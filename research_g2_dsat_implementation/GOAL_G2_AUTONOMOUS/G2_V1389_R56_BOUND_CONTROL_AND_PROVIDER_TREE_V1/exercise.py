from pathlib import Path
from _sha2 import sha256
import os,sys,json,types,time
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
def require(ok,msg):
    if not ok:raise RuntimeError(msg)
"""Bounded verification data only. The caller independently pins the physical byte stream."""
from _sha2 import sha256
import zlib

CONTROL_MAGIC=b'G2R56D01'
CONTROL_MAX=262144
CONTROL_WIRE_MAX=65536
def control_require(ok,issue):
    if not ok:raise ValueError(issue)
def control_pack(raw):
    control_require(type(raw)is bytes and 0<len(raw)<=CONTROL_MAX,'PLAIN_LENGTH')
    packet=CONTROL_MAGIC+len(raw).to_bytes(4,'little')+sha256(raw).digest()+zlib.compress(raw,9)
    control_require(len(packet)<=CONTROL_WIRE_MAX,'WIRE_LENGTH')
    return packet
def control_unpack(packet,pinned):
    control_require(type(packet)is bytes and 44<len(packet)<=CONTROL_WIRE_MAX,'WIRE_LENGTH')
    control_require(type(pinned)is str and len(pinned)==64 and sha256(packet).hexdigest()==pinned,'CONTROL_PIN')
    control_require(packet[:8]==CONTROL_MAGIC,'CONTROL_DOMAIN')
    n=int.from_bytes(packet[8:12],'little')
    control_require(0<n<=CONTROL_MAX,'PLAIN_LENGTH')
    obj=zlib.decompressobj()
    try:
        plain=obj.decompress(packet[44:],n+1)
    except zlib.error as exc:
        raise ValueError('DEFLATE_ERROR') from exc
    control_require(obj.eof and not obj.unused_data and not obj.unconsumed_tail,'CONTROL_BOUNDARY')
    control_require(len(plain)==n,'DECODED_LENGTH')
    control_require(sha256(plain).digest()==packet[12:44],'PLAIN_DIGEST')
    return plain


# Local helper reads are reported alongside the original role counters for overlap checks.
helper_reads=[]
def helper_content(path,cap,known=None):
    size=path.stat().st_size if known is None else known
    require(type(size)is int and 0<=size<=cap,'HELPER_WIDTH')
    with path.open('rb',buffering=0)as fd:
        data=fd.read(size+1)
    require(len(data)==size,'HELPER_EXACT_EOF')
    row=dict(path=str(path.resolve()),bytes=size,sha256=sha256(data).hexdigest())
    helper_reads.append(dict(**row,request=size+1))
    return row,data
def ref(p):
    return helper_content(p,2097152)[0]
def read(item):
    row,value=helper_content(Path(item['path']),2097152,item['bytes'])
    require(row['sha256']==item['sha256'] and Path(row['path'])==Path(item['path']),'HELPER_PIN')
    return value
def unpack(item):
    uncompressed=control_unpack(read(item),item['sha256'])
    require(len(uncompressed)==item['decoded_bytes'] and sha256(uncompressed).hexdigest()==item['decoded_sha256'],'CONTROL_BODY')
    return uncompressed
def initial_control(digest):
    row,encoded=helper_content(LIVE/'ready.z',CONTROL_WIRE_MAX)
    raw=control_unpack(encoded,digest)
    cfg=json.loads(raw)
    require(row['sha256']==digest and cfg['formal_role_starts']==0,'LOCAL_READY')
    return row,cfg
def doc(row):return json.loads(read(row))
def seal(name,data):
    path=HERE/name
    raw=(json.dumps(data,ensure_ascii=True,sort_keys=True,separators=(',',':'))+'\n').encode('ascii')
    with path.open('xb',buffering=0)as fd:
        require(fd.write(raw)==len(raw),'RECEIPT_SHORT')
        fd.flush()
        os.fsync(fd.fileno())
    row,body=helper_content(path,2097152,len(raw))
    require(body==raw,'READBACK_CHANGED')
    return row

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

