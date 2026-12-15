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

scope=checked(HERE/'SCOPE.md','634af357dec1f97a952eee0ed35c5791e23ca4a3eb5b62abe308c540aaff9460')
bound88=checked(ROOT/'G2_V1388_R56_BOUNDED_CONTROL_ENVELOPES_V1'/'verified.json','5c3039e1720927f5976377bf55436bd6718bde8ac9ca83b2797503d5dfcef88a')
assert doc(bound88)['transport']==lib88 and doc(bound88)['refusals']==70
assert template['owner']['sha256']=='45c4a2d389cb1ce2390ac099b16c56e4533337982c861902985f3a1252e00a4b'
assert template['script']['sha256']=='4e425f7ee30f06ffe9ab1b8a1741a3aa3ab0ed9e89a2ed38aaea6a24f777f801'
sample_text=read(template['script']).decode()
owner_template=read(template['owner']).decode()
original_owner=read(win['owner']).decode()
kernel_source=win['kernel']
assert kernel_source['sha256']=='55663d9d8389e63ad738592f48a4ea73a35bbb5152f08740401502ee07e0b36d'
read(kernel_source)
order=('ROOT','H','L','W')
profiles=catalogue['local']
assert [len(profiles[k])for k in order]==[92,96,105,105] and profiles['L']==profiles['W']
assert len(index)==114 and len({v['identity']for v in primary})==114
assert all(p79['identity_rows'][i]in profiles['W']for i in range(3))
assert not candidate['formal_loader_enabled'] and b'_QUALIFIED_LOADER_READY = False' in read(files['direct_loader.py'])
assert not catalogue['approved'] and catalogue['build']==j['candidate']
initial=controls['initial']
assert len(initial)==17 and p81['dll']in initial and all(x in v for v in profiles.values()for x in initial)
assert all(raw_reference(index[r['path']])==r for t in profiles.values()for r in t)
limits=prior_inputs['limits']
assert limits==dict(io=10000,faults=37,callbacks=66,trace=20480,milestones=1280,directories=22,payload=2097152,win32=2048,handles=16)
job_settings=prior_inputs['job']
assert job_settings==dict(flags=0x308,active=4,per_process=134217728,aggregate=268435456,ws_min=204800,ws_max=67108864)
image=Path(win['python']);cwd=Path(win['cwd'])
assert str(image)==controls['python'] and cwd==ROOT.parent.parent/'auth-lifecycle' and cwd.is_dir()
public={**win['public'],'candidate':files['targeted_validator.py']}
assert public==controls['public']
for item in public.values(): read(item)
group_names=previous_assembly['members']
transports={k:r['compressed']for k,r in check87['evidence'].items()}
assert sum(weights[k]*(r['bytes']+1) for k,r in transports.items())==2227303
intersections={}
for k in order:
    labels={t['path']for g in group_names[k] for t in groups[g]}
    yes=[r for r in profiles[k] if r['path']in labels]
    no=[r for r in profiles[k]if r not in initial and r not in yes]
    assert len(yes)==(67 if k=='ROOT'else 75) and len(labels)==len(yes)+4
    intersections[k]=dict(grouped_count=len(yes),grouped_bytes=sum(t['bytes']+1 for t in yes),ungrouped_count=len(no),ungrouped_bytes=sum(t['bytes']+1 for t in no))
assert sum(z['grouped_bytes']for z in intersections.values())==6266448
assert all(t in profiles['W']and t not in groups['A']+groups['B']for t in p79['identity_rows'])
matrix=prior_inputs['matrix']
assert doc(matrix)['rows'][1]['proposed_limit']['inner_R52_proposal']['parent_win32_calls']==4096
assert doc(matrix)['rows'][1]['approved_limit'] is None

