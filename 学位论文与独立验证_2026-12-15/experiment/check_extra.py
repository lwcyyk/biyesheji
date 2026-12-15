"""Reduced geometry, source binding assumptions, paired archive, and ablation checks."""
from pathlib import Path
from collections import Counter
from itertools import combinations
from functools import reduce
import json,hashlib,operator,sys
P=Path(__file__).resolve().parent
A=P.parents[1]/'全生命周期密码与凭据管理系统_整合版'
assert __debug__
def read(f):return json.loads(f.read_text(encoding='utf-8-sig'))
for f in read(P/'freeze.json'):
    assert hashlib.sha256((P.parents[1]/f['path'].replace('\\','/')).read_bytes()).hexdigest().upper()==f['Hash']
for filename in ['contracts_freeze','crypto_freeze','multi_freeze']:
    rows=read(P/(filename+'.json'))
    for f in rows if isinstance(rows,list) else [rows]:
        assert hashlib.sha256((P/f['Path'].split('\\')[-1]).read_bytes()).hexdigest().upper()==f['Hash']
def mul8(a,b):
    r=0
    for j in range(8):
        if b>>j&1:r^=a
        a=(a<<1)^(0x11b if a&128 else 0)
    return r
def geometry():
    # Independent enumeration of affine points and points at infinity over the byte subfield.
    root=A/'联合研究/pscd/revisions/pscd/public'
    model=read(root/'model_r5_n8.json')
    emb=read(root/'aes_parameters.json')['embed']
    assert model['dictionary']==[[1,emb[i],emb[mul8(i,i)]] for i in range(8)]
    hits=Counter()
    for a,b in combinations(range(8),2):
        slope=a^b
        hits[('infinity',slope)]+=1
        for x in range(256):
            if x not in (a,b):hits[x,mul8(x,slope)^mul8(a,b)]+=1
    hist=Counter(hits.values())
    assert hist=={1:6776,2:168,4:7} and sum(j-1 for j in hits.values())==189
    assert sum(j*(j-1)//2 for j in hits.values())==210
    return hist
def multiple():
    arr=[json.loads(s) for s in (P/(sys.argv[1] if len(sys.argv)>1 else 'multi.jsonl')).read_text(encoding='utf8').splitlines()]
    assert [(r['case'],r['U']) for r in arr]==[(i,s) for i in ['M1','M2','M2-unique'] for s in ['first','last']]
    out=[]
    for row in arr:
        src=row['source']; n=len(src['initial'])
        assert not set.intersection(*(set(w['revocations']['survivors']['affects'])-{'_','u','v'} for w in src['worlds'].values()))
        for method in ('R-J','AB1','A1','B-A'):
            d=row['methods'][method]; score=d['score']
            assert score['status']=='COMPLETED' and score['policy_check']=='ACCEPTED' and not score['safety_counterexamples']
            assert len(score['traces'])==n and {t['initial_world'] for t in score['traces']}==set(src['initial'])
            root=d['policy']['action'].split(':')[1]
            for t in score['traces']:
                assert t['approval_charges']==2 and t['completion']==1 and t['unresolved_obligations']==0
                assert 'z' in t['configuration'] and set(t['configuration'])&set(src['worlds'][t['initial_world']]['revocations']['survivors']['affects'])
            q=max(t['requests'] for t in score['traces'])
            assert q==score['C_Q'] and q==(4 if root==row['U'] else 5)
            if method=='R-J':assert q==4
            out.append([row['case'],row['U'],method,'U' if root==row['U'] else 'V',q])
    return out
res=dict(geometry=geometry(),ablation=multiple(),sc=[])
for i in range(2):
    r=read(A/f'evidence/SC_pair_1797265367492365100/{i}.json')
    x=r['run']; o=x['observed']
    assert r['matched'] and len(x['checks'])==40 and all(t['pass'] for t in x['checks'])
    assert (o['A_old_access_http'],o['B_update_http'],o['notes'])==(401,200,1)
    res['sc'].append([r['expected'],o['A_cut_and_checks_ms'],o['B_update_response_from_cut_request_ms']])
(P/'extra.json').write_text(json.dumps(res,indent=2),encoding='utf8')
print(res)