ORDER=('ROOT','H','L','W')
authorized=None
def restrict(event,args):
    global authorized
    if event=='subprocess.Popen':
        require(authorized is not None and args==authorized,'UNAPPROVED_CHILD')
        authorized=None
        return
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
        parent=self.info['holder']['pid']
        require(self.checks<=5 and self.info['parent']['pid']==os.getppid(),'PARENT_WINDOW')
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
        supplied=read(self.offer)
        require(raw==supplied and self.offer['sha256']==sha256(raw).hexdigest(),'INDEPENDENT_TEST_OFFER')
        return dict(role=self.role,attempt=attempt,offer_bytes=supplied,approved_offer_sha256=self.offer['sha256'],
           observe_originals=self.same,reserve_serial_window=self.reserve,acquire_source=self.acquire,
           release_source=self.release,receive_final_release=self.final)

origin_checks=[]
def check_loaded(role,target,phase):
    if role=='ROOT':return
    method=target.module_origins if role=='H' else target.verify_loaded_origins
    meter=target.IO_STATE if role=='H' else target.PRE_IO
    origin=lambda:[(name,str(getattr(m,'__file__',None) or ''),str(getattr(m,'__cached__',None) or ''))
        for name,m in tuple(sys.modules.items()) if m is not None]
    old=origin()
    n=meter['calls']
    row=dict(phase=phase,entered_ns=time.perf_counter_ns(),calls_before=n,module_count=len(old),origins_digest=sha256(wire(old)).hexdigest())
    row['entered_paths']=[p for _,p,_ in old if p and Path(p).is_absolute()] if phase in ('initial','after_catalogue','provider','R52-MF-T01/BASE') else None
    origin_checks.append(row)
    try:method({'files':origin_rows})
    except BaseException:
        row['unlisted_paths']=[p for _,p,_ in old if p and Path(p).is_absolute() and str(Path(p))not in {x['path']for x in origin_rows} and str(Path(p))!=target.SELF]
        raise
    require(old==origin(),'ORIGIN_CHANGE')
    count=meter['calls']-n
    require(count==sum(1 for _,_,path in old if path),'CACHE_CALL_COUNT')
    row.update(calls=count,calls_after=meter['calls'],returned_ns=time.perf_counter_ns(),
        absolute=[path for _,path,_ in old if path and Path(path).is_absolute()] if phase in ('initial','provider','R52-MF-T01/BASE','prior_work') else None)
def start_local_origin(role,cfg,target,catalogue,local):
    global origin_rows
    if role=='ROOT':return
    extra=[cfg['script'],cfg['files']['trusted_h.py' if role=='H' else 'targeted_validator.py']]
    require(extra[1]['path']==target.__file__ and extra[0]['path']==str(Path(__file__).resolve()),'EXTRA_SCOPE')
    extra.append(cfg['group_checker'])
    for rec in extra:
        require(all(local.rows[Path(rec['path'])][field]==rec[field] for field in ('bytes','sha256')),'LOCAL_ORIGINAL')
    origin_rows=catalogue['rows']+extra
    require(len(set(z['path'] for z in origin_rows))==len(origin_rows),'ORIGIN_UNIQUE')
    check_loaded(role,target,'initial')


