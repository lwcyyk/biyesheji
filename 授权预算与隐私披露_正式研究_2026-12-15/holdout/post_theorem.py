"""Post-registration theorem check, no new action policy. Same generic LP rows as score.py."""
from itertools import combinations,product
import collections,json,hashlib
from fractions import Fraction as F
from pathlib import Path
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix
P=Path(__file__).resolve().parent
assert __debug__
def direct(u,raw,b,k,a,r,alpha):
    prefixes=list(map(frozenset,combinations(u,b)))
    traces=[(x,frozenset(y)) for x in prefixes for y in combinations(sorted(set(u)-x),k)]+[(x,None) for x in prefixes]
    def evaluate(causal,alpha):
        n=len(raw); m=len(traces); M=n*m
        q=M; z=M+m; d=z+M; N=d+1
        eq=[];ub=[]
        def total(j,offset=0):
            return {offset+i:1 for i in j}
        eq.append((total(range(m),q),1))
        refs={}
        bounds=[(0.,1.)]*N
        for i,(A,B) in enumerate(raw):
            eq.append((total(range(m),i*m),1))
            ub.append((total([j for j,(x,y) in enumerate(traces) if y is None],i*m),alpha))
            if A in refs and causal:
                l=refs[A]
                for x in prefixes:
                    eq.append(({h*m+j:sign for h,sign in ((i,1),(l,-1)) for j,(X,Y) in enumerate(traces) if X==x},0))
            else:refs[A]=i
            for j,(x,y) in enumerate(traces):
                h=i*m+j
                if len(x&A)<a or y is not None and len((x|y)&B)<r:bounds[h]=(0,0)
                ub.extend([({h:1,q+j:-1,z+h:-1},0),({h:-1,q+j:1,z+h:-1},0)])
            ub.append(({**total(range(m),z+i*m),d:-2},0))
        def matrix(rows):
            ii,jj,aa=zip(*[(i,j,a)for i,(row,rhs) in enumerate(rows) for j,a in row.items()])
            return coo_matrix((aa,(ii,jj)),shape=(len(rows),N)).tocsr(),np.array([rhs for row,rhs in rows])
        A,B=matrix(ub);E,F=matrix(eq)
        target=np.zeros(N);target[d]=1
        res=linprog(target,A,B,E,F,bounds=bounds,method='highs',options={'time_limit':60,'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9})
        assert res.success,res.message
        x=res.x
        dual=float(B@res.ineqlin.marginals+F@res.eqlin.marginals+np.array(bounds)[:,1]@res.upper.marginals)
        gap=max(abs(dual-res.fun),max(abs(E@x-F)),max(A@x-B),float(max(x-np.array(bounds)[:,1])),float(-min(x)),abs(max(np.abs(x[:M].reshape((n,m))-x[q:z]).sum(axis=1))/2-res.fun))
        assert gap<1e-8
        return dict(alpha=alpha,causal=causal,value=res.fun,dual=dual,residual=gap,variables=N,equalities=len(eq))
    return [evaluate(True,0.0),evaluate(True,alpha),evaluate(False,0.0)]
def check(par):
    m,s,t,b,k,a,r=par
    u=frozenset(range(m))
    sets=lambda A,n:list(map(frozenset,combinations(sorted(A),n)))
    universe=[(A,B)for A in sets(u,s) for B in sets(A,s-t)]
    A,B=universe[0]
    first=sets(u,b); n=len(first)
    # Hand-count the masses on one world via explicit subsets, not a controller.
    C=F(0); R=F(0); ceiling=F(0)
    ledger=collections.defaultdict(lambda:[F(0),F(0)])
    for x in first:
        if len(x&A)<a:continue
        def fraction(D):
            Y=sets(u-x,k)
            return F(sum(len((x|y)&D)>=r for y in Y),len(Y))
        mass=fraction(B)
        ceiling+=mass/n
        if all(fraction(D)>0 for D in sets(A,s-t)):
            C+=mass/n;R+=F(1,n)
        else:ledger[len(x&A)][int(mass>0)]+=F(1,n)
    if not R:return None
    ledger['*']=[R,F(0)]
    one=max(v/d for d,v in ledger.values())
    two=max((sum(h+g for h,g in part)-C)/sum(h for h,g in part)
      for l in range(1,len(ledger)+1)for part in combinations(ledger.values(),l))
    slope=max(one,two)
    step=F(1,10000)
    obs=direct(u,universe,b,k,a,r,float(step))
    estimates=[1-C,1-C-slope*step,1-ceiling]
    gap=max(abs(o['value']-float(z)) for z,o in zip(estimates,obs))
    return dict(par=par,R=str(R),zero=str(1-C),foresight=str(1-ceiling),one=str(one),two=str(two),slope=str(slope),step=str(step),observed=[q['value'] for q in obs],gap=gap)
if __name__=='__main__':
    source=(P/'score.py').read_text(encoding='utf8')
    assert source[source.index('    prefixes=list'):source.index('    return [evaluate(')] in Path(__file__).read_text(encoding='utf8')
    stats=collections.Counter()
    out=[]
    for m in range(1,5):
        for s,b in product(range(m+1),repeat=2):
            for t,k,a in product(range(s+1),range(m-b+1),range(min(b,s)+1)):
                for r in range(s-t+1):
                    result=check((m,s,t,b,k,a,r))
                    if result is None:stats['infeasible_at_zero']+=1;continue
                    out.append(result)
                    stats['first' if F(result['one'])>F(result['two']) else 'second' if F(result['one'])<F(result['two']) else 'tie']+=1
    panel=[check(par) for par in [(5,4,2,3,1,2,2),(5,3,1,2,1,1,2)]]
    full=out+panel
    result=dict(census=stats,feasible_small=len(out),programs=len(full)*3,max_gap=max(v['gap'] for v in full),exceptions=sum(v['gap']>=1e-8 for v in full),extra_panels=panel,rows=out)
    (P/'post_theorem.json').write_text(json.dumps(result,indent=1),encoding='utf8')
    print({k:v for k,v in result.items() if k!='rows'})
    assert not result['exceptions']
