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

def invoke(abi,op,*args):
    call=abi.Frame()
    key=abi.API_NAMES.index(op)
    abi.invoke(call,key,args)
    out=call.snapshot()
    require(out['stage']==2 and out['opcode']==key,'ABI_STATUS')
    call.ack()
    return out['raw_return']
import threading
LIVE=HERE/'observations'
def stamp(abi,h,pid):
    times=[bytearray(8) for _ in range(4)]
    require(invoke(abi,'GetProcessId',h)==pid and invoke(abi,'GetProcessTimes',h,*times)==1 and
            not any(times[1]),'LIVE_ORIGINAL')
    return dict(pid=pid,created=str(int.from_bytes(times[0],'little')))
def wire(obj):return json.dumps(obj,ensure_ascii=True,sort_keys=True,separators=(',',':')).encode('ascii')
class Local:
    def __init__(self,role,rows,info):
        self.role=role
        self.rows=rows
        self.info=info
        self.opens=self.closes=self.checks=self.reads=self.nonshared=0
        self.active=False
        self.reserved=self.ack=None
        self.abi=None
    def same(self):
        self.checks+=1
        parent=os.getppid()
        require(self.checks<=5 and parent==self.info['holder']['pid'],'PARENT_WINDOW')
        h=_winapi.OpenProcess(0x1000,False,parent)
        try:owner=stamp(self.abi,h,parent)
        finally:_winapi.CloseHandle(h)
        own=stamp(self.abi,invoke(self.abi,'GetCurrentProcess'),os.getpid())
        return dict(holder=owner,recipient=own)
    def reserve(self,row):
        require(self.reserved is None and row['source_transfers']==17 and row['simultaneous_source_handles']==2,'FIRST_ONLY')
        self.reserved=row.copy()
        return True
    def acquire(self,n,row):
        require(not self.active and self.opens+1==n and self.reserved is not None,'LOCAL_READ_ORDER')
        item=self.rows[Path(row['path'])]
        require(all(row[k]==item[k] for k in ('bytes','identity','sha256')),'IMAGE_BINDING')
        self.opens+=1
        self.active=True
        return _winapi.CreateFile(row['path'],0x80000000,1,0,3,0x00200000,0)
    def release(self,n,row):
        require(self.active and self.opens==n==self.closes+1,'LOCAL_RELEASE_ORDER')
        self.closes+=1
        self.active=False
    def final(self,n):
        require(n==12 and not self.active and self.opens==self.closes==17 and self.ack is None,'ONE_LOCAL_ACK')
        self.ack=17
        return self.closes.to_bytes(4,'little')+b'CLOSE-OK'
    def other(self,row):
        original=self.rows[Path(row['path'])]
        require(all(original[k]==row[k] for k in ('bytes','identity','sha256')),'FIXED_SOURCE')
        self.nonshared+=1
        self.reads+=row['bytes']+1
        require(self.reads<33554432 and self.nonshared<=110,'LOCAL_READ_CEILING')
        read(row)
    def binding(self,certificate,attempt,initial):
        raw=wire(dict(schema='r56-shared-runtime-images/1',role=self.role,attempt=attempt,
            holder=self.info['holder'],recipient=self.info['recipient'],certificate=certificate,files=initial))
        return dict(role=self.role,attempt=attempt,offer_bytes=raw,approved_offer_sha256=sha256(raw).hexdigest(),
           observe_originals=self.same,reserve_serial_window=self.reserve,acquire_source=self.acquire,
           release_source=self.release,receive_final_release=self.final)
def prepare_subject(role,cfg,local,token):
    row=cfg['files']['direct_loader.py']
    loader=module(row,'_local_prefix')
    here=Path(row['path']).parent
    require(here==ROOT/'G2_V1277_R56_RECEIPT_IMAGE_GUARD_WORKTREE_V1'/'STAGED' and
          Path(loader._ROOT)==Path(row['future_path']).parent and not loader._QUALIFIED_LOADER_READY,'ORDINARY_ONLY')
    loader._ROOT=str(here)
    cert=cfg['catalogues'][role]
    catalogue=doc(cert)
    require(catalogue['formal_dispatch_allowed'] is False and catalogue['role']==role,'LOCAL_CERTIFICATE_ONLY')
    target,charge=loader.prepare(role,shared_binding=local.binding(cert,token,cfg['initial']))
    target.runtime()
    require(loader._QUALIFIED_LOADER_READY is False and target._prepared_role_arguments is None,'LOADER_GATE')
    shared=target._DIRECT_COMPONENTS['shared_runtime_catalogue']
    local.abi=target._DIRECT_COMPONENTS['backend']
    require(Path(local.abi.__file__)==Path(cfg['abi']) and not set(('shutil','bz2','lzma','_compression','_bz2','_lzma')).intersection(sys.modules),'IMAGE_PREFIX')
    if role in ('L','W'):target.verify_t01_runtime_catalogue(catalogue['rows'])
    shared.read_catalogue(role,cert,catalogue['rows'],local.other)
    require(local.opens==17 and local.ack==17 and local.checks==3,'INITIAL_RELEASE')
    require(len(catalogue['rows'])==local.nonshared+17,'CATALOGUE_COUNT')
    return target,charge,shared