class LocalGroupedValidation:
    """A non-authorizing adapter for the exact rows of this ordinary data run."""
    def __init__(self,role,local,cfg,catalogue):
        self.role=role
        self.local=local
        self.holder_checks=[]
        self.pidset=dict(holder=local.info['holder'],recipient=local.info['recipient'])
        self.used=set()
        self.pending=True
        self.normal_reads=0
        self.normal_bytes=0
        self.meter={}
        self.bound_source=cfg['group_checker']
        self.module=module(self.bound_source,'_current_group_data')
        self.raw=unpack(cfg['group_control'])
        test=json.loads(self.raw)
        require(test['holder']==local.info['holder'] and test['eligible'] is False and
                test['scope']==cfg['scope'] and test['end']==cfg['deadline_ns'],'BOUND_LOCAL_WINDOW')
        table=self.module.MEMBERS[role]
        self.items={r['path']:r for name in table for r in test['groups'][name]}
        self.relevant={r['path']for r in catalogue['rows']if r['path'] in self.items}
        require(len(self.relevant)==(67 if role=='ROOT'else 75),'CURRENT_ROLE_INTERSECTION')
        for item in [self.bound_source,cfg['group_control'],*self.items.values(),*test['archives'].values()]:
            original=local.rows[Path(item['path'])]
            require(original['links']==1 and all(original[k]==item[k]for k in ('path','bytes','sha256'))
                and ('identity'not in item or original['identity']==item['identity']),'SAME_PINNED_GROUP_INPUT')
        self.machine=self.module.SourceBatch(role,self.module,self.raw,cfg['group_control']['decoded_sha256'],cfg['deadline_ns'],local.abi)
        self.proof=self.machine.run(self.observe_pair)
        require(self.machine.state=='BODIES_VERIFIED_ORIGINALS_HELD' and
            sha256(wire(self.machine.ordered)).hexdigest()==cfg['ordered'][role],'SAME_WINDOW_PROOF')
        values=list(self.machine.parts.values())
        def sum_field(k):return sum(v['counts'][k]for v in values)
        self.billed_pairs=len(self.holder_checks)+1
        self.meter=dict(clock_attempts_reserved=self.billed_pairs,
            native=sum(sum_field(k) for k in ('opened','closed','identity_calls','body_calls'))+7*self.billed_pairs,
            io=sum(sum_field(k) for k in ('lstat','opened','closed','identity_calls','body_calls'))+7*self.billed_pairs+6,
            read_bytes=sum_field('body_requests')+sum_field('metadata')+72*self.billed_pairs+
                self.bound_source['bytes']+1+cfg['group_control']['bytes']+1)
        self.pending=False
    def observe_pair(self):
        require(os.getppid()==self.local.info['parent']['pid'],'ACTUAL_PARENT')
        pid=self.pidset['holder']['pid']
        original=_winapi.OpenProcess(0x1000,False,pid)
        try:owner=stamp(self.local.abi,original,pid)
        finally:_winapi.CloseHandle(original)
        current=stamp(self.local.abi,invoke(self.local.abi,'GetCurrentProcess'),os.getpid())
        state=dict(holder=owner,recipient=current)
        require(state==self.pidset,'SHARED_SOURCE_OWNER')
        self.holder_checks.append(dict(process=state,at=time.perf_counter_ns()))
        return state
    def verify(self,row):
        require(not self.pending and self.machine.state=='BODIES_VERIFIED_ORIGINALS_HELD','SUBJECT_READ_ORDER')
        path=row['path']
        if path not in self.relevant:
            self.local.other(row)
            self.normal_reads+=1
            self.normal_bytes+=row['bytes']+1
            return
        require(row==self.items[path] and path not in self.used,'ASSIGNMENT_MISMATCH')
        original=self.local.rows[Path(path)]
        require(all(original[k]==row[k]for k in ('bytes','identity','sha256','path')) and original['links']==1,
            'ISSUED_ORIGINAL_REQUIRED')
        self.used.add(path)
        self.local.nonshared+=1
    def final(self):
        require(self.used==self.relevant and len(self.used)+self.normal_reads==self.local.nonshared and
                self.normal_bytes==self.local.reads,'COMPLETE_CATALOGUE_FLOW')
        end=self.machine.finish(self.observe_pair,self.pidset)
        require(len(self.holder_checks)==self.billed_pairs and self.machine.state=='DATA_VERIFIED_ONLY','RELEASE_BILL')
        return dict(state=self.machine.state,proof=self.proof,identity_order=end,
            part=self.machine.parts,measure=self.meter,unpacked_rows=len(self.used),other_count=self.normal_reads,
            other_bytes=self.normal_bytes,pairs=self.holder_checks,extra_checks_only=4)

