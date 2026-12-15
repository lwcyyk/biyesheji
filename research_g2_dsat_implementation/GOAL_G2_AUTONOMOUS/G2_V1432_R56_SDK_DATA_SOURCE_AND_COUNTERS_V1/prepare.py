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
ledger=checked(ROOT/"G2_V1425_PARTIAL_LEDGER_V1.json","579f7bd639f31ef5a26dc1bf467ac34073648d61a9e109484f5b144c2f09a950")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1425'
assert prior['acceptance']['sha256']=='45562d5d119bc21bdcf63cacc82c27b539a3a0b9ea222f8b8db908c5790236d0'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
def make(p):return ref(p,p.read_bytes())
def d(n):
    p,=[p for p in ROOT.glob(f'G2_V{n}_*')if p.is_dir()];return p
def at(n,name):return (d(n)/name).read_text('utf8')
def pick(t,k):return next(n for n in t.body if getattr(n,'name',None)==k)
def show(s,i,j):print('\n'.join(f'{n} {t[:180]}' for n,t in enumerate(s.splitlines(),1)if i<=n<=j))
def match(s,*terms):return [(n,t[:160]) for n,t in enumerate(s.splitlines(),1)if any(k in t for k in terms)]

def acc(match):
    v,=[v for k,v in a.items() if match in k]
    return v

v1399=acc('r56_V1398')
v1401=acc('r56_V1400')
v1393=acc('r56_V1393')

state=doc(v1401['independent'])
sources=state['source_programs']
tree89=acc('r56_V1389')
trial=doc(tree89['actual'])
observed=doc(tree89['independent'])
current=doc(v1393['account'])
cfg=json.loads(at(1400,'actual/config.json'))
sdk=read(sources['direct_sdk']).decode()
facade=read(sources['file_facade']).decode()
header=read(cfg['source_batch']).decode()

from collections import Counter
audit27=checked(d(1427)/'independent.json','499d6d1cf26580fed92d2c81d686c27a88bb778ee2023add7436845a3cad83bc')
r27=doc(audit27)
m28=checked(d(1428)/'actual/outside.actual.json','56c1ce2e5118ef7cd8b4f31c6d247a5e2fc65308d1a07ec5ff6d6ab07755b347')
o=doc(m28)
t=doc(o['terminal'])
intent=doc(o['intent'])
birth=doc(t['birth'])
joint=doc(o['joint'])
offer,obs=map(json.loads,read(t['stdout']).splitlines())
data=doc(obs['request']['cfg'])
held=doc(o['originals'])
pts=list(zip(data['selected'],obs['compared'],strict=True))
staged=d(1337)/'STAGED'

buildref=acc('r56_V1336')['candidate']
build=doc(buildref)
profile_ref=acc("r56_V1378")['catalogue']
prof=doc(profile_ref)
target=Path(build['files'][0]['future_path']).parent

m29=checked(d(1429)/'classified.json','0c94375bb9cb464240ea81dfac14ca298a2f396734b134402d8fff0fe7ba16ee')
r29=doc(m29)
assert r29['actual']==m28 and r29['previous']==audit27
seed=doc(current['seed'])
reader_term=doc(seed['prior_slot_proof'])
rootpath=staged/'root_provider.py'

m30=checked(d(1430)/'actual/outside.actual.json','242cc99c6192120948c4e431a010d8f87c15371afa3ba49c16883bfd0c0664ff')
out=doc(m30)
term=doc(out['terminal'])
intro=doc(out['intent'])
when=doc(term['birth'])
handshake=doc(out['joint'])
offer2,sites=map(json.loads,read(term['stdout']).splitlines())
config=doc(sites['request']['cfg'])
parts=sites['entries']
priorTree=acc('r56_V1310')
priorSite=acc('r56_V1336')

m31=checked(d(1431)/'reconciliation.json','42172a4fff8a41429869fbdec88983fb5c75d836bf1c1e37368197d1642edadc')
r31=doc(m31)
assert r31['source']==m30 and r31['anchor']==ledger and r31['incremental_requests']==374298
core=config['core']

from contextlib import contextmanager
from copy import deepcopy
import ctypes,msvcrt,zlib,types
scope=checked(HERE/'SCOPE.md','c664ff6318cfb6a5a919c167ab86bcdce2f081b1a2b340393bfe0fe6e8789ab7')
def pin(h):
    f=ctypes.WinDLL('kernel32.dll',use_last_error=True).GetFileInformationByHandleEx
    f.argtypes=(ctypes.c_void_p,ctypes.c_int,ctypes.c_void_p,ctypes.c_uint32)
    f.restype=ctypes.c_int
    data=ctypes.create_string_buffer(24)
    assert f(h,18,data,24)
    return f'{int.from_bytes(data.raw[:8],"little"):016x}'+data.raw[8:].hex()
def take(x):
    with Path(x['path']).open('rb',buffering=0)as s:
        h=msvcrt.get_osfhandle(s.fileno())
        fid=pin(h)
        assert os.fstat(s.fileno()).st_nlink==1
        data=s.read(x['bytes']+1)
        assert len(data)==x['bytes'] and digest(data)==x['sha256'] and pin(h)==fid
    return data,fid
