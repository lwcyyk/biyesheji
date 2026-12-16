"""Offline scoring of actual engine operations. No model or planner imports."""
from pathlib import Path
import sys,hashlib,json,collections,datetime,math,itertools,random
from lock import validate
P=Path(__file__).resolve().parent
assert __debug__
METHODS=['AB1','A1','B-A','R-J','R-control']
def universe(f):
    s='abcd' if f=='F' else 'abcde'
    return s, [set(z)for z in itertools.combinations(s,2)] if f=='F' else [{s[j],s[(j+1)%5]}for j in range(5)]
def cost(f,b,blind):
    # Exhaust possible first/second tests as a finite decision tree, no use of planner statistics.
    s,worlds=universe(f)
    def check(w,probes):
        if not w:return 0
        values=[len(x)+2 for r in range(1,b)for x in itertools.combinations(s,r) if all(k.intersection(x) for k in w)]
        for i in probes:
            values.append(1+max(check([t for t in w if (i in t)==v],probes-{i}) for v in (True,False)))
        return min(values,default=math.inf)
    r=check(worlds,set() if blind else set('ab'))
    return None if r>8 else r
def judge(row,engine,plan):
    key=row['key'];f=key[0];cap=int(key[1]);m=key.split('/')[1];index=row['world']
    paths,worlds=universe(f);live=worlds[index]
    ev=row['events']
    if row['status']=='NO_DISPATCH':
        assert not ev and plan['policy'] is None and plan['status']=='IMPOSSIBLE'
        return None
    assert row['status']=='DONE' and plan['status']=='COMPLETED'
    assert ev[0]['op']=='place' and ev[0]['stage']=='setup'
    attr=row['attributes']
    assert attr['family']==f and not any(attr['grants'].values()) and not attr['cut']
    for j in paths+'z':
        a=attr['claims'][j]
        assert a['age']==(59 if j in live else 60) and 'common' in a['aud']
        assert ((a['epoch']==2)and 'notes:7'in a['aud'])==(j in live)
    chosen=set();asked=set()
    prefix=False
    for item in ev:
        op,j,flag=item['op'],item['id'],item['ok']
        q=item['receipt']
        assert 0<=item['ns']<=10_000_000_000
        if op in ('read','probe'):
            if engine=='opa':
                assert q['http']==200 and q['response']['result'] is flag and q['request']==dict(input=dict(op=op,id=j))
            else:
                assert q['decision']==('Allow' if flag else 'Deny')
                assert q['query']['principal']=='Credential::"'+j+'"' and q['query']['action']=='Action::"'+op+'"' and q['query']['resource']=='File::"notes:7"'
        else:
            assert flag is True
            if engine=='opa':
                assert q['http']==204 and q['path']==dict(place='',grant='/grants/'+j,cut='/cut')[op]
            else:assert q['entity_count']==len(paths)+3
        if op=='probe':
            assert not chosen and not prefix and j in 'ab' and j not in asked
            assert flag==(j in live)
            asked.add(j)
        if op=='grant':
            assert j not in chosen and j in paths+'z' and not prefix
            chosen.add(j)
        if op=='read':
            assert item['stage']==('after' if prefix else 'before')
            assert flag==(j in chosen and (not prefix or j in live))
        if op=='cut':
            assert not prefix and 'z'in chosen and len(chosen)>=2
            prefix=True
    assert prefix and len(chosen)<=cap and chosen.intersection(live)
    checks=[r for r in ev if r['op']=='read']
    assert [r['id'] for r in checks]==list((paths+'z_')*2)
    assert sum(r['stage']=='before'for r in checks)==len(paths)+2
    actions=[(e['op'],e['id'],e['ok'])for e in ev if e['stage']=='charged']
    assert len(actions)==len(asked)+len(chosen)+1<=8 and actions[-1][:2]==('cut','z')
    cur=plan['policy']
    for op,j,outcome in actions[:len(asked)]:
        assert cur['action']=='probe:'+j
        cur=cur['children']['y' if outcome else 'n']
    conf=plan['menu'][cur['action']]
    assert conf==[e['id'] for e in ev if e['op']=='grant']
    cut=cur['children']['ok']
    assert cut['action']=='stop:revoke:cut' and cut['children']['ok']['kind']=='done'
    return len(actions)
def check(d):
    time=validate(offline=True)
    keys=json.loads((P/'strategies.json').read_text())
    expected=[(f+str(b)+'/'+m,i) for f in 'FR' for i in range(len(universe(f)[1])) for b in range(1,len(universe(f)[0])+2)for m in METHODS]
    random.Random(20261216).shuffle(expected)
    summary={}
    for eng in ('opa','cedar'):
        path=d/(eng+'.jsonl')
        lines=[json.loads(z) for z in path.read_text(encoding='utf8').splitlines()]
        hdr=lines.pop(0)
        assert hdr['engine']==eng and datetime.datetime.fromisoformat(hdr['start'])>datetime.datetime.fromisoformat(time)
        assert [(r['key'],r['world'])for r in lines]==expected
        q={}; totals=collections.Counter();stats={};proof={}
        for row in lines:
            k=row['key']; n=judge(row,eng,keys[k])
            q.setdefault(k,[]).append(n)
            totals.update(e['stage'] for e in row['events'])
            totals.update('probe_'+str(e['ok'])for e in row['events']if e['op']=='probe')
        for k,ns in q.items():
            f,b,m=k[0],int(k[1]),k.split('/')[1]
            assert len(set(n is None for n in ns))==1
            target=cost(f,b,m=='R-control')
            val=max(ns) if ns[0] is not None else None
            assert val==keys[k]['model_Q']
            assert (val is None)==(target is None)
            if m in ('R-J','R-control'):assert val==target
            if val is not None:assert val>=target
            proof[k]=dict(n=ns,maximum=val,optimal=target)
            r=stats.setdefault(m,collections.Counter())
            r.update(dict(planned=len(ns),dispatched=sum(n!=None for n in ns),worstQ=val or 0,actualQ=sum(n or 0 for n in ns),feasible_groups=int(val!=None)))
        summary[eng]=dict(costs=stats,events=totals,groups=proof)
    assert summary['opa']==summary['cedar']
    return summary
if __name__=='__main__':
    d=P/sys.argv[1];z=check(d)
    print(z['opa']['costs'],z['opa']['events'])
    (d/'score.json').write_text(json.dumps(z,indent=2),encoding='utf8')
