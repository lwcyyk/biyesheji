"""Private observer: one original Entry adoption, explicit refusal before Commit.

CAPSULE is prepended by the qualified management host; no CLI selects a run.
"""
import sys
import _sha2

_code_open_events=[]
_unknown_code_paths=[]
_code_suffixes=('.py','.pyc','.pyd','.dll','.exe')
_allowed_code={row['path'].replace('/','\\').casefold() for row in CAPSULE['runtime_sources']}
_allowed_code.update(row['path'].replace('/','\\').casefold() for row in CAPSULE['source_records'])
_dynamic_compile=[]
def _source_event(event,args):
    if event=='open' and args and isinstance(args[0],str):
        path=args[0].replace('/','\\')
        if path.casefold().endswith(_code_suffixes):
            if path.casefold() not in _allowed_code:
                _unknown_code_paths.append(path)
                raise RuntimeError('UNLEASED_CODE_OPEN')
            if len(_code_open_events)>=512:raise RuntimeError('SOURCE_OPEN_EVENT_CAP')
            _code_open_events.append(path)
    elif event=='compile' and len(args)>1 and isinstance(args[1],str) and args[1].startswith('<'):
        if len(_dynamic_compile)>=128:raise RuntimeError('DYNAMIC_COMPILE_EVENT_CAP')
        value=args[0]
        if isinstance(value,str):value=value.encode('utf-8')
        _dynamic_compile.append({'filename':args[1],'sha256':_sha2.sha256(value).hexdigest() if isinstance(value,bytes) else None})
sys.addaudithook(_source_event)

from contextlib import ExitStack
import ctypes
from ctypes import wintypes
from hashlib import sha256
import json
import os
from pathlib import Path
import threading
import types
import struct
import time

DIRECTORY=Path(CAPSULE['directory'])
PRIVATE_SDDL=CAPSULE['private_sddl']
def require(value,label):
    if not value:raise ValueError(label)
def exact_module(name,record):
    with Path(record['path']).open('rb',buffering=0) as source:raw=source.read(record['bytes']+1)
    require(len(raw)==record['bytes'] and sha256(raw).hexdigest()==record['sha256'],'DRIVER_MODULE_BYTES')
    module=types.ModuleType(name);module.__file__=record['path'];sys.modules[name]=module
    exec(compile(raw,record['path'],'exec'),module.__dict__)
    return module
records={row['role']:row for row in CAPSULE['source_records']}
sdk=exact_module('_v577_exact_sdk',records['SDK'])
limits=sdk.default_limits()
limits['R2'].update(work_calls=4096,tail_calls=4096,work_read_bytes=8*1024*1024,tail_read_bytes=4*1024*1024)
limits['R3'].update(handles=64,named_bytes=32*1024*1024)
limits['R4'].update(files=24,directories=0)
limits['R6']['write_bytes']=4*1024*1024;limits['R7']['retained_bytes']=4*1024*1024
limits['R8'].update(work_seconds=60,tail_seconds=30)
api=sdk.Win32(sdk.new_budget(limits,shared=CAPSULE['shared_deadline']))
management_ack=sdk.OwnedHandle(api,int(CAPSULE['ack_read_handle']),'inherited_management_adoption_ack')
observer=exact_module('_v577_exact_observer',records['Observer'])
observer_retention=observer.R7ObserverReservation(api.budget.limits['R7']['retained_bytes'])

def record(api,path,value,*,raw=None):
    require(path.parent==DIRECTORY,'DRIVER_RECORD_PATH')
    if raw is None:raw=(json.dumps(value,ensure_ascii=True,indent=2)+'\n').encode('ascii')
    require(type(raw) is bytes and len(raw)<=32768,'DRIVER_RECORD_CAP')
    observer_retention.charge(path,len(raw))
    with api.open(path,0xc0020080,share=1,create=True,sddl=PRIVATE_SDDL) as target:
        initial=api.identity(target,path)
        require(initial['bytes']==0,'DRIVER_CREATE_NEW_EMPTY')
        for at in range(0,len(raw),8192):api.write(target,raw[at:at+8192])
        api.flush(target)
    return {'path':str(path),'identity':initial['identity'],'bytes':len(raw),'sha256':sha256(raw).hexdigest()}