inputs=checked(HERE/'inputs.json','d8bab6f640a85056312d585b869264347c7d07da5fc7c9f82c0cc3326dce65d4')
spec=doc(inputs)
assert spec['anchor']==ledger and spec['scope']==scope and spec['standard_streams']==report87
assert spec['control_library']==lib88 and spec['verified_control']==bound88 and spec['provider']==driver['independent']
assert spec['dll']==p81['dll'] and spec['driver_origins']==p81['metadata']
assert spec['job']==job_settings and spec['limits']==limits and spec['matrix']==matrix
assert not spec['approved'] and not spec['execution_authorized'] and not spec['formal_dispatch_allowed']
assert spec['ordinary_quota']==1 and spec['maximum_children']==4 and spec['automatic_retries']==0
assert spec['ordinary_intersections']==intersections and spec['source_pair']==j['candidate']
assert all(all(t[v]==transports[k][v]for v in ('path','bytes','sha256')) for k,t in spec['prepared'].items())
encode_frozen_catalogue=read(driver['catalogue'])
assert spec['catalogue']==driver['catalogue']
assert digest(encode_frozen_catalogue)==driver['catalogue']['sha256']
script=spec['script']
code=read(script).decode()
read(spec['checker']);read(spec['builder'])

import ctypes,types,sys,subprocess,time,msvcrt,_winapi
from ctypes import wintypes as wt
from contextlib import ExitStack
from types import SimpleNamespace as N
def require(ok,reason):
    if not ok:raise RuntimeError(reason)
def extract(source,names):
    nodes=[method(source,k) for k in names]
    exec(compile(ast.Module(nodes,type_ignores=[]),'<pinned local definitions>','exec',dont_inherit=True),globals())
mod=types.ModuleType('_locked_regular_files')
mod.__file__=helper['path']
exec(compile(read(helper),mod.__file__,'exec',dont_inherit=True),mod.__dict__)
extract(read(kernel_source),('Basic','Extended','kernel_calls'))
extract(original_owner,('Handles','guard','recheck','save','stamp'))
extract(code,('wire','signal','drain','command'))
LIVE=live=HERE/'observations'
api=ctypes.WinDLL(r'C:\Windows\System32\kernel32.dll',use_last_error=True)
wintypes=wt
class Memory(ctypes.Structure):
    _fields_=[('size',wt.DWORD),('faults',wt.DWORD)]+[(n,ctypes.c_size_t) for n in
        ('peak_ws','working_set','peak_paged_pool','paged_pool','peak_nonpaged_pool','nonpaged_pool','pagefile','peak_pagefile','private')]
class ProcessList(ctypes.Structure):
    _fields_=[('assigned',wt.DWORD),('listed',wt.DWORD),('ids',ctypes.c_size_t*8)]
def declare(name,result,*args):
    fn=getattr(api,name)
    fn.argtypes=list(args);fn.restype=result
    return fn
declare('GetProcessTimes',wt.BOOL,wt.HANDLE,*([ctypes.POINTER(ctypes.c_ulonglong)]*4))
declare('GetProcessId',wt.DWORD,wt.HANDLE)
declare('K32GetProcessMemoryInfo',wt.BOOL,wt.HANDLE,ctypes.POINTER(Memory),wt.DWORD)
declare('SetProcessWorkingSetSizeEx',wt.BOOL,wt.HANDLE,ctypes.c_size_t,ctypes.c_size_t,wt.DWORD)
declare('QueryFullProcessImageNameW',wt.BOOL,wt.HANDLE,wt.DWORD,wt.LPWSTR,ctypes.POINTER(wt.DWORD))
K=kernel_calls()
now=time.perf_counter_ns
def ok(value):
    if not value:raise ctypes.WinError(ctypes.get_last_error())
def pair(obj):
    x=stamp(obj)
    assert x['exited']=='0'
    return {k:x[k] for k in ('pid','created')}
def pidlist(job):
    p=ProcessList()
    size=wt.DWORD()
    ok(K.QueryInformationJobObject(job,3,ctypes.byref(p),ctypes.sizeof(p),ctypes.byref(size)))
    assert 0<=p.assigned==p.listed<=4
    return sorted(int(p.ids[j]) for j in range(p.listed))
def snapshot(job):
    out=Extended();length=wt.DWORD()
    ok(K.QueryInformationJobObject(job,9,ctypes.byref(out),ctypes.sizeof(out),ctypes.byref(length)))
    assert length.value==ctypes.sizeof(out)
    sample=dict(flags=out.basic.flags,active=out.basic.active,per_process=out.process_limit,aggregate=out.job_limit)
    assert all(value==job_settings[k] for k,value in sample.items())
    return dict(**sample,peak_job=out.peak_job,peak_process=out.peak_process,members=pidlist(job),at=now())
