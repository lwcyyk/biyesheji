"""Two candidate methods against actual read-only files and the current ordinary token."""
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
