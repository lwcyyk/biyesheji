"""Only a fixture adapter, existing planners and independent scoring. No action selection."""
import sys,json,csv,hashlib,traceback
from pathlib import Path
P=Path(__file__).resolve().parent
A=P.parents[1]/'全生命周期密码与凭据管理系统_整合版'
assert __debug__
for file,sha in json.loads((A/'core.sha256.json').read_text()).items():
    assert hashlib.sha256((A/'core'/file).read_bytes()).hexdigest()==sha
sys.path[:0]=[str(A/'core/src'),str(A/'ab3')]
from auth_lifecycle.a import compiler,audit,candidate,joint_reference,runtime
from independent import exact
def op(name,fee=0,q=0):
    return dict(interface=name,approval='owner',approvals=fee,requests=q)
def fixture(h,cap):
    gr='abcde'[:int(h['m'])]
    worlds={}; edges={}
    for j,(alive,obs) in enumerate(zip(h['survivors'].split('|'),h['labels'].split('|'),strict=True)):
        w='w'+str(j)
        live=set(alive.replace('-',''))
        # Unused dummy keeps the second revocation domain nonempty, even after total loss.
        c={g:dict(account='synthetic',type='grant',scope=['read'],token_labels=['at_'+g],issue=op('issue_'+g,1,1)) for g in gr+'z_' }
        tasks={t:dict(account='synthetic',permissions=['read']) for t in ('A','B')}
        paths={g:dict(task='A' if g=='z' else 'B',grants=[g],environment='direct',delegate=op('give_'+g)) for g in gr+'z'}
        units={u:dict(affects=sorted(members),verified=True,evidence='synthetic/'+w,coverage='all_material',revoke=op('stop_'+u,0,1) if u=='cut' else None) for u,members in [('cut',set(gr+'z')-live),('survivors',live|{'_'})]}
        worlds[w]=dict(schema='auth-lifecycle-b/1',tasks=tasks,credentials=c,revocations=units,
            environments=dict(direct=dict(kind='direct',controlled=False,create=op('open'),stop=None)),paths=paths,
            scenarios=dict(keepB=dict(local=[],remote=['A'],preserve=['B'])),approved=['owner'],
            budgets=dict(approvals=cap,requests=8,isolated_environments=0,units=2),horizon=1)
        edges[w]=[[dict(observation=y,to_world=w,sessions=[],withdraw=[]) for y in obs]]
    return dict(schema='auth-lifecycle-a/1',account='synthetic',caller='test',worlds=worlds,initial=list(worlds),scenario='keepB',
      probes=dict(view=dict(operation=op('view',0,1),phase='before',caller='test',scope=['/revocations'],outcomes=edges)),
      cleanups={},faults={},budget=dict(requests=8,approvals=cap),horizon=3)
def test(h,b):
    result={'id':h['id'],'cap':b,'methods':{}}
    try:
        source=fixture(h,b)
        a=compiler.compile_model(source,node_limit=20000)
        assert a.status=='COMPILED',repr(a)[:300]
        z=a.bundle
        result.update(source=source,digest=z['source_digest'],audit=audit.check_compilation(z)['verdict'])
        assert result['audit']=='ACCEPTED'
        for name in ('AB1','A1','B-A','R-J','R-control'):
            out=joint_reference.solve(z,use_probes=name=='R-J') if name.startswith('R-') else candidate.solve(z,method='B-A' if name=='B-A' else 'A1',feedback=name=='AB1')
            r=runtime.evaluate(z,out)
            result['methods'][name]=dict(solver=out.status,why=out.reason,policy=out.policy,status=r['status'],safety=r['safety_counterexamples'],
               traces=[{k:t[k] for k in ('initial_world','configuration','requests','approval_charges','completion','G','unresolved_obligations','history')} for t in r['traces']],
               Q=r.get('C_Q') if r['completion'] else None,check=r.get('policy_check'),nodes=out.stats)
        for scope in ('joint','control'):
            r=exact(z,scope=scope)
            result[scope]={k:r[k] for k in ('status','value','reference_states')}
    except Exception:
        result['error']=traceback.format_exc()
    return result
if __name__=='__main__':
    for h in csv.DictReader((P/'H.csv').open(encoding='utf8')):
        for b in range(1,int(h['m'])+2):
            print(json.dumps(test(h,b),separators=(',',':')),flush=True)