def prepare_subject(role,cfg,local,token):
    row=cfg['files']['direct_loader.py']
    loader=module(row,'_local_prefix')
    here=Path(row['path']).parent
    require(here==ROOT/'G2_V1337_R56_SINGLE_LSTAT_GUARDS_WORKTREE_V1'/'STAGED' and
          Path(loader._ROOT)==Path(row['future_path']).parent and not loader._QUALIFIED_LOADER_READY,'ORDINARY_ONLY')
    loader._ROOT=str(here)
    cert=cfg['catalogues'][role]
    catalogue=json.loads(unpack(cert))
    require(catalogue['formal_dispatch_allowed'] is False and catalogue['role']==role,'LOCAL_CERTIFICATE_ONLY')
    target,charge=loader.prepare(role,shared_binding=local.binding(cert,token,cfg['initial']))
    target.runtime()
    require(loader._QUALIFIED_LOADER_READY is False and target._prepared_role_arguments is None,'LOADER_GATE')
    shared=target._DIRECT_COMPONENTS['shared_runtime_catalogue']
    local.abi=target._DIRECT_COMPONENTS['backend']
    require(Path(local.abi.__file__)==Path(cfg['abi']) and not set(('shutil','bz2','lzma','_compression','_bz2','_lzma')).intersection(sys.modules),'IMAGE_PREFIX')
    if role in ('L','W'):target.verify_t01_runtime_catalogue(catalogue['rows'])
    local.groups=LocalGroupedValidation(role,local,cfg,catalogue)
    start_local_origin(role,cfg,target,catalogue,local)
    shared.read_catalogue(role,cert,catalogue['rows'],local.groups.verify)
    require(local.opens==17 and local.ack==17 and local.checks==3,'INITIAL_RELEASE')
    require(len(catalogue['rows'])==local.nonshared+17,'CATALOGUE_COUNT')
    if role=='H':check_loaded(role,target,'after_catalogue')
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
        budget.take('io',target.PRE_IO['calls']);budget.take('win32',charge['win32'])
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

class ProviderProbe:
    def __init__(self,cfg):
        self.expected=cfg['driver_origins']
        self.dll=cfg['provider']
        self.filenames={t['record']['path'] for t in self.expected.values() if t['provider']!='frozen'}|{'<frozen importlib.machinery>'}
        self.codes=[]
        self.open_events=[]
        self.active=True
        require(not set(self.expected).intersection(sys.modules),'DRIVER_ORIGIN_ALREADY_LOADED')
        sys.addaudithook(self.inspect_event)
    def inspect_event(self,event,args):
        if self.active:
            if event=='exec' and args[0].co_filename in self.filenames:
                self.codes.append(args[0])
            elif event=='open' and type(args[0])is str and args[0]in self.filenames:
                self.open_events.append(args[0])
    def finish(self,api,loaded):
        self.active=False
        import _imp,marshal
        found={}
        def encode_code(code):
            return sha256(marshal.dumps(code,2)).hexdigest()
        require(len(self.codes)==3,'R56_EXPECTED_THREE_EXEC_EVENTS')
        current=invoke(api,'GetCurrentProcess')
        buf=bytearray(2048)
        count=invoke(api,'K32GetModuleFileNameExW',current,sys.dllhandle,buf,1024)
        require(0<count<1024,'R56_LIBRARY_PATH_WIDTH')
        dll_path=bytes(buf[:count*2]).decode('utf-16-le')
        require(Path(dll_path)==Path(self.dll['path']) and self.dll in loaded,'R56_FROZEN_PROVIDER_IDENTITY')
        for name,t in self.expected.items():
            ref=t['record']
            module=sys.modules[name]
            sm=module.__spec__
            loader=sm.loader if isinstance(sm.loader,type)else type(sm.loader)
            require(module.__file__==ref['path'] and sm.origin==t['provider'] and
                loader.__module__+'.'+loader.__name__==t['loader'],'R56_PROVIDER_DRIFT')
            emits=[q for q in self.codes if q.co_filename==('<frozen '+name+'>' if sm.origin=='frozen' else ref['path'])]
            require(len(emits)==1,'R56_SINGLE_EXEC')
            observed=emits[0]
            if sm.origin=='frozen':
                expected=_imp.get_frozen_object(name)
                require(_imp.is_frozen(name) and expected==sm.loader.get_code(name),'R56_FROZEN_COMPARISON')
            else:
                require(not _imp.is_frozen(name) and self.open_events.count(ref['path'])==1,'R56_SOURCE_OBSERVATION')
                expected=compile(read(ref),ref['path'],'exec',dont_inherit=True)
            require(expected==observed and encode_code(expected)==encode_code(observed),'R56_OBSERVED_CODE')
            found[name]=dict(source=ref,origin=sm.origin,sha256=encode_code(observed),
                same_prior_marshal=encode_code(observed)==t['code_digest'],program_reads=self.open_events.count(ref['path']))
        self.codes.clear()
        return dict(dll=self.dll,observed_dll=dll_path,modules=found,query_calls=2,query_bytes=2048)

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
                check_loaded('W',target,variant)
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
def binary(name,raw):
    p=LIVE/name
    with p.open('xb',buffering=0) as f:
        require(f.write(raw)==len(raw),'STREAM_SHORT')
        os.fsync(f.fileno())
    row=ref(p)
    require(row['bytes']==len(raw) and row['sha256']==sha256(raw).hexdigest(),'STREAM_DIGEST')
    return row
