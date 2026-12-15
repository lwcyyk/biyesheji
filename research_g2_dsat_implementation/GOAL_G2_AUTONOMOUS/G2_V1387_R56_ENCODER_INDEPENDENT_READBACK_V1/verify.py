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

from contextlib import contextmanager
from collections import Counter
import binascii
assert attempt['anchor']==ticket['anchor']==ledger and ticket['baseline']==p72['inputs']
assert ticket['program']['sha256']=='dc5d37b2253c88700dd3ad9f53000edc60b26107f925f66a8cf82045956d6713'
assert ticket['reference']==sdk['independent'] and ticket['source']==driver['lookup']
assert ticket['compressor']['sha256']=='4cd7d776c686427226a151789d2d61f0b2ed2c392148cc4e69c0238362fafecf'
assert ticket['provider']['sha256']=='5bd20fb38499d95c39594f41d4781b6181b3304b7f1f4d06b0182f514e7eaa74'
assert attempt['state']=='OFFLINE_STANDARD_STREAMS_CAPTURED'
assert attempt['ordinary_remaining']==attempt['automatic_retries']==attempt['role_starts']==attempt['formal_credit']==0
assert attempt['held']==attempt['released']==122 and ticket['quota_per_group']==1
assert not attempt['approved'] and not attempt['formal_dispatch_allowed']
for t in [ticket['compressor'],ticket['provider'],ticket['scope'],ticket['program'],ticket['reference'],ticket['source'],ticket['profile']]:read(t)
held=doc(attempt['originals'])
assert len(held)==len({item['identity']for item in held})==122
assert [raw_reference(q)for q in held[:114]]==[raw_reference(q)for q in primary]
for row in held:
    path=Path(row['path']);body=path.read_bytes()
    assert path.resolve()==path and row['links']==path.stat().st_nlink
    assert len(body)==row['bytes']and digest(body)==row['sha256']and row['body_and_EOF_requested']==len(body)+1
directory=Path(ref86['path']).parent
verified=[];encoders={};evidence=[]
previous_tick=attempt['ready'];last_exit=0
for k in ('A','B'):
    rec=attempt['costs'][k]
    end=doc(attempt['terminal'][k]);birth=doc(end['birth'])
    proc=end['original']
    assert int(proc['exited'])>int(proc['created'])>last_exit
    last_exit=int(proc['exited'])
    assert birth['owner']==attempt['intent']and birth['original']=={**proc,'exited':'0'}and birth['pid']==proc['pid']
    assert birth['command'][0]==ticket['compressor']['path'] and '-si'+k+'.bin' in birth['command']
    assert previous_tick<=birth['start']<=birth['at']<end['at']<=attempt['last_check']<attempt['ended']
    previous_tick=end['at']
    assert end['exit']==0 and end['closed'] and all(end['eof'].values())and not end['late']and not read(end['stderr'])
    gz=read(end['stdout']);rz=read(rec['zlib'])
    assert gz[:4]==b'\x1f\x8b\x08\x08' and gz[10:16]==(k+'.bin\x00').encode('ascii')
    assert rec['deflate_offset']==16 and gz[16:-8]==rz[2:-4]
    assert (int.from_bytes(rz[:2],'big')%31)==0 and rz[0]==120 and not rz[1]&32
    expected=b''.join(read(item)for item in groups[k])
    assert len(expected)==birth['body_bytes']==int.from_bytes(gz[-4:],'little') and digest(expected)==birth['body_sha256']
    assert binascii.crc32(expected)==int.from_bytes(gz[-8:-4],'little')
    assert zlib.adler32(expected)==int.from_bytes(rz[-4:],'big')
    assert zlib.decompress(rz)==zlib.decompress(gz,wbits=31)==expected
    old=read(p72['streams'][k]['stream'])
    assert zlib.decompress(old)==expected
    # The prior original identity comes from the completed protected-input observations, not the new streams.
    @contextmanager
    def original(row):
        current=index[row['path']]
        assert raw_reference(current)==row and current['links']==1
        verified.append(current['identity'])
        yield current['identity'],current['bytes'],1
    original_shape=codec.verify_only(k,groups[k],old,digest(old),original)
    state=codec.verify_only(k,groups[k],rz,digest(rz),original)
    assert state['files']==original_shape['files']==len(groups[k]) and state['stream_end']
    assert state['logical_bytes']==len(expected) and state['largest_output_block']<=16384
    challenges=[]
    for label,packet,sha,why in (
         ('stale_digest',rz,digest(old),'TRANSPORT_DIGEST'),('suffix',rz+b'0',digest(rz+b'0'),'TRAILING_DATA'),
         ('short',rz[:-1],digest(rz[:-1]),'PREMATURE_END')):
        try:codec.verify_only(k,groups[k],packet,sha,original)
        except ValueError as e:
            assert str(e)==why,(label,str(e))
            challenges.append(dict(case=label,issue=str(e)))
        else:raise AssertionError(label)
    encoders[k]=dict(original=proc,exit=end['exit'],eof=end['eof'],elapsed_ns=end['at']-birth['start'],gzip=end['stdout'],
        compressed=rec['zlib'],baseline=p72['streams'][k]['stream'],old=original_shape,current=state,
        calls=weights[k],body_saving=(len(old)-len(rz))*weights[k],challenges=challenges)
