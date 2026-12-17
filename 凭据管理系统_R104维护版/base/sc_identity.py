"""Private loopback acceptance fixture. No existing Keycloak database, clients or users are used."""
from pathlib import Path
import base64,hashlib,hmac,ipaddress,json,os,secrets,shutil,ssl,subprocess,sys,threading,time,tempfile,datetime as dt
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs,urlencode,urlsplit
import requests
from cryptography import x509
from cryptography.hazmat.primitives import hashes,serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID
from auth_lifecycle.online_state.lab import free_port,protect_directory
ROOT=Path(__file__).resolve().parent
DIST=ROOT.parent/'auth-lifecycle'/'.runtime'/'l1'/'dist'
NODE_DEPS=Path(r'C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1130-87-0_26.1130.87.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules')
FLAGS=getattr(subprocess,'CREATE_NO_WINDOW',0)
def need(ok,why):
    if not ok:raise RuntimeError(why)
def token():return secrets.token_urlsafe(32)
def url64(b):return base64.urlsafe_b64encode(b).decode('ascii').rstrip('=')
def local_request(url,cert,method="GET",**kw):
    u=urlsplit(url)
    need(u.scheme=='https' and u.hostname=='127.0.0.1' and u.port is not None and u.username is None,'NON_LOCAL')
    with requests.Session() as client:
        client.trust_env=False
        return client.request(method,url,verify=str(cert),allow_redirects=False,timeout=kw.pop('timeout',12),**kw)
def tls(root):
    key=rsa.generate_private_key(public_exponent=65537,key_size=2048)
    now=dt.datetime.now(dt.timezone.utc)
    name=x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,"local-credential-test")])
    crt=(x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(key.public_key())
      .serial_number(x509.random_serial_number()).not_valid_before(now-dt.timedelta(minutes=5)).not_valid_after(now+dt.timedelta(days=1))
      .add_extension(x509.SubjectAlternativeName([x509.IPAddress(ipaddress.ip_address('127.0.0.1'))]),False)
      .add_extension(x509.BasicConstraints(ca=True,path_length=0),True).sign(key,hashes.SHA256()))
    pub=root/'leaf.pem';priv=root/'tls.key'
    pub.write_bytes(crt.public_bytes(serialization.Encoding.PEM))
    priv.write_bytes(key.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.PKCS8,serialization.NoEncryption()))
    pin=base64.b64encode(hashlib.sha256(key.public_key().public_bytes(serialization.Encoding.DER,serialization.PublicFormat.SubjectPublicKeyInfo)).digest()).decode()
    return pub,priv,pin