def signal(name):
    with (LIVE/name).open('xb',buffering=0):pass
def pending(name,deadline):
    checks=0
    while not (LIVE/name).is_file():
        checks+=1
        require(checks<3000 and time.perf_counter_ns()<deadline,'GATE_'+name)
        time.sleep(.005)
    return checks
def drain(ch,label,deadline):
    # Poll both byte streams on this parent thread. Read through EOF even after an expired wait.
    streams={'stdout':ch.stdout,'stderr':ch.stderr}
    buffers={k:bytearray() for k in streams}
    accounting={k:dict(peeks=0,requests=0,read_calls=0,eof=None,overflow=False,returned=0) for k in streams}
    late=False
    while True:
        ended=ch.poll() is not None
        if not late and time.perf_counter_ns()>=deadline:
            late=True
            seal('observations/'+label+'.cutoff.json',dict(state='UNKNOWN_NO_RETRY',pid=ch.pid))
        changed=False
        for key,f in streams.items():
            data=buffers[key]; bill=accounting[key]
            if bill['eof'] is not None:continue
            if ended:width=4096
            else:
                bill['peeks']+=1
                try:available,_=_winapi.PeekNamedPipe(msvcrt.get_osfhandle(f.fileno()),0)
                except OSError as exc:
                    if exc.winerror!=109:raise
                    available=1
                if not available:continue
                width=min(4096,available)
            bill['requests']+=width;bill['read_calls']+=1
            raw=os.read(f.fileno(),width)
            changed=True
            if raw:
                bill['returned']+=len(raw)
                space=max(0,65536-len(data))
                data.extend(raw[:space])
                if len(raw)>space:bill['overflow']=True
            else:
                bill['eof']=time.perf_counter_ns()
                f.close()
        if ended and all(k['eof'] is not None for k in accounting.values()):break
        if not changed:time.sleep(.005)
    return bytes(buffers['stdout']),bytes(buffers['stderr']),accounting,late
def command(cfg,role,ready):
    return [cfg['python'],'-I','-S','-B','-X','utf8',cfg['script']['path'],'--bound-sources-once',role,ready['sha256']]
