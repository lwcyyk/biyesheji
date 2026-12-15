from pathlib import Path
from _sha2 import sha256
import os,sys,json,types,time
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
def require(ok,msg):
    if not ok:raise RuntimeError(msg)
def ref(p):
    raw=p.read_bytes()
    return dict(path=str(p.resolve()),bytes=len(raw),sha256=sha256(raw).hexdigest())
def read(row):
    p=Path(row['path'])
    with p.open('rb',buffering=0) as fd:
        raw=fd.read(row['bytes']+1)
        require(len(raw)==row['bytes'] and sha256(raw).hexdigest()==row['sha256'],'PIN_'+p.name)
    return raw
def doc(row):return json.loads(read(row))
def seal(name,data):
    path=HERE/name
    wire=(json.dumps(data,indent=2,ensure_ascii=True)+'\n').encode()
    with path.open('xb',buffering=0) as fd:
        require(fd.write(wire)==len(wire),'RECEIPT_SHORT')
        fd.flush()
        os.fsync(fd.fileno())
    require(path.read_bytes()==wire,'READBACK_CHANGED')
    return ref(path)
def ordinary_input():
    require(sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode,'PY312_FLAGS')
    path=ROOT/'G2_V1207_R56_LOCAL_TRACE_WORKTREE_V1/build.json'
    pin=ref(path)
    require(pin['sha256']=='54a035a72d8eb425ae1ce0bd00b97e083eb1e1620c563fa86cfa4a9f726eb38b','V1207_INPUT')
    plan=doc(pin)
    require(not plan['formal_dispatch_allowed'] and not plan['driver_modified'],'LIMITED')
    binary=doc(doc(plan['features'])['intent'])['inputs']
    require(Path(binary[0]['path'])==Path(sys.executable),'PY312_IMAGE')
    for row in binary:read(row)
    return pin,plan
def module(row,key):
    mod=types.ModuleType(key)
    mod.__file__=row['path']
    sys.modules[key]=mod
    exec(compile(read(row),mod.__file__,'exec',dont_inherit=True),mod.__dict__)
    return mod

import gc
import _winapi
import msvcrt
from contextlib import ExitStack

def restrict(event,args):
    if event.startswith(('socket.','sqlite3.','subprocess.')) or event in ('os.exec','os.spawn','os.system',
       'os.remove','os.rename','os.rmdir','os.link','os.symlink'):
        raise RuntimeError('COMPONENT_EXTERNAL_ACTION')
    if event in ('open','os.mkdir') and type(args[0]) is not int:
        if event=='os.mkdir' or args[2] & (os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND):
            require(Path(os.path.abspath(args[0])).is_relative_to(HERE),'COMPONENT_OUTPUT_ONLY')

def hold(stack,row):
    p=Path(row['path'])
    h=_winapi.CreateFile(str(p),0x80000000,1,0,3,0x80,0)
    try:fd=msvcrt.open_osfhandle(h,os.O_RDONLY|os.O_BINARY)
    except BaseException:
        _winapi.CloseHandle(h)
        raise
    handle=stack.enter_context(os.fdopen(fd,'rb',buffering=0))
    before=os.fstat(fd)
    data=handle.read(row['bytes']+1)
    require(len(data)==row['bytes'] and sha256(data).hexdigest()==row['sha256'] and before.st_nlink==1,'GUARD_'+p.name)
    return handle,(before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_nlink)

def recheck(records):
    for key,(h,before) in records.items():
        require(not h.closed,'ORIGINAL_CLOSED_'+key)
        info=os.fstat(h.fileno())
        require((info.st_dev,info.st_ino,info.st_size,info.st_mtime_ns,info.st_nlink)==before,'ORIGINAL_CHANGED_'+key)

