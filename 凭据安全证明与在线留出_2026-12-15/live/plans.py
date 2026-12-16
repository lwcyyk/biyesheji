"""Only the original planners produce decisions. This fixture supplies possible worlds, never an actual-world index."""
import sys,json,itertools,copy,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parents[1]/'学位论文与独立验证_2026-12-15/experiment'))
from contracts import fixture,compiler,audit,candidate,joint_reference,runtime,exact
assert __debug__
METHODS=('AB1','A1','B-A','R-J','R-control')
def possible(f):
    return list(itertools.combinations('abcd',2)) if f=='F' else [tuple('abcde'[i]+'abcde'[(i+1)%5])for i in range(5)]
def setup(f,b):
    ws=possible(f)
    contract=fixture(dict(m=4 if f=='F' else 5,survivors='|'.join(''.join(w)for w in ws),labels='|'.join('n'for w in ws)),b)
    template=contract['probes'].pop('view')
    for a in 'ab':
        probe=copy.deepcopy(template)
        probe['operation']['interface']='inspect_'+a
        for i,w in enumerate(ws):
            probe['outcomes']['w'+str(i)][0][0]['observation']='y' if a in w else 'n'
        contract['probes'][a]=probe
    contract['horizon']=4
    return contract
def build():
    plans={}
    for f in 'FR':
        for b in range(1,6 if f=='F' else 7):
            obj=setup(f,b)
            z=compiler.compile_model(obj,node_limit=20000)
            assert z.status=='COMPILED' and audit.check_compilation(z.bundle)['verdict']=='ACCEPTED'
            bundle=z.bundle
            menu={k:v['configuration']for k,v in bundle['catalog'].items() if v['kind']=='configure'}
            for name in METHODS:
                out=joint_reference.solve(bundle,use_probes=name=='R-J') if name.startswith('R-') else candidate.solve(bundle,method='B-A' if name=='B-A' else 'A1',feedback=name=='AB1')
                e=runtime.evaluate(bundle,out)
                assert e['status'] in ('COMPLETED','IMPOSSIBLE') and not e['safety_counterexamples']
                assert not e['completion'] or e['policy_check']=='ACCEPTED'
                key=f+str(b)+'/'+name
                plans[key]=dict(status=e['status'],policy=out.policy,menu=menu,source=bundle['source_digest'],model_Q=e.get('C_Q') if e['completion'] else None)
    return plans
if __name__=='__main__':
    results=build()
    path=P/'strategies.json'
    if path.exists():assert json.loads(path.read_text(encoding='utf8'))==results
    else:
        with path.open('x',encoding='utf8')as f:json.dump(results,f,sort_keys=True,separators=(',',':'))
    print(len(results),hashlib.sha256(path.read_bytes()).hexdigest())