def launch(cfg,role,parent,ready,stamp_process):
    import subprocess
    argv=command(cfg,role,ready)
    env={'SystemRoot':r'C:\Windows','WINDIR':r'C:\Windows'}
    require(time.perf_counter_ns()<cfg['deadline_ns'] and parent['pid']==os.getpid(),'CHILD_ORDER')
    before=time.perf_counter_ns()
    with subprocess.Popen(argv,executable=argv[0],cwd=cfg['cwd'],env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE,close_fds=True,creationflags=8) as child:
        b=stamp_process(child)
        info=dict(holder=cfg['holder'],parent=parent,recipient={k:b[k] for k in ('pid','created')},role=role)
        data=wire(info)
        require(len(data)<=1024 and b['exited']=='0','BIRTH_PROTOCOL')
        ticket=seal('observations/'+role+'.birth.json',dict(ready=ready,original=b,info=info,observed=time.perf_counter_ns(),began=before))
        signal(role+'.born')
        sent=child.stdin.write(data)
        child.stdin.close()
        out,err,bills,late=drain(child,role,cfg['deadline_ns'])
        after=stamp_process(child)
        status=child.returncode
    child._handle.Close()
    outref=binary(role+'.stdout.raw',out)
    errref=binary(role+'.stderr.raw',err)
    end=seal('observations/'+role+'.terminal.json',dict(birth=ticket,original=after,exit=status,late=late,
        stdin_bytes=sent,stdout=outref,stderr=errref,streams=bills,closed=True,observed=time.perf_counter_ns()))
    require(after['pid']==b['pid'] and after['created']==b['created'] and int(after['exited'])>int(b['created']),'ORIGINAL_TERMINAL')
    require(sent==len(data) and not late and not err and status==0 and not any(z['overflow'] for z in bills.values()),'CHILD_FAILED_'+role)
    payload=json.loads(out)
    require(payload['case']==role and payload['state']=='OBSERVED_TERMINAL_BACKING' and payload['issue'] is None,'CHILD_RESULT')
    require(Path(payload['receipt']['path'])==LIVE/(role+'.actual.json') and doc(payload['receipt'])['role']==role,'CHILD_REPORT')
    return end

def role_launch(cfg,role,ready,info,backend):
    global authorized
    import subprocess
    child=ORDER[ORDER.index(role)+1]
    argv=command(cfg,child,ready)
    require(authorized is None,'SINGLE_CHILD')
    authorized=(argv[0],subprocess.list2cmdline(argv),cfg['cwd'],{'SystemRoot':r'C:\Windows','WINDIR':r'C:\Windows'})
    def observe(ch):
        h=int(ch._handle);times=[bytearray(8) for _ in range(4)]
        require(invoke(backend,'GetProcessId',h)==ch.pid and invoke(backend,'GetProcessTimes',h,*times)==1,'CHILD_HANDLE')
        return dict(pid=ch.pid,created=str(int.from_bytes(times[0],'little')),exited=str(int.from_bytes(times[1],'little')))
    result=launch(cfg,child,info['recipient'],ready,observe)
    require(authorized is None,'CHILD_EVENT')
    return result