def setup(controls):
    pin,plan=ordinary_input()
    trace=doc(plan['trace_conflict'])
    sources=trace['sources']
    dep=doc(doc(sources['source_refs'])['workload_refs'])
    require(dep['worker_source']['sha256']==plan['source']['sha256'],'READER_VERSION')
    fixture=Path(r'D:\G2-CC02-FormalHostCode-V1\G2_R56_W_FIXTURE_INPUTS_V1')
    driver=Path(r'D:\G2-CC02-FormalHostCode-V1\G2_R56_PROJECT_INPUTS_V1\tests\test_dsat_runner_poison_classification.py')
    public=dict(Driver=dict(path=str(driver),bytes=59734,sha256='d578403369d3e65e8b0dec0748975f14cac9815cb4a80c856097fba269fbb238'),
           fixture=dict(path=str(fixture/'R52_LOCAL_FIXTURE_SPEC.json'),bytes=1516,sha256='5b797999f4bfcc2b18c9dfe10bbb84e2c4bf3a9c4a9aea47f9136ae00c425ef0'),
           manifest=dict(path=str(fixture/'R42_28_TEST_MANIFEST.json'),bytes=200249,sha256='aaf20e86f733b2eaa7b09254bfaca86b4d23ca69ef4ebf6fc001e11b9db0219d'),
           candidate=plan['worktree'],loader=dep['loader'],base=plan['source'],proposal=sources['R52_budget'])
    for row in dep['T01_rows']:
        public['T01_'+row['module']]={k:row[k] for k in ('path','bytes','sha256')}
    require(len(public)==13 and len(dep['T01_rows'])==6,'T01_CATALOGUE')
    for val in public.values():read(val)
    budget=doc(sources['R52_budget'])
    require(all(r['approved_maximum'] is None for r in budget['resources']),'SCOPE_PENDING_ONLY')
    rows=[r['proposed_maximum'] for r in budget['resources']]
    limited=dict(io=rows[1]['explicit_python_io_operations'],faults=rows[0]['deterministic_fault_raises'],
         callbacks=rows[0]['synthetic_callback_invocations'],trace=rows[0]['trace_callbacks'],
         milestones=rows[0]['persisted_milestones'],directories=rows[3]['new_directories'],
         payload=rows[5]['joint_payload_bytes'],win32=512,handles=16)
    require((limited['trace'],limited['callbacks'],limited['faults'],limited['milestones'])==(20480,66,37,1280),'BUDGET_SHAPE')
    require(not set(('shutil','bz2','lzma','_compression','_bz2','_lzma')).intersection(sys.modules),'T01_COLD_IMPORTS')
    require(sys.gettrace() is None and sys.monitoring.get_tool(sys.monitoring.PROFILER_ID) is None,'OBSERVATION_UNAVAILABLE')
    require(read(controls) and doc(controls)['build']==pin,'INTERFACE_CONTROL')
    new_pin=ref(ROOT/'G2_V1211_R56_DRIVER_ORIGINAL_WINDOW_V1/build.json')
    require(new_pin['sha256']=='7b62c957f9d6715c64a3de70b91ab5f68f1a95b5d95820eeafedfafa0ea090ac','DRIVER_WINDOW_BUILD')
    next_plan=doc(new_pin)
    negative=ref(ROOT/'G2_V1212_R56_DRIVER_IDENTITY_CONTROLS_V1/actual.json')
    require(negative['sha256']=='c46b3b275f3ad1572125e8f07539f1fbb5e825f767019f145a9f8b30c607e6b9'
            and doc(doc(negative)['intent'])['build']==new_pin,'DRIVER_WINDOW_CONTROLS')
    require(next_plan['previous']==plan['worktree'] and next_plan['driver']==public['Driver'],'DRIVER_WINDOW_PRIOR')
    public['candidate']=next_plan['worktree']
    read(public['candidate'])
    last=ref(ROOT/'G2_V1217_R56_TRACE_TERMINAL_RESERVATION_V1/build.json')
    require(last['sha256']=='ec118d038b8ea953b1c9ab13df02705c27dd1802d9873370977dc8a84f40bb6b','FINAL_DELIVERY_PIN')
    receipt=ref(ROOT/'G2_V1218_R56_FINAL_DELIVERY_BOUND_CONTROLS_V1/checks.actual.json')
    require(receipt['sha256']=='d1bcb3cfc77047f7c4baa3547dfe98c67748140b71af5b702608c152fbc6c3dc'
            and doc(receipt)['passed'] and doc(doc(receipt)['intent'])['build']==last,'FAILURE_SCOPE')
    require(doc(last)['prior_worktree']==public['candidate'],'DIRECT_PREDECESSOR')
    public['candidate']=doc(last)['worktree']
    read(public['candidate'])
    pin=last
    return pin,public,limited

