"""Supplemental falsification check for finite supports; only standard full-distribution LP values."""
from pathlib import Path
from fractions import Fraction as F
from itertools import product
from collections import Counter
from scipy.optimize import linprog
from scipy.sparse import coo_matrix
import json,math
P=Path(__file__).resolve().parent
if not __debug__:raise RuntimeError('do not disable checks')
def solve(states,q,alpha,preview):
    # states[i] lists all allowed rules. A rule is the vector of allowed Y-bitmasks at each X.
    n=len(states[0][0]);m=3*n # three symbols per prefix: bottom, 0, 1
    bounds=[]
    def var(hi=1.0,lo=0.0):bounds.append((float(lo),float(hi)));return len(bounds)-1
    eq=[];ub=[];D=var()
    Q=[var() if q is None else var(x,x) for x in (q or [0]*m)]
    eq.append(({i:1 for i in Q},1))
    for pis in states:
        root=None
        for pi in pis:
            allowed=[1 if i%3==0 else int(bool(pi[i//3] & (1<<(i%3-1))))for i in range(m)]
            p=[var(x)for x in allowed]
            eq.append(({j:1 for j in p},1))
            ub.append(({j:1 for j in p[::3]},float(alpha)))
            if not preview and root is not None:
                for x in range(n):
                    I=range(3*x,3*x+3)
                    eq.append(({**{p[i]:1 for i in I},**{root[i]:-1 for i in I}},0))
                    # The controller sees only the local continuation v at its selected x.
                    for pi0,p0 in past:
                        if pi[x]==pi0[x]:
                            for i in I:eq.append(({p[i]:1,p0[i]:-1},0))
            if root is None:root=p;past=[]
            past.append((pi,p));v=[]
            for a,b in zip(p,Q):
                t=var();v.append(t)
                ub.append(({a:1,b:-1,t:-1},0));ub.append(({a:-1,b:1,t:-1},0))
            ub.append(({D:-2,**{i:1 for i in v}},0))
    def mat(rec):
        ii,jj,aa=zip(*[(i,j,val)for i,(d,rhs) in enumerate(rec)for j,val in d.items()])
        return coo_matrix((aa,(ii,jj)),shape=(len(rec),len(bounds))).tocsr(),[b for _,b in rec]
    A,b=mat(ub);E,f=mat(eq)
    res=linprog([1]+[0]*(len(bounds)-1),A,b,E,f,bounds=bounds,method='highs',options={'time_limit':10})
    assert res.success
    assert max(max(A@res.x-b),max(abs(E@res.x-f)),res.x[0]-res.fun)<1e-8
    return res.fun
def check():
    Q=[[F(1,6)]*6,[F(x,21)for x in range(1,7)],[F(x,10)for x in (0,0,3,4,2,1)]]
    values=[F(0),F(1,4),F(1)]
    stats=Counter();records=[];gap=0.
    for table in product(range(4),repeat=4):
        # Each prefix sees one of two support masks. Empty masks allow abort only.
        if not (all(table[:2]) or all(table[2:])):
            stats['no_robust_prefix']+=1;continue
        stats['included']+=1
        policies=sorted(set(product(table[:2],table[2:])))
        for i,q in enumerate(Q):
            for alpha in values:
                mass=min(alpha,q[0]+q[3])
                for x in range(2):
                    mass+=min(sum(q[x*3+1+k] for k in range(2) if mask&(1<<k)) for mask in table[2*x:2*x+2])
                vals=[solve([policies],q,alpha,preview) for preview in (False,True)]
                gap=max(gap,*[abs(v-float(1-mass))for v in vals])
                stats['LP']+=2
                records.append([table,i,str(alpha),str(1-mass),vals])
    assert gap<1e-8
    cross=[]
    for states,goal in [([[(1,0,1),(0,1,1)],[(1,1,0)]],[.5,1/3]),([list(product([0,1],[0,1],[1])),[(1,1,0)]],[.5,.5])]:
        v=[solve(states,None,0,p)for p in (False,True)]
        assert max(abs(u-w) for u,w in zip(v,goal))<1e-8
        cross.append(v);stats['LP']+=2
    return dict(counts=stats,max_abs_error=gap,counterexample=cross,rows=records)
if __name__=='__main__':
    r=check();print(r['counts'],r['max_abs_error'],r['counterexample'])
    (P/'rect_results.json').write_text(json.dumps(r,separators=(',',':')),encoding='utf8')