class Realm:
    def __init__(self,root):
        self.root=Path(root);self.cert,self.priv,self.pin=tls(root)
        self.proc=None;self.log=None
        self.base='https://127.0.0.1:'+str(free_port())
        self.issuer=self.base+'/realms/credential-lab'
        self.ep=self.issuer+'/protocol/openid-connect'
        self.password=token();self.user='student-demo';self.clients={'publisher':token(),'reader':token()}
        self.permissions={'publisher':['docs.read','notes.write','updates.read'],'reader':['updates.read']}
        self.sessions={};self.sub=None
    def start(self,cb):
        self.redirect=cb+'/cb'
        home=self.root/'kc';home.mkdir()
        src=DIST/'keycloak'/'keycloak-26.8.1'
        java=DIST/'java/jdk-21.0.9+10-jre/bin/java.exe'
        need((src/'lib/quarkus-run.jar').is_file() and java.is_file(),'MISSING_KEYCLOAK_OR_JAVA')
        for d in ['conf','data/import','providers','themes','bin']:(home/d).mkdir(parents=True)
        shutil.copytree(src/'lib',home/'lib',ignore=shutil.ignore_patterns('*.log'))
        shutil.copyfile(src/'conf/cache-ispn.xml',home/'conf/cache-ispn.xml')
        (home/'conf/keycloak.conf').write_text('',encoding='ascii')
        self.home=home
        def scope(name):return {'name':name,'protocol':'openid-connect','attributes':{'include.in.token.scope':'true','display.on.consent.screen':'true'}}
        spec={'realm':'credential-lab','enabled':True,'registrationAllowed':False,'sslRequired':'all','accessTokenLifespan':300,
              'revokeRefreshToken':True,'refreshTokenMaxReuse':0,
              'users':[{'username':self.user,'firstName':'Local','lastName':'Study','email':'study@example.test','emailVerified':True,
                'enabled':True,'requiredActions':[],'credentials':[{'type':'password','value':self.password,'temporary':False}]}],
              'clientScopes':[scope(k) for k in self.permissions['publisher']],
              'clients':[dict(clientId=cid,publicClient=False,enabled=True,secret=sec,
                 standardFlowEnabled=True,directAccessGrantsEnabled=False,implicitFlowEnabled=False,fullScopeAllowed=False,
                 serviceAccountsEnabled=False,protocol='openid-connect',redirectUris=[self.redirect],defaultClientScopes=[],
                 optionalClientScopes=self.permissions[cid],attributes={'pkce.code.challenge.method':'S256'},
                 protocolMappers=[{'name':'recipient','protocol':'openid-connect','protocolMapper':'oidc-audience-mapper',
                  'config':{'included.client.audience':cid,'access.token.claim':'true','introspection.token.claim':'true'}},
                  {'name':'subject','protocol':'openid-connect','protocolMapper':'oidc-sub-mapper','config':{'access.token.claim':'true','introspection.token.claim':'true'}},
                  {'name':'demo-username','protocol':'openid-connect','protocolMapper':'oidc-usermodel-property-mapper',
                  'config':{'user.attribute':'username','claim.name':'preferred_username','jsonType.label':'String',
                            'id.token.claim':'true','access.token.claim':'true','userinfo.token.claim':'true','introspection.token.claim':'true'}}])for cid,sec in self.clients.items()]}
        file=home/'data/import/credential-lab-realm.json'
        file.write_text(json.dumps(spec),encoding='utf-8')
        opts=[str(java),'-Xms96m','-Xmx512m','-XX:ActiveProcessorCount=4','-Djava.awt.headless=true',
           '-Djava.util.concurrent.ForkJoinPool.common.threadFactory=io.quarkus.bootstrap.forkjoin.QuarkusForkJoinWorkerThreadFactory',
           '-Dkc.home.dir='+str(home),'-Djboss.server.config.dir='+str(home/'conf'),'-Dkeycloak.theme.dir='+str(home/'themes'),
           '-Djava.util.logging.manager=org.jboss.logmanager.LogManager','-Dquarkus-log-max-startup-records=10000','-Dpicocli.disable.closures=true',
           '-cp',str(home/'lib/quarkus-run.jar'),'io.quarkus.bootstrap.runner.QuarkusEntryPoint',
           'start-dev','--import-realm','--http-enabled=false','--http-host=127.0.0.1','--cache=local','--hostname='+self.base,
           '--https-port='+str(urlsplit(self.base).port),'--https-certificate-file='+str(self.cert),'--https-certificate-key-file='+str(self.priv)]
        self.log=(home/'server.log').open('wb')
        env={k:v for k,v in os.environ.items() if not k.upper().startswith(('KC_','QUARKUS_','KEYCLOAK','JAVA_TOOL','JDK_JAVA','_JAVA'))}
        self.proc=subprocess.Popen(opts,cwd=home,env=env,stdout=self.log,stderr=subprocess.STDOUT,creationflags=FLAGS)
        until=time.monotonic()+100
        while time.monotonic()<until:
            if self.proc.poll() is not None:
                if self.proc.returncode==10 and '-Dkc.config.built=true' not in opts:
                    opts.insert(1,'-Dkc.config.built=true')
                    self.proc=subprocess.Popen(opts,cwd=home,env=env,stdout=self.log,stderr=subprocess.STDOUT,creationflags=FLAGS)
                    continue
                raise RuntimeError('PROVIDER_START')
            try:
                r=local_request(self.issuer+'/.well-known/openid-configuration',self.cert,timeout=2)
                if r.status_code==200:
                    cfg=r.json()
                    need(cfg['issuer']==self.issuer and cfg['token_endpoint']==self.ep+'/token' and cfg['authorization_endpoint']==self.ep+'/auth' and 'S256'in cfg['code_challenge_methods_supported'],'ISSUER')
                    return
            except requests.RequestException:pass
            time.sleep(.5)
        raise RuntimeError('PROVIDER_TIMEOUT')
    def close(self):
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
            try:self.proc.wait(timeout=7)
            except subprocess.TimeoutExpired:self.proc.kill();self.proc.wait(timeout=5)
        if self.log:self.log.close()
    def browser(self,url,kind,password):
        data=dict(url=url,kind=kind,username=self.user,password=password,pin=self.pin,site=self.redirect[:-3])
        child=subprocess.run(['node',str(ROOT/'site_browser.cjs')],cwd=ROOT,env={**os.environ,'NODE_PATH':str(NODE_DEPS)},
                   input=json.dumps(data).encode(),capture_output=True,timeout=55,creationflags=FLAGS)
        need(child.returncode==0,'BROWSER_'+kind.upper())
        return json.loads(child.stdout)
    def oidc(self,cid,collector,password):
        state=token();verifier=token()
        collector.expect(state,self.issuer)
        args=dict(client_id=cid,redirect_uri=self.redirect,response_type='code',scope=' '.join(['openid']+self.permissions[cid]),
             state=state,code_challenge_method='S256',code_challenge=url64(hashlib.sha256(verifier.encode()).digest()))
        self.browser(self.ep+'/auth?'+urlencode(args),'oauth',password)
        code=collector.collect(state)
        self.exchange(cid,dict(grant_type='authorization_code',code=code,code_verifier=verifier,redirect_uri=self.redirect))
    def exchange(self,cid,data):
        r=local_request(self.ep+'/token',self.cert,'POST',auth=(cid,self.clients[cid]),data=data)
        need(r.status_code==200,'TOKEN_EXCHANGE')
        v=r.json()
        need(v['token_type'].lower()=='bearer' and set(v['scope'].split())==set(['openid']+self.permissions[cid]),'SCOPE')
        fact=self.inspect(cid,v['access_token'])
        need(fact.get('active') and fact.get('iss')==self.issuer and fact.get('client_id')==cid and fact.get('azp')==cid and cid in ([fact['aud']] if isinstance(fact.get('aud'),str) else fact.get('aud',[])) and fact.get('preferred_username')==self.user,'ACCOUNT')
        need(self.sub is None or self.sub==fact['sub'],'ACCOUNT_CHANGED')
        self.sub=fact['sub']
        self.sessions[cid]=(v['access_token'],v['refresh_token'])
    def inspect(self,cid,access):
        r=local_request(self.ep+'/token/introspect',self.cert,'POST',auth=(cid,self.clients[cid]),data={'token':access})
        need(r.status_code==200,'INTROSPECT')
        return r.json()
    def refresh(self,cid):
        at,rt=self.sessions[cid]
        self.exchange(cid,dict(grant_type='refresh_token',refresh_token=rt))
        need(self.sessions[cid][1]!=rt,'REFRESH_NOT_ROTATED')
        return not self.inspect(cid,rt).get('active',True)
    def retire(self,cid):
        at,rt=self.sessions[cid]
        r=local_request(self.ep+'/revoke',self.cert,'POST',auth=(cid,self.clients[cid]),data=dict(token=rt,token_type_hint='refresh_token'))
        need(r.status_code==200,'REVOCATION_RESPONSE')
        return dict(access_inactive=self.inspect(cid,at).get('active') is False,
                    refresh_inactive=self.inspect(cid,rt).get('active') is False)
