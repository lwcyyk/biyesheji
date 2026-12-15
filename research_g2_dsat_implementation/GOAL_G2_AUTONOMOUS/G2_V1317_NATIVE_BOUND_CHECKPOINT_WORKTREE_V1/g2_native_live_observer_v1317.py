"""Same-attempt observer adapter for the protected native issuer.

This module contains no automatic launcher or approval generator. A qualified
site entry supplies actual protected readbacks, existing budgets, finalized
documents, and a real post-Commit independent decision. Missing physical facts
refuse before creation. All unresolved originals remain owned by this session.
"""
from contextlib import ExitStack
import ctypes
from ctypes import wintypes
from hashlib import sha256
import json
import os
from functools import wraps
from pathlib import Path
import queue
import threading

CODE=Path(r'D:\G2-CC02-FormalHostCode-V1')
PYTHON=Path(r'C:\Program Files\Python314\python.exe')
SDK=CODE/'cc02_windows_host_1a8397bec67994ad.py'
ISSUER=CODE/'g2_native_source_issuer_v971.exe'
QUERY_WAIT=0x101000
OBSERVER_GRANT=QUERY_WAIT|0x20000

def require(value,label):
    if not value:raise ValueError(label)

def observer_clock_work_deadline(window, actual_frequency, budget, sampled_ns):
    require(type(window) is dict and window.get('schema')=='g2-absolute-qpc-window/1',
            'OBSERVER_CLOCK_WINDOW_REQUIRED')
    fields=('frequency_hz','epoch_qpc','issuer_work_qpc','issuer_hard_qpc','outer_hard_qpc')
    require(all(type(window.get(key)) is int and 0<window[key]<2**63 for key in fields),
            'OBSERVER_CLOCK_WINDOW_FIELDS')
    frequency,epoch,work,hard,outer=(window[key] for key in fields)
    ns=1_000_000_000
    expected_epoch_ns=budget.work_until_ns-int(budget.limits['R8']['work_seconds'])*ns
    require(frequency==actual_frequency and epoch==expected_epoch_ns*frequency//ns and
            epoch<work<hard<outer and sampled_ns*frequency<work*ns and
            work*ns<=budget.work_until_ns*frequency and outer*ns<=budget.tail_until_ns*frequency and
            hard*ns<(budget.tail_until_ns-5*ns)*frequency,
            'OBSERVER_CLOCK_WINDOW_MISMATCH_OR_EXPIRED')
    approval=window.get("approval_until_qpc")
    entry=window.get("entry",{}).get("work_until_qpc")
    cycles=window.get("approval_poll_cycles");interval=window.get("approval_poll_interval_ms")
    require(all(type(value) is int for value in (approval,entry,cycles,interval)) and
            epoch<approval<entry and approval<work and sampled_ns*frequency<approval*ns and
            2<=cycles<=128 and 1<=interval<=1000,"OBSERVER_POST_COMMIT_WINDOW_REQUIRED")
    commit=window.get('commit_until_qpc')
    commit_polls=window.get('commit_poll_cycles')
    commit_interval=window.get('commit_poll_interval_ms')
    require(all(type(x) is int for x in (commit,commit_polls,commit_interval))
            and epoch<commit<approval and sampled_ns*frequency<commit*ns
            and 2<=commit_polls<=128 and 1<=commit_interval<=1000,'OBSERVER_COMMIT_WINDOW_REQUIRED')
    return work*ns//frequency,commit*ns//frequency,approval*ns//frequency


def owned_transition(function):
    @wraps(function)
    def transition(self,*args,**kwargs):
        try:return function(self,*args,**kwargs)
        except Exception as error:
            if self.created:
                return self.retain_unknown(function.__name__+':'+type(error).__name__+':'+str(error)[:128])
            try:
                if self.observer_grant is not None:self.observer_grant.close(tail=True)
                for pipe in reversed(self.pipes):pipe.close(tail=True)
                self.held.close()
            except Exception:
                return self.retain_unknown('PRECREATE_CLOSE_UNKNOWN')
            raise
    return transition

