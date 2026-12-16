"""Registered E1-B smoke and isolated machine-principal semantics checks. No user data."""
import json,sys,tempfile,secrets,random,shutil,os,time
from pathlib import Path
from native import requests,ports,certificate,binary,run,P,now
assert __debug__
def design():
    rows=[(c,first,trial) for c in ('same','distinct')for first in ('alpha','beta') for trial in range(3)]
    random.Random(20261215).shuffle(rows)
    return rows
def main(service,mode):
    with tempfile.TemporaryDirectory(prefix='reg1-oauth-') as tmp,requests.Session() as h:
        d=Path(tmp);finger=certificate(d);port,admin=ports(2);h.trust_env=False;h.verify=str(d/'cert.pem')
        url='https://127.0.0.1:'+str(port)
        mgr='https://127.0.0.1:'+str(admin)
        clients=[dict(client_id='reg1test'+str(i),client_secret=secrets.token_hex(32),response_types=[],grant_types=['client_credentials'],
            token_endpoint_auth_method='client_secret_basic',scope='alpha beta')for i in range(12)]
        if service=='hydra':
            def side(q):
                return dict(host='127.0.0.1',port=q,tls={'enabled':True,'cert':{'path':str(d/'cert.pem')},'key':{'path':str(d/'cert.key')}})
            cfg=dict(dsn='memory',serve=dict(public=side(port),admin=side(admin)),urls={'self':{'issuer':url+'/'},'login':url+'/login','consent':url+'/consent'},
                secrets=dict(system=[secrets.token_hex(32)]),strategies=dict(access_token='opaque'),log=dict(level='error'))
            (d/'lab.json').write_text(json.dumps(cfg))
            cmd=[binary('hydra'),'serve','all','--sqa-opt-out','--config',str(d/'lab.json')]
        else:
            assert service=='node'
            (d/'clients.json').write_text(json.dumps(dict(port=port,clients=clients)))
            cmd=[shutil.which('node'),str(P/'issuer.mjs')]
        with run(cmd,{},d,port):
            conf=h.get(url+'/.well-known/openid-configuration',timeout=10,allow_redirects=False)
            assert conf.status_code==200 and conf.json()['issuer'].rstrip('/')==url
            if service=='hydra':
                assert h.get(mgr+'/health/ready',timeout=10,allow_redirects=False).status_code==200
            if mode=='smoke':print(service,'ready, TLS OK');return
            token=conf.json()['token_endpoint'];revoke=conf.json()['revocation_endpoint']
            intro=mgr+'/admin/oauth2/introspect' if service=='hydra' else conf.json()['introspection_endpoint']
            assert token.startswith(url+'/') and revoke.startswith(url+'/') and (service=='hydra' or intro.startswith(url+'/'))
            path=P/mode;path.mkdir(exist_ok=True)
            with (path/(service+'.jsonl')).open('x',encoding='utf8') as f:
                print(json.dumps(dict(service=service,start=now(),tls_sha256=finger,issuer=url,token=token,revoke=revoke,introspection=intro)),file=f,flush=True)
                for i,(c,first,trial) in enumerate(design()):
                    client=clients[i];cid=client['client_id'];auth=(cid,client['client_secret'])
                    second=first if c=='same' else ('beta' if first=='alpha' else 'alpha')
                    row=dict(index=i,client=cid,condition=c,target=first,sibling=second,trial=trial,events=[],time=now())
                    def post(endpoint,kind,data,ca,slot):
                        start=time.perf_counter_ns()
                        res=h.post(endpoint,json=data if kind=='register' else None,data=None if kind=='register' else data,auth=ca,timeout=10,allow_redirects=False)
                        item=dict(operation=kind,slot=slot,http=res.status_code,duration_ns=time.perf_counter_ns()-start)
                        row['events'].append(item)
                        if not 200<=res.status_code<300:raise ValueError('unsuccessful endpoint')
                        return res
                    def issue(scope,slot):
                        rr=post(token,'issue',dict(grant_type='client_credentials',scope=scope),auth,slot).json()
                        row['events'][-1].update(wanted=scope,scope=rr.get('scope'),bearer=rr['token_type'].lower()=='bearer')
                        return rr['access_token']
                    def state(t,slot):
                        rr=post(intro,'introspect',dict(token=t),None if service=='hydra' else auth,slot).json()
                        row['events'][-1].update(active=rr['active'],scope=rr.get('scope'),same_client=rr.get('client_id')==cid)
                    try:
                        if service=='hydra':post(mgr+'/admin/clients','register',client,None,'client')
                        x=issue(first,'X');y=issue(second,'Y')
                        row['distinct']=x!=y
                        state(x,'X');state(y,'Y')
                        post(revoke,'revoke',dict(token=x),auth,'X')
                        state(x,'X');state(y,'Y')
                        xx=issue(first,'X2');row['fresh']=xx not in (x,y);state(xx,'X2')
                    except Exception as e:row['failure']=type(e).__name__
                    print(json.dumps(row,separators=(',',':')),file=f,flush=True)
                print(service,'recorded',len(design()),flush=True)
if __name__=='__main__':main(*sys.argv[1:])