def make_job(stack):
    job=K.CreateJobObjectW(None,None)
    ok(job)
    stack.callback(_winapi.CloseHandle,job)
    cfg=Extended()
    cfg.basic.flags=job_settings['flags'];cfg.basic.active=job_settings['active']
    cfg.process_limit=job_settings['per_process'];cfg.job_limit=job_settings['aggregate']
    ok(K.SetInformationJobObject(job,9,ctypes.byref(cfg),ctypes.sizeof(cfg)))
    return job
def check_handle(process,job,expected):
    h=int(process._handle)
    assert pair(process)==expected
    member=wt.BOOL()
    ok(K.IsProcessInJob(h,job,ctypes.byref(member)))
    assert member.value
    buf=ctypes.create_unicode_buffer(512)
    size=wt.DWORD(len(buf))
    ok(api.QueryFullProcessImageNameW(h,0,buf,ctypes.byref(size)))
    assert Path(buf.value)==image
    return h
def read_ws(h):
    lo=ctypes.c_size_t();hi=ctypes.c_size_t();flags=wt.DWORD()
    ok(K.GetProcessWorkingSetSizeEx(h,ctypes.byref(lo),ctypes.byref(hi),ctypes.byref(flags)))
    assert lo.value==job_settings['ws_min'] and hi.value==job_settings['ws_max'] and flags.value & 4 and not flags.value & 8
    return dict(minimum=lo.value,maximum=hi.value,flags=flags.value)
def sample(process,job,expected):
    begin=now()
    h=check_handle(process,job,expected)
    ws=read_ws(h)
    m=Memory()
    m.size=ctypes.sizeof(m)
    ok(api.K32GetProcessMemoryInfo(h,ctypes.byref(m),m.size))
    assert pair(process)==expected
    return dict(birth=expected,ws=ws,working_set=m.working_set,private=m.private,peak_ws=m.peak_ws,peak_commit=m.peak_pagefile,
                begin=begin,end=now())
def wait_for(name,root,due):
    checks=0
    while not (LIVE/name).exists():
        checks+=1
        if root.poll() is not None:raise RuntimeError('EARLY_ROOT_END_'+name)
        if now()>=due or checks>6000:raise TimeoutError(name)
        time.sleep(.005)
    return checks
active_reads=[]
def observe_read(path,expected=None):
    p=Path(path)
    size=p.stat().st_size if expected is None else expected['bytes']
    assert 0<=size<=2097152
    with p.open('rb',buffering=0)as f:
        body=f.read(size+1)
    assert len(body)==size
    item=ref(p,body)
    if expected is not None:assert all(item[k]==expected[k]for k in item)
    active_reads.append(dict(**item,requested=size+1))
    return item,body
def identify(path):return observe_read(path)[0]
def read(rec):return observe_read(Path(rec['path']),rec)[1]
def save(name,value):
    path=live/name
    raw=value if type(value)is bytes else encode(value)
    with path.open('xb') as f:
        assert f.write(raw)==len(raw)
        f.flush()
        os.fsync(f.fileno())
    item,actual=observe_read(path)
    assert raw==actual
    return item
