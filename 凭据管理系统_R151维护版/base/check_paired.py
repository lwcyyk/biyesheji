"""Run unchanged A/B/AB planners and the independent joint reference on frozen inputs only."""
from pathlib import Path
import json,time,hashlib,sys,collections
import workbench as wb
from auth_lifecycle.a import compiler,audit,runtime,candidate,joint_reference
ROOT=Path(__file__).resolve().parent
F=ROOT/'evidence'/'paired'
def checksum(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check():
    plan=wb.read(F/'design.json')
    for file,d in plan['frozen'].items():
        if checksum(ROOT/file)!=d:raise RuntimeError('input or solver changed')
    rows=[]
    for index,case in enumerate(plan['cases']):
        spec=wb.read(F/(case+'.json'))
        built=compiler.compile_model(spec,node_limit=20000)
        assert built.status=='COMPILED',case
        b=built.bundle
        assert audit.check_compilation(b)['verdict']=='ACCEPTED'
        names=plan['methods']
        for method in names[index%len(names):]+names[:index%len(names)]:
            start=time.perf_counter_ns()
            ans=joint_reference.solve(b,node_limit=100000) if method=='R-J' else candidate.solve(b,
                  method='B-A' if method=='B-A' else 'A1',feedback=method=='AB1',node_limit=100000)
            elapsed=time.perf_counter_ns()-start
            z=runtime.evaluate(b,ans)
            rows.append(dict(case=case,method=method,status=z['status'],solver=ans.status,Q=z.get('C_Q'),G=z.get('max_G'),
             checks=z.get('policy_check'),obligations=z.get('unresolved_obligations'),safety_count=len(z.get('safety_counterexamples',[])),
             source_digest=b['source_digest'],solver_ns=elapsed))
    return dict(plan_sha=checksum(F/'design.json'),rows=rows)
if __name__=='__main__':
    r=check()
    print(json.dumps(r,ensure_ascii=False))
