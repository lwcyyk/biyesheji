"""Independent validation via SciPy/HiGHS on the hand-authored incidence matrices.
Never imported by the application. No planner or source compiler imported here."""
from pathlib import Path
import csv,json,sys,collections,itertools
import scipy, numpy as np
from scipy.optimize import milp,LinearConstraint,Bounds,linprog
P=Path(__file__).resolve().parent
assert __debug__
H=list(csv.DictReader((P/'H.csv').open(encoding='utf8')))
def ip(h,seen):
    paths='abcde'[:int(h['m'])]
    worlds=h['survivors'].split('|'); labels=h['labels'].split('|') if seen else ['!']*len(worlds)
    lab=sorted(set(''.join(labels)))
    # One binary per (label,path), one integer for maximum number of B approvals.
    var=list(itertools.product(lab,paths))
    n=len(var)+1
    A=[]; b=[]
    for w,L in zip(worlds,labels,strict=True):
        for y in L:
            A.append([int(z==y and p in w) for z,p in var]+[0]);b.append(1)
    for y in lab:
        A.append([-int(z==y) for z,p in var]+[1]);b.append(0)
    r=milp([0]*(n-1)+[1],integrality=np.ones(n),bounds=Bounds(0,[1]*(n-1)+[len(paths)]),
           constraints=LinearConstraint(A,b,np.inf),options={'mip_rel_gap':0.0})
    if r.status==2:return 'INF'
    assert r.success and max(abs(r.x-r.x.round()))<1e-7 and np.min(np.array(A)@r.x.round()-b)>=0
    return str(round(r.fun)+1)
def expected(h,cap,control):
    vals=[]
    if cap>=float(h['blind']):vals.append(int(h['blind'])+1)
    if not control and cap>=float(h['aware']):vals.append(int(h['aware'])+2)
    return min(vals) if vals else None
def score():
    rows=[json.loads(s) for s in (P/(sys.argv[1] if len(sys.argv)>1 else 'contracts.jsonl')).read_text(encoding='utf8').splitlines()]
    assert [(r['id'],r['cap']) for r in rows]==[(h['id'],i) for h in H for i in range(1,int(h['m'])+2)]
    table=[]; by={}
    for h in H:
        by[h['id']]=dict(blind=ip(h,False),aware=ip(h,True))
        assert all(h[k]==v for k,v in by[h['id']].items())
        for r in rows:
            if r['id']!=h['id']:continue
            assert 'error' not in r and r['audit']=='ACCEPTED'
            for k,ctrl in [('control',True),('joint',False)]:
                q=expected(h,r['cap'],ctrl)
                assert r[k]['value']==q and r[k]['status']==('IMPOSSIBLE_IN_MODEL' if q is None else 'FEASIBLE')
            assert set(r['methods'])=={'R-J','AB1','A1','B-A','R-control'}
            for name,d in r['methods'].items():
                best=expected(h,r['cap'],name=='R-control')
                assert d['status']==('COMPLETED' if best is not None else 'IMPOSSIBLE') and not d['safety']
                q=d['Q']
                if best is not None:
                    assert d['check']=='ACCEPTED' and q>=best and (not name.startswith('R-') or best==q)
                    assert {t['initial_world'] for t in d['traces']}==set(r['source']['initial'])
                    assert max(t['requests'] for t in d['traces'])==q
                    used={}
                    for t in d['traces']:
                        ix=int(t['initial_world'][1:])
                        obs=[a['observation'] for a in t['history'][1:] if a['action'].startswith('probe:')]
                        c=set(t['configuration'])
                        assert 'z' in c and c & set(h['survivors'].split('|')[ix])
                        assert t['completion']==1 and not t['unresolved_obligations'] and len(c)==t['approval_charges']<=r['cap']
                        assert t['requests']==len(c)+1+len(obs) and len(obs)<=1
                        assert t['history'][-1]['action']=='stop:revoke:cut'
                        if obs:assert obs[0] in h['labels'].split('|')[ix]
                        assert used.setdefault(tuple(obs),c)==c
                    assert len(d['traces'])==sum(len(y) if () not in used else 1 for y in h['labels'].split('|'))
                else:assert q is None
                table.append(dict(id=r['id'],cap=r['cap'],method=name,status=d['status'],Q=q,opt=best,gap=q-best if best else None,traces=len(d['traces'])))
    with (P/'compare.csv').open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,list(table[0]));w.writeheader();w.writerows(table)
    agg={}
    for m in sorted(set(t['method'] for t in table)):
        a=[t for t in table if t['method']==m]
        agg[m]=dict(completed=sum(t['Q']!=None for t in a),totalQ=sum(t['Q'] or 0 for t in a),traces=sum(t['traces'] for t in a),gap=dict(collections.Counter(str(t['gap']) for t in a)))
    return dict(ip=by,aggregate=agg)