def main():
    require(__debug__ and len(sys.argv)==4 and sys.argv[1]=='--bound-sources-once','COMPONENT_ONLY')
    require(sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode,'RUNTIME')
    case=sys.argv[2]
    require(case in ORDER,'CASE')
    role=case
    info=json.loads(sys.stdin.buffer.read(1025))
    ready,cfg=initial_control(sys.argv[3])
    require(len(wire(info))<=1024 and info['holder']==cfg['holder'] and info['recipient']['pid']==os.getpid()
        and info['parent']['pid']==os.getppid() and info['role']==role and cfg['script']==ref(Path(__file__)) and cfg['formal_role_starts']==0,'PARENT')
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
        checks=pending(role+'.issued',cfg['deadline_ns'])
        header=ref(LIVE/(role+'.owner.json'))
        grant=doc(header)
        require(grant['ready']==ready and grant['info']==info and grant['attempt']==token and
                grant['formal_authority'] is False and grant['member'] and grant['ws']['flags']&4,'OUTER_FIXTURE')
        local.offer=grant['offer']
        result.update(outer_record=header,issue_polls=checks)
        target,charge,shared=prepare_subject(role,cfg,local,token)
        result['loader']=charge
        result['initial']=dict(opened=local.opens,closed=local.closes,nonshared=local.nonshared,
             nonshared_requests=local.reads,reserve=local.reserved,final_ack=local.ack)
        stage='budget'
        budget,native,counter,ledger=owner_budget(role,cfg,target,charge,start)
        stage='origins'
        if role in ('H','L'):check_loaded(role,target,'provider')
        if role=='W':check_loaded(role,target,'prior_work')
        calls=local.reserved['native_calls']+local.opens+5*7
        gcounters=local.groups.meter
        io=calls+local.groups.normal_reads*3+gcounters['io']
        calls+=gcounters['native']
        requests=local.reads+local.reserved['native_metadata_read_bytes']+5*72+gcounters['read_bytes']
        require(counter['calls']+io<=10000 and counter['read_bytes']+requests<=33554432,'PREFIX_COST')
        counter['calls']+=io;counter['read_bytes']+=requests
        budget.take('win32',calls);budget.take('io',io)
        if 'read_bytes' in budget.used:budget.take('read_bytes',requests)
        result['charged_initial']=dict(win32=calls,io=io,requests=requests)
        if role=='W':
            stage='workload'
            probe=ProviderProbe(cfg)
            workload(LIVE/'work',cfg['public'],target,budget,native,result)
            stage='same_interpreter_code'
            result['observed_code']=probe.finish(local.abi,cfg['initial'])
            budget.take('win32',2)
            budget.take('io',2)
            counter['calls']+=2
            counter['read_bytes']+=2048
            require(counter['read_bytes']<=33554432,'PROVIDER_READ_LIMIT')
            mark=seal('observations/W.measured.json',dict(info=info,used=budget.used,receipt=result['witness'],at=time.perf_counter_ns()))
            signal('W.at_barrier')
            result['sample_polls']=pending('W.release',min(cfg['deadline_ns'],time.perf_counter_ns()+8_000_000_000))
            result['sample_bound']=ref(LIVE/'common.json')
            require(doc(result['sample_bound'])['mark']==mark,'WINDOW_ACK')
        else:
            stage='unique_descendant'
            result['next_terminal']=role_launch(cfg,role,ready,info,local.abi)
        stage='terminal_guard'
        require(len(origin_checks)==dict(ROOT=0,H=3,L=2,W=22)[role],'CALLS')
        result['before']=dict(budget.used)
        result['counter_before']={k:counter[k] for k in ('calls','read_bytes')}
        result['terminal_names']=census(local.abi)
        result['proof']=shared.before_success_receipt(native,ledger=ledger,counter=counter if role=='W' else None)
        require(shared.state=='ROLE_SUCCESS_CUSTODY_CHECKED','TERMINAL_PROOF')
        result['group_receipt']=local.groups.final()
        after=shared.state
        try:shared.before_success_receipt(native,ledger=ledger,counter=counter if role=='W' else None)
        except ValueError as err:require(str(err)=='SHARED_CATALOGUE_SUCCESS_SCOPE' and shared.state==after,'SECOND_GUARD')
        else:raise RuntimeError('REPEATED')
        require(not local.active and not native.handles and not native.ownership_unknown and not native.direct_views and
             not native.native_return_slots and not native.pending_api,'RELEASE_STATUS')
        require(time.monotonic()<budget.hard_deadline and time.perf_counter_ns()<cfg['deadline_ns'],'CUTOFF')
        result.update(state='OBSERVED_TERMINAL_BACKING',
            terminal_state=after,identity_observations=local.checks,used=dict(budget.used),
            counter_after={k:counter[k] for k in ('calls','read_bytes')},cleanup_reserve=native.cleanup_reserve,
            second_refused=True,end=time.perf_counter_ns(),handles=0,views=0,ledger_rows=ledger.events if ledger else [])
    except BaseException as exc:
        import traceback
        result.update(issue=dict(stage=stage,kind=type(exc).__name__,message=str(exc)[:300],traceback=traceback.format_exc()[-1000:]),
           used=dict(budget.used) if budget else None)
    result.update(origins=origin_checks,cache_count=sum(x.get('calls',0) for x in origin_checks))
    result['helper_reads_before_report']=helper_reads[:]
    report=seal('observations/'+case+'.actual.json',result)
    print(json.dumps(dict(case=case,state=result['state'],receipt=report,issue=result.get('issue'))),flush=True)
    return 2 if result.get('issue') else 0
if __name__=='__main__':raise SystemExit(main())