class EventCapture:
    """One live byte collector; two instances run concurrently with waits."""
    def __init__(self,api,handle,cap,events=False):
        self.api=api;self.handle=handle;self.cap=cap
        self.raw=bytearray();self.pending=bytearray();self.eof=False;self.issue=None
        self.queue=queue.Queue(maxsize=8) if events else None
        self.done=threading.Event()
        self.thread=threading.Thread(target=self.drain,daemon=False)
    def start(self):self.thread.start()
    def drain(self):
        try:
            while True:
                body=self.api.read(self.handle,512,tail=True)
                if not body:
                    self.eof=True
                    require(not self.pending,'OBSERVER_PARTIAL_EVENT')
                    break
                require(len(self.raw)+len(body)<=self.cap,'OBSERVER_RAW_CAPACITY')
                self.raw.extend(body)
                if self.queue is not None:
                    self.pending.extend(body)
                    require(len(self.pending)<=4096,'OBSERVER_EVENT_WIDTH')
                    while b'\n' in self.pending:
                        line,_,self.pending=self.pending.partition(b'\n')
                        self.queue.put_nowait(json.loads(line))
        except Exception as error:
            self.issue={'type':type(error).__name__,'message':str(error)[:192]}
        finally:self.done.set()
    def event(self,expected,seconds=3):
        value=self.queue.get(timeout=seconds)
        require(value.get('event')==expected,'OBSERVER_EVENT_ORDER')
        return value

class R7ObserverReservation:
    FAILURE_CAPS = {'unknown_retained.json':32768, 'observer.unknown.json':32768}

    def __init__(self, maximum):
        failure_reserve=sum(self.FAILURE_CAPS.values())
        require(type(maximum) is int and maximum>=failure_reserve,'OBSERVER_R7_FAILURE_RESERVE')
        self.maximum=maximum
        self.normal_limit=maximum-failure_reserve
        self.normal_reserved=0
        self.failures={}
        self.lock=threading.Lock()

    def charge(self, path, width):
        require(type(width) is int and width>=0,'OBSERVER_R7_REQUEST_WIDTH')
        name=path.name.casefold()
        with self.lock:
            if name in self.FAILURE_CAPS:
                require(name not in self.failures and width<=self.FAILURE_CAPS[name],
                        'OBSERVER_R7_FAILURE_RECORD_ONCE_OR_WIDTH')
                self.failures[name]=width
            else:
                require(self.normal_reserved+width<=self.normal_limit,'OBSERVER_R7_OBSERVER_LIMIT')
                self.normal_reserved+=width

    def snapshot(self):
        with self.lock:
            return {'ceiling':self.maximum,'normal_limit':self.normal_limit,'normal_reserved':self.normal_reserved,
                    'failure_requested':dict(self.failures),'failure_ceiling':sum(self.FAILURE_CAPS.values())}


def require_commit_witness_contract(contract, authority_birth):
    reference = contract.get("commit_witness")
    require(type(reference) is dict and set(reference) == {"authority_pid", "authority_created", "endpoint"}
            and type(reference["authority_pid"]) is int and reference["authority_pid"] > 0
            and reference["authority_pid"] == authority_birth["pid"]
            and reference["authority_created"] == str(authority_birth["created"]),
            "COMMIT_WITNESS_CONTRACT_AUTHORITY")
    prefix = r"\\.\pipe\g2-native-commit-v684-"
    endpoint = reference["endpoint"]
    require(type(endpoint) is str and endpoint.startswith(prefix) and len(endpoint) == len(prefix) + 32
            and all(c in "0123456789abcdef" for c in endpoint[len(prefix):]),
            "COMMIT_WITNESS_CONTRACT_ENDPOINT")
    return reference


