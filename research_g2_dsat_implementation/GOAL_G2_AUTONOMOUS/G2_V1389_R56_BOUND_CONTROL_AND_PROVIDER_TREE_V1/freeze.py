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

provision="\n# The only consumers are bounded JSON parsers. No executable content is loaded from a control packet.\ndef make_packet(name,doc,stack,held):\n    plain=encode(doc)\n    encoded=control.control_pack(plain)\n    path=live/name\n    with path.open('xb',buffering=0)as stream:\n        assert stream.write(encoded)==len(encoded)\n        stream.flush()\n        os.fsync(stream.fileno())\n    row=ref(path,encoded)\n    pin_data(stack,held,row,plain)\n    return dict(**row,decoded_bytes=len(plain),decoded_sha256=digest(plain))\ndef pin_data(stack,held,item,plain=None,group=None):\n    path=Path(item['path'])\n    assert path.is_absolute() and (group is None or plain is None)\n    for elem in reversed((path,*path.parents)):assert not elem.lstat().st_file_attributes&0x400\n    fd,h=mod.original_source(stack,path)\n    class Record:\n        def __init__(self):self.body=bytearray()\n        def write(self,b):\n            assert len(b)+len(self.body)<=item['bytes']\n            self.body.extend(b);return len(b)\n    data=Record()\n    facts,cost=mod.check_body(fd,h,item if 'identity'in item else None,copy=data)\n    assert facts['bytes']==item['bytes'] and facts['sha256']==item['sha256']\n    stats=os.fstat(fd)\n    assert stats.st_nlink==1\n    frozen=dict(path=str(path),**facts,**cost,mtime=stats.st_mtime_ns,links=1)\n    held.append((fd,h,frozen))\n    wire_data=bytes(data.body)\n    assert digest(wire_data)==item['sha256']\n    if plain is not None:\n        assert control.control_unpack(wire_data,item['sha256'])==plain\n    if group is not None:\n        from contextlib import contextmanager\n        @contextmanager\n        def held_match(src):\n            original=index[src['path']]\n            assert raw_reference(original)==src and original['links']==1\n            before=orig_table[original['path']]\n            assert raw_reference(before)==src\n            yield original['identity'],original['bytes'],1\n        orig_table={z['path']:z for _,_,z in held}\n        checked_stream=codec.verify_only(group,groups[group],wire_data,item['sha256'],held_match)\n        assert checked_stream==check87['evidence'][group]['current']\n    return raw_reference(frozen)\nclass Archives:\n    def __init__(self):\n        self.receipts={}\n    def finish(self):\n        assert len(self.receipts)==2 and sum(v['bytes']for v in self.receipts.values())==454121\n        self.state='ORIGINAL_GUARDS_HELD_RELEASE_PENDING'\n        return len(self.receipts)\ndef packed_setup(stack,held,caller,until,intent):\n    for row in primary:\n        guard(stack,held,Path(row['path']),row)\n    assert len(held)==114 and sum(t['body_and_EOF_requested']for fd,h,t in held)==24754233\n    bag=Archives()\n    for key in ('A','B'):\n        bag.receipts[key]=pin_data(stack,held,spec['prepared'][key],group=key)\n    recheck(held)\n    known={Path(z['path']):z for _,_,z in held}\n    for t in [script,caller,helper,scope,inputs,j['candidate'],kernel_source,spec['builder'],spec['checker'],\n              spec['control_library'],*public.values()]:\n        p=Path(t['path'])\n        if p in known:assert known[p]['bytes']==t['bytes'] and known[p]['sha256']==t['sha256']\n        else:\n            guard(stack,held,p,t)\n            known[p]=t\n    pin_data(stack,held,spec['catalogue_packet'],encode_frozen_catalogue)\n    owner=doc(intent)['holder']\n    bound=make_packet('group_control.z',dict(schema='g2-r56-current-ab-data/1',scope=scope,holder=owner,eligible=False,\n        fixture_only=True,role_starts=0,groups=groups,archives=bag.receipts,end=until),stack,held)\n    assert bound['decoded_bytes']<=49152\n    certificates={}\n    for role in order:\n        certificates[role]=make_packet(role+'.catalogue.z',dict(role=role,formal_dispatch_allowed=False,ordinary=True,rows=profiles[role]),stack,held)\n    recheck(held)\n    all_rows=[r for fd,h,r in held]\n    assert len(all_rows)==len({r['identity']for r in all_rows})\n    conf=dict(intent=intent,holder=owner,physical=all_rows,catalogues=certificates,public=public,\n        files=files,initial=initial,limits=limits,deadline_ns=until,python=str(image),cwd=str(cwd),script=script,\n        abi=files['g2_platform_abi.cp312-win_amd64.pyd']['path'],held_at=now(),formal_role_starts=0,scope=scope,\n        ordered=previous_assembly['ordered_identity_sha256'],group_control=bound,group_checker=spec['checker'],\n        driver_origins=spec['driver_origins'],provider=spec['dll'],intersection=intersections)\n    packet=make_packet('ready.z',conf,stack,held)\n    ready={k:packet[k]for k in ('path','bytes','sha256')}\n    return ready,conf,bag\n"
housekeeping="\n# Local helper reads are reported alongside the original role counters for overlap checks.\nhelper_reads=[]\ndef helper_content(path,cap,known=None):\n    size=path.stat().st_size if known is None else known\n    require(type(size)is int and 0<=size<=cap,'HELPER_WIDTH')\n    with path.open('rb',buffering=0)as fd:\n        data=fd.read(size+1)\n    require(len(data)==size,'HELPER_EXACT_EOF')\n    row=dict(path=str(path.resolve()),bytes=size,sha256=sha256(data).hexdigest())\n    helper_reads.append(dict(**row,request=size+1))\n    return row,data\ndef ref(p):\n    return helper_content(p,2097152)[0]\ndef read(item):\n    row,value=helper_content(Path(item['path']),2097152,item['bytes'])\n    require(row['sha256']==item['sha256'] and Path(row['path'])==Path(item['path']),'HELPER_PIN')\n    return value\ndef unpack(item):\n    uncompressed=control_unpack(read(item),item['sha256'])\n    require(len(uncompressed)==item['decoded_bytes'] and sha256(uncompressed).hexdigest()==item['decoded_sha256'],'CONTROL_BODY')\n    return uncompressed\ndef initial_control(digest):\n    row,encoded=helper_content(LIVE/'ready.z',CONTROL_WIRE_MAX)\n    raw=control_unpack(encoded,digest)\n    cfg=json.loads(raw)\n    require(row['sha256']==digest and cfg['formal_role_starts']==0,'LOCAL_READY')\n    return row,cfg\ndef doc(row):return json.loads(read(row))\ndef seal(name,data):\n    path=HERE/name\n    raw=(json.dumps(data,ensure_ascii=True,sort_keys=True,separators=(',',':'))+'\\n').encode('ascii')\n    with path.open('xb',buffering=0)as fd:\n        require(fd.write(raw)==len(raw),'RECEIPT_SHORT')\n        fd.flush()\n        os.fsync(fd.fileno())\n    row,body=helper_content(path,2097152,len(raw))\n    require(body==raw,'READBACK_CHANGED')\n    return row\n"
observation="\nclass ProviderProbe:\n    def __init__(self,cfg):\n        self.expected=cfg['driver_origins']\n        self.dll=cfg['provider']\n        self.filenames={t['record']['path'] for t in self.expected.values() if t['provider']!='frozen'}|{'<frozen importlib.machinery>'}\n        self.codes=[]\n        self.open_events=[]\n        self.active=True\n        require(not set(self.expected).intersection(sys.modules),'DRIVER_ORIGIN_ALREADY_LOADED')\n        sys.addaudithook(self.inspect_event)\n    def inspect_event(self,event,args):\n        if self.active:\n            if event=='exec' and args[0].co_filename in self.filenames:\n                self.codes.append(args[0])\n            elif event=='open' and type(args[0])is str and args[0]in self.filenames:\n                self.open_events.append(args[0])\n    def finish(self,api,loaded):\n        self.active=False\n        import _imp,marshal\n        found={}\n        def encode_code(code):\n            return sha256(marshal.dumps(code,2)).hexdigest()\n        require(len(self.codes)==3,'R56_EXPECTED_THREE_EXEC_EVENTS')\n        current=invoke(api,'GetCurrentProcess')\n        buf=bytearray(2048)\n        count=invoke(api,'K32GetModuleFileNameExW',current,sys.dllhandle,buf,1024)\n        require(0<count<1024,'R56_LIBRARY_PATH_WIDTH')\n        dll_path=bytes(buf[:count*2]).decode('utf-16-le')\n        require(Path(dll_path)==Path(self.dll['path']) and self.dll in loaded,'R56_FROZEN_PROVIDER_IDENTITY')\n        for name,t in self.expected.items():\n            ref=t['record']\n            module=sys.modules[name]\n            sm=module.__spec__\n            loader=sm.loader if isinstance(sm.loader,type)else type(sm.loader)\n            require(module.__file__==ref['path'] and sm.origin==t['provider'] and\n                loader.__module__+'.'+loader.__name__==t['loader'],'R56_PROVIDER_DRIFT')\n            emits=[q for q in self.codes if q.co_filename==('<frozen '+name+'>' if sm.origin=='frozen' else ref['path'])]\n            require(len(emits)==1,'R56_SINGLE_EXEC')\n            observed=emits[0]\n            if sm.origin=='frozen':\n                expected=_imp.get_frozen_object(name)\n                require(_imp.is_frozen(name) and expected==sm.loader.get_code(name),'R56_FROZEN_COMPARISON')\n            else:\n                require(not _imp.is_frozen(name) and self.open_events.count(ref['path'])==1,'R56_SOURCE_OBSERVATION')\n                expected=compile(read(ref),ref['path'],'exec',dont_inherit=True)\n            require(expected==observed and encode_code(expected)==encode_code(observed),'R56_OBSERVED_CODE')\n            found[name]=dict(source=ref,origin=sm.origin,sha256=encode_code(observed),\n                same_prior_marshal=encode_code(observed)==t['code_digest'],program_reads=self.open_events.count(ref['path']))\n        self.codes.clear()\n        return dict(dll=self.dll,observed_dll=dll_path,modules=found,query_calls=2,query_bytes=2048)\n"