assert len(set(verified))==79
weighted=sum(rec['body_saving']for rec in encoders.values())
old_requests=sum(weights[k]*(prices[k]+1)for k in weights)
new_requests=sum(weights[k]*(encoders[k]['compressed']['bytes']+1)for k in weights)
assert weighted==old_requests-new_requests==attempt['weighted_saving']==100738
assert sum(weights.values())==9 and old_requests==2328041
prep=dict(verified_base_once=sum(q['body_and_EOF_requested']for q in held[:114]),
    controls_held=sum(q['body_and_EOF_requested']for q in held[114:]),body_loaded_again=sum(rec['current']['logical_bytes']for rec in encoders.values()),
    encoder_input=sum(rec['current']['logical_bytes']for rec in encoders.values()),
    raw_stdout=sum(rec['gzip']['bytes']for rec in encoders.values()),prepared_bytes=sum(rec['compressed']['bytes']for rec in encoders.values()))
cases=dict(reference=cap,prior=p83['terms']['conditional_total'],old_requests=old_requests,current_requests=new_requests,
    reduction=weighted,projected_total=p83['terms']['conditional_total']-weighted,room=weighted-71828,
    shortage_after_prior_fallback=240788-weighted,if_recreated_from_disk=prep['prepared_bytes']+2+71828-weighted)
assert cases['room']==28910 and cases['shortage_after_prior_fallback']==140050
print(prep,cases)

inventory=[make(p)for p in sorted(directory.iterdir())]
assert len(inventory)==13
assessment=dict(schema='g2-v1387-ab-encoder-audit/1',anchor=ledger,state='CURRENT_EXACT_BODIES_RESTORED_BY_ORIGINAL_DECODER',
   program=make(Path(__file__)),offline=ref86,inputs=p72['inputs'],historical=sdk['independent'],raw_inventory=inventory,
   decoder=p72['checker'],evidence=encoders,held=122,released=122,preparation=prep,projection=cases,formal_credit=0,
   limits=['Offline encoding bodies and compressor references are not part of a measured runtime budget. The prepared objects would have to be held from first use, without a second copy at activation.',
      'Decoder computation only. The 79 file identities in this check are from the locked V1386 window. This is not a new live cross-process release or formal source attestation.',
      'The unchanged serialized corpus and position counts are necessary for this projection. Other control, deployment, failure and shutdown costs are open.'],
   ordinary_remaining=0,automatic_retries=0,role_starts=0,formal_R56_starts=0,formal_native_starts=0,
   formal_native_remaining=1,formal_dispatch_allowed=False,protected_writes=0,actual_formal_overrun='UNKNOWN')
out=HERE/'independent.json'
create(out,encode(assessment))
print(make(out))
