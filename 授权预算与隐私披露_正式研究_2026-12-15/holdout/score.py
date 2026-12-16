"""Independent finite LP and replay checks. This script only scores archives."""
import json,sys,math,collections,hashlib
from itertools import combinations,product
from pathlib import Path
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix
from fractions import Fraction
P=Path(__file__).resolve().parent
assert __debug__
def rows(p):
    return [json.loads(z) for z in p.read_text(encoding='utf8').splitlines()]
def bits(U,X):return [j in X for j in U]
def native_record(r,kind,service):
    s,t=r['S'],r['T']; ev=r['events']
    assert len(ev)==26 and 'failure' not in r
    assert all(e['http'] in (200,201,204) for e in ev)
    v=[]
    for n,e in enumerate(ev):
        if n in (0,9,18):
            if service=='openfga':
                assert e['url'].endswith('/write')
                tgs=e['request']['deletes' if n and kind=='J' else 'writes']['tuple_keys']
                if n:assert tgs==[dict(user='actor:alice',relation='direct' if kind=='J' else 'veto',object='unit:r'+str(r['index'])+('_a' if n==9 else '_b'))]
            else:
                assert e['url']=='/v1/relationships/write'
                if n:
                    u=e['request']['updates']
                    assert len(u)==1 and u[0]['operation']==('OPERATION_DELETE' if kind=='J' else 'OPERATION_CREATE')
                    assert u[0]['relationship']['relation']==('direct' if kind=='J' else 'veto')
                    assert u[0]['relationship']['resource']['objectId']=='r'+str(r['index'])+('_a' if n==9 else '_b')
            continue
        if service=='openfga':
            assert e['url'].endswith('/check')
            obj=e['request']['tuple_key']['object'][5:]
            rel=e['request']['tuple_key']['relation']
            assert e['request']['tuple_key']['user']=='actor:alice' and e['request']['consistency']=='HIGHER_CONSISTENCY'
            flag=e['response']['allowed']
            assert type(flag)==bool
        else:
            assert e['url']=='/v1/permissions/check'
            obj=e['request']['resource']['objectId'];rel=e['request']['permission']
            assert e['request']['subject']['object']['objectId']=='alice' and e['request']['consistency']==dict(fullyConsistent=True)
            flag={'PERMISSIONSHIP_HAS_PERMISSION':True,'PERMISSIONSHIP_NO_PERMISSION':False}[e['response']['permissionship']]
        stages=['a','b']+['path'+str(j) for j in range(5)]
        name=(['negative']+stages+stages+['level'+str(min(s))]+stages)[len(v)]
        assert obj=='r'+str(r['index'])+'_'+name and rel==('anchor' if n==17 else 'effective')
        v.append(flag)
    assert v==[r['guard']]+r['initial']+r['first']+[r['observed_anchor']]+r['last']
    assert v==[False]+[True]*7+[False,True]+bits(range(5),s)+[min(s) in t]+[False,False]+bits(range(5),t)
    return frozenset(i for i,b in enumerate(r['first'][2:]) if b),frozenset(i for i,b in enumerate(r['last'][2:]) if b)
def panel(raw,tag):
    u=range(5)
    s,t,b,k,a,r=(4,2,3,1,2,2) if tag=='P' else (3,1,2,1,1,2)
    expected={(frozenset(A),frozenset(B)) for A in combinations(u,s) for B in combinations(A,s-t)}
    assert len(raw)==len(expected)==30 and set(raw)==expected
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
    return [evaluate(c,alpha) for c in (True,False) for alpha in (0.,1/60,1/24,1/12)]
def replay(records):
    base=P.parents[1]/'学位论文与独立验证_2026-12-15/experiment'
    sys.path.insert(0,str(base))
    from contracts import test
    data=[];summary={}
    for tag in ['P','Q']:
        group=collections.defaultdict(list)
        for v in records:
            if v['panel']==tag:group[tuple(v['S'])].append(v)
        for s,aa in sorted(group.items()):
            # The schema is the full set of possible final states. The service result is for scoring only.
            m=len(s); ids='abcd'[:m]
            worlds=list(combinations(range(m),2))
            h=dict(id=tag+''.join(map(str,s)),m=m,survivors='|'.join(''.join(ids[j] for j in w) for w in worlds),
                labels='|'.join('y' if 0 in w else 'n' for w in worlds))
            for cap in range(1,m+2):
                item=test(h,cap)
                assert item['audit']=='ACCEPTED' and 'error' not in item
                for meth,o in item['methods'].items():
                    # All 2-subsets require m-1 positions. A negative anchor leaves all 2-subsets on m-1.
                    blind=m; aware=1+max(1,m-2)
                    opts=([blind+1] if cap>=blind else [])+([aware+2] if meth!='R-control' and cap>=aware else [])
                    opt=min(opts,default=None)
                    assert o['status']==('COMPLETED' if opts else 'IMPOSSIBLE') and not o['safety']
                    if opts:
                        assert o['check']=='ACCEPTED' and o['Q']>=opt
                        if meth.startswith('R-'):assert o['Q']==opt
                        assert len(o['traces'])==len(aa)
                        for v in aa:
                            observed=tuple(j for j,k in enumerate(s) if v['last'][2+k])
                            wi='w'+str(worlds.index(observed))
                            tr,=[t for t in o['traces'] if t['initial_world']==wi]
                            assert tr['completion']==1 and tr['approval_charges']<=cap and tr['unresolved_obligations']==0
                            assert not v['last'][1] and 'z' in tr['configuration']
                            chosen=[s[ids.index(j)]for j in tr['configuration'] if j!='z']
                            assert any(v['last'][2+k] for k in chosen)
                            for e in tr['history'][1:]:
                                if e['action'].startswith('probe:'):assert e['observation']==('y' if v['observed_anchor'] else 'n')
                    data.append(dict(task=h['id'],cap=cap,method=meth,Q=o['Q'],optimum=opt,status=o['status'],traces=len(o['traces']),digest=item['digest'],policy=o['policy']))
    for m in sorted({t['method'] for t in data}):
        g=[t for t in data if t['method']==m]
        summary[m]=dict(tasks=len(g),completed=sum(t['Q'] is not None for t in g),Q=sum(t['Q'] or 0 for t in g),traces=sum(t['traces'] for t in g))
    return data,summary
def main():
    root=P/sys.argv[1]
    scores={}
    for s,k in product(['openfga','spicedb'],['J','V']):
        header,*rs=rows(root/(s+k+'.jsonl'))
        assert header['service']==s and header['kind']==k and len(rs)==60 and set(r['index']for r in rs)==set(range(60))
        panels={tag:[]for tag in ('P','Q')}
        for r in rs:panels[r['panel']].append(native_record(r,k,s))
        lp={tag:panel(v,tag) for tag,v in panels.items()}
        data,summary=replay(rs)
        scores[s+k]=dict(LP=lp,summary=summary,records=len(rs),events=sum(len(r['events'])for r in rs))
        (root/(s+k+'.policies.json')).write_text(json.dumps(data,separators=(',',':')),encoding='utf8')
        print(s+k,{k:[round(a['value'],5)for a in v]for k,v in lp.items()},summary,flush=True)
    (root/'score.json').write_text(json.dumps(scores,indent=2),encoding='utf8')
if __name__=='__main__':main()
