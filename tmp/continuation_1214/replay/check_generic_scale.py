"""Cross-check repeated disjoint inputs with the existing HiGHS solver.
Rows are deadline-cover constraints, not live jobs or RPCs.
"""
from pathlib import Path
import csv,numpy as np
from scipy.linalg import block_diag
from scipy.optimize import milp, LinearConstraint, Bounds
root=Path(__file__).resolve().parent
M=np.loadtxt(root/'cover_matrix.csv',skiprows=1,delimiter=',')
table=[]
for m in [1,2,4,8,16]:
    x=block_diag(*([M]*m))
    z=milp(c=np.ones(x.shape[1]),integrality=1,bounds=Bounds(0,1),constraints=LinearConstraint(x,1,np.inf),options={'mip_rel_gap':0.0})
    assert z.success and round(z.mip_dual_bound)==round(z.fun)==3*m and z.mip_gap==0
    table.append([m,2*m,4*m,6*m,x.shape[1],int(z.fun),int(z.mip_dual_bound),4*m,8*m])
with (root/'scale.csv').open('w',encoding='utf-8-sig',newline='')as f:
    out=csv.writer(f)
    out.writerow(['copies','agent_labels','task_labels','alternative_scenarios','binary_columns','deadline12_cost','solver_dual','all_D_cost','deadline8_cost'])
    out.writerows(table)
print(table)