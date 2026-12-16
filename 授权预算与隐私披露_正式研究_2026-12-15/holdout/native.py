"""REG1 stock service tests, synthetic subjects and private loopback instances only."""
import contextlib,hashlib,ipaddress,json,os,random,secrets,socket,subprocess,sys,tempfile,time,ssl
from datetime import datetime,timezone,timedelta
from pathlib import Path
from itertools import combinations
import requests
from cryptography import x509
from cryptography.hazmat.primitives import serialization,hashes
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID
P=Path(__file__).resolve().parent
D=P.parent/'.runtime'
assert __debug__
def sha(b):return hashlib.sha256(b).hexdigest()
def now():return datetime.now(timezone.utc).isoformat()
def read(p):return json.loads(p.read_text(encoding='utf8'))
def binary(service):
    p=D/(service+'.exe')
    assert sha(p.read_bytes())==read(P/(service+'.pin.json'))['sha256']
    return str(p)
def ports(n):
    with contextlib.ExitStack() as stack:
        sockets=[stack.enter_context(socket.socket()) for i in range(n)]
        for s in sockets:s.bind(('127.0.0.1',0))
        return [s.getsockname()[1] for s in sockets]
def certificate(d):
    k=rsa.generate_private_key(public_exponent=65537,key_size=2048)
    n=x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,'127.0.0.1')])
    ts=datetime.now(timezone.utc)
    cert=(x509.CertificateBuilder().subject_name(n).issuer_name(n).public_key(k.public_key()).serial_number(x509.random_serial_number())
      .not_valid_before(ts-timedelta(minutes=3)).not_valid_after(ts+timedelta(hours=2))
      .add_extension(x509.SubjectAlternativeName([x509.IPAddress(ipaddress.ip_address('127.0.0.1'))]),critical=False)
      .add_extension(x509.BasicConstraints(ca=True,path_length=None),critical=True).sign(k,hashes.SHA256()))
    (d/'cert.pem').write_bytes(cert.public_bytes(serialization.Encoding.PEM))
    (d/'cert.key').write_bytes(k.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.PKCS8,serialization.NoEncryption()))
    return cert.fingerprint(hashes.SHA256()).hex()
