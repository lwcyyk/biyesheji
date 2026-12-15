"""Prepare a local read-only SDK check, retaining the tool process boundary."""
import ast,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
C=R/'R56_ROOT_EXACT_TWO_LINK_IMAGE_CANDIDATE_V1'
D=R/'R56_ROOT_EXACT_TWO_LINK_IMAGE_READONLY_CONTROL_V1'
assert not D.exists()
controls=json.loads((C/'controls_actual.json').read_bytes())
assert controls['state']=='PASS_MOCK_BOUNDARY_CONTROLS' and controls['control_count']==22
rows=json.loads((R/'R56_NATIVE_GUARD_V20_CUSTODY109_CANDIDATE_V1'/'held_rows.json').read_bytes())
loader=next(row for row in rows if row['path'].endswith('G2_R56_DIRECT_SOURCE_V20\\direct_loader.py'))
stage=json.loads((C/'stage_actual.json').read_bytes())
plan={'loader':loader,'candidate':stage['items'][0],'scope':stage['exact_scope']}
probe=r'''"""Two candidate methods against actual read-only files and the current ordinary token."""
import ast,hashlib,json,os,sys,time,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
PLAN=json.loads((HERE/'plan.json').read_bytes())
def verified(reference):
    with Path(reference['path']).open('rb',buffering=0) as f:raw=f.read(reference['bytes']+1)
    assert len(raw)==reference['bytes'] and hashlib.sha256(raw).hexdigest()==reference['sha256']
    return raw
loader_raw=verified(PLAN['loader'])
loader=types.ModuleType('_r56_readonly_exact_image_loader');loader.__file__=PLAN['loader']['path']
exec(compile(loader_raw,loader.__file__,'exec'),loader.__dict__)
assert loader._QUALIFIED_LOADER_READY is False
target,load_charge=loader.prepare('ROOT');target.runtime()
raw=verified(PLAN['candidate']);tree=ast.parse(raw)
cls=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='Protection')
methods=[n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name in ('protected','pin_source')]
env=dict(target.__dict__);env['_EXACT_TWO_LINK_IMAGE']=PLAN['scope']
subset=ast.Module(body=[ast.ClassDef(name='CandidateProtection',bases=[],keywords=[],body=methods,decorator_list=[])],type_ignores=[])
exec(compile(ast.fix_missing_locations(subset),'<two candidate methods only>','exec'),env)
limit={k:10000 for k in ('io','read_bytes','win32','clocks','control','payload','directories','pipe_hint')}
limit.update(read_bytes=33554432,payload=2097152,handles=32)
budget=target.RootBudget(limit,time.monotonic());counter={'calls':0,'read_bytes':0}
native=types.SimpleNamespace(handles=set(),calls={})
obj=env['CandidateProtection'].__new__(env['CandidateProtection'])
obj.sdk=target._DIRECT_COMPONENTS['root'][3]
obj.ledger=target.Bridge(budget,counter,native,{'handles':32})
obj.api=obj.sdk.Win32(obj.ledger,target._DIRECT_COMPONENTS['backend'])
obj.pins=[];obj.records=[]
ordinary=primary=self_process=None
result={'schema':'r56-exact-two-link-image-readonly-control/1','state':'UNKNOWN',
        'candidate_sha256':PLAN['candidate']['sha256'],'loader_charge':load_charge,
        'formal_native_starts':0,'formal_admission_calls':0,'new_job_objects':0,
        'protected_writes':0,'credential_reads':0,'impersonation_calls':0,
        'Protection_constructor':'NOT_CALLED; two methods only; current ordinary token',
        'production_candidate_imports':0,'source_read_loop_substitution':False,'whole_R1_R8':'UNKNOWN'}
def save(name,value):
    body=(json.dumps(value,ensure_ascii=True,indent=2)+'\n').encode()
    assert len(body)<=131072
    with (HERE/name).open('xb') as f:f.write(body);f.flush();os.fsync(f.fileno())
try:
    self_process=obj.api.open_process(0x101000,os.getpid(),operation='readonly_current_process')
    result['self_process']=obj.api.fingerprint(self_process,expected_pid=os.getpid())
    facts=obj.api.token(self_process);result['self_token']=facts
    assert facts['type']==1 and facts['elevated']==0 and facts['appcontainer']==0
    assert facts['user_sid']==obj.sdk.OWNER_SID
    # Query/duplicate this process's own ordinary token, without impersonation.
    obj.ledger.charge('readonly_open_own_primary_token',calls=2)
    primary=obj.api._owned_native(28,((1<<64)-1,10,bytearray(8)),'readonly_own_primary')
    obj.ledger.charge('readonly_duplicate_own_identification_token')
    ordinary=obj.api._owned_native(42,(primary.value,),'readonly_ordinary_identification')
    stats,used=obj.api.process._token_info(ordinary.value,10,56)
    assert used==56 and int.from_bytes(stats[24:28],'little')==2 and int.from_bytes(stats[28:32],'little')==1
    obj.ordinary=ordinary
    before_calls,before_read=counter['calls'],counter['read_bytes']
    reference={k:PLAN['scope'][k] for k in ('path','bytes','sha256')}
    observed=obj.pin_source(reference)
    result['pin_source_calls']=counter['calls']-before_calls
    result['pin_source_read_requests']=counter['read_bytes']-before_read
    result['observed']=observed;result['records']=obj.records
    assert observed['identity']==PLAN['scope']['identity'] and observed['bytes']==PLAN['scope']['bytes']
    assert observed['sha256']==PLAN['scope']['sha256'] and len(obj.pins)==1
    assert obj.records[-1]['links']==2 and obj.records[-1]['scope']=='R56_EXACT_SYSTEM_IMAGE_LINKS_V1'
    # Preserve the already-returned metadata and charges before releasing this pin.
    result['before_release_record']='before_release.json'
    save('before_release.json',{'observed':observed,'records':obj.records,'ledger_events':obj.ledger.events,
                              'source_handle_value':str(obj.pins[0].value),'self_process':result['self_process'],
                              'self_token':facts,'counter_before_release':dict(counter)})
    result['state']='PASS_SCOPED_READONLY_TWO_METHOD_SDK'
except BaseException as error:
    result['issue']={'type':type(error).__name__,'message':str(error)[:1024]}
finally:
    result['close_issues']=[]
    handles=list(reversed(obj.pins))+[ordinary,primary,self_process]
    for handle in handles:
        if handle is not None and not handle.closed:
            try:handle.close(tail=True)
            except BaseException as error:result['close_issues'].append({'name':handle.name,'type':type(error).__name__,'message':str(error)[:256]})
    result['counter']=dict(counter);result['ledger_events']=obj.ledger.events
    result['live_handles']=obj.ledger.live_handles;result['peak_handles']=obj.ledger.peak_handles
    result['retained_handles']=len(obj.ledger.retained);result['owned_handles']=len(obj.api.owned)
    result['pending_file_frames']=len(obj.api.files.pending)
    if result['close_issues'] or result['live_handles'] or result['owned_handles'] or result['pending_file_frames']:
        result['state']='UNKNOWN_CLEANUP_OR_FRAME'
    save('actual.json',result)
    if result['close_issues']:
        print('UNKNOWN_READONLY_HANDLE_CLOSE_NO_RETRY',flush=True)
        while True:time.sleep(30)
print(json.dumps({'state':result['state'],'counter':result['counter'],'live_handles':result['live_handles']}),flush=True)
'''
ast.parse(probe)
runner=r'''"""Normal local child; preserve original process handle and raw streams."""
import ctypes,hashlib,json,os,subprocess,time
from ctypes import wintypes as w
from pathlib import Path
HERE=Path(__file__).resolve().parent
STAGE=json.loads((HERE/'stage_actual.json').read_bytes())
probe=HERE/'probe.py';raw=probe.read_bytes()
assert hashlib.sha256(raw).hexdigest()==STAGE['probe_sha256']
python=Path(r'D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V2\python.exe')
assert hashlib.sha256(python.read_bytes()).hexdigest()=='50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869'
with (HERE/'launch.slot').open('xb') as f:f.write(b'ONE_NORMAL_LOCAL_READONLY_TWO_METHOD_CONTROL\n');f.flush();os.fsync(f.fileno())
k=ctypes.WinDLL('kernel32',use_last_error=True)
k.GetProcessTimes.argtypes=[w.HANDLE]+[ctypes.POINTER(w.FILETIME)]*4;k.GetProcessTimes.restype=w.BOOL
k.IsProcessInJob.argtypes=[w.HANDLE,w.HANDLE,ctypes.POINTER(w.BOOL)];k.IsProcessInJob.restype=w.BOOL
def snapshot(handle):
    ts=[w.FILETIME() for _ in range(4)];assert k.GetProcessTimes(handle,*map(ctypes.byref,ts))
    job=w.BOOL();assert k.IsProcessInJob(handle,None,ctypes.byref(job))
    value=lambda t:str((t.dwHighDateTime<<32)|t.dwLowDateTime)
    return {'created':value(ts[0]),'exited':value(ts[1]),'in_job':bool(job.value)}
loader="import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);b=p.read_bytes();assert sha256(b).hexdigest()=="+repr(STAGE['probe_sha256'])+";exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})"
p=subprocess.Popen([str(python),'-I','-S','-B','-u','-X','utf8','-c',loader,str(probe)],
    stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
result={'schema':'r56-exact-two-link-image-readonly-launch/1','pid':p.pid,'initial':snapshot(p._handle),'state':'UNKNOWN',
        'formal_native_starts':0,'credential_reads':0,'protected_writes':0,'boundary':'normal local child; no elevation or management provider'}
try:out,err=p.communicate(timeout=25)
except subprocess.TimeoutExpired:
    result['observation_timeout']=True
    print('READONLY_PROCESS_STILL_RETAINED_NO_RESTART',flush=True)
    out,err=p.communicate()
result['terminal']=snapshot(p._handle);result['exit']=p.returncode
for name,data in [('stdout.raw',out),('stderr.raw',err)]:
    with (HERE/name).open('xb') as f:f.write(data);f.flush();os.fsync(f.fileno())
    result[name]={'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
result['stdout_eof_via_communicate']=result['stderr_eof_via_communicate']=True
if (HERE/'actual.json').exists():
    actual=json.loads((HERE/'actual.json').read_bytes());result['child_state']=actual['state']
    if actual['state']=='PASS_SCOPED_READONLY_TWO_METHOD_SDK' and p.returncode==0 and not err and not result.get('observation_timeout'):
        assert result['initial']['created']==result['terminal']['created'] and result['terminal']['exited']!='0'
        result['state']='PASS_SCOPED_READONLY_TWO_METHOD_CONTROL'
p._handle.Close();result['original_handle_released_after_terminal']=True
with (HERE/'launch.actual.json').open('x') as f:json.dump(result,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
print(json.dumps(result))
'''
ast.parse(runner)
D.mkdir()
items=[]
for name,data in {'probe.py':probe.encode(),'launch.py':runner.encode(),'plan.json':(json.dumps(plan,indent=2)+'\n').encode()}.items():
    with (D/name).open('xb') as f:f.write(data)
    items.append({'path':str(D/name),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
record={'state':'PASS_SCOPED_STATIC','probe_sha256':items[0]['sha256'],'items':items,
 'scope':'read-only current apphelp and own ordinary token through V20 SDK; two extracted candidate methods',
 'max_local_launches':1,'elevations':0,'management_provider_calls':0,'formal_native_starts':0,
 'protected_writes':0,'credential_reads':0,'new_jobs':0,'whole_R1_R8':'UNKNOWN'}
with (D/'stage_actual.json').open('x') as f:json.dump(record,f,indent=2);f.write('\n')
print(json.dumps({'state':record['state'],'probe':items[0]}))
