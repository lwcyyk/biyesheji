from hashlib import sha256
import json
import os
from pathlib import Path


def digest(data):
    return sha256(data).hexdigest()


def ref(path, data):
    return {"path": str(path.resolve()), "bytes": len(data), "sha256": digest(data)}


def checked(path, expected):
    data = path.read_bytes()
    assert digest(data) == expected, path
    return ref(path, data)


def read(info):
    path = Path(info["path"])
    body = path.read_bytes()
    assert all(info[k] == v for k, v in ref(path, body).items()), path
    return body


def doc(info):
    return json.loads(read(info))


def encode(obj):
    return (json.dumps(obj, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def create(path, data):
    with path.open("xb") as stream:
        assert stream.write(data) == len(data)
        stream.flush()
        os.fsync(stream.fileno())
    assert path.read_bytes() == data


ROOT=Path(__file__).resolve().parent.parent
HERE=Path(__file__).resolve().parent
ledger=checked(ROOT/"G2_V1225_PARTIAL_LEDGER_V1.json","6e5027e8392495b62facc5d86a3cf1eb2ed981a56c75f2b03ccd94df931067c0")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1225'
assert prior['acceptance']['sha256']=='57321a81d255b385e0a049345698a441881ef6de46678a6ce686cad4fe457cba'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import types,zlib
from contextlib import contextmanager
from collections import Counter
if not __debug__:raise RuntimeError('assertions required')
evidence=checked(ROOT/'G2_V1231_R56_GROUPED_READBACK_AND_RESOURCE_SITES_V1'/'grouped_sites.actual.json',
 'ffb9965cfee33faf554c585a28048d394ea48ecc44f3fd2430a936c02919e8a5')
s=doc(evidence)
assert s['anchor']==ledger and s['formal_credit']==0
for row in s['actual_files']:read(row)
codec=types.ModuleType('_archived_data_comparator')
assert s['codec']['sha256']=='6e3958e8692474b03cbc5dd5524ec17bfc4c7e25ef9ef01a8dff49acdeb16634'
exec(compile(read(s['codec']),s['codec']['path'],'exec'),codec.__dict__)
outer=doc(s['owner'])
control=doc(outer['manifest'])
facts={x['path']:x for x in doc(outer['retained'])}
trials=[]
def reject(name,kind,rows,raw,expected,reason,wrong=-1,limit=None):
    opened=[]
    closed=[]
    @contextmanager
    def replay(row):
        old=facts[row['path']]
        index=len(opened)
        opened.append(old['identity'])
        try:
            yield ('0'*48 if index==wrong else old['identity']),old['bytes'],old['links']
        finally:
            closed.append(old['identity'])
    try:
        codec.verify_only(name,rows,raw,expected,replay)
    except ValueError as exc:
        text=str(exc)
        assert text in reason,(kind,text)
    else:
        raise AssertionError(('unexpected success',kind))
    assert opened==closed
    if limit is not None:assert len(opened)==limit,(kind,len(opened))
    trials.append(dict(group=name,case=kind,index=wrong,first=text,opened=len(opened),released=len(closed),
                       witness_order=digest(''.join(opened).encode()),submitted=digest(raw)))
for name,packet in control['groups'].items():
    rows=packet['rows']
    raw=read(packet['archive'])
    plain=zlib.decompress(raw)
    assert len(plain)==sum(r['bytes'] for r in rows)
    def submit(kind,wire,reason,limit=None):
        reject(name,kind,rows,wire,digest(wire),reason,limit=limit)
    reject(name,'outer_digest',rows,raw,'0'*64,['TRANSPORT_DIGEST'],limit=0)
    reject(name,'short_catalogue',rows[:-1],raw,digest(raw),['FILE_COUNT'],limit=0)
    submit('too_wide',b'x'*(codec.PROFILES[name][3]+1),['TRANSPORT_WIDTH'],0)
    submit('truncated',raw[:-1],['PREMATURE_END'])
    submit('combined',raw+raw,['TRANSPORT_WIDTH','TRAILING_DATA'],0)
    submit('trailing',raw+b'X',['TRAILING_DATA'])
    submit('extra_decoded',zlib.compress(plain+b'X',9),['EXTRA_PLAINTEXT'])
    submit('checksum',raw[:-1]+bytes([raw[-1]^1]),['TRANSPORT_FORMAT'])
    at=0
    for index,row in enumerate(rows):
        reject(name,'wrong_ID',rows,raw,digest(raw),['ORIGINAL_BINDING'],index,index+1)
        if row['bytes']>0:
            ix=at+row['bytes']-1
            forged=plain[:ix]+bytes([plain[ix]^1])+plain[ix+1:]
            bad=zlib.compress(forged,9)
            reject(name,'wrong_body_'+str(index),rows,bad,digest(bad),['FILE_DIGEST'],limit=index+1)
        else:
            invalid=rows.copy()
            invalid[index]=dict(row,sha256='0'*64)
            reject(name,'empty_bad_hash',invalid,raw,digest(raw),['EMPTY_SOURCE'],limit=0)
        at+=row['bytes']
totals=Counter(t['first'] for t in trials)
assert len(trials)==184 and totals['ORIGINAL_BINDING']==80 and totals['FILE_DIGEST']==79 and totals['EMPTY_SOURCE']==1
record=dict(schema='g2-v1232-in-memory-verification-failures/1',anchor=ledger,inputs=evidence,
 state='ARCHIVED_INPUT_MUTATIONS_REFUSED',counts=totals,tests=trials,case_count=len(trials),
 scope='Offline local rejection checks over copies. Recorded identity tuples replayed via context manager. No live source lease, OS handle, pipe, timing or first failure of a formal role is claimed.',
 formal_native_starts=0,formal_native_remaining=1,formal_R56_starts=0,protected_writes=0,
 formal_dispatch_allowed=False,formal_credit=0,automatic_retries=0)
target=HERE/'rejections.actual.json'
wire=encode(record)
if target.exists():assert target.read_bytes()==wire
else:create(target,wire)
print(json.dumps([ref(target,wire),ref(Path(__file__),Path(__file__).read_bytes()),totals]))