def owner_budget(role,cfg,target,charge,start):
    limits=cfg['limits'].copy()
    if role in ('ROOT','H'):
        limits.update(clocks=8192,control=8192,pipe_hint=1<<20,read_bytes=33554432)
    params={'_capacity':{'successor_native_cleanup_reserve':96 if role in ('ROOT','H') else 88}}
    if role=='ROOT':
        budget=target.RootBudget(limits,start)
        counter=dict(calls=charge['io'],read_bytes=charge['read_bytes'])
        budget.take('io',charge['io']);budget.take('win32',charge['win32']);budget.take('read_bytes',charge['read_bytes'])
        host=module(cfg['files']['trusted_h.py'],'_component_host')
        host._DIRECT_COMPONENTS=target._DIRECT_COMPONENTS.copy()
        host.runtime()
        native=host.Native(budget,params)
        provider=target
    elif role=='H':
        budget=target.HostBudget(dict(host_limits=limits,_ticket={'outer_start_monotonic':start}))
        native=target.Native(budget,params)
        counter=target.IO_STATE
        counter['budget']=budget
    else:
        budget=target.Budget.__new__(target.Budget)
        budget.limits=limits
        budget.used=dict.fromkeys(limits,0)
        budget.take('io',charge['io']);budget.take('win32',charge['win32'])
        budget.deadline=start+20
        budget.read_deadline=start+25
        budget.hard_deadline=start+30
        budget.current_row=None
        budget.attempt_witnesses=[]
        target.ACTIVE_BUDGET=budget
        native=target.Native(budget,params)
        counter=target.PRE_IO
    if role in ('H','L'):
        provider=module(cfg['files']['root_provider.py'],'_component_provider')
        provider._DIRECT_COMPONENTS=target._DIRECT_COMPONENTS.copy()
        provider.runtime()
    if role=='W':return budget,native,counter,None
    bridge=provider.Bridge(budget,counter,native,{'handles':16})
    return budget,native,counter,bridge
def workload(output,public,target,budget,native,result):
    initial_trace=sys.gettrace();initial_argv=sys.argv
    slot=sys.monitoring.PROFILER_ID
    guard=[];rows=[]
    target.SELF=target.__file__
    target.OUTPUT=str(output)
    require(target.DRIVER==public['Driver']['path'] and target.DRIVER_SHA==public['Driver']['sha256'],'FULL_DRIVER')
    journal=None
    try:
        fixture={'_inputs':{'R52_LOCAL_FIXTURE_SPEC.json':doc(public['fixture']),'original_manifest':doc(public['manifest'])},
                 '_self_sha':public['candidate']['sha256']}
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
    
        require((len(rows),budget.used['faults'],budget.used['callbacks'])==(20,37,66),'EXACT_WORKLOAD')
        result['rows']=rows
        result['witness']=ref(witness_path)
        require(result['witness']['bytes']==width,'EXACT_JOURNAL')
    finally:
        if journal is not None and not journal.closed:target.io_call('suite.witness.close',journal.close)
        if hasattr(budget,'driver_source') and not budget.driver_source.finished:budget.driver_source.finish()
    require(target.worker_native_custody(native)['state']=='RELEASE_CONFIRMED','INPUT_RELEASE')

def census(abi):
    owner=invoke(abi,'GetCurrentProcess')
    bases=bytearray(4096);total=bytearray(4)
    require(invoke(abi,'K32EnumProcessModulesEx',owner,bases,len(bases),total,3)==1,'SELF_ENUM')
    width=int.from_bytes(total,'little')
    require(0<width<=4096 and width%8==0,'SELF_ENUM_WIDTH')
    found=[]
    for at in range(0,width,8):
        h=int.from_bytes(bases[at:at+8],'little')
        buf=bytearray(2048)
        n=invoke(abi,'K32GetModuleFileNameExW',owner,h,buf,1024)
        require(0<n<1024,'SELF_NAME')
        found.append(bytes(buf[:n*2]).decode('utf-16-le'))
    return found
