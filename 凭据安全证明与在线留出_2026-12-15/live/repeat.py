"""REG2B. The same precomputed actions and stock engines, a single projection per fresh process."""
from pathlib import Path
from contextlib import contextmanager
import os,sys,subprocess,hashlib,json,tempfile,ast,datetime
from collect import series,backend,now,P
from lock import validate,hashfile
assert __debug__
def project(p,menu):
    if p is None:return None
    if p['kind']=='done':return dict(kind='done')
    a=p['action']
    if a in menu:assert isinstance(menu[a],list)
    return dict(kind='act',action=a,children={k:project(v,menu)for k,v in p['children'].items()})
def payload(plan):
    menu=plan['menu']
    policy=project(plan['policy'],menu)
    allowed={k:v for k,v in menu.items() if '"'+k+'"' in json.dumps(policy)}
    msg=json.dumps({'policy':policy,'menu':allowed,**({'status':'IMPOSSIBLE'} if policy is None else {})},sort_keys=True,separators=(',',':'))
    assert not any(x in msg for x in ['model_Q','belief','optimal','method','world','source','remaining','digest'])
    return msg
source=(P/'follow.py').read_text(encoding='utf8')
funcs=[ast.get_source_segment(source,n)for n in ast.parse(source).body if isinstance(n,ast.FunctionDef)and n.name in ('path','send')]
assert len(funcs)==2
program='import sys,json\n'+'\n'.join(funcs)+'\nprint(json.dumps([path(json.loads(sys.stdin.readline()),send),"-"]),flush=True)\n'
@contextmanager
def trial():
    clean={k:v for k,v in os.environ.items() if k.upper() in ('SYSTEMROOT','WINDIR','SYSTEMDRIVE')}
    with tempfile.TemporaryDirectory(prefix='blind-case-') as tmp,subprocess.Popen([sys.executable,'-I','-B','-S','-c',program],text=True,stdin=subprocess.PIPE,stdout=subprocess.PIPE,cwd=tmp,env=clean,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0)) as pr:
        try:yield pr
        finally:
            pr.stdin.close()
            try:pr.wait(timeout=10)
            except subprocess.TimeoutExpired:pr.kill();pr.wait()
def run_one(api,proc,case,plan):
    key,i,data=case
    import time
    msg=payload(plan)
    sent=[]
    log=dict(key=key,world=i,attributes=data,at=now(),events=[],initial_sha=hashlib.sha256(msg.encode()).hexdigest(),answers=sent)
    b=int(key[1]);q=8
    def op(mode,j,stage):
        nonlocal b,q
        st=time.perf_counter_ns()
        item=dict(op=mode,id=j,stage=stage,before=[b,q])
        log['events'].append(item)
        if stage=='charged':q-=1;b-=int(mode=='grant')
        assert min(b,q)>=0
        ok,receipt=api.ask(mode,j) if mode in ('probe','read') else api.update(mode,j,data)
        item.update(ok=ok,receipt=receipt,ns=time.perf_counter_ns()-st,after=[b,q])
        if item['ns']>10_000_000_000:raise TimeoutError()
        return ok
    def audit(stage):
        for j in data['claims']:op('read',j,stage)
    try:
        proc.stdin.write(msg+'\n');proc.stdin.flush()
        for n in range(10):
            action,j=json.loads(proc.stdout.readline())
            if action in ('NO_DISPATCH','DONE'):
                log.update(status=action,remaining=[b,q]);return log
            if n==0:op('place','-','setup')
            if action=='cut':audit('before')
            bit=op(action,j,'charged')
            assert type(bit)==bool
            sent.append(bit);proc.stdin.write(json.dumps(bit)+'\n');proc.stdin.flush()
            if action=='cut':audit('after')
        raise ValueError('message bound')
    except Exception as e:log.update(status='ERROR',error=type(e).__name__);return log
def main(name):
    stamp=validate()
    dst=P/name;dst.mkdir(exist_ok=False)
    hashes={k:hashfile(P/k) for k in ('REG2B.md','repeat.py','repeat_check.py','freeze.json')}
    (dst/'before.json').write_text(json.dumps(dict(time=now(),parent=stamp,hashes=hashes,worker_sha=hashlib.sha256(program.encode()).hexdigest()),indent=2),encoding='utf8')
    table=json.loads((P/'strategies.json').read_text(encoding='utf8'))
    for engine in ['opa','cedar']:
        with backend(engine)as (api,meta),(dst/(engine+'.jsonl')).open('x',encoding='utf8')as f:
            print(json.dumps(dict(engine=engine,meta=meta,start=now())),file=f,flush=True)
            for case in series():
                with trial()as pr:r=run_one(api,pr,case,table[case[0]])
                print(json.dumps(r,separators=(',',':')),file=f,flush=True)
                if r['status']=='ERROR':raise RuntimeError('failure retained')
        print(engine,'OK',flush=True)
if __name__=='__main__':main(sys.argv[1])

