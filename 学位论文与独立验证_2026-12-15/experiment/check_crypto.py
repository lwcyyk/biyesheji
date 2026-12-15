"""Independent external-vector score. No PSCD imports. Raw logged MP-SPDZ field values are retained."""
from pathlib import Path
import gzip,base64,json,hashlib,collections,re,statistics,sys
from fractions import Fraction
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
P=Path(__file__).resolve().parent
assert __debug__
def read(f):return json.loads(f.read_text(encoding='utf8'))
c=read(P/'cavp.json')['rows']
v=list(map(json.loads,(P/(sys.argv[1] if len(sys.argv)>1 else 'crypto.jsonl')).read_text(encoding='utf8').splitlines()))
order=[('P0','pscd'),('P0','pad_only'),('P1','pscd'),('P2','pscd')]
assert [(r['count'],r['profile'],r['method']) for r in v]==[(i,p,m) for i in range(15) for p,m in order[i%4:]+order[:i%4]]
agg=collections.defaultdict(list); ids=set(); by={}; seen={}
for r in v:
    i=r['count'];p=r['profile'];m=r['method']; x=c[i]
    assert i==int(x['Count']) and r['exits']==[0,0] and 'exception' not in r
    support=[[],[0],[1],[0,1,2],[0,1,2,3]][i%5]
    valid=len(support)<=3
    assert r['status']==('PASS' if valid else 'EXPECTED_REJECT')
    a=AESGCM(bytes.fromhex(x['Key']))
    raw=r['records'];claims=r['claims']
    assert len(raw)==len(claims)==4 and len(set(t['nonce'] for t in raw))==4
    assert (raw,claims)==seen.setdefault(i,(raw,claims))
    for j,t in enumerate(raw):
        nonce=bytes.fromhex(t['nonce']);aad=bytes.fromhex(t['aad'])
        if j==0:
            assert (t['nonce'],t['aad'],t['ciphertext'])==(x['IV'],x['AAD'],x['CT'])
            plain=bytes.fromhex(x['PT'])
        else:
            plain=bytes([j])*16
            assert nonce==j.to_bytes(12,'big') and aad==bytes([100+j])*16
        enc=a.encrypt(nonce,plain,aad)
        if not j:assert enc.hex()==x['CT']+x['Tag']
        assert enc[:16].hex()==t['ciphertext']
        for k,(actual,received) in enumerate(((enc[-16:],bytes.fromhex(t['tag'])),(plain,bytes.fromhex(claims[j])))):
            assert int.from_bytes(actual,'little')^int.from_bytes(received,'little')==int(2*j+k in support)
    s=r['reply']; t=s['profile_output']; rec=s['receipt']
    assert s['state']=='COMMITTED' and rec['handle'] not in ids and rec['policy']==dict(gate_enabled=True,forbidden_pairs=[])
    assert rec['profile']==p==t['profile'] and rec['method']==m==t['method']
    ids.add(rec['handle'])
    assert rec['source_id']=='aes-'+hashlib.sha256(json.dumps(raw,sort_keys=True).encode()).hexdigest()[:20]
    assert all(re.fullmatch('[0-9a-f]{32}',s) for s in t['field_output'])
    data=[int(s,16) for s in t['field_output']]
    diff=[128*int(k in support) for k in range(8)] # bit 0 of first byte is polynomial bit 7
    if p=='P0':
        assert t['public_status'] is None and len(data)==(17 if m=='pscd' else 9)
        expected=dict(accepted=valid,support=support if valid else None,residuals=diff if valid else None)
        assert r['decoded']==expected==by.setdefault(i,r['decoded'])
    else:
        assert t['public_status']==int(valid)
        if p=='P1':
            assert len(data)==16 and [k for k in range(8) if data[k] or data[k+8]]==(support if valid else [])
        else:assert data==(diff if valid else [0]*8)
    for party in (0,1):
        log=gzip.decompress(base64.b64decode(r[f'log{party}'])).decode(errors='replace')
        assert 'PSCD_DONE' in log
        vals=[(int(j),int(x,16)) for j,x in re.findall(r'PSCD_OUT index=(\d+) value=([0-9a-fA-F]+)',log)]
        assert vals==list(enumerate(data)),(i,party,vals[:1])
        assert re.findall(r'PSCD_STATUS value=([0-9a-fA-F]+)',log)==([] if p=='P0' else [format(int(valid),'032x')])
        if not party:
            assert int(re.search(r"Spent [^\n]+?, (\d+) rounds[^\n]*?on the online phase",log)[1])==r["metrics"]["online_rounds"]
            for k,pat in [('reported_seconds',r'^Time = ([\d.e+-]+) seconds'),('global_data_sent_MB',r'^Global data sent = ([\d.e+-]+) MB'),('triples_consumed',r'^\s+(\d+)\s+Triples$')]:
                assert float(re.search(pat,log,re.M)[1])==r['metrics'][k]
    agg[p+'_'+m].append(r)
report={}
for k,rows in agg.items():
    report[k]=dict(status=dict(collections.Counter(r['status'] for r in rows)),fields=len(rows[0]['reply']['profile_output']['field_output']))
    for z in ('triples_consumed','online_rounds','global_data_sent_MB','reported_seconds'):
        a=[r['metrics'][z] for r in rows]
        report[k][z]=[min(a),statistics.median(a),max(a)]
model=read(P.parents[1]/'全生命周期密码与凭据管理系统_整合版/联合研究/pscd/revisions/pscd/public/model_r5_n8.json')
assert all(r['reply']['receipt']['public_model_sha256']==hashlib.sha256(json.dumps(model,sort_keys=True).encode()).hexdigest() for r in v)
q=2**128; U=28*(q-1)-189; D=U-3*(q-1); O=q*q+q+1-8-U; h=Fraction(model['high_density']);l=Fraction(model['low_density'])
assert U==model['U'] and U*h+O*l==3*(q-1)*h+(q-1)**2*l==1 and D*(h-l)==5*l==Fraction(model['delta'])
report['P1_ideal_upper']=float(5*l)
report['count']=len(ids)
(P/((Path(sys.argv[1]).stem+'_score.json') if len(sys.argv)>1 else 'crypto_score.json')).write_text(json.dumps(report,indent=2),encoding='utf8')
print(report)