def exercise(root,job,job_stack,stack,held,ready,config,result,until,peers):
    touch={}
    prior=config['holder']
    for k,role in enumerate(order):
        polls=wait_for(role+'.born',root,until)
        ticket=identify(live/(role+'.birth.json'))
        birth=doc(ticket)
        info=birth['info'];recipient=info['recipient']
        assert info['role']==role and info['parent']==prior and info['holder']==config['holder'] and birth['ready']==ready
        assert birth['original']=={**recipient,'exited':'0'}
        assert recipient['pid'] not in {t['pid'] for t in touch.values()}
        assert int(recipient['created'])>=int(prior['created'])
        members=sorted([t['pid'] for t in touch.values()]+[recipient['pid']])
        assert members==pidlist(job)
        if role=='ROOT':
            assert recipient==pair(root)
            obj=root
        else:
            h=_winapi.OpenProcess(0x0500,False,recipient['pid'])
            job_stack.callback(_winapi.CloseHandle,h)
            obj=N(pid=recipient['pid'],_handle=h)
        # Only the four members of this test job, before any candidate code.
        h=check_handle(obj,job,recipient)
        ok(api.SetProcessWorkingSetSizeEx(h,job_settings['ws_min'],job_settings['ws_max'],6))
        first=sample(obj,job,recipient)
        peers[role]=obj
        token=digest(wire(info)+role.encode()+bytes.fromhex(ready['sha256']))
        payload=dict(schema='r56-shared-runtime-images/1',role=role,attempt=token,holder=config['holder'],
                     recipient=recipient,certificate=config['catalogues'][role],files=config['initial'])
        raw=wire(payload)
        assert len(raw)<=16384
        offer=save(role+'.offer.raw',raw)
        guard(stack,held,Path(offer['path']),offer)
        recheck(held)
        message=dict(ready=ready,birth=ticket,info=info,attempt=token,offer=offer,member=True,ws=first['ws'],
            initial=first,job=snapshot(job),formal_authority=False,polls=polls,issued=now())
        note=save(role+'.owner.json',message)
        guard(stack,held,Path(note['path']),note)
        result['offers'][role]=note
        assert now()<until and pair(obj)==recipient
        touch[role]=recipient
        prior=recipient
        signal(role+'.issued')
    polls=wait_for('W.at_barrier',root,until)
    mark=identify(live/'W.measured.json')
    state=doc(mark)
    assert state['info']['recipient']==prior and state['used']['faults']==37 and state['used']['callbacks']==66
    read(state['receipt'])
    recheck(held)
    first=snapshot(job)
    window={key:sample(peers[key],job,touch[key]) for key in order}
    last=snapshot(job)
    assert first['members']==last['members']==sorted(t['pid'] for t in touch.values())
    assert state['at']<=first['at']<=last['at']<until
    rec=save('common.json',dict(mark=mark,offers=result['offers'],window=window,before=first,after=last,polls=polls))
    result['common']=rec
    guard(stack,held,Path(rec['path']),rec)
    signal('W.release')


# The only consumers are bounded JSON parsers. No executable content is loaded from a control packet.
def make_packet(name,doc,stack,held):
    plain=encode(doc)
    encoded=control.control_pack(plain)
    path=live/name
    with path.open('xb',buffering=0)as stream:
        assert stream.write(encoded)==len(encoded)
        stream.flush()
        os.fsync(stream.fileno())
    row=ref(path,encoded)
    pin_data(stack,held,row,plain)
    return dict(**row,decoded_bytes=len(plain),decoded_sha256=digest(plain))
def pin_data(stack,held,item,plain=None,group=None):
    path=Path(item['path'])
    assert path.is_absolute() and (group is None or plain is None)
    for elem in reversed((path,*path.parents)):assert not elem.lstat().st_file_attributes&0x400
    fd,h=mod.original_source(stack,path)
    class Record:
        def __init__(self):self.body=bytearray()
        def write(self,b):
            assert len(b)+len(self.body)<=item['bytes']
            self.body.extend(b);return len(b)
    data=Record()
    facts,cost=mod.check_body(fd,h,item if 'identity'in item else None,copy=data)
    assert facts['bytes']==item['bytes'] and facts['sha256']==item['sha256']
    stats=os.fstat(fd)
    assert stats.st_nlink==1
    frozen=dict(path=str(path),**facts,**cost,mtime=stats.st_mtime_ns,links=1)
    held.append((fd,h,frozen))
    wire_data=bytes(data.body)
    assert digest(wire_data)==item['sha256']
    if plain is not None:
        assert control.control_unpack(wire_data,item['sha256'])==plain
    if group is not None:
        from contextlib import contextmanager
        @contextmanager
        def held_match(src):
            original=index[src['path']]
            assert raw_reference(original)==src and original['links']==1
            before=orig_table[original['path']]
            assert raw_reference(before)==src
            yield original['identity'],original['bytes'],1
        orig_table={z['path']:z for _,_,z in held}
        checked_stream=codec.verify_only(group,groups[group],wire_data,item['sha256'],held_match)
        assert checked_stream==check87['evidence'][group]['current']
    return raw_reference(frozen)