def once(src,left,right):
    assert src.count(left)==1,left
    return src.replace(left,right)
def out(name,data):
    if type(data)==str:
        compile(data,name,'exec',dont_inherit=True)
        data=data.encode()
    return ref(HERE/name,data),data
module_source=read(p72['checker']).decode()
archdir=Path(transports['A']['path']).parent
assert archdir==Path(transports['B']['path']).parent
checker=once(module_source,'TEST=Path(__file__).resolve().parent/"actual"', 'TEST=Path('+repr(str(archdir))+')')
checker=once(checker,"p=TEST/(group+'.deflate')","p=TEST/(group+'.zlib')")
for k,rec in transports.items():
    checker=once(checker,p72['streams'][k]['stream']['sha256'],rec['sha256'])
    read(rec)
for k in ('verify_only','validate','SourceBatch'):
    assert ast.dump(method(checker,k))==ast.dump(method(module_source,k))
control_text=read(lib88).decode()
code=sample_text[:sample_text.index('def ref(p):')]+control_text+'\n'+housekeeping+'\n'+sample_text[sample_text.index('def module(row,key):'):]
code=once(code,'def workload(output,public,target,budget,native,result):',observation+'\ndef workload(output,public,target,budget,native,result):')
code=once(code,"    catalogue=doc(cert)","    catalogue=json.loads(unpack(cert))")
code=once(code,"self.raw=read(cfg['group_control'])","self.raw=unpack(cfg['group_control'])")
code=once(code,"self.raw,cfg['group_control']['sha256']","self.raw,cfg['group_control']['decoded_sha256']")
code=once(code,"self.bound_source['bytes']+1+len(self.raw)+1)","self.bound_source['bytes']+1+cfg['group_control']['bytes']+1)")
code=once(code,"    ready=ref(LIVE/'ready.json')\n    require(ready['sha256']==sys.argv[3],'FROZEN_WINDOW')\n    cfg=doc(ready)",
    "    ready,cfg=initial_control(sys.argv[3])")
