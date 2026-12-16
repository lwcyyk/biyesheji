"""Post-hoc proof check using generic LP constraints. Does not emit or deploy any controller."""
from itertools import combinations, product
from fractions import Fraction as F
from pathlib import Path
from math import comb
import json,collections
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix
assert __debug__
P=Path(__file__).resolve().parent
def subs(a,n):return [frozenset(x) for x in combinations(sorted(a),n)]
def lp(param,alpha,full):
    m,s,t,b,k,a,r=param;U=set(range(m));S=subs(U,s);X=subs(U,b)
    # Complete raw support. Each entry uses only S, the prefix and the observed T.
    T={u:subs(u,s-t)for u in S}
    rec=[(x,y)for x in X for y in subs(U-x,k)+[None]]
    bounds=[];eq=[];ub=[]
    def var(hi=1):
        bounds.append((0,hi));return len(bounds)-1
    def unit(v):return {j:1 for j in v}
    d=var();q={v:var()for v in rec};eq.append((unit(q.values()),1))
    for u in S:
        p={x:var(int(len(x&u)>=a))for x in X};eq.append((unit(p.values()),1))
        AB={};DD={}
        for x in X:
            for v in T[u]:
                weights=[];dists=[]
                for h,y in rec:
                    if h!=x:continue
                    j=var(int(y is None or len((x|y)&v)>=r))
                    if y is None:AB[x,v]=j
                    weights.append(j);slack=var();dists.append(slack)
                    ub.append(({j:1,q[(x,y)]:-1,slack:-1},0));ub.append(({j:-1,q[(x,y)]:1,slack:-1},0))
                eq.append(({**unit(weights),p[x]:-1},0))
                DD[x,v]=var(2);ub.append(({**unit(dists),DD[x,v]:-1},0))
        if full:
            # One pair of constraints for every function from the prefix set into the future set.
            for world in product(T[u],repeat=len(X)):
                keys=list(zip(X,world))
                ub.append((unit(AB[g]for g in keys),float(alpha)))
                ub.append(({**unit(DD[g]for g in keys),d:-2},0))
        else:
            h={x:var()for x in X};f={x:var(2)for x in X}
            for x in X:
                for v in T[u]:
                    ub.append(({AB[x,v]:1,h[x]:-1},0));ub.append(({DD[x,v]:1,f[x]:-1},0))
            ub.append((unit(h.values()),float(alpha)));ub.append(({**unit(f.values()),d:-2},0))
    def mat(rows):
        ii,jj,vv=zip(*[(i,j,y)for i,(row,_)in enumerate(rows)for j,y in row.items()])
        return coo_matrix((vv,(ii,jj)),shape=(len(rows),len(bounds))).tocsr(),np.array([rhs for _,rhs in rows])
    L,z=mat(ub);E,g=mat(eq)
    cost=np.zeros(len(bounds));cost[d]=1
    rr=linprog(cost,L,z,E,g,bounds=bounds,method='highs',options=dict(primal_feasibility_tolerance=1e-9,dual_feasibility_tolerance=1e-9,time_limit=30))
    if rr.status==2:return None
    assert rr.success,rr.message
    dual=float(z@rr.ineqlin.marginals+g@rr.eqlin.marginals+np.array(bounds)[:,1]@rr.upper.marginals)
    assert max(abs(rr.fun-dual),max(L@rr.x-z),max(abs(E@rr.x-g)),max(rr.x-np.array(bounds)[:,1]),-min(rr.x))<1e-8
    return rr.fun
def target(param,alpha):
    m,s,t,b,k,a,r=param
    u=set(range(m));S=set(range(s))
    counts=[min(sum(len((x|y)&v)>=r for y in subs(u-x,k)) for v in subs(S,s-t)) for x in subs(u,b) if len(S&x)>=a]
    if not counts or (not any(counts) and alpha<1):return None
    # Independent count at a representative S, with no binomial expression for g_h.
    A=F(len(counts),comb(m,b))
    H=F(sum(counts),comb(m,b)*comb(m-b,k))
    return 1-H-(A-H)*min(1,alpha/A)
def census():
    for m in range(1,4):
        for s,b in product(range(m+1),repeat=2):
            for t,k in product(range(s+1),range(m-b+1)):
                for a,r in product(range(min(s,b)+2),range(s-t+2)):
                    yield (m,s,t,b,k,a,r)
def run():
    agg=collections.Counter(); rows=[];maxgap=0
    small=list(census())
    for par in small+[(5,4,2,3,1,2,2),(5,3,1,2,1,1,2)]:
        for alpha in ([F(0),F(1,20),F(1,2),F(1)] if par[0]<=3 else [F(0),F(1,60),F(1,24),F(1,20),F(1,12),F(3,8),F(1,2),F(9,10),F(1)]):
            ref=target(par,alpha)
            obs=[]
            for full in ([True,False] if par[0]<=3 else [False]):
                result=lp(par,alpha,full)
                agg['enumerated' if full else 'epigraph']+=1
                assert (result is None)==(ref is None),(par,alpha,full,ref,result)
                if ref is not None:
                    gap=abs(float(ref)-result);maxgap=max(maxgap,gap)
                    assert gap<1e-8,(par,alpha,full,ref,result)
                obs.append(result)
            agg['infeasible' if ref is None else 'feasible']+=1
            rows.append([par,str(alpha),None if ref is None else str(ref),obs])
    return dict(counts=dict(agg),small_families=len(small),max_abs_error=maxgap,rows=rows)
if __name__=='__main__':
    report=run()
    print(report['counts'],report['small_families'],report['max_abs_error'],report['rows'][-18:],flush=True)
    (P/'adaptive_results.json').write_text(json.dumps(report,separators=(',',':')),encoding='utf8')