class Archives:
    def __init__(self):
        self.receipts={}
    def finish(self):
        assert len(self.receipts)==2 and sum(v['bytes']for v in self.receipts.values())==454121
        self.state='ORIGINAL_GUARDS_HELD_RELEASE_PENDING'
        return len(self.receipts)
def packed_setup(stack,held,caller,until,intent):
    for row in primary:
        guard(stack,held,Path(row['path']),row)
    assert len(held)==114 and sum(t['body_and_EOF_requested']for fd,h,t in held)==24754233
    bag=Archives()
    for key in ('A','B'):
        bag.receipts[key]=pin_data(stack,held,spec['prepared'][key],group=key)
    recheck(held)
    known={Path(z['path']):z for _,_,z in held}
    for t in [script,caller,helper,scope,inputs,j['candidate'],kernel_source,spec['builder'],spec['checker'],
              spec['control_library'],*public.values()]:
        p=Path(t['path'])
        if p in known:assert known[p]['bytes']==t['bytes'] and known[p]['sha256']==t['sha256']
        else:
            guard(stack,held,p,t)
            known[p]=t
    pin_data(stack,held,spec['catalogue_packet'],encode_frozen_catalogue)
    owner=doc(intent)['holder']
    bound=make_packet('group_control.z',dict(schema='g2-r56-current-ab-data/1',scope=scope,holder=owner,eligible=False,
        fixture_only=True,role_starts=0,groups=groups,archives=bag.receipts,end=until),stack,held)
    assert bound['decoded_bytes']<=49152
    certificates={}
    for role in order:
        certificates[role]=make_packet(role+'.catalogue.z',dict(role=role,formal_dispatch_allowed=False,ordinary=True,rows=profiles[role]),stack,held)
    recheck(held)
    all_rows=[r for fd,h,r in held]
    assert len(all_rows)==len({r['identity']for r in all_rows})
    conf=dict(intent=intent,holder=owner,physical=all_rows,catalogues=certificates,public=public,
        files=files,initial=initial,limits=limits,deadline_ns=until,python=str(image),cwd=str(cwd),script=script,
        abi=files['g2_platform_abi.cp312-win_amd64.pyd']['path'],held_at=now(),formal_role_starts=0,scope=scope,
        ordered=previous_assembly['ordered_identity_sha256'],group_control=bound,group_checker=spec['checker'],
        driver_origins=spec['driver_origins'],provider=spec['dll'],intersection=intersections)
    packet=make_packet('ready.z',conf,stack,held)
    ready={k:packet[k]for k in ('path','bytes','sha256')}
    return ready,conf,bag