code=once(code,"            workload(LIVE/'work',cfg['public'],target,budget,native,result)","""            probe=ProviderProbe(cfg)
            workload(LIVE/'work',cfg['public'],target,budget,native,result)
            stage='same_interpreter_code'
            result['observed_code']=probe.finish(local.abi,cfg['initial'])
            budget.take('win32',2)
            budget.take('io',2)
            counter['calls']+=2
            counter['read_bytes']+=2048
            require(counter['read_bytes']<=33554432,'PROVIDER_READ_LIMIT')""")
code=once(code,"    report=seal('observations/'+case+'.actual.json',result)","""    result['helper_reads_before_report']=helper_reads[:]
    report=seal('observations/'+case+'.actual.json',result)""")
code=code.replace('--joined-archive-once','--bound-sources-once')
for k in ('workload','owner_budget','drain','launch','role_launch','census','Local','restrict','check_loaded'):
    assert ast.dump(method(sample_text,k))==ast.dump(method(code,k)),k
assert code.count("workload(LIVE/")==1 and 'not loader._QUALIFIED_LOADER_READY' in code
assert 'native.ownership_unknown' in code and "target.verify_t01_extension_images(native)" in code
reader,sbytes=out('exercise.py',code)
ver,checker_bytes=out('source_batch.py',checker)
old_data=read(driver['catalogue'])
data=control.control_pack(old_data)
assert control.control_unpack(data,digest(data))==old_data and data[:8]==b'G2R56D01'
manifest,raw_catalog=out('catalogue.z',data)
# Freeze physical identities for delivery, using only the already prepared local files.
prepared={}
with Handles()as stack:
    retained=[]
    for k,r in transports.items():
        guard(stack,retained,Path(r['path']),r)
        prepared[k]=raw_reference(retained[-1][2])
    recheck(retained)