def codec_paths():
    if sys.implementation.cache_tag != "cpython-314":
        raise RuntimeError("COMMAND_CODEC_INTERPRETER")
    encodings = Path(sys.base_prefix) / "Lib" / "encodings"
    return encodings / "utf_16_le.py", encodings / "__pycache__" / "utf_16_le.cpython-314.pyc"

def normalized(path):
    return str(path).replace("/", "\\").casefold()

def check_command_codec(source_window, observed_code_opens):
    """Run beneath the existing source guard and before recording creation intent."""
    source, cache = codec_paths()
    expected = {normalized(source), normalized(cache)}
    selected = [row for row in source_window if normalized(row["path"]) in expected]
    if len(selected) != 2 or {normalized(row["path"]) for row in selected} != expected:
        raise RuntimeError("COMMAND_CODEC_SOURCE_LEASE_MISSING")
    if "encodings.utf_16_le" in sys.modules:
        raise RuntimeError("COMMAND_CODEC_ALREADY_LOADED")
    before = len(observed_code_opens)
    if "A\U0001f642".encode("utf-16-le") != b"A\x00=\xd8B\xde":
        raise RuntimeError("COMMAND_CODEC_ENCODING")
    module = sys.modules.get("encodings.utf_16_le")
    if (module is None or normalized(getattr(module, "__file__", "")) != normalized(source)
            or normalized(getattr(module, "__cached__", "")) != normalized(cache)):
        raise RuntimeError("COMMAND_CODEC_MODULE_ORIGIN")
    opened = observed_code_opens[before:]
    if not opened or any(normalized(path) not in expected for path in opened):
        raise RuntimeError("COMMAND_CODEC_OPEN_WINDOW")
    return {"source": str(source), "cache": str(cache), "observed_code_opens": opened,
            "scope": "guarded code open selection during command encoding"}

def issuer_creation_observation(attempt_intent, reserved_before, reserved_now, process_returned):
    """Classify the pinned SDK counter and original handle separately from intent."""
    delta = reserved_now - reserved_before
    if delta == 0 and not process_returned:
        state = "NATIVE_CREATE_NOT_REACHED"
        native_issued = False
    elif delta == 1 and process_returned:
        state = "SDK_RETURNED_ORIGINAL_PROCESS_HANDLE"
        native_issued = True
    else:
        state = "NATIVE_CREATE_OR_RETURN_UNKNOWN"
        native_issued = None
    return {"creation_intent_recorded": bool(attempt_intent), "sdk_process_reservation_delta": delta,
            "original_process_handle_returned": bool(process_returned), "native_create_issued": native_issued,
            "state": state}


class KnownTerminalFailure(Exception):pass
class CandidateObserver(observer.LiveIssuerObservation):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._reservation_baseline = self.api.budget.snapshot()['process_starts']
        self._intent_checkpoint_completed = False

    def creation_observation(self):
        return issuer_creation_observation(
            self._intent_checkpoint_completed, self._reservation_baseline,
            self.api.budget.snapshot()['process_starts'], self.process is not None)

    def checkpoint(self, name, extra=None):
        facts = self.creation_observation()
        if name == 'CREATE_INTENT':
            facts['record_kind'] = 'DURABLE_INTENT_BEFORE_ANY_NATIVE_CREATE'
        result = super().checkpoint(name, {**(extra or {}), 'creation_observation': facts,
                                           'creation_issued': facts['native_create_issued']})
        if name == 'CREATE_INTENT':
            self._intent_checkpoint_completed = True
        return result
    def start_birth(self):
        # Reuse the exact protected body; this host owns its exception boundary
        # so the SDK tail epoch is selected before any known-resource cleanup.
        try:return observer.LiveIssuerObservation.start_birth.__wrapped__(self)
        except Exception as error:
            self.api.budget.cleanup=True
            facts = self.creation_observation()
            if facts['state'] != 'NATIVE_CREATE_NOT_REACHED' or self.api.budget.retained:
                return self.retain_unknown('start_birth:' + type(error).__name__ + ':' + str(error)[:128])
            raise
    def retain_unknown(self,reason):
        self.api.budget.cleanup=True
        # A failed admission may already have returned a known terminal before
        # birth. Observe the owned originals and streams before classifying it.
        if self.process is not None and self.api.wait(self.process,0,tail=True):
            complete=all(capture.done.wait(tail_seconds(2)) and capture.eof and not capture.issue for capture in self.captures)
            entry_safe=self.entry is None or self.api.wait(self.entry,0,tail=True)
            if complete and entry_safe:
                raw=bytes(self.captures[0].raw)
                try:receipt=json.loads(raw.splitlines()[-1])
                except Exception:receipt={}
                if receipt.get('closed') is True and receipt.get('entry_creates')==0 and receipt.get('entry_resumes')==0:
                    raise KnownTerminalFailure(reason)
        return super().retain_unknown(reason)

