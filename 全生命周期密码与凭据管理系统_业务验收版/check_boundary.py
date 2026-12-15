"""Finite replay using unchanged exact reference and its public action scopes."""
import copy,sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
import sc_contract
sys.path.insert(0,str(ROOT/'ab3'))
from independent import exact
from auth_lifecycle.a.compiler import compile_model
from auth_lifecycle.a.audit import check_compilation
from auth_lifecycle.checker import check_policy
def run():
    rows=[]
    for approvals in (1,2,3):
        for probe in ('distinct','absent','merged'):
            v=sc_contract.scenario();v['budget']['approvals']=approvals
            for b in v['worlds'].values():b['budgets']['approvals']=approvals
            if probe=='absent':v['probes']={}
            if probe=='merged':
                for s in v['probes']['z_native']['outcomes'].values():s[0][0]['observation']='same'
            z=compile_model(v)
            assert z.status=='COMPILED' and check_compilation(z.bundle)['verdict']=='ACCEPTED'
            for scope in ('control','joint'):
                r=exact(z.bundle,scope=scope)
                expected=approvals==3 or (approvals==2 and probe=='distinct' and scope=='joint')
                assert (r['status']=='FEASIBLE')==expected
                if expected:
                    assert r['value']==4
                    assert check_policy(z.bundle['l0'],r['policy']).verdict=='ACCEPTED'
                else:assert r['status']=='IMPOSSIBLE_IN_MODEL'
                rows.append(dict(approvals=approvals,probe=probe,scope=scope,verdict=r['status'],Q=r['value'],
                                 root=r['policy']['action'] if expected else None,source=z.bundle['source_digest']))
    return {'rows':rows,'scope':'Two predeclared worlds. Model counts only. No advantage over unrestricted joint planning.'}
if __name__=='__main__':print(json.dumps(run(),indent=2))
