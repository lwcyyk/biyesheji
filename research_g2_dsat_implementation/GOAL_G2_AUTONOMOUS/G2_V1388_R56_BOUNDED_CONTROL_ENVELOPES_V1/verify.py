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
ledger=checked(ROOT/"G2_V1385_PARTIAL_LEDGER_V1.json","28f11ffda2d478d3b7666379f623cf28aac5fc417c31be1ad66c6973b3ffcf03")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1385'
assert prior['acceptance']['sha256']=='2b086e42d59fea9c5083cf86068cac05fc65601e85709bdba6ab698c00588cce'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
def acc(key):
    x,=[t for k,t in a.items() if key in k]
    return x
def d(n):
    p,=[p for p in ROOT.glob('G2_V'+str(n)+'_*') if p.is_dir()]
    return p
def at(v,name):return (d(v)/name).read_text('utf8')
def make(p):return ref(p,p.read_bytes())
def show(s,i,j):print('\n'.join(f'{n} {t[:190]}' for n,t in enumerate(s.splitlines(),1)if i<=n<=j))
def match(s,terms,lim=13):return [(i,t.strip()[:140])for i,t in enumerate(s.splitlines(),1) if any(k in t for k in terms)][:lim]
def functions(s):return [(x.lineno,x.name)for x in ast.walk(ast.parse(s)) if isinstance(x,(ast.FunctionDef,ast.ClassDef))]

j=acc("r56_V1336")
cat=doc(j['catalogue'])
candidate=doc(j['candidate'])
files={Path(r['path']).name:r for r in candidate['files']}
def code(name):return read(files[name+'.py']).decode()
Ldr,WH,W,Rp=[code(n) for n in ['direct_loader','trusted_h','targeted_validator','root_provider']]
pr=acc("r56_V1310")
win=doc(pr['inputs'])

corrected=acc("r56_V1355")
book=doc(corrected["catalogue"])
prior_group=acc("r56_V1357")
records=doc(prior_group["ordinary"])
roster=doc(doc(corrected["actual"])["originals"])[:111]
assert len(roster)==111 and sum(t['bytes']+1 for t in roster)==24732458

pair=acc('r56_V1371')
verify=acc('r56_V1373')
tree=acc('r56_V1376')
driver=acc('r56_V1378')
sdk=acc('r56_V1382')
receipts=[doc(ref)for ref in (pair['independent'],verify['independent'],tree['independent'],driver['lookup'],driver['independent'],sdk['independent'])]
p72,p75,p77,p79,p81,p83=receipts
catalogue=doc(driver['catalogue'])
primary=p79['current_physical']
assert len(primary)==114 and not catalogue['approved'] and not catalogue['execution_authorized']

import sys,types,ctypes,time,subprocess,traceback,zlib,struct
from ctypes import wintypes
from contextlib import ExitStack
def compact(data):return json.dumps(data,ensure_ascii=True,sort_keys=True,separators=(',',':')).encode('ascii')
def method(src,k):return next(t for t in ast.parse(src).body if getattr(t,'name',None)==k)
def raw_reference(item):return {k:item[k]for k in ('path','bytes','identity','sha256')}
def unique_load(x,name):
    candidate=types.ModuleType(name)
    candidate.__file__=x['path']
    exec(compile(read(x),candidate.__file__,'exec',dont_inherit=True),candidate.__dict__)
    return candidate
assert __debug__ and not ctypes.windll.shell32.IsUserAnAdmin()
helper=win['helper']
assert helper['sha256']=='a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c'
assert win['owner']['sha256']=='e0feed5c58d7abce2d7689d5e2c5c604282f83e2dd8b17eb4ee2e2bf750f4beb'
mod=unique_load(helper,'_held')
exec(compile(ast.Module([method(read(win['owner']),k) for k in ('Handles','stamp','guard','recheck')],type_ignores=[]),'<fixed-custody>','exec'),globals())
api=ctypes.WinDLL('kernel32.dll',use_last_error=True)
api.GetProcessTimes.argtypes=[wintypes.HANDLE]+[ctypes.POINTER(ctypes.c_ulonglong)]*4
api.GetProcessTimes.restype=wintypes.BOOL
api.GetProcessId.argtypes=[wintypes.HANDLE];api.GetProcessId.restype=wintypes.DWORD
clock=time.perf_counter_ns
previous_assembly=doc(p72['inputs'])
groups=previous_assembly['group_inputs']
assert p72['checker']['sha256']=='f5d658498cb21c4492d70c895f37b9a3be26a1558115a7614ed2976458a2ff14'
codec=unique_load(p72['checker'],'_verification_only')
index={t['path']:t for t in primary}
for k,v in groups.items():
    codec.validate(k,v)
    assert all(index[row['path']]['links']==1 and raw_reference(index[row['path']])==row for row in v)
    assert digest(compact(v))==codec.PROFILES[k][4]
