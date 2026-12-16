"""REG2. Local synthetic test worlds only. Policy worker never receives attributes or final checks."""
import hashlib,json,secrets,itertools,sys,os,subprocess,tempfile,random,time,contextlib,copy
from pathlib import Path
P=Path(__file__).resolve().parent
D=P.parent/'.runtime'
W=P.parents[1]/'授权预算与隐私披露_正式研究_2026-12-15/holdout'
sys.path[:0]=[str(D),str(W)]
import cedarpy,requests
from native import certificate,ports,run,sha,now,read
assert __debug__
def worlds(fam):
    # Direct histories: F visits all pairs, R the five adjacent pairs.
    names='abcd' if fam=='F' else 'abcde'
    for i in range(6 if fam=='F' else 5):
        eligible=('ab','ac','ad','bc','bd','cd')[i] if fam=='F' else ('ab','bc','cd','de','ea')[i]
        claims={}
        for label in names+'z_':
            good=label in eligible
            claims[label]=dict(age=59 if good else 60,epoch=2 if good or ord(label)%2 else 1,
                 aud=['common']+(['notes:7'] if good or ord(label)%2==0 else []))
        yield dict(family=fam,claims=claims,grants={c:False for c in claims},cut=False)
def series():
    table=[]
    for f in 'FR':
        for ix,obj in enumerate(worlds(f)):
            for b in range(1,6 if f=='F' else 7):
                for m in ('AB1','A1','B-A','R-J','R-control'):
                    table.append((f+str(b)+'/'+m,ix,obj))
    random.Random(20261216).shuffle(table)
    return table
class Embedded:
    def __init__(self):
        self.policy=cedarpy.PolicySet.from_str((P/'rule.cedar').read_text(encoding='utf8'))
    def update(self,mode,label,data):
        if mode=='place':self.obj=copy.deepcopy(data)
        elif mode=='grant':self.obj['grants'][label]=True
        elif mode=='cut':self.obj['cut']=True
        else:raise AssertionError(mode)
        def entity(k,name,attr):return dict(uid=dict(type=k,id=name),attrs=attr,parents=[])
        ents=[entity('File','notes:7',dict(cut=self.obj['cut'],family=self.obj['family']))]+[
             entity('Credential',c,dict(**v,granted=self.obj['grants'][c]))for c,v in self.obj['claims'].items()]
        self.handle=cedarpy.Entities.from_json_str(json.dumps(ents))
        return True,dict(entity_count=len(self.handle),state_digest=sha(str(self.handle).encode()))
    def ask(self,mode,label):
        rq=dict(principal='Credential::"'+label+'"',action='Action::"'+mode+'"',resource='File::"notes:7"',context={})
        ans=cedarpy.is_authorized(rq,self.policy,self.handle)
        assert not ans.diagnostics.errors
        return ans.decision==cedarpy.Decision.Allow,dict(decision=ans.decision.value,query=rq)
class Remote:
    def __init__(self,host,session):self.host=host;self.h=session
    def update(self,mode,label,data):
        tail={'place':'','grant':'/grants/'+label,'cut':'/cut'}[mode]
        z=self.h.put(self.host+'/v1/data/ins'+tail,json=data if mode=='place' else True,timeout=10,allow_redirects=False)
        if z.status_code!=204:raise ValueError('put status '+str(z.status_code))
        return True,dict(http=204,path=tail)
    def ask(self,mode,label):
        body=dict(input=dict(op=mode,id=label))
        z=self.h.post(self.host+'/v1/data/testcase/allow',json=body,timeout=10,allow_redirects=False)
        if z.status_code!=200:raise ValueError('ask status '+str(z.status_code))
        answer=z.json()['result']
        assert type(answer)==bool
        return answer,dict(http=z.status_code,request=body,response=z.json(),response_sha256=sha(z.content))
@contextlib.contextmanager
def backend(engine):
    if engine=='cedar':
        yield Embedded(),dict(kind='embedded',file='rule.cedar')
        return
    assert engine=='opa'
    assert sha((D/'opa.exe').read_bytes())==read(P/'opa.json')['sha256']
    with tempfile.TemporaryDirectory(prefix='REG2-') as root,requests.Session() as session:
        d=Path(root); fingerprint=certificate(d);port=ports(1)[0];key=secrets.token_hex(24)
        session.trust_env=False;session.verify=str(d/'cert.pem');session.headers['Authorization']='Bearer '+key
        (d/'testauth.rego').write_text('package system.authz\nimport rego.v1\ndefault allow := false\nallow if { input.identity == "'+key+'" }\n')
        cmd=[str(D/'opa.exe'),'run','--server','--skip-version-check','--addr','127.0.0.1:'+str(port),'--tls-cert-file',str(d/'cert.pem'),
           '--tls-private-key-file',str(d/'cert.key'),'--min-tls-version','1.3','--log-level','error','--authentication','token','--authorization','basic',str(d/'testauth.rego'),str(P/'rule.rego')]
        with run(cmd,{},d,port):
            host='https://127.0.0.1:'+str(port)
            r=session.get(host+'/health',timeout=10,allow_redirects=False)
            assert r.status_code==200,r.status_code
            yield Remote(host,session),dict(kind='server',fingerprint=fingerprint,origin=host)
@contextlib.contextmanager
def worker():
    with subprocess.Popen([sys.executable,'-I','-B',str(P/'follow.py')],text=True,encoding='utf8',stdin=subprocess.PIPE,stdout=subprocess.PIPE,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0)) as ch:
        try:yield ch
        finally:
            ch.stdin.close()
            try:ch.wait(timeout=5)
            except subprocess.TimeoutExpired:ch.kill();ch.wait()
def take(api,proc,case):
    key,i,data=case
    log=dict(key=key,world=i,attributes=data,at=now(),events=[])
    def op(mode,id,stage):
        st=time.perf_counter_ns()
        item=dict(op=mode,id=id,stage=stage)
        log['events'].append(item)
        val,receipt=api.ask(mode,id) if mode in ('probe','read') else api.update(mode,id,data)
        ns=time.perf_counter_ns()-st
        item.update(ok=val,receipt=receipt,ns=ns)
        if ns>10_000_000_000:raise TimeoutError()
        return val
    def audit(stage):
        for j in data['claims']:op('read',j,stage)
    def tell(v):
        proc.stdin.write(json.dumps(v)+'\n');proc.stdin.flush()
    try:
        tell(key)
        for n in range(10):
            act,j=json.loads(proc.stdout.readline())
            if act in ('NO_DISPATCH','DONE'):
                log['status']=act;return log
            if n==0:op('place','-','setup')
            if act=='cut':audit('before')
            val=op(act,j,'charged')
            tell(val)
            if act=='cut':audit('after')
        raise ValueError('message bound')
    except Exception as e:
        log.update(status='ERROR',error=type(e).__name__);return log
if __name__=='__main__':
    engine,output=sys.argv[1:3]
    with backend(engine) as (api,meta):
        if output=='preflight':print(engine,'interface ready');sys.exit()
        from lock import validate
        validate()
        (P/output).mkdir(exist_ok=True)
        with worker() as proc,(P/output/(engine+'.jsonl')).open('x',encoding='utf8') as f:
            print(json.dumps(dict(engine=engine,meta=meta,start=now())),file=f,flush=True)
            for case in series():
                row=take(api,proc,case)
                print(json.dumps(row,separators=(',',':')),file=f,flush=True)
                if row['status']=='ERROR':raise RuntimeError('retained failure')
        print(engine,'recorded',len(series()),flush=True)
