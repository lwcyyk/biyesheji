"""Score all registered slots including absent, unavailable and negative outcomes."""
from pathlib import Path
import json,sys,itertools,collections
P=Path(__file__).resolve().parent
assert __debug__
def score(d):
    outcome={}
    for s in ['hydra','node']:
        path=d/(s+'.jsonl')
        rows=[json.loads(k) for k in path.read_text(encoding='utf8').splitlines()]if path.is_file() else []
        if rows:
            header=rows.pop(0)
            assert header['service']==s and len(header['tls_sha256'])==64 and header['issuer'].startswith('https://127.0.0.1:')
        assert len(set(x['client']for x in rows))==len(rows)
        booked={(x['condition'],x['target'],x['trial']):x for x in rows}
        assert len(booked)==len(rows)<=12
        counts=collections.Counter()
        for c,scope,k in itertools.product(['same','distinct'],['alpha','beta'],range(3)):
            x=booked.get((c,scope,k))
            if not x:counts['missing']+=1;continue
            assert (x['sibling']==scope)==(c=='same')
            if 'failure' in x:counts['failed']+=1;continue
            ev=x['events']
            if s=='hydra':
                assert ev[0]['operation']=='register'
                ev=ev[1:]
            assert [(z['operation'],z['slot'])for z in ev]==[('issue','X'),('issue','Y'),('introspect','X'),('introspect','Y'),('revoke','X'),('introspect','X'),('introspect','Y'),('issue','X2'),('introspect','X2')]
            assert all(200<=e['http']<300 for e in ev)
            ownership=all(e['same_client'] for e in ev if e.get('active'))
            scopes=all(set((ev[i]['scope'] or '').split())=={w} for i,w in [(2,scope),(3,x['sibling']),(6,x['sibling']),(8,scope)])
            act=[e['active']for e in ev if 'active'in e]
            if not ownership or not scopes:counts['scope_or_client_mismatch']+=1
            elif not x['distinct'] or not x['fresh']:counts['same_material']+=1
            elif act!=[True,True,False,True,True]:counts['unexpected_activity']+=1
            else:counts['pass_'+c]+=1
        outcome[s]=dict(counts)
        assert sum(counts.values())==12
    return outcome
if __name__=='__main__':
    d=P/sys.argv[1]; res=score(d)
    print(res)
    (d/'oauth_score.json').write_text(json.dumps(res,indent=2),encoding='utf8')