raw,fid=take(core)
assert fid==core['identity']
packed=zlib.compress(raw,9)
assert len(packed)==43029 and digest(packed)=='47ba81c07a73049069ae8df771a2951eac64353b148c9993f4a81ff4efc5df72'
assert zlib.decompress(packed)==raw
def canonical(obj):return json.dumps(obj,ensure_ascii=True,sort_keys=True,separators=(',',':')).encode('ascii')
plan=(1,len(raw),len(raw),49152,digest(canonical([core])))
tag=digest(packed)
assert header.count('def verify_only(')==1 and header.count('                h.update(data)')==1
# Reuse the bounded verifier as a separate single-source data adapter.
# The original group decoder remains intact. Do not publish a partial byte string.
view=header[header.index('def verify_only('):header.index('import os,stat,_winapi')]
view=view.replace('def verify_only(group,rows,packed,expected,check_original):',
    '''def _decode_sdk(rows,packed,expected,check_original):
    group="C"
    pieces=[]''').replace('                h.update(data)','                h.update(data)\n                pieces.append(data)')
view=view.replace('    return dict(files=with_verified','    output=b"".join(pieces)\n    need(len(output)==TOTAL and sha256(output).hexdigest()==rows[0]["sha256"],"RETURN_BODY")\n    return output,dict(files=with_verified')
view+='''
def sdk_data(rows,packed,check_original):
    return _decode_sdk(rows,packed,SDK_DIGEST,check_original)
'''
addition='\nPROFILES["C"]='+repr(plan)+'\nSDK_DIGEST='+repr(tag)+'\n'+view
source=header+addition
compile(source,'sdk_data.py','exec')
module=types.ModuleType('sdk_comparison')
exec(compile(source,'<sdk-comparison>','exec'),module.__dict__)
@contextmanager
def correct(row):
    yield core['identity'],len(raw),1
content,stats=module.sdk_data([core],packed,correct)
assert content==raw and stats['files']==1 and stats['stream_end'] and stats['logical_bytes']==187148
rejections={}
def reject(label,fn,expected):
    try:fn()
    except ValueError as exc:
        assert str(exc)==expected,(label,str(exc),expected)
        rejections[label]=str(exc)
    else:raise AssertionError(label)
for k,v in [('path',str(Path(core['path']).with_name('sdk.other.py'))),('identity','0'*48),('sha256','0'*64),('bytes',len(raw)-1)]:
    reject(k,lambda:module.sdk_data([{**core,k:v}],packed,correct),'LOCKED_CORPUS')
for label,rows in [('missing',[]),('duplicate',[core,core])]:
    reject(label,lambda:module.sdk_data(rows,packed,correct),'FILE_COUNT')
for field,val in [('id',('0'*48,len(raw),1)),('size',(core['identity'],len(raw)-1,1)),('link',(core['identity'],len(raw),2))]:
    @contextmanager
    def wrong(row):
        yield val
    reject('original_'+field,lambda:module.sdk_data([core],packed,wrong),'ORIGINAL_BINDING')
for name,bad in [('truncate',packed[:-1]),('suffix',packed+b'x'),('flip',bytes([packed[0]^1])+packed[1:])]:
    reject(name,lambda:module.sdk_data([core],bad,correct),'TRANSPORT_DIGEST')
for label,body,reason in [('extra',zlib.compress(raw+b'x',9),'EXTRA_PLAINTEXT'),
        ('trailing',packed+b'x','TRAILING_DATA'),('cut',packed[:-1],'PREMATURE_END'),
        ('wrong_content',zlib.compress(bytes([raw[0]^1])+raw[1:],9),'FILE_DIGEST')]:
    reject('inner_'+label,lambda:module._decode_sdk([core],body,digest(body),correct),reason)
assert len(rejections)==16

assert not (HERE/'prepare.intent.json').exists()
artifact=HERE/'C.zlib'
assert not artifact.exists()
create(HERE/'prepare.intent.json',encode(dict(anchor=ledger,source=core,expected=tag,
    schema='g2-v1432-prep/1',ordinary_process_starts=0,formal_starts=0,scope=scope)))
create(artifact,packed)
record=make(artifact)
actual,identity=take(record)
assert actual==packed and identity!=core['identity']
record['identity']=identity
create(HERE/'sdk_data.py',source.encode('utf8'))
assert source.startswith(header)
result=dict(schema='r56-sdk-single-stream-data/1',anchor=ledger,scope=scope,creator=make(Path(__file__)),
    origin=m31,prior=cfg['source_batch'],expected=core,stream=record,reader=make(HERE/'sdk_data.py'),
    intent=make(HERE/'prepare.intent.json'),source_request_on_encode=len(raw)+1,offline_encoder=zlib.ZLIB_RUNTIME_VERSION,
    new_stream_write=len(packed),source_delta=len(source.encode())-len(header.encode()),decode=stats,refusals=rejections,
    sensitivity='Data only. The side file is additional user-space evidence. Preparation and outside verification have separate charges. No replacement of protected records.',
    automatic_retries=0,approved=False,formal_dispatch_allowed=False,formal_native_starts=0,formal_native_remaining=1,
    formal_R56_starts=0,role_starts=0,protected_writes=0,formal_credit=0)
create(HERE/'profile.json',encode(result))
print(make(HERE/'profile.json'),record,result['reader'])