@contextlib.contextmanager
def run(cmd,env,d,port):
    env={**os.environ,**env}
    with (d/'server.log').open('wb') as log:
        proc=subprocess.Popen(cmd,env=env,cwd=d,stdout=log,stderr=log,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        try:
            until=time.monotonic()+30
            while time.monotonic()<until:
                if proc.poll() is not None:
                    lines=(d/'server.log').read_text(encoding='utf8',errors='replace').splitlines()
                    print('startup error categories', [s for s in ['flag','datastore','configuration','not supported','TLS','migration','issuer','error','unknown','Secret','failed','memory','SyntaxError','module','TypeError','invalid','required'] if s.lower() in ' '.join(lines).lower()],flush=True)
                    raise RuntimeError('process_exit_'+str(proc.returncode))
                try:
                    with socket.create_connection(('127.0.0.1',port),timeout=.25):break
                except OSError:time.sleep(.1)
            else:raise TimeoutError('startup')
            yield proc
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:proc.wait(timeout=8)
                except subprocess.TimeoutExpired:proc.kill();proc.wait(timeout=5)
def attr(name,kind):
    direct={'this':{}}
    binary={'intersection' if kind=='J' else 'difference':{'child':[{'computedUserset':{'relation':'base'}},{'computedUserset':{'relation':'permit' if kind=='J' else 'veto'}}]}}
    if kind=='V':
        binary={'difference':dict(zip(('base','subtract'),binary['difference']['child']))}
    # a base member may be direct, hold an independent anchor, or inherit from the parent
    base={'union':{'child':[{'computedUserset':{'relation':r}} for r in ('direct','anchor')]+[
       {'tupleToUserset':{'tupleset':{'relation':'via'},'computedUserset':{'relation':'effective'}}}]}}
    return {'type':'unit','relations':{'base':base,'direct':direct,'permit':direct,'veto':direct,'anchor':direct,'effective':binary,'via':direct},
      'metadata':{'relations':{n:{'directly_related_user_types':[{'type':'unit' if n=='via' else 'actor'}]} for n in ('direct','permit','veto','anchor','via')}}}
class API:
    def __init__(self,service,kind,base,http):
        self.service=service;self.kind=kind;self.base=base;self.http=http;self.fga=service=='openfga';self.log=[]
    def post(self,url,body):
        a=time.perf_counter_ns()
        r=self.http.post(self.base+url,json=body,timeout=10,allow_redirects=False)
        entry=dict(url=url,request=body,http=r.status_code,elapsed_ns=time.perf_counter_ns()-a,sha=sha(r.content))
        self.log.append(entry)
        if r.status_code not in (200,201,204):
            try:code=str(r.json().get('code','-'))[:60]
            except Exception:code='format'
            raise RuntimeError('HTTP_'+str(r.status_code)+'_'+code)
        result=r.json() if r.content else {}
        entry['response']=result
        return result
    def setup(self):
        if self.fga:
            self.db='/stores/'+self.post('/stores',{'name':'thesis-reg-one'})['id']
            body={'schema_version':'1.1','type_definitions':[{'type':'actor'},attr('unit',self.kind)]}
            self.model=self.post(self.db+'/authorization-models',body)['authorization_model_id']
        else:
            op='& permit' if self.kind=='J' else '- veto'
            schema='definition actor {}\ndefinition unit {\n relation direct: actor\n relation via: unit\n permission base = direct + anchor + via->effective\n relation permit: actor\n relation veto: actor\n relation anchor: actor\n permission effective = base '+op+'\n}'
            self.post('/v1/schema/write',{'schema':schema})
    def edit(self,edges,remove=False):
        if self.fga:
            ts=[dict(user='actor:alice' if src=='' else 'unit:'+src,relation=rel,object='unit:'+u) for u,rel,src in edges]
            self.post(self.db+'/write',{'authorization_model_id':self.model,('deletes' if remove else 'writes'):{'tuple_keys':ts}})
        else:
            a=[]
            for u,rel,src in edges:
                sub={'object':{'objectType':'actor','objectId':'alice'}}
                if src:
                    sub={'object':{'objectType':'unit','objectId':src}}
                a.append(dict(operation='OPERATION_DELETE' if remove else 'OPERATION_CREATE',
                   relationship=dict(resource=dict(objectType='unit',objectId=u),relation=rel,subject=sub)))
            self.post('/v1/relationships/write',{'updates':a})
    def check(self,u,rel='effective'):
        if self.fga:
            r=self.post(self.db+'/check',dict(authorization_model_id=self.model,tuple_key={'user':'actor:alice','object':'unit:'+u,'relation':rel},consistency='HIGHER_CONSISTENCY'))
            x=r['allowed']
            if type(x)!=bool:raise ValueError('check')
            return x
        r=self.post('/v1/permissions/check',dict(consistency=dict(fullyConsistent=True),resource=dict(objectType='unit',objectId=u),
                 permission=rel,subject={'object':dict(objectType='actor',objectId='alice')}))
        return {'PERMISSIONSHIP_HAS_PERMISSION':True,'PERMISSIONSHIP_NO_PERMISSION':False}[r['permissionship']]
@contextlib.contextmanager
def serve(service,kind):
    with tempfile.TemporaryDirectory(prefix='reg1-e1-') as tmp,requests.Session() as http:
        d=Path(tmp);finger=certificate(d)
        h,g=ports(2); key=secrets.token_hex(24)
        http.trust_env=False;http.verify=str(d/'cert.pem');http.headers['Authorization']='Bearer '+key
        if service=='openfga':
            cmd=[binary(service),'run','--http-addr',f'127.0.0.1:{h}','--grpc-addr',f'127.0.0.1:{g}','--datastore-engine','memory',
             '--playground-enabled=false','--metrics-enabled=false','--authn-method=preshared','--http-tls-enabled=true',
             '--http-tls-cert',str(d/'cert.pem'),'--http-tls-key',str(d/'cert.key')]
            env={'OPENFGA_AUTHN_PRESHARED_KEYS':key}
        else:
            cmd=[binary(service),'serve','--grpc-addr',f'127.0.0.1:{g}','--http-enabled','--http-addr',f'127.0.0.1:{h}',
                 '--http-tls-cert-path',str(d/'cert.pem'),'--http-tls-key-path',str(d/'cert.key'),'--datastore-engine','memory',
                 '--telemetry-endpoint=','--metrics-enabled=false','--dispatch-cluster-enabled=false']
            env={'SPICEDB_GRPC_PRESHARED_KEY':key}
        with run(cmd,env,d,h):
            api=API(service,kind,f'https://127.0.0.1:{h}',http)
            api.finger=finger
            yield api
def sample(a,i,s,t):
    # Use the native parent relation in both schemas.
    p='r'+str(i)+'_';r=p+'a';v=p+'b'
    edges=[(r,'direct',''),(v,'direct',''),(p+'negative','direct','')]
    gates=[r,v]
    for j in range(5):
        branch=r if j not in s else v if j not in t else ''
        mid=p+'level'+str(j);end=p+'path'+str(j)
        edges.extend([(mid,'via' if branch else 'anchor',branch),(end,'via',mid)])
        gates.extend([mid,end])
    if a.kind=='J':edges.extend((g,'permit','') for g in gates)
    else:edges.append((p+'negative','veto',''))
    a.edit(edges)
    def snap():
        return [a.check(k) for k in [r,v]+[p+'path'+str(j) for j in range(5)]]
    def cut(obj):
        if a.kind=='J':a.edit([(obj,'direct','')],True)
        else:a.edit([(obj,'veto','')])
    control=a.check(p+'negative')
    begin=snap()
    cut(r)
    first=snap()
    # Only the observed first-stage mask decides the index. No truth label in this query.
    j=next(k for k,b in enumerate(first[2:]) if b)
    label=a.check(p+'level'+str(j),'anchor')
    cut(v)
    return dict(guard=control,initial=begin,first=first,observed_anchor=label,last=snap())
def cases():
    out=[]
    for panel,n in [('P',4),('Q',3)]:
        for s in combinations(range(5),n):
            for t in combinations(s,2):out.append((panel,s,t))
    random.Random(20261215).shuffle(out)
    return out
def main():
    service,kind,mode=sys.argv[1:4]
    if mode=='schema':
        with serve(service,kind) as a:
            try:a.setup()
            except Exception:
                if a.log:print(a.log[-1]['url'],a.log[-1]['http'])
                raise
            print('schema',service,kind,'OK')
        return
    output=P/mode
    output.mkdir(exist_ok=True)
    with (output/(service+kind+'.jsonl')).open('x',encoding='utf8') as f:
        def save(row):
            print(json.dumps(row,separators=(',',':')),file=f,flush=True)
        with serve(service,kind) as a:
            a.setup()
            save(dict(service=service,kind=kind,tls_sha256=a.finger,start=now(),setup=a.log))
            for i,(panel,s,t) in enumerate(cases()):
                a.log=[];result=dict(index=i,panel=panel,S=s,T=t,at=now())
                try:result.update(sample(a,i,s,t))
                except Exception as e:
                    result.update(failure=type(e).__name__,reason=str(e)[:80] if type(e)==RuntimeError else 'execution')
                result.update(events=a.log)
                save(result)
                if result.get('failure'):raise RuntimeError('Stop on first failed interface. Retain remaining denominators.')
            print(service,kind,'recorded',len(cases()),flush=True)
if __name__=='__main__':main()
