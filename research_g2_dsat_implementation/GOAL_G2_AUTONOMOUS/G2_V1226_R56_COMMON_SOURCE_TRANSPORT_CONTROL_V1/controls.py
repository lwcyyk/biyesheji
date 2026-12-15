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

import zlib, types
from copy import deepcopy
from contextlib import contextmanager
if not __debug__:raise RuntimeError('assertions required')
owner=a['r56_V1221_to_V1223_image_profile_and_staged_set']
stage=doc(owner['prepared_only'])
roles=doc(stage['minimum_lists'])
cat=doc(stage['V942'])
src={Path(x['path']):x for x in cat['source_rows']}
pin=checked(HERE/'verify_only.py','1eae94d84bf706ca9c9de216d5d62e041fc28c6d950f0e040eaa367126b41f88')
lib=types.ModuleType('_test_codec')
exec(compile(read(pin),pin['path'],'exec'),lib.__dict__)
tables={role:roles['L_W_shared' if role in ('L','W') else role]['runtime_files' if role=='ROOT' else 'files']
        for role in ('ROOT','H','L','W')}
common=set.intersection(*[{Path(row['path']) for row in rows} for rows in tables.values()])
paths=sorted(p for p in common if p.is_relative_to(Path(lib.LIB)) and p.suffix=='.py')
assert not set(paths).intersection(Path(row['path']) for row in cat['current_T01_originals'])
rows=[{name:src[p][name] for name in ('path','bytes','identity','sha256')} for p in paths]
lib.validate(rows)
for row in rows:
    assert src[Path(row['path'])]['links']==1
    for table in tables.values():
        member,=[raw for raw in table if raw['path']==row['path']]
        assert all(row[k]==member[k] for k in ('path','bytes','sha256'))
parts=[read(item) for item in rows]
data=b''.join(parts)
blob=zlib.compress(data,9)
assert len(data)==1324179
samples=[]
@contextmanager
def fake(row):
    samples.append(row['path'])
    yield row['identity'],row['bytes'],1
def exercise(body,lookup=fake,profile=None,fixed=None):
    return lib.verify_only(rows if profile is None else profile,body,digest(body) if fixed is None else fixed,lookup)
control=exercise(blob)
assert samples==[r['path'] for r in rows]
rejected={}
def reject(name,expected,body=blob,**kwargs):
    try:exercise(body,**kwargs)
    except ValueError as exc:
        assert str(exc)==expected,(name,str(exc))
        rejected[name]=str(exc)
    else:raise AssertionError(name)
empty=deepcopy(rows)
next(r for r in empty if r['bytes']==0)['sha256']='0'*64
reject('wrong_empty_digest','EMPTY_SOURCE',profile=empty)
reject('missing_file','FILE_COUNT',profile=rows[:-1])
reject('duplicate','ORDER_OR_ALIAS',profile=rows[:1]+rows[:-1])
reject('permuted','ORDER_OR_ALIAS',profile=[rows[1],rows[0]]+rows[2:])
reject('multistream','TRAILING_DATA',blob+blob[:100])
reject('appended','TRAILING_DATA',blob+b'x')
reject('over_cap','TRANSPORT_WIDTH',bytes(lib.MAX_STREAM+1))
reject('truncated','PREMATURE_END',blob[:-4])
reject('late_byte','EXTRA_PLAINTEXT',zlib.compress(data+b'x',9))
reject('mutated','FILE_DIGEST',zlib.compress(b'!'+data[1:],9))
reject('untrusted_hash','TRANSPORT_DIGEST',fixed='0'*64)
for name,fact in [('fileid',('0'*48,rows[0]['bytes'],1)),('two_links',(rows[0]['identity'],rows[0]['bytes'],2)),
                  ('width',(rows[0]['identity'],rows[0]['bytes']+1,1))]:
    @contextmanager
    def wrong(row):yield fact
    reject(name,'ORIGINAL_BINDING',lookup=wrong)
report=dict(schema='g2-common-stdlib-codec-matrix/1',anchor=ledger,stage=owner['prepared_only'],
    source_catalogue=stage['V942'],minimum_lists=stage['minimum_lists'],scope=ref(HERE/'SEPARATION_AND_SCOPE.md',(HERE/'SEPARATION_AND_SCOPE.md').read_bytes()),
    verifier=pin,checker=ref(Path(__file__),Path(__file__).read_bytes()),sources=rows,
    codec_version=zlib.ZLIB_RUNTIME_VERSION,baseline_one=sum(r['bytes']+1 for r in rows),
    per_file_stream_total=sum(len(zlib.compress(b,9)) for b in parts),
    single_stream_sha256=digest(blob),single_stream_bytes=len(blob),accepted=control,
    first_failures=rejected,control_scope='In-memory SHA and codec controls with synthetic identity return values only; physical custody remains a separate experiment.',
    protected_writes=0,formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False)
target=HERE/'ordinary_inputs.json'
content=encode(report)
if target.exists():assert target.read_bytes()==content
else:create(target,content)
print(json.dumps([ref(target,content),report['accepted'],rejected]))