assert len(stack.closed)==2
plan=dict(schema='v1389-r56-bounded-control-originals-fixture/1',scope=scope,anchor=ledger,
   previous=tree['actual'],standard_streams=report87,verified_control=bound88,provider=driver['independent'],
   driver_origins=p81['metadata'],dll=p81['dll'],catalogue=driver['catalogue'],catalogue_packet=manifest,
   source_pair=j['candidate'],builder=make(Path(__file__)),checker=ver,control_library=lib88,script=reader,prepared=prepared,
   reference=sdk['independent'],matrix=matrix,limits=limits,job=job_settings,ordinary_intersections=intersections,
   approved=False,execution_authorized=False,formal_dispatch_allowed=False,formal_role_starts=0,ordinary_quota=1,
   maximum_children=4,automatic_retries=0)
input_ref,plan_bytes=out('inputs.json',encode(plan))
prefix=Path(__file__).read_text('utf8').split('\nprovision=')[0]
setup=prefix+f"""
inputs=checked(HERE/'inputs.json','{input_ref['sha256']}')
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
"""
ops=owner_template[owner_template.index('import ctypes,types,sys,subprocess,time,msvcrt,_winapi'):]
ops=ops[:ops.index('archive=types.ModuleType')]+provision+'\n'+ops[ops.index('def run_tree('):]
ops=once(ops,'--single-integrated-window','--single-bound-control-tree')
ops=once(ops,"g2-v1376-live-grouped-catalogue-and-same-W/1","g2-v1389-native-control-and-W-ordinary/1")
ops=once(ops,"result['state']='ORDINARY_INTEGRATED_ARCHIVE_AND_W_RETURNED'","""assert set(seen['W']['observed_code']['modules'])==set(spec['driver_origins'])
        result['state']='ORDINARY_CURRENT_CODES_GROUPS_AND_W_OBSERVED'""")

# The table of controls is changed only in its transport. Record active reads separately from prior comparisons.
ops=once(ops,'def identify(path):\n    return ref(path,path.read_bytes())',"""active_reads=[]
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
    return item""")
ops=once(ops,"    rec=save('outside.actual.json',result)","    result['helper_reads_before_report']=active_reads[:]\n    rec=save('outside.actual.json',result)")
driver_text=setup+'\n'+ops
for name in ('exercise','sample','snapshot','make_job','run_tree','check_handle'):
    assert ast.dump(method(driver_text,name))==ast.dump(method(owner_template,name))
owner,controller=out('owner.py',driver_text)
for item,data in ((manifest,raw_catalog),(reader,sbytes),(ver,checker_bytes),(input_ref,plan_bytes),(owner,controller)):
    create(Path(item['path']),data)
print(owner,input_ref,reader,ver,manifest)