def retain(reason):
    try:record(api,DIRECTORY/'observer.unknown.json',{'state':'UNKNOWN_RETAINED_NO_RETRY','reason':reason,
        'formal_native_starts':0,'automatic_retries':0})
    except Exception:pass
    threading.Event().wait()

def tail_seconds(maximum,reserve=5):
    remaining=(api.budget.tail_until_ns-sdk.moment_ns())/1_000_000_000-reserve
    require(remaining>0,'DRIVER_TAIL_FINALIZATION_RESERVE')
    return min(maximum,remaining)

def wait_tail(process,milliseconds):
    allowed=max(1,int(tail_seconds(milliseconds/1000)*1000))
    return api.wait(process,allowed,tail=True)

def close_known(session):
    management_ack.close(tail=True)
    if session.entry is not None:session.entry.close(tail=True)
    if session.thread is not None:session.thread.close(tail=True)
    if session.process is not None:session.process.close(tail=True)
    if session.observer_grant is not None:session.observer_grant.close(tail=True)
    for pipe in reversed(session.pipes):pipe.close(tail=True)
    session.held.close()

def wait_management_ack():
    for _ in range(64):
        available=wintypes.DWORD()
        api.budget.charge('PeekNamedPipe_management_adoption_ack',read=4)
        api.win(api.PeekNamedPipe(management_ack.value,None,0,None,ctypes.byref(available),None),'management ack peek')
        if available.value:
            require(available.value==1 and api.read(management_ack,1)==b'A','MANAGEMENT_ORIGINAL_ADOPTION_ACK')
            management_ack.close(tail=True);return
        time.sleep(0.01)
    raise RuntimeError('MANAGEMENT_ACK_WINDOW_EXPIRED')

def observe_ack_consumed(session):
    raw=wintypes.HANDLE()
    api.budget.charge('DuplicateHandle_CPP_original_control_reader_query')
    api.win(api.DuplicateHandle(session.process.value,session.pipes[0].value,api.GetCurrentProcess(),
        ctypes.byref(raw),0x120089,False,0),'original CPP control reader')
    with sdk.OwnedHandle(api,raw.value,'CPP_control_reader_peek_only') as query:
        for poll in range(64):
            available=wintypes.DWORD()
            api.budget.charge('PeekNamedPipe_CPP_ACK_consumption',read=4)
            api.win(api.PeekNamedPipe(query.value,None,0,None,ctypes.byref(available),None),'ACK consumption peek')
            if not available.value:
                require(not api.wait(session.process,0) and not api.wait(session.entry,0),'ACK_CONSUMPTION_LIVE_ORIGINALS')
                return {'pending_bytes':0,'polls':poll+1,'scope':'read-consumption observation; validation bound later to native issue and control-read trace'}
            time.sleep(0.01)
    raise RuntimeError('CPP_ACK_CONSUMPTION_WINDOW_EXPIRED')

def validate_control_reads(trace_body,ack_raw,refusal_raw):
    row_type=struct.Struct('<HBBIIII4xQQQQ')
    require(row_type.size==56 and len(trace_body)%56==0,'DRIVER_TRACE_ABI')
    reads=[row for row in row_type.iter_unpack(trace_body) if row[0]==6 and row[6]>0]
    require(len(reads)>=2,'DRIVER_CONTROL_READ_TRACE_MISSING')
    expected=[len(ack_raw),len(refusal_raw)]
    require([row[4] for row in reads[-2:]]==expected and [row[6] for row in reads[-2:]]==expected and
            all(row[2]==2 and row[3]==0 and row[7]==1 for row in reads[-2:]),'DRIVER_ACK_AND_REFUSAL_READ_TRACE')
    return {'expected_lengths':expected,'actual_last_read_requests':[row[4] for row in reads[-2:]],
            'actual_last_transfers':[row[6] for row in reads[-2:]]}

