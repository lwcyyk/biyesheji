"""Invoke the existing general MILP solver on static baseline tables. No candidate implementation."""
import csv, json, scipy, numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from pathlib import Path
root=Path(__file__).resolve().parent
def load(name):
    with (root/name).open(encoding='utf-8-sig') as f: return list(csv.DictReader(f))
def baseline(cost,M,lower,upper,labels):
    r=milp(c=cost,integrality=1,bounds=Bounds(0,1),constraints=LinearConstraint(M,lower,upper),options={'mip_rel_gap':0.0})
    assert r.success and abs(r.fun-r.mip_dual_bound)<1.e-7
    return dict(value=float(r.fun),dual=float(r.mip_dual_bound),gap=float(r.mip_gap),status=r.message,
            chosen=[label for label,x in zip(labels,r.x) if x>0.5])
rows=load('cover_matrix.csv')
labels=list(rows[0])
matrix=np.array([list(map(int,line.values()))for line in rows])
a=baseline(np.ones(12),matrix,1,np.inf,labels)
assert a['value']==3
rows=load('expiry_table.csv')
b=baseline([int(t['max_TB'])for t in rows],[[1]*8,[int(t['cost']) for t in rows]],[1,0],[1,2],[t['option'] for t in rows])
assert b['value']==8
# Alternative generic baseline on the 16 supplied rows. Choose a single column BEFORE the scenario.
rows=load('factorial_16.csv')
names=['none','U','F','D','UF','UD','FD','UFD']
upper=np.array([[int(t[n])for n in names] for t in rows])
a1=baseline(upper.max(0),[[1]*8,[0,1,1,1,2,2,2,3]],[1,0],[1,1],names)
a2=baseline(upper.max(0),[[1]*8,[0,1,1,1,2,2,2,3]],[1,0],[1,2],names)
assert a1['value']==12 and a2['value']==8
assert (upper[:,:4].min(1)==[int(t['K1_min']) for t in rows]).all()
assert (upper[:,:7].min(1)==[int(t['K2_min']) for t in rows]).all()
record=dict(method='scipy.optimize.milp on fixed cost and incidence tables',scipy=scipy.__version__,numpy=np.__version__,
             six_scenarios_deadline12=a,C15_two_slots=b,all16_one_slot=a1,all16_two_slots=a2)
print(json.dumps(record,indent=2))
(root/'baseline_result.json').write_text(json.dumps(record,indent=2),encoding='utf8')