def enumeration():
    out={}
    for m in [2,3,4]:
        k=collections.Counter()
        for size in range(1,2**m):
            for family in itertools.combinations(range(1,2**m),size):
                k['families']+=1
                if all(x&y for x,y in itertools.combinations(family,2)):
                    k['pairwise']+=1
                    if not any(all(x & 2**j for x in family) for j in range(m)):k['false_positive']+=1
        out[m]=dict(k)
    return out
# Post-design exploratory equality check. Two LPs, no production actions.
def tv_lp():
    # Enumerate every nonempty family on three paths, with one or two B approvals.
    worst=0.; count=0; results=[]
    for mask,budget in itertools.product(range(1,128),[1,2]):
        w=[i+1 for i in range(7) if mask>>i&1]
        a=[k for k in range(1,8) if k.bit_count()<=budget]
        inc=np.array([[int(bool(x&y)) for y in a] for x in w])
        k,n=inc.shape
        fc=linprog(np.ones(n),-inc,-np.ones(k),method='highs')
        assert fc.success
        # Free variables p_{i,a}, q_a, |p-q| slacks and radius with nonnegative bounds.
        N=(2*k+1)*n+1
        v=np.eye(N);p=v[:k*n].reshape(k,n,N);q=v[k*n:(k+1)*n];s=v[(k+1)*n:-1].reshape(k,n,N)
        A=[s[i].sum(axis=0)-2*v[-1] for i in range(k)]
        E=[q.sum(axis=0)]+[pi.sum(axis=0) for pi in p];rhs=[1]*(k+1)
        for i,j in itertools.product(range(k),range(n)):
            A+=[p[i,j]-q[j]-s[i,j],q[j]-p[i,j]-s[i,j]]
            if not inc[i,j]:E.append(p[i,j]);rhs.append(0)
        r=linprog(v[-1],A,[0]*len(A),E,rhs,method='highs')
        assert r.success
        worst=max(worst,abs(r.fun-(1-1/fc.fun)));count+=1
        results.append([mask,budget,fc.fun,r.fun])
    assert worst<1e-8
    return dict(pairs=count,max_abs_difference=worst,columns=['mask','B_budget','fractional_cover','direct_TV'],data=results)
def archive():
    f=P.parents[1]/'异构凭据研究_乙任务接续与必要代价_2026-12-14/evidence/native_observations_28.csv'
    a=list(csv.DictReader(f.open(encoding='utf-8-sig')))
    assert len(set((r['implementation'],r['case'],r['repeat']) for r in a))==len(a)==28
    by={}
    for r in a:
        assert r['status']=='OBSERVED'
        by.setdefault(r['implementation']+'/'+r['case'],[]).append(json.loads(r['observation']))
    assert len(by)==14 and all(len(t)==2 and t[0]==t[1] for t in by.values())
    return {k:t[0] for k,t in by.items()}
if __name__=='__main__':
    out=dict(scipy=scipy.__version__,**score(),enum=enumeration(),archive=archive(),tv=tv_lp())
    (P/'checked.json').write_text(json.dumps(out,indent=2),encoding='utf8')
    print(out['aggregate'],out['enum'],out['tv']['max_abs_difference'])
