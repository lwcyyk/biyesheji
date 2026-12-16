from pathlib import Path
import sys,json,datetime,hashlib,collections
from judge import check,P
from lock import hashfile,get
assert __debug__
def wire(plan):
    options={}
    def node(p):
        if p is None:return None
        if 'action' not in p:return {'kind':'done'}
        k=p['action']
        if k.startswith('configure:'):options[k]=plan['menu'][k]
        return {'action':k,'kind':'act','children':{s:node(t)for s,t in p['children'].items()}}
    msg=json.dumps(dict(policy=node(plan['policy']),menu=options,**({'status':'IMPOSSIBLE'} if plan['policy'] is None else {})),separators=(',',':'),sort_keys=True)
    return hashlib.sha256(msg.encode()).hexdigest()
def readall(f):return [json.loads(r) for r in f.read_text(encoding='utf8').splitlines()]
def score(folder):
    base=P/'run';bins=get(folder/'before.json')
    assert all(hashfile(P/k)==h for k,h in bins['hashes'].items())
    results=check(folder)
    assert results==get(base/'score.json')
    plans=get(P/'strategies.json')
    counts=collections.Counter()
    def seq(r):return [(e['stage'],e['op'],e['id'],e['ok'])for e in r['events']]
    for e in ('opa','cedar'):
        k=e+'.jsonl';z=readall(folder/k);u=readall(base/k)
        assert z[0]['start']>=bins['time']
        for r,t in zip(z[1:],u[1:],strict=True):
            assert r['key']==t['key'] and r['world']==t['world'] and r['attributes']==t['attributes']
            assert r['initial_sha']==wire(plans[r['key']])
            assert r['answers']==[w['ok'] for w in r['events'] if w['stage']=='charged']
            assert seq(r)==seq(t) and r['status']==t['status']
            b,q=int(r['key'][1]),8
            for op in r['events']:
                assert op['before']==[b,q]
                b-=int(op['op']=='grant')
                q-=int(op['stage']=='charged')
                assert op['after']==[b,q] and min(b,q)>=0
            assert r['remaining']==[b,q]
            counts['rows']+=1;counts['responses']+=len(r['answers']);counts['metered_and_evidence']+=len(r['events'])
    return dict(counts)
if __name__=='__main__':print(json.dumps(score(P/sys.argv[1]),indent=2))