def run_tree(ready,conf,stack,held,until,results):
    viewers={}
    job_stack=ExitStack()
    with job_stack:
        job=make_job(job_stack)
        results['job_created']=snapshot(job)
        assert results['job_created']['members']==[]
        env={'SystemRoot':r'C:\Windows','WINDIR':r'C:\Windows'}
        started=now()
        assert started<until
        with subprocess.Popen(command(conf,'ROOT',ready),executable=str(image),cwd=str(cwd),env=env,
              stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,close_fds=True,creationflags=8) as root:
            root_stamp=stamp(root)
            info=dict(holder=conf['holder'],parent=conf['holder'],recipient=pair(root),role='ROOT')
            ticket=save('ROOT.birth.json',dict(ready=ready,original=root_stamp,info=info,began=started,observed=now()))
            results['root_birth']=ticket
            sent=0
            issue=None
            try:
                ok(K.AssignProcessToJobObject(job,int(root._handle)))
                results['assigned']=snapshot(job)
                assert results['assigned']['members']==[root.pid]
                signal('ROOT.born')
                sent=root.stdin.write(wire(info))
                root.stdin.close()
                assert sent==len(wire(info))
                exercise(root,job,job_stack,stack,held,ready,conf,results,until,viewers)
            except BaseException:
                import traceback
                issue=traceback.format_exc()[-1800:]
                results['issue_at_gate']=issue
                if not root.stdin.closed:root.stdin.close()
            out,err,bills,late=drain(root,'ROOT',until)
            last=stamp(root)
            status=root.returncode
        root._handle.Close()
        terminal=save('ROOT.terminal.json',dict(birth=ticket,original=last,exit=status,late=late,stdin_bytes=sent,
          stdout=save('ROOT.stdout.raw',out),stderr=save('ROOT.stderr.raw',err),streams=bills,closed=True,observed=now()))
        results['root_terminal']=terminal
        results['job_finished']=snapshot(job)
        results['descendant_stamps']={r:stamp(proc) for r,proc in viewers.items() if r!='ROOT'}
        for leaf in sorted(live.glob('*.actual.json')):
            results['reports'][leaf.name]=identify(leaf)
        assert not issue,issue
        assert not results['job_finished']['members'] and len(viewers)==4 and len(results['reports'])==4
        assert status==0 and not err and not late and last['pid']==root_stamp['pid'] and last['created']==root_stamp['created']
        assert int(last['exited'])>int(last['created']) and all(x['eof'] and not x['overflow'] for x in bills.values())
        assert json.loads(out)['receipt']==results['reports']['ROOT.actual.json']
        for role in order:
            x=doc(results['reports'][role+'.actual.json'])
            assert x['state']=='OBSERVED_TERMINAL_BACKING' and x['proof']['matched']==(19 if role=='W' else 17)
            if role!='ROOT':
                assert doc(identify(live/(role+'.terminal.json')))['original']==results['descendant_stamps'][role]
    results['query_and_job_close_returned']=True

def main():
    assert __debug__ and sys.argv[1:]==['--single-bound-control-tree'] and not (HERE/'actual').exists() and not live.exists() and not ctypes.windll.shell32.IsUserAnAdmin()
    owner=ref(Path(__file__),Path(__file__).read_bytes())
    holder=pair(N(pid=os.getpid(),_handle=-1))
    begin=now()
    deadline=begin+90_000_000_000
    live.mkdir()
    purpose=save('outside.intent.json',dict(anchor=ledger,inputs=inputs,scope=scope,owner=owner,script=script,holder=holder,
      begin=begin,deadline=deadline,one_batch=1,maximum_ordinary_children=4,formal_role_starts=0,automatic_retries=0))
    result=dict(schema='g2-v1389-native-control-and-W-ordinary/1',anchor=ledger,intent=purpose,state='UNKNOWN_NO_RETRY',
        offers={},reports={},ordinary_remaining=0,automatic_retries=0,formal_R56_starts=0,formal_native_starts=0,
        formal_native_remaining=1,protected_writes=0,formal_dispatch_allowed=False)
    stack=Handles()
    held=[]
    try:
        try:
            with stack:
                ready,conf,bag=packed_setup(stack,held,owner,deadline,purpose)
                result['ready']=ready
                try:run_tree(ready,conf,stack,held,deadline,result)
                finally:
                    recheck(held)
                    assert bag.finish()==2
                    result['archives']=save('archive-hold.json',dict(terminal=bag.state,items=bag.receipts,at=now()))
                    result['last_identity_ns']=now()
                    result['held_records']=save('originals.json',[r for fd,h,r in held])
        finally:
            result.update(held=len(held),released=len(stack.closed),closed_ns=now())
        assert len(held)==len(stack.closed) and result['closed_ns']<deadline
        seen={k:doc(result['reports'][k+'.actual.json']) for k in order}
        assert all(x['group_receipt']['state']=='DATA_VERIFIED_ONLY' for x in seen.values())
        assert seen['L']['used']['win32']+seen['W']['used']['win32']<=4096
        assert set(seen['W']['observed_code']['modules'])==set(spec['driver_origins'])
        result['state']='ORDINARY_CURRENT_CODES_GROUPS_AND_W_OBSERVED'
    except BaseException:
        import traceback
        result['issue']=traceback.format_exc()[-2400:]
    result['helper_reads_before_report']=active_reads[:]
    rec=save('outside.actual.json',result)
    print(json.dumps([rec,result['state'],result.get('issue'),result.get('issue_at_gate')]))
    return 2 if 'issue' in result else 0
if __name__=='__main__':raise SystemExit(main())
