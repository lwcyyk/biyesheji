"""Second read-only path for the locked raw logs and the auxiliary exact checker."""
from pathlib import Path
from itertools import combinations,product
from fractions import Fraction as F
import json,sys,hashlib,random,collections,datetime
from freeze import verify
from oauth_score import score as oauth_score
from score import rows
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parents[1]/'学位论文与独立验证_2026-12-15/experiment'))
from contracts import test
assert __debug__
def read(p):return json.loads(p.read_text(encoding='utf8'))
def dt(d):return datetime.datetime.fromisoformat(d)
def changes(event,service):
    q=event['request']
    if service=='openfga':
        op='writes' if 'writes' in q else 'deletes'
        return {(t['object'][5:],t['relation'],t['user'],op=='writes') for t in q[op]['tuple_keys']}
    out=set()
    for t in q['updates']:
        e=t['relationship'];s=e['subject']['object']
        out.add((e['resource']['objectId'],e['relation'],s['objectType']+':'+s['objectId'],t['operation']=='OPERATION_CREATE'))
    return out
def run():
    a=verify('R1');b=verify('O1')
    x=P/'R1';o=P/'O1'
    total=collections.Counter()
    policies=set();digests=set();by=collections.Counter()
    for impl,k in product(['openfga','spicedb'],'JV'):
        f=x/(impl+k+'.jsonl')
        hdr,*rr=rows(f)
        assert dt(hdr['start'])>=dt(a['created_utc'])
        scheduled=[(tag,list(s),list(t))for tag,n in [('P',4),('Q',3)]for s in combinations(range(5),n)for t in combinations(s,2)]
        random.Random(20261215).shuffle(scheduled)
        assert scheduled==[(y['panel'],y['S'],y['T'])for y in rr]
        for i,y in enumerate(rr):
            pre=f'r{i}_'; A,T=y['S'],y['T']; total['worlds']+=1
            e=y['events']; assert len(e)==26
            total['events']+=len(e); total['checks']+=len(e)-3
            edits=changes(e[0],impl)
            for j in range(5):
                mid,end=pre+'level'+str(j),pre+'path'+str(j)
                assert (end,'via','unit:'+mid,True) in edits
                assert (mid,'anchor' if j in T else 'via','actor:alice' if j in T else 'unit:'+pre+('b' if j in A else 'a'),True) in edits
            for index,key in ((9,'a'),(18,'b')):
                assert changes(e[index],impl)=={(pre+key,'direct' if k=='J' else 'veto','actor:alice',k=='V')}
            assert y['initial']==[True]*7 and y['guard'] is False
            assert y['first']==[False,True]+[j in A for j in range(5)] and y['last']==[False,False]+[j in T for j in range(5)]
            assert y['observed_anchor']==(A[0] in T)
        pol=x/(impl+k+'.policies.json')
        policies.add(hashlib.sha256(pol.read_bytes()).hexdigest())
        for r in read(pol):
            digests.add(r['digest']); by[r['method'],r['status']]+=1
            total['policy_rows']+=1
        for tag,vals in read(x/'score.json')[impl+k]['LP'].items():
            for lp in vals:
                total['LP']+=1
                if lp['alpha']==0:
                    expected=(F(7,10) if tag=='P' else F(5,6)) if lp['causal'] else (F(2,5) if tag=='P' else F(7,10))
                elif lp['causal'] and lp['alpha']<=.05:
                    expected=F(7,10)-5*lp['alpha'] if tag=='P' else F(5,6)-13*lp['alpha']/6
                else: continue
                assert abs(float(expected)-lp['value'])<1.e-8
                total['closed_form_checks']+=1
    assert len(policies)==1 and len(digests)==9
    # Check the separate raw-table reference for both action scopes on every distinct source formulation.
    for tag,n in [('P',4),('Q',3)]:
        labels='abcd'[:n]; worlds=list(combinations(range(n),2))
        h=dict(id=tag,m=n,survivors='|'.join(labels[j]+labels[k] for j,k in worlds),labels='|'.join('y' if 0 in e else 'n'for e in worlds))
        for cap in range(1,n+2):
            z=test(h,cap)
            assert z['digest'] in digests
            for name,ref in [('joint','R-J'),('control','R-control')]:
                assert z[name]['value']==z['methods'][ref]['Q']
                assert z[name]['status']==('FEASIBLE' if z['methods'][ref]['Q']!=None else 'IMPOSSIBLE_IN_MODEL')
                total['extra_reference_checks']+=1
    assert oauth_score(o)==read(o/'oauth_score.json')
    for service in ('node','hydra'):
        head,*auth=rows(o/(service+'.jsonl'))
        assert dt(head['start'])>=dt(b['created_utc'])
        assert len(auth)==12
        for row in auth:
            assert [v['active'] for v in row['events'] if 'active'in v]==[True,True,False,True,True] and row['fresh'] and row['distinct']
            total['oauth_trials']+=1
    total['contract_digests']=len(digests); total['unique_policy_archives']=len(policies)
    return dict(summary=dict(total),strata={str(k):v for k,v in by.items()})
if __name__=='__main__':print(json.dumps(run(),indent=2))
