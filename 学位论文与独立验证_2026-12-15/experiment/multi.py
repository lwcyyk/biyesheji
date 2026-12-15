"""Exploratory two-probe ablation on the existing code only."""
import copy,json
from contracts import fixture,candidate,compiler,audit,runtime,joint_reference
assert __debug__
for case,survival,u,v in [('M1','a|a|a|b','1112','1122'),('M2','a|ac|ac|ac|ac|b|c','1111123','1222211'),('M2-unique','a|ac|b|c','1123','1211')]:
    for uslot in ['first','last']:
        s=fixture(dict(survivors=survival,labels='|'.join(u),m=3 if case!='M1' else 2),2)
        s['horizon']=4
        if case=='M1':
            for i,w in enumerate(s['worlds'].values()):
                for g in ('u','v'):
                    w['credentials'][g]=dict(w['credentials']['_'],token_labels=['spare_'+g],issue=dict(w['credentials']['_']['issue'],interface='spare_'+g))
                    unit='cut' if i & (1 if g=='u' else 2) else 'survivors'
                    w['revocations'][unit]['affects'].append(g)
        template=s['probes'].pop('view')
        for slot in ['first','last']:
            probe=copy.deepcopy(template)
            probe['operation']['interface']='inspect_'+slot
            for j,d in enumerate(probe['outcomes'].values()):d[0][0]['observation']=(u if slot==uslot else v)[j]
            s['probes'][slot]=probe
        result=dict(case=case,U=uslot,source=s,methods={})
        a=compiler.compile_model(s)
        assert a.status=='COMPILED' and audit.check_compilation(a.bundle)['verdict']=='ACCEPTED'
        for m in ('R-J','AB1','A1','B-A'):
            out=joint_reference.solve(a.bundle) if m=='R-J' else candidate.solve(a.bundle,method='B-A' if m=='B-A' else 'A1',feedback=m=='AB1')
            z=runtime.evaluate(a.bundle,out)
            result['methods'][m]=dict(policy=out.policy,stats=out.stats,score=z,
              ranks=[d for d in out.diagnostics if 'rankings' in d])
        print(json.dumps(result,separators=(',',':')),flush=True)