class LiveIssuerObservation:
    def __init__(self,sdk,api,recorder,directory,source_records,control_contract_ref,*,reservation):
        self.sdk=sdk;self.api=api;self.record=recorder;self.directory=Path(directory)
        self.sources={row['role']:row for row in source_records}
        require(set(self.sources)=={'issuer','Entry','ROOT','S','Observer','SDK','Python'},'OBSERVER_SOURCE_SET')
        self.held=ExitStack();self.pins=[];self.namespace_pins=[];self.pipes=[];self.captures=[]
        self.process=self.thread=self.entry=self.observer_grant=None
        self.witness_authority=self.witness_authority_birth=None
        self.issuer_birth=self.entry_birth=None
        self.created=self.resumed=self.terminal=self.committed=False
        self.pending=False;self.challenge=None;self.commit_sha=None
        self.commit_identity=None
        self.start_issued=False
        self.self_ref=None;self.native_birth=None
        self.contract_ref=control_contract_ref
        self.python_file_calls=0
        self.observer_retention=reservation
    def guard_sources(self):
        require(Path(__file__).resolve()==Path(self.sources['Observer']['path']) and
                Path(self.sdk.__file__).resolve()==SDK and
                Path(self.sources['SDK']['path'])==SDK and Path(self.sources['Python']['path'])==PYTHON and
                Path(self.sources['issuer']['path'])==ISSUER,'OBSERVER_PROTECTED_MODULE_BINDING')
        ordinary=self.held.enter_context(self.api.linked_ordinary_token())
        self.ordinary=ordinary
        self.guard_python_namespace(ordinary)
        for row in self.sources.values():
            require(row.get('identity') and row.get('readback_state')=='PASS' and row.get('bytes',0)>0 and
                    isinstance(row.get('sha256'),str) and len(row['sha256'])==64,'ACTUAL_SOURCE_READBACK_REQUIRED')
            handle=self.held.enter_context(self.api.open(Path(row['path']),0x80020080,share=1))
            identity=self.api.identity(handle,Path(row['path']),directory=False)
            descriptor=self.api.descriptor(handle)
            rights=self.api.allowed_mask(descriptor['raw'],ordinary)
            require(identity['identity']==row['identity'] and identity['bytes']==row['bytes'] and
                    descriptor['owner'] in ('S-1-5-32-544','S-1-5-18') and
                    (descriptor['protected'] or
                     (row['role']=='Python' and row['namespace_readback_state']=='PASS' and
                      descriptor['owner']==row['owner'] and descriptor['protected']==row['descriptor_protected'] and
                      descriptor['sha256']==row['descriptor_sha256'])) and
                    not rights&0xD0156,'OBSERVER_SOURCE_OBJECT_PROTECTION')
            digest=sha256();remaining=row['bytes']
            while remaining:
                chunk=min(65536,remaining);data=self.api.read(handle,chunk)
                require(len(data)==chunk,'OBSERVER_SOURCE_SHORT_READ')
                digest.update(data);remaining-=chunk
            require(not self.api.read(handle,1) and digest.hexdigest()==row['sha256'],'OBSERVER_SOURCE_DIGEST')
            self.api.source_end_identity(handle,row)
            self.pins.append((handle,row))
    def guard_python_namespace(self,ordinary):
        row=self.sources['Python']
        expected_paths=[Path('C:/'),Path('C:/Program Files'),Path('C:/Program Files/Python314')]
        refs=row.get('namespace_readback',[])
        require(row.get('namespace_readback_state')=='PASS' and len(refs)==3,'PYTHON_NAMESPACE_ACTUAL_REQUIRED')
        for index,(path,ref) in enumerate(zip(expected_paths,refs,strict=True)):
            require(Path(ref['path'])==path and ref.get('readback_state')=='PASS','PYTHON_NAMESPACE_PATH_BINDING')
            handle=self.held.enter_context(self.api.open(path,0x120081,directory=True,share=3))
            actual=self.api.identity(handle,path,directory=True)
            descriptor=self.api.descriptor(handle)
            rights=self.api.allowed_mask(descriptor['raw'],ordinary)
            denied=0xC0040 if index==0 else 0xD0156
            require(actual['identity']==ref['identity'] and descriptor['sha256']==ref['descriptor_sha256'] and
                    descriptor['owner']==ref['owner'] and descriptor['owner'] in ('S-1-5-18','S-1-5-32-544','S-1-5-80-956008885-3418522649-1831038044-1853292631-2271478464') and
                    descriptor['protected']==ref['descriptor_protected'] and
                    rights==ref['ordinary_maximum'] and not rights&denied,'PYTHON_NAMESPACE_EFFECTIVE_PROTECTION')
            self.namespace_pins.append((handle,ref))
    def recheck_sources(self):
        for handle,row in self.pins:self.api.source_end_identity(handle,row)
        for handle,ref in self.namespace_pins:
            actual=self.api.identity(handle,Path(ref['path']),directory=True)
            descriptor=self.api.descriptor(handle)
            rights=self.api.allowed_mask(descriptor['raw'],self.ordinary)
            require(actual['identity']==ref['identity'] and descriptor['sha256']==ref['descriptor_sha256'] and
                    rights==ref['ordinary_maximum'],'PYTHON_NAMESPACE_CONTINUOUS_GUARD')
    def checkpoint(self,name,extra=None):
        value={'schema':'g2-live-observer-checkpoint/1','state':name,'automatic_retries':0,
               'issuer':self.issuer_birth,'entry':self.entry_birth,'creation_issued':self.created,
               'resume_issued':self.resumed,'formal_acceptance':'PENDING_DOWNSTREAM_VERIFICATION'}
        if extra is not None:
            require(type(extra) is dict and
                    {'state','schema','automatic_retries','issuer','entry','resume_issued','formal_acceptance'}.isdisjoint(extra),
                    'OBSERVER_CHECKPOINT_RESERVED_FIELD')
            value.update(extra)
        return self.record(self.api,self.directory/(name.lower()+'.json'),value)
    def bind_witness_authority(self, original, birth):
        require(self.witness_authority is None and not self.created and not original.closed
                and birth["exited"] == 0 and not birth["in_job"], "OBSERVER_WITNESS_AUTHORITY_ORIGINAL")
        self.witness_authority = original
        self.witness_authority_birth = birth.copy()

    def guard_contract(self):
        ref=self.contract_ref
        require(ref.get('readback_state')=='PASS' and ref.get('identity') and
                Path(ref['path'])==self.directory/'issuer_control_contract.json' and 0<ref['bytes']<=8192,
                'ACTUAL_APPROVED_CONTROL_CONTRACT_REQUIRED')
        pin=self.held.enter_context(self.api.open(Path(ref['path']),0x80020080,share=1))
        actual=self.api.identity(pin,Path(ref['path']),directory=False)
        raw=self.api.read(pin,ref['bytes'])
        require(actual['identity']==ref['identity'] and actual['bytes']==ref['bytes'] and
                len(raw)==ref['bytes'] and not self.api.read(pin,1) and sha256(raw).hexdigest()==ref['sha256'],
                'CONTROL_CONTRACT_PHYSICAL_BINDING')
        body=json.loads(raw)
        require(body['schema']=='g2-live-issuer-control-contract/1' and body['state']=='APPROVED' and
                body['bootstrap_and_final_record_included'] is True,'APPROVED_CONTROL_CONTRACT_SCOPE')
        self.pins.append((pin,actual))
        require(self.witness_authority is not None, 'OBSERVER_WITNESS_ORIGINAL_REQUIRED')
        require_commit_witness_contract(body, self.witness_authority_birth)
        self.api.budget.charge("issuer_clock_win32_load_resolve_query",calls=3,read=8)
        kernel=ctypes.WinDLL(r"C:\Windows\System32\kernel32.dll",use_last_error=True)
        frequency=ctypes.c_int64()
        query=kernel.QueryPerformanceFrequency
        query.argtypes=[ctypes.POINTER(ctypes.c_int64)];query.restype=wintypes.BOOL
        self.api.win(query(ctypes.byref(frequency)),"issuer clock frequency")
        work_until,self.commit_until_ns,self.approval_until_ns=observer_clock_work_deadline(body.get("r8_qpc_window"),frequency.value,
                                            self.api.budget,self.sdk.moment_ns())
        return work_until
    def archive_raw(self,path,body):
        self.observer_retention.charge(path,len(body))
        self.api.budget.creation('files')
        self.api.budget.charge('outer_raw_open_write_flush_close_reserved_bound',calls=4,write=len(body),tail=True)
        self.api.budget.hold()
        stream=None;closed=False
        try:
            self.python_file_calls+=1;stream=path.open('xb',buffering=0)
            self.python_file_calls+=1
            require(stream.write(body)==len(body),'OBSERVER_SHORT_ARCHIVE')
            self.python_file_calls+=1;os.fsync(stream.fileno())
        finally:
            if stream is not None:
                try:
                    self.python_file_calls+=1;stream.close();closed=True
                except Exception:
                    self.api.budget.retained.append(stream)
                    raise
            if stream is None or closed:self.api.budget.released()
        return {'path':str(path),'bytes':len(body),'sha256':sha256(body).hexdigest()}
    def send(self,value):
        raw=(json.dumps(value,ensure_ascii=True,separators=(',',':'))+'\n').encode('ascii')
        require(len(raw)<4096,'OBSERVER_CONTROL_CAPACITY')
        self.api.write(self.pipes[1],raw)
    @owned_transition
    def start_birth(self):
        require(not self.created and not self.pending,'OBSERVER_SINGLE_ATTEMPT')
        self.guard_sources()
        issuer_work_ns=self.guard_contract()
        current=self.sdk.types.SimpleNamespace(value=self.api.GetCurrentProcess()) if hasattr(self.sdk,'types') else None
        if current is None:
            class SelfReference:pass
            current=SelfReference();current.value=self.api.GetCurrentProcess()
        self.self_ref=self.api.fingerprint(current,expected_pid=os.getpid())
        token=self.api.token(current);descriptor=self.api.descriptor(current)
        require(not self.self_ref['in_job'] and not int(self.self_ref['exited']) and
                Path(self.self_ref['image'])==PYTHON and token['type']==1 and token['elevated']==1 and
                descriptor['protected'] and descriptor['owner']=='S-1-5-32-544','OBSERVER_QUALIFIED_PRIVATE_HOST')
        duplicate=wintypes.HANDLE()
        self.api.budget.charge('observer_query_wait_readcontrol_launch_grant')
        self.api.win(self.api.DuplicateHandle(current.value,current.value,current.value,ctypes.byref(duplicate),
                                             OBSERVER_GRANT,True,0),'observer launch grant')
        self.observer_grant=self.sdk.OwnedHandle(self.api,duplicate.value,'observer_private_query_wait')
        witness_copy=wintypes.HANDLE()
        self.api.budget.charge('witness_authority_original_query_wait_launch_grant')
        self.api.win(self.api.DuplicateHandle(current.value,self.witness_authority.value,current.value,
            ctypes.byref(witness_copy),QUERY_WAIT,True,0),'witness authority launch grant')
        witness_grant=self.held.enter_context(self.sdk.OwnedHandle(
            self.api,witness_copy.value,'issuer_witness_authority_launch_copy'))
        for child_reads in (True,False,False):self.pipes.extend(self.api.pipe(child_reads=child_reads))
        sin,stdin,pout,sout,perr,serr=self.pipes
        self.checkpoint('CREATE_INTENT',{'source_records':list(self.sources.values())})
        require(self.sdk.moment_ns()<issuer_work_ns,"OBSERVER_ISSUER_WINDOW_EXPIRED_BEFORE_CREATE")
        self.created=True
        self.process,self.thread,pid=self.api.create_process(ISSUER,(
            '--control-protected-source-issuer',self.sources['issuer']['sha256'],str(os.getpid()),
            str(self.self_ref['created']),str(self.observer_grant.value),str(self.directory),self.contract_ref['sha256'],
            str(witness_grant.value)),
            [sin,sout,serr,self.observer_grant,witness_grant],sin,sout,serr,appcontainer=False)
        self.issuer_birth=self.api.fingerprint(self.process,expected_pid=pid)
        identity=self.api.token(self.process)
        require(Path(self.issuer_birth['image'])==ISSUER and not self.issuer_birth['in_job'] and
                not int(self.issuer_birth['exited']) and identity['elevated']==1 and identity['type']==1,
                'OBSERVER_ISSUER_ORIGINAL')
        for item in (sin,sout,serr,self.observer_grant,witness_grant):item.close()
        self.captures=[EventCapture(self.api,pout,16384,events=True),EventCapture(self.api,perr,8192)]
        for capture in self.captures:capture.start()
        self.api.budget.charge('observer_resume_issuer_once')
        self.resumed=True
        require(self.api.ResumeThread(self.thread.value)==1,'OBSERVER_ISSUER_RESUME_RETURN')
        self.thread.close();self.thread=None
        event=self.captures[0].event('ENTRY_BORN_SUSPENDED')
        self.native_birth=event
        require(event['issuer_pid']==pid and event['issuer_created']==str(self.issuer_birth['created']) and
                event['source_guards_live'] is True and event['issuer_same_backing'] is True and
                event['loaded_initial']==event['loaded_final'] and event['loaded_initial']&(1<<11),
                'OBSERVER_NATIVE_SOURCE_BIRTH_WITNESS')
        query=wintypes.HANDLE()
        self.api.budget.charge('observer_Entry_query_from_original_issuer')
        self.api.win(self.api.DuplicateHandle(self.process.value,int(event['original_handle']),current.value,
                     ctypes.byref(query),QUERY_WAIT,False,0),'original Entry query duplicate')
        self.entry=self.sdk.OwnedHandle(self.api,query.value,'observer_original_Entry_query_wait')
        self.entry_birth=self.api.fingerprint(self.entry,expected_pid=event['pid'])
        require(str(self.entry_birth['created'])==event['created'] and not int(self.entry_birth['exited']) and
                Path(self.entry_birth['image'])==Path(self.sources['Entry']['path']),
                'OBSERVER_ENTRY_BIRTH_JOIN')
        self.checkpoint('ENTRY_ORIGINAL_ADOPTED')
        self.send({'op':'ACK_ORIGINAL','pid':event['pid'],'created':event['created']})
        return self.entry_birth
    def _birth_receipt_body(self,manifest_sha,scope):
        require(self.entry_birth and not self.committed and len(manifest_sha)==64,'BIRTH_RECEIPT_ORDER')
        self.recheck_sources()
        require(not self.api.wait(self.entry,0) and not self.api.wait(self.process,0),'BIRTH_ORIGINALS_LIVE')
        return {'schema':'g2-independent-issuer-birth/1','scope':scope,
            'original_process_handles_observed':True,'issuer_image_same_backing':True,
            'source_guards_held_at_entry_birth':True,'independent_receipt_readback':True,
            'issuer_pid':self.issuer_birth['pid'],'issuer_created':str(self.issuer_birth['created']),
            'observer_pid':os.getpid(),'observer_created':str(self.self_ref['created']),
            'entry_pid':self.entry_birth['pid'],'entry_created':str(self.entry_birth['created']),
            'manifest_sha256':manifest_sha,'entry_sha256':self.sources['Entry']['sha256'],
            'entry_file_id':self.sources['Entry']['identity'],'issuer_file_id':self.sources['issuer']['identity'],
            'issuer_sha256':self.sources['issuer']['sha256'],
            'backing_basis':'independent original birth plus audited protected issuer source-guard control flow'}
    @owned_transition
    def seal_birth_receipt(self,manifest_sha,scope):
        value=self._birth_receipt_body(manifest_sha,scope)
        path=self.directory/'issuer_birth_receipt.json'
        expected=(json.dumps(value,ensure_ascii=True,indent=2)+'\n').encode('ascii')
        require(len(expected)<=8192,'BIRTH_RECEIPT_CAPACITY')
        reference=self.record(self.api,path,value,raw=expected)
        handle=self.held.enter_context(self.api.open(path,0x80020080,share=1))
        actual=self.api.identity(handle,path,directory=False)
        require(actual['bytes']==len(expected) and self.api.read(handle,len(expected))==expected and
                not self.api.read(handle,1) and reference['sha256']==sha256(expected).hexdigest(),
                'INDEPENDENT_BIRTH_SEAL_READBACK')
        self.api.source_end_identity(handle,actual)
        # All guards and both original process observations remain live after
        # the actual readback; only then can a caller bind the runtime document.
        self.recheck_sources()
        require(not self.api.wait(self.entry,0) and not self.api.wait(self.process,0),
                'BIRTH_ORIGINALS_LIVE_AFTER_READBACK')
        return {**reference,'identity':actual['identity']}
    @owned_transition
    def commit(self,plan_ref,commit_ref):
        require(self.entry_birth and not self.committed and not self.challenge,'OBSERVER_COMMIT_ONCE')
        identity=commit_ref.get('identity')
        require(type(identity) is str and len(identity)==48 and all(c in '0123456789abcdef' for c in identity),
                'OBSERVER_COMMIT_IDENTITY_REQUIRED')
        require(self.sdk.moment_ns()<self.commit_until_ns,'OBSERVER_COMMIT_WINDOW_EXPIRED')
        self.send({'op':'COMMIT','plan':plan_ref,'commit':commit_ref})
        remaining=self.commit_until_ns-self.sdk.moment_ns()
        require(remaining>0,'OBSERVER_COMMIT_WINDOW_EXPIRED')
        event=self.captures[0].event('COMMIT_OBSERVED',seconds=remaining/1_000_000_000)
        require(self.sdk.moment_ns()<self.commit_until_ns,'OBSERVER_COMMIT_ACK_WINDOW_EXPIRED')
        require(event['commit_sha256']==commit_ref['sha256'] and event['entry_resumes']==0 and
                len(event['challenge'])==64,'OBSERVER_ACTUAL_COMMIT_ACK')
        self.committed=True;self.challenge=event['challenge'];self.commit_sha=commit_ref['sha256']
        self.commit_identity=identity
        self.checkpoint('COMMIT_OBSERVED',{'challenge':self.challenge,'commit':commit_ref})
        return event
    def pin_start_decision(self, reference):
        path=self.directory/'independent_start_approval.json'
        size=reference.get('bytes')
        identity=reference.get('identity')
        require(reference.get('path')==str(path) and type(size) is int and 0<size<=8192 and
                type(identity) is str and len(identity)==48 and all(c in '0123456789abcdef' for c in identity) and
                identity!=self.commit_identity,'OBSERVER_START_DECISION_REFERENCE')
        handle=self.held.enter_context(self.api.open(path,0x80020080,share=1))
        actual=self.api.identity(handle,path,require_unique_link=True)
        descriptor=self.api.descriptor(handle)
        ordinary_access=self.api.allowed_mask(descriptor['raw'],self.ordinary)
        require(actual['identity']==identity and actual['bytes']==size and
                descriptor['owner'] in ('S-1-5-32-544','S-1-5-18') and descriptor['protected'] and
                not ordinary_access&0xD0156,'OBSERVER_START_DECISION_ORIGINAL')
        raw=self.api.read(handle,size)
        require(len(raw)==size and not self.api.read(handle,1) and
                sha256(raw).hexdigest()==reference.get('sha256'),'OBSERVER_START_DECISION_BYTES')
        self.api.source_end_identity(handle,actual)
        self.pins.append((handle,actual))

        def unique_members(items):
            result=dict(items)
            require(len(result)==len(items),'OBSERVER_START_DECISION_DUPLICATE_MEMBER')
            return result

        return json.loads(raw,object_pairs_hook=unique_members)

    @owned_transition
    def start_after_decision(self,approval_ref,approval_binding):
        require(self.committed and self.commit_identity and not self.start_issued,
                'OBSERVER_POST_COMMIT_DECISION_REQUIRED')
        require(self.sdk.moment_ns()<self.approval_until_ns,'OBSERVER_POST_COMMIT_DECISION_EXPIRED')
        digest=approval_ref.get('sha256') if type(approval_ref) is dict else None
        require(type(digest) is str and len(digest)==64 and all(c in '0123456789abcdef' for c in digest)
                and type(approval_binding) is dict
                and approval_binding=={'schema':'g2-protected-start-reference/1','sha256':digest},
                'OBSERVER_START_DECISION_REFERENCE_BINDING')
        body=self.pin_start_decision(approval_ref)
        require(type(body) is dict and
                body.get('schema')=='g2-live-issuer-independent-start/1' and body.get('decision')=='APPROVE' and
                body.get('post_commit_challenge')==self.challenge and body.get('commit_sha256')==self.commit_sha,
                'OBSERVER_POST_COMMIT_DECISION_BODY')
        for role,birth in (('issuer',self.issuer_birth),('entry',self.entry_birth),('observer',self.self_ref)):
            require(type(body.get(role+'_pid')) is int and body[role+'_pid']==birth['pid'] and
                    body.get(role+'_created')==str(birth['created']),'OBSERVER_START_DECISION_INSTANCE')
        require(not self.api.wait(self.entry,0) and not self.api.wait(self.process,0),
                'OBSERVER_START_DECISION_ORIGINALS_LIVE')
        require(self.sdk.moment_ns()<self.approval_until_ns,'OBSERVER_POST_COMMIT_DECISION_EXPIRED')
        self.start_issued=True
        self.send({'op':'START','approval':approval_ref})
        self.pipes[1].close()
    @owned_transition
    def finalize(self,timeout_ms):
        require(self.process and self.entry and self.committed,'OBSERVER_FINAL_SCOPE')
        if not self.api.wait(self.process,timeout_ms,tail=True):return self.retain_unknown('ISSUER_TERMINAL_UNKNOWN')
        self.terminal=True
        if not all(capture.done.wait(5) and capture.eof and capture.issue is None for capture in self.captures):
            return self.retain_unknown('ORIGINAL_STREAM_EOF_UNKNOWN')
        self.api.terminal_fingerprint(self.entry,self.entry_birth)
        issuer_end=self.api.terminal_fingerprint(self.process,self.issuer_birth)
        self.recheck_sources()
        result={'terminal_state':'ORIGINALS_TERMINAL_STREAMS_COMPLETE','issuer_terminal':issuer_end,
                'issuer_exit':self.api.exit_code(self.process),'downstream_acceptance':'PENDING_OFFLINE_VERIFIER'}
        native=json.loads(bytes(self.captures[0].raw).splitlines()[-1])
        require(result['issuer_exit']==0 and native['state']=='LIVE_CONTROLLER_TERMINAL' and
                native['stdout_eof'] and native['stderr_eof'] and native['closed'] and native['trace_exported'],
                'NATIVE_TERMINAL_SEAL_REQUIRED')
        for lane in ('stdout','stderr'):
            path=self.directory/('issuer.entry.'+lane+'.raw')
            pin=self.held.enter_context(self.api.open(path,0x80020080,share=1))
            actual=self.api.identity(pin,path,directory=False)
            require(actual['identity']==native[lane+'_file_id'] and actual['bytes']==native[lane+'_bytes'],
                    'INNER_RAW_FILE_ID_AND_LENGTH')
            digest=sha256();left=actual['bytes']
            while left:
                chunk=min(left,65536);raw=self.api.read(pin,chunk)
                require(len(raw)==chunk,'INNER_RAW_SHORT_READ');digest.update(raw);left-=chunk
            require(not self.api.read(pin,1) and digest.hexdigest()==native[lane+'_sha256'],'INNER_RAW_FULL_SHA')
            self.api.source_end_identity(pin,actual)
            result['inner_'+lane]={**actual,'path':str(path),'sha256':digest.hexdigest(),'EOF':True}
        path=self.directory/'issuer.trace.prefix.bin'
        pin=self.held.enter_context(self.api.open(path,0x80020080,share=1))
        actual=self.api.identity(pin,path,directory=False)
        require(actual['identity']==native['trace_file_id'] and
                actual['bytes']==native['trace_prefix_rows']*56 and actual['bytes']<=4096*56,
                'TRACE_PREFIX_PHYSICAL_BINDING')
        digest=sha256();left=actual['bytes']
        while left:
            chunk=min(left,65536);raw=self.api.read(pin,chunk)
            require(len(raw)==chunk,'TRACE_PREFIX_SHORT_READ');digest.update(raw);left-=chunk
        require(not self.api.read(pin,1) and digest.hexdigest()==native['trace_sha256'],'TRACE_PREFIX_COMPLETE_SHA')
        self.api.source_end_identity(pin,actual)
        result['trace_prefix']={**actual,'sha256':digest.hexdigest()}
        for name,capture in zip(('stdout','stderr'),self.captures,strict=True):
            raw=bytes(capture.raw)
            path=self.directory/('observer.issuer.'+name+'.raw')
            result[name]={**self.archive_raw(path,raw),'EOF':True}
        self.entry.close(tail=True);self.process.close(tail=True)
        for pipe in reversed(self.pipes):pipe.close(tail=True)
        self.held.close()
        result['archive_python_file_calls_actual']=self.python_file_calls
        result['observer_R7_before_final_checkpoint']=self.observer_retention.snapshot()
        return self.checkpoint('CLOSED_COMPLETE',result)
    def retain_unknown(self,reason):
        if not self.pending:
            self.pending=True
            try:self.checkpoint('UNKNOWN_RETAINED',{'reason':reason})
            except Exception:pass  # A failed recorder cannot release live custody.
        # The entry owns all originals/source pins/readers, with no retry path.
        threading.Event().wait()