def local_image_names(native,target):
    # Diagnostic-only observation of this W, separate from the T01 mapping check.
    current=native.good('GetCurrentProcess')
    handles=bytearray(4096)
    count=bytearray(4)
    native.good('K32EnumProcessModulesEx',current,handles,len(handles),count,3)
    used=int.from_bytes(count,'little')
    require(0<used<=len(handles) and used%8==0,'SELF_MODULE_COUNT')
    paths=[]
    for i in range(0,used,8):
        raw=bytearray(2048)
        h=int.from_bytes(handles[i:i+8],'little')
        length=native.good('K32GetModuleFileNameExW',current,h,raw,1024)
        require(0<length<1024,'SELF_MODULE_WIDTH')
        paths.append(bytes(raw[:2*length]).decode('utf-16-le'))
    return dict(paths=paths,additional_metadata_outside_PRE_IO=4100+2048*len(paths),API_calls=2+len(paths))

def run():
    controls=ref(ROOT/'G2_V1208_R56_EXACT_EVENT_ADAPTER_CONTROLS_V1/controls.actual.json')
    require(controls['sha256']=='3ef4b458888b801e37908371287a0c3b3f5d0bf31ae1af633cf5fcc127f5d850','INTERFACE_RESULT')
    pin,public,limits=setup(controls)
    intent_source=ref(Path(__file__))
    start=time.monotonic()
    scope=ref(HERE/'SCOPE.md')
    intent=seal('local.intent.json',dict(scope=scope,checker=ref(Path(__file__)),build=pin,inputs=public,
                  host_pid=os.getpid(),ordinary_W_component_limit=1,maximum_variants=20,
                  limited=limits,formal_R56_starts=0,automatic_retries=0,controls=controls))
    result=dict(schema='g2-v1219-capped-ordinary-w/1',intent=intent,host_pid=os.getpid(),state='UNKNOWN_NO_RETRY',
       formal_native_starts=0,formal_native_remaining=1,formal_R56_starts=0,formal_loader_entry_called=False,
       formal_dispatch_allowed=False,original_28_54='NOT_RUN',automatic_retries=0,protected_writes=0,remaining=0)
    output=HERE/'outputs'
    records={}
    journal=None
    guard=[]
    stage='hold'
    budget=None
    rows=[]
    try:
        sys.addaudithook(restrict)
        arrival=doc(ref(HERE/'custody.ready.json'))
        require(arrival['actor']==os.getppid() and arrival['component']==intent_source
                and arrival['candidate']==public['candidate'] and arrival['runtime_count']==106,'EXTERNAL_SOURCES_NOT_HELD')
        with ExitStack() as stack:
            records={k:hold(stack,val) for k,val in public.items()}
            result['source_stats']={k:list(x[1]) for k,x in records.items()}
            stage='loader'
            loader=module(public['loader'],'_current_profile_component')
            published,charge=loader.prepare('W')
            require(Path(published.__file__)==Path(public['base']['path']),'PUBLISHED_BASE')
            require('shared_runtime_catalogue' not in published._DIRECT_COMPONENTS,'LOCAL_COMPONENT_ONLY')
            target=module(public['candidate'],'_worktree_observation_component')
            target._DIRECT_COMPONENTS=published._DIRECT_COMPONENTS.copy()
            target.runtime()
            # The local subject inventory must identify the bytes actually tested.
            target.SELF=target.__file__
            target.OUTPUT=str(output)
            require(target.DRIVER==public['Driver']['path'] and target.DRIVER_SHA==public['Driver']['sha256'],'FULL_DRIVER')
            require(not set(target.T01_PYTHON_MODULES).intersection(sys.modules),'T01_PRIOR_IMPORT')
            initial_trace=sys.gettrace()
            initial_argv=sys.argv
            slot=sys.monitoring.PROFILER_ID
            result['loader']=charge
            budget=target.Budget.__new__(target.Budget)
            budget.limits=limits
            budget.used=dict.fromkeys(limits,0)
            budget.take('io',charge['io'])
            budget.take('win32',charge['win32'])
            budget.deadline=start+20
            budget.read_deadline=start+25
            budget.hard_deadline=start+30
            budget.current_row=None
            budget.attempt_witnesses=[]
            target.ACTIVE_BUDGET=budget
            native=target.Native(budget,{'_capacity':{'successor_native_cleanup_reserve':88}})
            fixture={'_inputs':{'R52_LOCAL_FIXTURE_SPEC.json':doc(public['fixture']),'original_manifest':doc(public['manifest'])},
                     '_self_sha':public['candidate']['sha256']}
            result['before_T01_image_names']=local_image_names(native,target)
            budget.driver_source=target.DriverSourceWindow(native)
            source_start=dict(target.PRE_IO)
            budget.driver_source.begin()
            result['driver_initial_delta']=target.PRE_IO['read_bytes']-source_start['read_bytes']
            oracle=target.independent_oracle
            def record_oracle(c):
                outcome=oracle(c)
                require(c.monitor_restored and c.driver_import_guard.hits==1,'TRACE_AND_IMPORT')
                guard.append(dict(variant=c.variant_id,events=dict(c.monitor_counts),main_exception_sites=list(c.main_exception_sites),
                                  call_line=c.lines['call'],imports=c.driver_import_guard.hits,
                                  driver_main_code=c.main_code.co_filename,restored=c.monitor_restored))
                return outcome
            target.independent_oracle=record_oracle
            budget.take('directories')
            target.io_call('component.output.mkdir',output.mkdir,exist_ok=False)
            witness_path=output/'LOCAL_CONTROL_FLOW_WITNESS.jsonl'
            journal=target.io_call('suite.witness.open',witness_path.open,'xb',buffering=0)
            width=0
            for test,suffixes in target.CASE_VARIANTS:
                for suffix in suffixes:
                    variant=test+'/'+suffix
                    stage=variant
                    budget.admit()
                    budget.current_row=dict(variant_id=variant,status='NOT_RUN',executed=False,driver_main_entry_observed=False)
                    before=dict(budget.used)
                    finder=None
                    if variant=='R52-MF-T01/BASE':
                        finder,consumed=target.make_t01_source_finder(native)
                        sys.meta_path.insert(0,finder)
                    try:
                        entry=vars(target)['case_T'+test[-2:]]
                        verdict,witness,refs=entry(fixture,budget,suffix)
                    finally:
                        if finder is not None:sys.meta_path.remove(finder)
                    if finder is not None:
                        require(set(consumed)==set(target.T01_PYTHON_MODULES),'T01_MISSING_MODULE')
                        result['T01']=dict(consumed=consumed,loaded=target.observe_t01_loaded_paths(),
                                           extension_images=target.verify_t01_extension_images(native))
                        witness['V760_t01']=result['T01']
                        result['T01_image_names']=local_image_names(native,target)
                    require(verdict['status']=='PASS' and witness['observation_complete'] and
                            budget.current_row['driver_main_entry_observed'],'ONE_VARIANT')
                    require(sys.argv is initial_argv and sys.gettrace() is initial_trace and sys.monitoring.get_tool(slot) is None,
                            'TOOL_RELEASE')
                    require(len(guard)==len(rows)+1 and guard[-1]['variant']==variant,'ORACLE_COUNT')
                    seen=sum(guard[-1]['events'].values())
                    require(seen==budget.used['trace']-before['trace'],'TRACE_CHARGE')
                    gc.collect()
                    require(all(x() is None for x in refs),'SUBJECT_RELEASE_REQUIRED')
                    line=target.canonical(dict(variant_id=variant,result=verdict,witness=witness))
                    width+=len(line)
                    require(width<=524288,'JOURNAL_WIDTH')
                    budget.take('payload',len(line))
                    require(target.io_call('suite.witness.write',journal.write,line)==len(line),'WRITE_SHORT')
                    target.io_call('suite.witness.flush',journal.flush)
                    target.io_call('suite.witness.fsync',os.fsync,journal.fileno())
                    rows.append(dict(**guard[-1],trace=seen,trace_cumulative=budget.used['trace'],journal_bytes=len(line),
                                     sha256=sha256(line).hexdigest(),subject_released=True,
                                     source_uses=budget.driver_source.uses,
                                     identity_requests=budget.driver_source.identity_requests))
            budget.driver_source.finish()
            result['driver_window']=budget.driver_source.receipt()
            require(result['driver_window']['original_closed'] and budget.driver_source.uses==20,'DRIVER_SOURCE_CLOSED')
            result['terminal_image_names']=local_image_names(native,target)
            target.io_call('suite.witness.close',journal.close)
            require((len(rows),budget.used['faults'],budget.used['callbacks'])==(20,37,66),'EXACT_WORKLOAD')
            body=target.read_bytes(witness_path,524288)
            require(len(body)==width,'EXACT_JOURNAL_LENGTH')
            result.update(witness=dict(path=str(witness_path),bytes=width,sha256=sha256(body).hexdigest()),
                          source_meter=target.PRE_IO,native=target.worker_native_custody(native))
            require(result['native']['state']=='RELEASE_CONFIRMED','NATIVE_CUSTODY')
            recheck(records)
            result['sources_rechecked']=True
        require(all(h.closed for h,_ in records.values()) and time.monotonic()<budget.hard_deadline,'FINAL_CLOSURE')
        result['state']='PASS_ORDINARY_TERMINAL_GUARD_WORKLOAD_ONLY'
    except BaseException as exc:
        result['issue']=dict(where=stage,kind=type(exc).__name__,message=str(exc)[:480])
        if budget is not None:
            result['first_row']=budget.current_row
            result['known_events_at_failure']=len(budget.attempt_witnesses[-1]['events']) if budget.attempt_witnesses else None
        if budget is not None and hasattr(budget,'driver_source'):
            if not budget.driver_source.finished:
                try:budget.driver_source.finish()
                except BaseException as cleanup:result['driver_close_issue']=type(cleanup).__name__
            result['driver_window']=budget.driver_source.receipt()
        if journal is not None and not journal.closed:
            try:
                journal.close()
                result['journal_close_after_failure']=journal.closed
            except BaseException as err:result['close_issue']=type(err).__name__
        import traceback
        result['traceback']=traceback.format_exc()[-2100:]
    result.update(rows=rows,elapsed_s=time.monotonic()-start,source_handles_closed=all(h.closed for h,_ in records.values()),
                  budget=budget.used if budget else None,tool_free=sys.monitoring.get_tool(sys.monitoring.PROFILER_ID) is None)
    ref_result=seal('local.actual.json',result)
    print(json.dumps(dict(state=result['state'],receipt=ref_result,budget=result['budget'],count=len(rows),
                       issue=result.get('issue'),traceback=result.get('traceback'))))
    return 0 if result['state'].startswith('PASS') else 2

if __name__=='__main__':
    require(__debug__ and sys.argv[1:]==['--ordinary-terminal-window-once'],'SCOPE')
    raise SystemExit(run())