def main():
    session=None;result={'schema':'g2-v577-private-birth-refusal/1','state':'UNKNOWN_NO_RETRY',
        'formal_native_starts':0,'automatic_retries':0,'commit_messages':0,'start_messages':0,
        'formal_G4_qualified':False,'scope':'same-build candidate Entry birth/refusal; sources leased before observer creation'}
    try:
        result['host']=sdk.verified_admin(api,job_free=True)
        self_ref=types.SimpleNamespace(value=api.GetCurrentProcess())
        descriptor=api.descriptor(self_ref)
        require(descriptor['owner']=='S-1-5-32-544' and descriptor['protected'],'DRIVER_PRIVATE_HOST')
        result['command_codec_preflight'] = check_command_codec(CAPSULE['runtime_sources'], _code_open_events)
        session=CandidateObserver(sdk,api,record,DIRECTORY,CAPSULE['source_records'],CAPSULE['contract_ref'],
                                  reservation=observer_retention)
        birth=session.start_birth()
        result['entry_birth']=birth;result['issuer_birth']=session.issuer_birth
        result['source_native_birth']=session.native_birth
        # The management host derives its own CPP/Entry queries from the
        # original observer process before acknowledging this ownership offer.
        print(json.dumps({'event':'OWNED_TREE_OFFER','issuer_pid':session.issuer_birth['pid'],
            'issuer_created':str(session.issuer_birth['created']),'issuer_original':str(session.process.value),
            'entry_pid':birth['pid'],'entry_created':str(birth['created']),
            'entry_query':str(session.entry.value)},ensure_ascii=True),flush=True)
        wait_management_ack()
        result['ACK_consumption']=observe_ack_consumed(session)
        record(api,DIRECTORY/'refusal.intent.json',{'state':'NO_COMMIT_CANDIDATE_REFUSAL','entry':birth,
            'entry_resume_allowed':False,'formal_native_starts':0,'automatic_retries':0})
        refusal={'op':'NO_COMMIT_CANDIDATE_REFUSAL'}
        ack_raw=(json.dumps({'op':'ACK_ORIGINAL','pid':birth['pid'],'created':str(birth['created'])},
                           ensure_ascii=True,separators=(',',':'))+'\n').encode('ascii')
        refusal_raw=(json.dumps(refusal,ensure_ascii=True,separators=(',',':'))+'\n').encode('ascii')
        session.send(refusal)
        api.budget.cleanup=True
        session.pipes[1].close(tail=True)
        if not wait_tail(session.process,45000):return retain('ISSUER_TERMINAL_TIMEOUT')
        session.terminal=True
        result['issuer_terminal']=api.terminal_fingerprint(session.process,session.issuer_birth)
        result['issuer_exit']=api.exit_code(session.process)
        try:
            measured=api.peak(session.process)
            result['R5_issuer_observation']={'state':'OBSERVED','peak_working_set':measured['working_set'],
                'peak_pagefile_usage':measured['private_commit'],'scope':'original handle kernel counters; no hard R5 enforcement claim'}
        except OSError as error:
            result['R5_issuer_observation']={'state':'UNKNOWN','winerror':error.winerror}
        require(all(capture.done.wait(tail_seconds(5)) and capture.eof and not capture.issue for capture in session.captures),
                'DRIVER_ISSUER_DUAL_EOF')
        native=json.loads(bytes(session.captures[0].raw).splitlines()[-1])
        result['native']=native
        require(native['state']=='REFUSED_OR_UNQUALIFIED' and native['entry_creates']==1 and
                native['entry_resumes']==0 and native['entry_terminal'] and native['entry_exit']==92 and
                native['closed'] and not native['issue'] and native['trace_exported'] and not native['committed'] and
                not native['post_commit_start_approved'] and result['issuer_exit']==2,'DRIVER_EXPECTED_FIRST_REFUSAL')
        result['entry_terminal']=api.terminal_fingerprint(session.entry,session.entry_birth)
        result['entry_exit']=api.exit_code(session.entry)
        require(result['entry_exit']==92,'DRIVER_ENTRY_ORIGINAL_EXIT')
        for name,capture in zip(('stdout','stderr'),session.captures,strict=True):
            result['issuer_'+name]={**session.archive_raw(DIRECTORY/('observer.issuer.'+name+'.raw'),bytes(capture.raw)),
                                   'EOF':True}
        trace_path=DIRECTORY/'issuer.trace.prefix.bin'
        with api.open(trace_path,0x80020080,share=1) as trace:
            actual=api.identity(trace,trace_path);digest=sha256();left=actual['bytes']
            trace_body=bytearray()
            require(actual['identity']==native['trace_file_id'] and left==native['trace_prefix_rows']*56,'DRIVER_TRACE_ID')
            while left:
                width=min(left,65536);body=api.read(trace,width);require(len(body)==width,'DRIVER_TRACE_SHORT');digest.update(body);trace_body.extend(body);left-=width
            require(not api.read(trace,1) and digest.hexdigest()==native['trace_sha256'],'DRIVER_TRACE_HASH')
            api.source_end_identity(trace,actual)
            result['trace']={**actual,'sha256':digest.hexdigest()}
        result['control_frame_proof']={**validate_control_reads(trace_body,ack_raw,refusal_raw),'native_issue':native['issue'],
            'scope':'exact frozen control flow plus two separate completed control reads; no COMMIT/START'}
        session.recheck_sources()
        close_known(session)
        require(not api.budget.retained and api.budget.live_handles==0,'DRIVER_KNOWN_CLOSE')
        result['state']='PASS_CANDIDATE_PRIVATE_ENTRY_BIRTH_REFUSAL'
        result['Entry_stream_scope']='never-resumed Entry; native issuer does not independently certify Entry EOF in this refusal path'
    except KnownTerminalFailure as error:
        api.budget.cleanup=True
        result['state']='FAIL_ADMISSION_BEFORE_ENTRY'
        result['issue']={'type':type(error).__name__,'message':str(error)[:160]}
        for name,capture in zip(('stdout','stderr'),session.captures,strict=True):
            result['issuer_'+name]={**session.archive_raw(DIRECTORY/('observer.issuer.'+name+'.raw'),bytes(capture.raw)),'EOF':True}
        close_known(session)
    except Exception as error:
        api.budget.cleanup=True
        result['issue']={'type':type(error).__name__,'message':str(error)[:192]}
        if session is not None:
            result['creation_observation'] = session.creation_observation()
        if (session is None or result['creation_observation']['state'] == 'NATIVE_CREATE_NOT_REACHED'):
            if session is not None:close_known(session)
            else:management_ack.close(tail=True)
            if api.budget.retained or api.budget.live_handles:return retain('OBSERVER_PRECREATE_CLOSE_UNKNOWN')
            result['state']='FAIL_OBSERVER_ADMISSION_BEFORE_CPP_CREATION'
        else:return retain('OBSERVER_FIRST_FAILURE:'+type(error).__name__)
    api.budget.cleanup=True
    if session is not None:
        result['creation_observation'] = session.creation_observation()
    else:
        result['creation_observation'] = issuer_creation_observation(False, 0, 0, False)
    result['source_open_events']=_code_open_events
    result['unknown_code_paths']=_unknown_code_paths
    result['dynamic_compile_observations']=_dynamic_compile
    result['source_consumption_scope']='open selection observed after bootstrap; dynamic generated-code and initial interpreter proof remain separate'
    result['boot_named_source_observation']=BOOTSTRAP_FOOTPRINT
    result['meter_snapshot_before_final_record']=api.budget.snapshot()
    result['observer_R7_before_final_record']=observer_retention.snapshot()
    result['final_record_suffix']={'record_file':1,'scope':'SDK writes and close charged after snapshot; independent manager must confirm actual exit/EOF'}
    record(api,DIRECTORY/'observer.result.json',result)
    print(json.dumps({'state':result['state'],'path':str(DIRECTORY/'observer.result.json')},ensure_ascii=True),flush=True)
    return 0 if result['state'].startswith('PASS_') else 2

if __name__=='__main__':
    try:raise SystemExit(main())
    finally:
        if api.budget.retained or api.budget.live_handles:retain('OBSERVER_FINAL_CLOSE_UNKNOWN')