def main():
    require(__debug__ and len(sys.argv)==4 and sys.argv[1]=='--local-guard-only','COMPONENT_ONLY')
    require(sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode,'RUNTIME')
    case=sys.argv[2]
    require(case in ('ROOT','H','L','W','H_extra'),'CASE')
    role='H' if case=='H_extra' else case
    ready=ref(LIVE/'ready.json')
    require(ready['sha256']==sys.argv[3],'FROZEN_WINDOW')
    cfg=doc(ready)
    info=json.loads(sys.stdin.buffer.read(1025))
    require(len(wire(info))<=1024 and info['holder']==cfg['holder'] and info['recipient']['pid']==os.getpid()
        and cfg['holder']['pid']==os.getppid() and cfg['script']==ref(Path(__file__)) and cfg['formal_role_starts']==0,'PARENT')
    require(Path(cfg['python'])==Path(sys.executable) and time.perf_counter_ns()<cfg['deadline_ns'],'CONTROL_TIME')
    token=sha256(wire(info)+case.encode()+bytes.fromhex(ready['sha256'])).hexdigest()
    start=time.monotonic()
    purpose=seal('observations/'+case+'.intent.json',dict(case=case,ready=ready,info=info,attempt=token,begin=time.perf_counter_ns()))
    result=dict(state='UNKNOWN_NO_RETRY',intent=purpose,role=role,case=case,formal_R56_starts=0,
       role_main_invocations=0,automatic_retries=0,protected_writes=0)
    budget=None
    stage='initial'
    try:
        sys.addaudithook(restrict)
        local=Local(role,{Path(z['path']):z for z in cfg['physical']},info)
        target,charge,shared=prepare_subject(role,cfg,local,token)
        result['loader']=charge
        result['initial']=dict(opened=local.opens,closed=local.closes,nonshared=local.nonshared,
             nonshared_requests=local.reads,reserve=local.reserved,final_ack=local.ack)
        stage='budget'
        budget,native,counter,ledger=owner_budget(role,cfg,target,charge,start)
        calls=local.reserved['native_calls']+local.opens+5*7
        io=calls+local.nonshared*3
        requests=local.reads+local.reserved['native_metadata_read_bytes']+5*72
        require(counter['calls']+io<=10000 and counter['read_bytes']+requests<=33554432,'PREFIX_COST')
        counter['calls']+=io;counter['read_bytes']+=requests
        budget.take('win32',calls);budget.take('io',io)
        if 'read_bytes' in budget.used:budget.take('read_bytes',requests)
        result['charged_initial']=dict(win32=calls,io=io,requests=requests)
        if role=='W':
            stage='workload'
            workload(LIVE/'work',cfg['public'],target,budget,native,result)
        if case=='H_extra':
            stage='thread_condition'
            done=threading.Event()
            thread=threading.Thread(target=done.set)
            thread.start();thread.join(timeout=2)
            require(done.is_set() and not thread.is_alive(),'THREAD_CONTROL')
        stage='terminal_guard'
        result['before']=dict(budget.used)
        result['counter_before']={k:counter[k] for k in ('calls','read_bytes')}
        if case=='H_extra':
            result['extra_census_outside_budget']=census(local.abi)
            require(any(Path(p).name.lower()=='kernel.appcore.dll' for p in result['extra_census_outside_budget']),'NEGATIVE_CONDITION_MISSING')
        try:
            proof=shared.before_success_receipt(native,ledger=ledger,counter=counter if role=='W' else None)
            result['proof']=proof
            require(case!='H_extra' and shared.state=='ROLE_SUCCESS_CUSTODY_CHECKED','WRONG_SUCCESS')
        except ValueError as first:
            result['first_refusal']=str(first)
            require(case=='H_extra' and str(first)=='R56_SERIAL_LIVE_SET_CHANGED' and shared.state=='UNKNOWN_NO_RETRY','UNEXPECTED_REFUSAL')
        after=shared.state
        try:shared.before_success_receipt(native,ledger=ledger,counter=counter if role=='W' else None)
        except ValueError as err:require(str(err)=='SHARED_CATALOGUE_SUCCESS_SCOPE' and shared.state==after,'SECOND_GUARD')
        else:raise RuntimeError('REPEATED')
        require(not local.active and not native.handles and not native.ownership_unknown and not native.direct_views and
             not native.native_return_slots and not native.pending_api,'RELEASE_STATUS')
        require(time.monotonic()<budget.hard_deadline and time.perf_counter_ns()<cfg['deadline_ns'],'CUTOFF')
        result.update(state='OBSERVED_REJECTION' if case=='H_extra' else 'OBSERVED_TERMINAL_BACKING',
            terminal_state=after,identity_observations=local.checks,used=dict(budget.used),
            counter_after={k:counter[k] for k in ('calls','read_bytes')},cleanup_reserve=native.cleanup_reserve,
            second_refused=True,end=time.perf_counter_ns(),handles=0,views=0,ledger_rows=ledger.events if ledger else [])
    except BaseException as exc:
        import traceback
        result.update(issue=dict(stage=stage,kind=type(exc).__name__,message=str(exc)[:300],traceback=traceback.format_exc()[-1000:]),
           used=dict(budget.used) if budget else None)
    report=seal('observations/'+case+'.actual.json',result)
    print(json.dumps(dict(case=case,state=result['state'],receipt=report,issue=result.get('issue'))),flush=True)
    return 2 if result.get('issue') else 0
if __name__=='__main__':raise SystemExit(main())