assert set(groups)=={'A','B'} and sum(len(v)for v in groups.values())==79
prices={k:p72['streams'][k]['stream']['bytes'] for k in groups}
weights={k:1+len([role for role,g in previous_assembly['members'].items()if k in g])for k in groups}
assert weights=={'A':5,'B':4} and prices=={'A':429436,'B':45213}
cap=33554432
assert p83['terms']['conditional_total']-cap==71828
assert p83['terms']['plus_earlier_fallback_gap']==240788

ref86=checked(ROOT/'G2_V1386_R56_DEFLATE_PROVIDER_COMPARISON_V1'/'actual'/'outside.actual.json','c1de83db32c66756c16fdb1eba99562c378758bbe01514e927ab209fcab1c249')
attempt=doc(ref86)
ticket=doc(attempt['intent'])

report87=checked(ROOT/'G2_V1387_R56_ENCODER_INDEPENDENT_READBACK_V1'/'independent.json','aeaab1fd97c81aaf8039dbde9b2d890f5053d29ced3684fc75383be5e0d5c74d')
check87=doc(report87)
assert check87['offline']==ref86 and check87['projection']['reduction']==100738
prev=doc(tree['actual'])
assert prev['state']=='UNKNOWN_NO_RETRY' and not prev['ordinary_remaining']
template=doc(prev['intent'])
prior_inputs=doc(template['inputs'])
controls=doc(prev['ready'])
lib88=checked(ROOT/'G2_V1388_R56_BOUNDED_CONTROL_ENVELOPES_V1'/'bounded_control.py','8e69d06c3c8fa00426bb1fb32d9b79bc7b04a30bdd1b3e4619b92b34aca1ea35')
control=unique_load(lib88,'_data_bound')

scope=checked(HERE/'SCOPE.md','6ca2a595146225de62c1654e0d9b7b8fa68bd1a00adeede0158c658d0c520d80')
old_refs={'ready':prev['ready'],'group_control':controls['group_control'],**controls['catalogues'],'book':driver['catalogue']}
results={}
for k,item in old_refs.items():
    raw=read(item)
    packet=control.control_pack(raw)
    pin=digest(packet)
    again=control.control_unpack(packet,pin)
    assert raw==again and digest(again)==item['sha256'] and json.loads(again)==doc(item)
    assert len(packet)==len(zlib.compress(raw,9))+44
    probes=[]
    def fail(name,payload,why,expected=None):
        try:control.control_unpack(payload,digest(payload)if expected is None else expected)
        except ValueError as exc:
            assert str(exc)==why,(k,name,str(exc))
            probes.append([name,why])
        else:raise AssertionError('unexpected '+name)
    fail('body_hash_as_wire_pin',packet,'CONTROL_PIN',item['sha256'])
    fail('truncated',packet[:-1],'CONTROL_BOUNDARY')
    fail('trailing',packet+b'!','CONTROL_BOUNDARY')
    fail('two_members',packet+packet[44:],'CONTROL_BOUNDARY')
    fail('magic',b'X'+packet[1:],'CONTROL_DOMAIN')
    fail('inner_digest',packet[:12]+bytes([packet[12]^1])+packet[13:],'PLAIN_DIGEST')
    for n in (0,262145):fail('bound_'+str(n),packet[:8]+n.to_bytes(4,'little')+packet[12:],'PLAIN_LENGTH')
    fail('long_claim',packet[:8]+(len(raw)+1).to_bytes(4,'little')+packet[12:],'DECODED_LENGTH')
    fail('small_claim',packet[:8]+(1).to_bytes(4,'little')+packet[12:],'CONTROL_BOUNDARY')
    results[k]=dict(original=item,wire_bytes=len(packet),wire_sha256=pin,compressed_content=len(packet)-44,
        request_width=len(packet)+1,conservative_one_read_delta=len(raw)-len(packet)-1,refusals=probes)
assert results['ready']['conservative_one_read_delta']*4==239148
# Only compare the historical documents here. The earlier V1372 budget prices different inputs.
inventory=dict(schema='g2-v1388-control-widths/1',anchor=ledger,scope=scope,transport=lib88,verifier=make(Path(__file__)),sources=old_refs,
    prior=tree['actual'],state='EXACT_SEVEN_BODIES_AND_NEGATIVE_CHECKS_VERIFIED',tests=results,
    refusals=sum(len(z['refusals'])for z in results.values()),ready_reduction=239148,
    comparison='The historical four copies of ready.json were not all counted by the previous V1372 aggregate model. No further credit taken.',
    formal_credit=0,formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,role_starts=0,protected_writes=0,
    actual_formal_overrun='UNKNOWN',formal_R56_starts=0)
dest=HERE/'verified.json'
create(dest,encode(inventory))
print(make(dest),inventory['refusals'],[(k,x['wire_bytes'])for k,x in results.items()])
