"""One management-side source epoch and private observer creation.

This is the trusted Windows manager's execution endpoint. The controlled
runtime subject begins at the private observer's suspended creation. Its
source handles and ancestor identities are held before that creation.
"""
from contextlib import ExitStack
import ctypes
from ctypes import wintypes
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
import threading
import types

HERE=Path(__file__).resolve().parent
BASE=Path('D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS')
CODE=Path(r'D:\G2-CC02-FormalHostCode-V1')
SDK=CODE/'cc02_windows_host_1a8397bec67994ad.py'
PYTHON=Path(r'C:\Program Files\Python314\python.exe')
DIRECTORY=INPUTS=INPUT_BYTES=INPUT_SHA=INPUT_ID=None
PRIVATE='O:BAG:BAD:P(A;;FA;;;SY)(A;;FA;;;BA)(A;;RC;;;OW)(A;;FRFX;;;S-1-5-21-3999791725-3004789629-844009965-1001)'
SD_OWNERS=('S-1-5-18','S-1-5-32-544','S-1-5-80-956008885-3418522649-1831038044-1853292631-2271478464')
ROLE_RUN='native-formal-positive-v693'
MANAGER_TRANSPORT_OWNER = "manager_transport"
TRANSPORT_OWNER_FIELDS = ("instances", "work_calls", "tail_calls", "work_read_bytes", "tail_read_bytes", "write_bytes", "starts")

def require(value,label):
    if not value:raise ValueError(label)
def exact(path, size, digest, budget, operation):
    budget.charge(operation, read=size + 1, calls=3)
    with path.open("rb", buffering=0) as source:
        raw = source.read(size + 1)
    require(len(raw) == size and sha256(raw).hexdigest() == digest, "MANAGEMENT_FROZEN_INPUT")
    return raw


sdk=api=plan=None


def load_manager_sdk(transport_budget, transport_sdk):
    global sdk
    require(sdk is None, "POSITIVE_MANAGER_SDK_BOOTSTRAP_ONCE")
    # The already-bound transport SDK owns the clock meter for this process.
    # Keep the current source digest check and distinct R2 owner rows.
    require(type(transport_sdk) is types.ModuleType
            and sys.modules.get(transport_sdk.__name__) is transport_sdk
            and Path(transport_sdk.__file__) == SDK
            and type(transport_budget) is transport_sdk.Budget
            and transport_sdk.Budget.charge.__globals__ is transport_sdk.__dict__
            and transport_sdk.moment_ns.__globals__ is transport_sdk.__dict__,
            "POSITIVE_MANAGER_TRANSPORT_SDK_ORIGINAL")
    exact(SDK, 187148, "1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d",
          transport_budget, "manager_bootstrap_sdk_open_read_close")
    sdk = transport_sdk

NANOSECONDS = 1_000_000_000
ROLE_FIELDS = ('entry', 'root', 'supervisor')


def require_clock(condition, issue):
    if not condition:
        raise ValueError(issue)


def clock_json(value):
    return json.dumps(value, ensure_ascii=True, separators=(',', ':'), allow_nan=False).encode('ascii')


def manager_clock_window(budget, frequency, offsets, sampled_ns):
    require_clock(type(frequency) is int and 0 < frequency <= 2**53, 'MANAGEMENT_QPC_FREQUENCY')
    r8 = budget.limits['R8']
    work_seconds, tail_seconds = r8['work_seconds'], r8['tail_seconds']
    require_clock(all(type(value) is int and value > 0 for value in (work_seconds, tail_seconds)),
                  'MANAGEMENT_R8_BUDGET_DURATIONS')
    origin_ns = budget.work_until_ns - work_seconds * NANOSECONDS
    require_clock(0 < origin_ns <= sampled_ns < budget.work_until_ns and
                  budget.tail_until_ns == budget.work_until_ns + tail_seconds * NANOSECONDS,
                  'MANAGEMENT_R8_ACTIVE_BUDGET')
    ordered = ('supervisor_work_ms', 'supervisor_hard_ms', 'root_work_ms', 'root_hard_ms',
               'entry_work_ms', 'entry_hard_ms', 'issuer_work_ms', 'issuer_hard_ms', 'outer_hard_ms')
    controls={f'{phase}_{name}' for phase in ('commit','approval')
              for name in ('until_ms','poll_cycles','poll_interval_ms')}
    require_clock(type(offsets) is dict and offsets.keys() == set(ordered)|controls and
                  all(type(offsets[key]) is int and 0 < offsets[key] <= 1000*(work_seconds+tail_seconds)
                      for key in ordered), 'MANAGEMENT_R8_APPROVED_OFFSETS_REQUIRED')
    commit=offsets['commit_until_ms']
    approval=offsets['approval_until_ms']
    require_clock(all(type(x) is int for x in (commit,approval))
                  and 0<commit<approval<offsets['entry_work_ms'],'MANAGEMENT_R8_COMMIT_START_ORDER')
    for phase in ('commit','approval'):
        polls=offsets[f'{phase}_poll_cycles']
        interval=offsets[f'{phase}_poll_interval_ms']
        require_clock(type(polls) is int and type(interval) is int and 2<=polls<=128
                      and 1<=interval<=1000,'MANAGEMENT_R8_CONTROL_POLLS')
    absolute = {key: origin_ns + offsets[key]*1_000_000 for key in ordered}
    require_clock(absolute['issuer_work_ms'] <= budget.work_until_ns and
                  absolute['outer_hard_ms'] <= budget.tail_until_ns and
                  absolute['issuer_hard_ms'] < budget.tail_until_ns - 5*NANOSECONDS,
                  'MANAGEMENT_R8_OUTER_BUDGET')

    ticks = {key: ns * frequency // NANOSECONDS for key, ns in absolute.items()}
    epoch = origin_ns * frequency // NANOSECONDS
    boundaries = [epoch, *(ticks[key] for key in ordered)]
    require_clock(all(left < right for left, right in zip(boundaries, boundaries[1:])) and
                  boundaries[-1] < 2**63, 'MANAGEMENT_R8_PHASE_ORDER_OR_TICK_COLLAPSE')
    require_clock(sampled_ns * frequency < ticks['issuer_work_ms'] * NANOSECONDS,
                  'MANAGEMENT_R8_ISSUER_WINDOW_EXPIRED')

    window = {'schema': 'g2-absolute-qpc-window/1', 'frequency_hz': frequency, 'epoch_qpc': epoch,
              'outer_hard_qpc': ticks['outer_hard_ms'], 'issuer_work_qpc': ticks['issuer_work_ms'],
              'issuer_hard_qpc': ticks['issuer_hard_ms']}
    commit_qpc=(origin_ns+commit*1_000_000)*frequency//NANOSECONDS
    approval_qpc=(origin_ns+approval*1_000_000)*frequency//NANOSECONDS
    require_clock(sampled_ns*frequency<commit_qpc*NANOSECONDS
                  and commit_qpc<approval_qpc<ticks['entry_work_ms'],'MANAGEMENT_R8_CONTROL_CUTOFF')
    window.update(commit_until_qpc=commit_qpc,approval_until_qpc=approval_qpc)
    for phase in ('commit','approval'):
        for name in ('poll_cycles','poll_interval_ms'):
            key=f'{phase}_{name}'
            window[key]=offsets[key]
    for role in ROLE_FIELDS:
        window[role] = {'work_until_qpc': ticks[role+'_work_ms'], 'hard_until_qpc': ticks[role+'_hard_ms']}
    return clock_json(window)


def attach_clock_window(document, window_raw):
    require_clock(type(document) is dict and document and 'r8_qpc_window' not in document,
                  'MANAGEMENT_R8_UNIQUE_DOCUMENT_WINDOW')
    require_clock(type(window_raw) is bytes and 0 < len(window_raw) <= 1024,
                  'MANAGEMENT_R8_WINDOW_WIDTH')
    window = json.loads(window_raw)
    require_clock(type(window) is dict and window.get('schema') == 'g2-absolute-qpc-window/1' and
                  clock_json(window) == window_raw, 'MANAGEMENT_R8_CANONICAL_WINDOW')
    return clock_json(document)[:-1] + b',"r8_qpc_window":' + window_raw + b'}\n'


def sample_manager_clock_window(offsets):
    api.budget.charge("manager_clock_win32_load_resolve_query",calls=3,read=8)
    kernel=ctypes.WinDLL(r"C:\Windows\System32\kernel32.dll",use_last_error=True)
    frequency=ctypes.c_int64()
    query=kernel.QueryPerformanceFrequency
    query.argtypes=[ctypes.POINTER(ctypes.c_int64)];query.restype=wintypes.BOOL
    api.win(query(ctypes.byref(frequency)),"manager clock frequency")
    return manager_clock_window(api.budget,frequency.value,offsets,sdk.moment_ns())


class ManagerRetention:
    def __init__(self, maximum, unknown_reserve):
        require(type(maximum) is int and type(unknown_reserve) is int and 0<unknown_reserve<=maximum,
                'MANAGEMENT_R7_UNKNOWN_RESERVE_REQUIRED')
        self.maximum=maximum
        self.unknown_reserve=unknown_reserve
        self.normal=0
        self.unknown=0
        self.claimed=set()
        self.lock=threading.Lock()

    def charge(self,path,width):
        name=path.name.casefold()
        with self.lock:
            require(name not in self.claimed,'MANAGEMENT_R7_PATH_ONCE')
            if name=='management.unknown.json':
                require(width<=self.unknown_reserve,'MANAGEMENT_R7_UNKNOWN_WIDTH')
                self.unknown=width
            else:
                require(self.normal+width<=self.maximum-self.unknown_reserve,'MANAGEMENT_R7_RETENTION_LIMIT')
                self.normal+=width
            self.claimed.add(name)

    def snapshot(self):
        with self.lock:
            return {'ceiling':self.maximum,'normal_reserved':self.normal,
                    'unknown_reserved':self.unknown,'unknown_ceiling':self.unknown_reserve}


# Optional protocol for this pair of sources. Older plans keep independent slots.
ORDERED_TERMINAL_PROFILE = "g2-manager-ordered-terminal-v1"
ORDERED_TERMINAL_CAP = 524288
POST_RESULT_UNKNOWN_CAP = 269


def ordered_terminal_mode(candidate):
    if "r7_manager_terminal_accounting" not in candidate:
        return False
    selector = candidate["r7_manager_terminal_accounting"]
    maximum = candidate.get("r7_manager_unknown_reserve_bytes")
    require(type(selector) is str and selector == ORDERED_TERMINAL_PROFILE,
            "TERMINAL_ACCOUNTING_PROFILE_REQUIRED")
    require(type(maximum) is int and maximum == ORDERED_TERMINAL_CAP,
            "TERMINAL_EARLY_UNKNOWN_CAP")
    return True

class OrderedManagerRetention(ManagerRetention):
    """Reserve a full first terminal file and the complete post-result failure record."""
    def __init__(self, maximum, unknown_reserve):
        super().__init__(maximum, unknown_reserve)
        require(unknown_reserve == ORDERED_TERMINAL_CAP and
                maximum >= ORDERED_TERMINAL_CAP + POST_RESULT_UNKNOWN_CAP,
                'ORDERED_TERMINAL_RETENTION_SIZE')

    def charge(self, path, width):
        require(type(width) is int and width >= 0, 'ORDERED_TERMINAL_WIDTH')
        name = path.name.casefold()
        with self.lock:
            require(name not in self.claimed, 'MANAGEMENT_R7_PATH_ONCE')
            require('management.unknown.json' not in self.claimed, 'ORDERED_AFTER_UNKNOWN')
            result_claimed = 'management.result.json' in self.claimed
            if name == 'management.unknown.json':
                bound = POST_RESULT_UNKNOWN_CAP if result_claimed else self.unknown_reserve
                require(width <= bound, 'MANAGEMENT_R7_UNKNOWN_WIDTH')
                require(self.normal + width <= self.maximum, 'MANAGEMENT_R7_RETENTION_LIMIT')
                self.unknown = width
            else:
                require(not result_claimed, 'ORDERED_AFTER_RESULT')
                if name == 'management.result.json':
                    require(width <= ORDERED_TERMINAL_CAP, 'ORDERED_RESULT_WIDTH')
                    reserve = POST_RESULT_UNKNOWN_CAP
                else:
                    reserve = ORDERED_TERMINAL_CAP + POST_RESULT_UNKNOWN_CAP
                require(self.normal + width <= self.maximum - reserve, 'MANAGEMENT_R7_RETENTION_LIMIT')
                self.normal += width
            # The claim precedes the first file operation. It survives all later exceptions.
            self.claimed.add(name)


def manager_retention_for_plan(candidate, maximum):
    cls = OrderedManagerRetention if ordered_terminal_mode(candidate) else ManagerRetention
    return cls(maximum, candidate.get('r7_manager_unknown_reserve_bytes'))

manager_retention=None


def persist_manager_file(path,raw,*,report_identity=False):
    require(path.parent==DIRECTORY and manager_retention is not None,'MANAGEMENT_R7_BOUND_DIRECTORY_REQUIRED')
    manager_retention.charge(path,len(raw))
    identity=None
    with api.open(path,0xc0020080,create=True,sddl=PRIVATE,share=1) as target:
        if report_identity:
            identity=api.identity(target,path)
            require(identity['bytes']==0,'MANAGEMENT_CREATE_NEW')
        for at in range(0,len(raw),8192):
            api.write(target,raw[at:at+8192])
        api.flush(target)
    return identity


def record(path,value,*,window_raw=None):
    raw=(json.dumps(value,ensure_ascii=True,indent=2)+'\n').encode('ascii')
    if window_raw is not None:raw=attach_clock_window(value,window_raw)
    require(len(raw)<=512*1024,'MANAGEMENT_RECORD_CAP')
    identity=persist_manager_file(path,raw,report_identity=True)
    return {'path':str(path),'identity':identity['identity'],'bytes':len(raw),'sha256':sha256(raw).hexdigest()}

SOURCE_READ_CHUNK = 65536


def pin_source(stack,ref,*,require_unique_link=False,keep_body=False):
    path=Path(ref['path']);handle=stack.enter_context(api.open(path,0x80020080,share=1))
    before=api.identity(handle,path,require_unique_link=require_unique_link)
    require(before['identity']==ref['identity'] and before['bytes']==ref['bytes'],'MANAGEMENT_SOURCE_ID')
    require(not keep_body or 0 < before['bytes'] <= SOURCE_READ_CHUNK, 'MANAGEMENT_OBSERVER_BODY_WIDTH')
    digest=sha256();left=before['bytes']
    while left:
        count=min(left,SOURCE_READ_CHUNK);body=api.read(handle,count)
        require(len(body)==count,'MANAGEMENT_SOURCE_SHORT');digest.update(body);left-=count
    require(not api.read(handle,1) and digest.hexdigest()==ref['sha256'],'MANAGEMENT_SOURCE_SHA')
    api.source_end_identity(handle,before)
    return handle, before, body if keep_body else None

def recheck(sources,parents):
    for handle,row in sources:api.source_end_identity(handle,row)
    for handle,path,before in parents:
        after=api.identity(handle,path,directory=True)
        require(after['identity']==before['identity'],'MANAGEMENT_PARENT_CHANGED')

"""Manager-side source custody functions embedded in the derived manager."""


def codec_authority(plan):
    runtime = plan['runtime_sources']
    names = [os.path.normcase(row['path']) for row in runtime]
    require(len(names) == len(set(names)) == plan['runtime_source_count'], 'MANAGEMENT_SOURCE_SET_SHAPE')
    encodings = PYTHON.parent / 'Lib' / 'encodings'
    expected = {os.path.normcase(str(encodings / 'utf_16_le.py')),
                os.path.normcase(str(encodings / '__pycache__' / 'utf_16_le.cpython-314.pyc'))}
    guards = {os.path.normcase(row['path']): row for row in plan['command_codec_objects']}
    require(len(plan['command_codec_objects']) == len(guards) == 2 and set(guards) == expected,
            'MANAGEMENT_CODEC_AUTHORITY_SET')
    by_path = dict(zip(names, runtime, strict=True))
    for path, authority in guards.items():
        source = by_path.get(path)
        require(source is not None and all(source[key] == authority[key] for key in ('identity', 'bytes', 'sha256')),
                'MANAGEMENT_CODEC_RUNTIME_JOIN')
        require(authority['owner'] in SD_OWNERS and not authority['ordinary_maximum'] & 0xD0156,
                'MANAGEMENT_CODEC_EXPECTED_AUTHORITY')
    for row in plan['protected_role_objects']:
        path = os.path.normcase(row['path'])
        source = by_path.get(path)
        require(source is not None and path not in guards and
                all(source[key] == row[key] for key in ('identity', 'bytes', 'sha256')) and
                row['owner'] in SD_OWNERS and not row['ordinary_maximum'] & 0xD0156,
                'MANAGEMENT_PROTECTED_ROLE_RUNTIME_JOIN')
        guards[path] = row
    require(len(guards) == 8, 'MANAGEMENT_ROLE_AUTHORITY_SET')
    return guards


def require_codec_descriptor(handle, expected, ordinary):
    descriptor = api.descriptor(handle)
    maximum = api.allowed_mask(descriptor['raw'], ordinary)
    require(descriptor['sha256'] == expected['descriptor_sha256'] and descriptor['owner'] == expected['owner']
            and maximum == expected['ordinary_maximum'] and not maximum & 0xD0156,
            'MANAGEMENT_CODEC_ACTUAL_AUTHORITY')


def pin_runtime_sources(held, ordinary, plan, observer):
    codec_guards = codec_authority(plan)
    observer_path = os.path.normcase(observer['path'])
    observer_guard = codec_guards.get(observer_path)
    require(observer_guard is not None and observer_guard.get('role') == 'Observer'
            and all(observer_guard[key] == observer[key] for key in ('identity', 'bytes', 'sha256')),
            'MANAGEMENT_OBSERVER_RUNTIME_BINDING')
    observer_body = None
    source_rows = []
    parents = {}
    codec_rows = []
    for parent in DIRECTORY.parents:
        canonical = os.path.normcase(str(parent))
        handle = held.enter_context(api.open(parent, 0x120081, directory=True, share=3))
        parents[canonical] = (handle, parent, api.identity(handle, parent, directory=True))
    for source in plan['runtime_sources']:
        path = Path(source['path'])
        canonical = os.path.normcase(str(path))
        codec = codec_guards.get(canonical)
        is_observer = canonical == observer_path
        handle, identity, body = pin_source(
            held, source, require_unique_link=codec is not None, keep_body=is_observer)
        source_rows.append((handle, identity))
        if codec is not None:
            require_codec_descriptor(handle, codec, ordinary)
            codec_rows.append((handle, codec))
        if is_observer:
            observer_body = body
        for parent in path.parents:
            canonical = os.path.normcase(str(parent))
            if canonical in parents:
                continue
            parent_handle = held.enter_context(api.open(parent, 0x120081, directory=True, share=3))
            parents[canonical] = (parent_handle, parent, api.identity(parent_handle, parent, directory=True))
            descriptor = api.descriptor(parent_handle)
            maximum = api.allowed_mask(descriptor['raw'], ordinary)
            if canonical.startswith(('c:\\windows', 'c:\\program files', 'd:\\g2-cc02-formalhostcode-v1')):
                require(descriptor['owner'] in SD_OWNERS and not maximum & 0xD0156,
                        'MANAGEMENT_RUNTIME_DIRECTORY_AUTHORITY')
    require(len(source_rows) == plan['runtime_source_count'] and len(codec_rows) == 8, 'MANAGEMENT_FULL_SOURCE_SET')
    require(observer_body is not None, 'MANAGEMENT_OBSERVER_BODY_MISSING')
    return source_rows, list(parents.values()), codec_rows, observer_body


def recheck_runtime_sources(source_rows, parent_rows, codec_rows, ordinary):
    recheck(source_rows, parent_rows)
    for handle, authority in codec_rows:
        require_codec_descriptor(handle, authority, ordinary)


def duplicate_query(original,remote,label):
    raw=wintypes.HANDLE()
    api.budget.charge('DuplicateHandle_'+label)
    api.win(api.DuplicateHandle(original.value,int(remote),api.GetCurrentProcess(),ctypes.byref(raw),0x101000,False,0),label)
    return sdk.OwnedHandle(api,raw.value,label)

def retained_report(reason,extra=None):
    archive=None
    try:
        saved=record(DIRECTORY/'management.unknown.json',{'state':'UNKNOWN_RETAINED_NO_RETRY','reason':reason,
            'extra':extra,'formal_native_starts':None if extra is None else extra.get('formal_native_starts'),'automatic_retries':0})
        # This token covers the returned record call only. Check the original independently.
        archive={'record_returned':True,'identity':saved['identity'],'bytes':saved['bytes'],
                 'sha256':saved['sha256'],'meter_after_record':api.budget.snapshot()}
    except Exception:pass
    try:
        line=json.dumps({'state':'UNKNOWN_RETAINED_NO_RETRY','reason':reason,'archive':archive},ensure_ascii=True,separators=(',',':'))
        if len(line)+2<=1024:print(line,flush=True)
        else:print(json.dumps({'state':'UNKNOWN_RETAINED_NO_RETRY','reason':'NOTICE_WIDTH','archive':None}),flush=True)
    except Exception:pass
    threading.Event().wait()

def remaining_seconds(maximum,tail=False,reserve=5):
    until=api.budget.tail_until_ns if tail else api.budget.work_until_ns
    remaining=(until-sdk.moment_ns())/1_000_000_000-reserve
    require(remaining>0,'MANAGEMENT_FINALIZATION_TIME_RESERVE')
    return min(maximum,remaining)

ERROR_BROKEN_PIPE = 109
ERROR_IO_PENDING = 997


class OverlappedPacket(ctypes.Structure):
    _fields_ = [
        ("internal", ctypes.c_size_t), ("internal_high", ctypes.c_size_t),
        ("offset", wintypes.DWORD), ("offset_high", wintypes.DWORD),
        ("event", wintypes.HANDLE),
    ]


class OverlappedByteReader:
    def __init__(self, sdk, api, pipe, kernel):
        self.sdk, self.api, self.pipe, self.kernel = sdk, api, pipe, kernel
        self.first_cutoff = self.late = self.late_error = self.unarchived = None
        self.work_fence = None
        self.pending = None
        api.budget.charge("CreateEventW_capture", tail=True)
        handle = kernel.CreateEventW(None, True, False, None)
        api.win(handle not in (None, 0), "capture completion event")
        self.event = sdk.OwnedHandle(api, handle, "capture_completion_event")

    def read(self, pipe, maximum, *, tail=True):
        self.sdk.need(pipe is self.pipe and self.pending is None and not self.event.closed
                      and type(maximum) is int and 0 < maximum <= 512, "CAPTURE_OVERLAPPED_READ_SCOPE")
        api = self.api
        # A new overlapped ReadFile resets this completed event.
        packet = OverlappedPacket()
        packet.event = self.event.value
        buffer = ctypes.create_string_buffer(maximum)
        api.budget.charge("ReadFile_capture_overlapped", read=maximum, tail=tail)
        self.pending = (packet, buffer)
        try:
            ok = api.ReadFile(pipe.value, buffer, maximum, None, ctypes.byref(packet))
            error = 0 if ok else ctypes.get_last_error()
            primary = self.work_fence is not None and self.first_cutoff is None
            actual = wintypes.DWORD()
            if error == ERROR_IO_PENDING and primary:
                ok, error = self.timed_original(packet, actual, tail)
            elif error != ERROR_BROKEN_PIPE:
                if not ok and error != ERROR_IO_PENDING:
                    raise ctypes.WinError(error, "capture ReadFile")
                if error == ERROR_IO_PENDING:
                    self.wait(tail=tail)
                api.budget.charge("GetOverlappedResult_capture", read=4, tail=tail)
                ok = self.kernel.GetOverlappedResult(pipe.value, ctypes.byref(packet), ctypes.byref(actual), False)
                error = 0 if ok else ctypes.get_last_error()
            if not ok and error != ERROR_BROKEN_PIPE:
                raise ctypes.WinError(error, "capture overlapped result")
            if primary:
                now = self.sdk.moment_ns()
                if now >= self.work_fence:
                    self.note_cutoff(now, (bool(ok),error,actual.value))
            if error == ERROR_BROKEN_PIPE:
                self.pending = None
                return b""
            self.pending = None
            self.sdk.need(0 < actual.value <= maximum, "CAPTURE_OVERLAPPED_RETURN_WIDTH")
            return bytes(buffer.raw[:actual.value])
        except BaseException:
            if self.pending is not None:
                api.budget.retained.append(self)
            raise

    def note_cutoff(self, now, completed):
        self.first_cutoff = dict(packet=self.pending[0],buffer=self.pending[1],
            pipe=self.pipe,event=self.event,thread=threading.get_native_id(),
            deadline_ns=self.work_fence,observed_ns=now,completed=completed)
        raise self.sdk.HostUnknown("CAPTURE_OVERLAPPED_DEADLINE")

    def timed_original(self, packet, width, tail):
        # A timeout leaves the same I/O in flight. A success has already consumed its result.
        while True:
            now = self.sdk.moment_ns()
            remaining = self.work_fence - now
            if remaining <= 0:
                self.note_cutoff(now,None)
            ms = min(0xFFFFFFFE,max(1,remaining // 1_000_000))
            self.api.budget.charge("GetOverlappedResultEx_capture",read=4,tail=tail)
            ok = self.kernel.GetOverlappedResultEx(self.pipe.value,ctypes.byref(packet),
                                                   ctypes.byref(width),ms,False)
            code = 0 if ok else ctypes.get_last_error()
            if not ok and code == self.sdk.WAIT_TIMEOUT:
                width.value = 0
                continue
            return ok,code

    def wait(self, *, tail):
        api = self.api
        effective_tail = tail or api.budget.cleanup
        limit = api.budget.tail_until_ns if effective_tail else api.budget.work_until_ns
        while True:
            remaining = limit - self.sdk.moment_ns()
            if remaining <= 0:
                raise self.sdk.HostUnknown("CAPTURE_OVERLAPPED_DEADLINE")
            milliseconds = min(1000, max(1, remaining // 1_000_000))
            api.budget.charge("WaitForSingleObject_capture_event", tail=tail)
            status = api.WaitForSingleObject(self.event.value, milliseconds)
            if status == 0:
                return
            self.sdk.need(status == self.sdk.WAIT_TIMEOUT, "CAPTURE_OVERLAPPED_WAIT_STATUS")

    def close(self):
        self.sdk.need(self.pending is None, "CAPTURE_OVERLAPPED_STILL_PENDING")
        self.event.close(tail=True)


def bind_manager_capture_kernel(api):
    bindings = {
        "CreateNamedPipeW": (wintypes.HANDLE, (wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD,
                            wintypes.DWORD, wintypes.DWORD, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p)),
        "CreateEventW": (wintypes.HANDLE, (ctypes.c_void_p, wintypes.BOOL, wintypes.BOOL, wintypes.LPCWSTR)),
        "ConnectNamedPipe": (wintypes.BOOL, (wintypes.HANDLE, ctypes.POINTER(OverlappedPacket))),
        "GetOverlappedResultEx": (wintypes.BOOL, (wintypes.HANDLE, ctypes.POINTER(OverlappedPacket),
                                  ctypes.POINTER(wintypes.DWORD), wintypes.DWORD, wintypes.BOOL)),
        "GetOverlappedResult": (wintypes.BOOL, (wintypes.HANDLE, ctypes.POINTER(OverlappedPacket),
                                ctypes.POINTER(wintypes.DWORD), wintypes.BOOL)),
    }
    api.budget.charge("capture_kernel_load_and_resolve", calls=1+len(bindings))
    kernel = ctypes.WinDLL(r"C:\Windows\System32\kernel32.dll", use_last_error=True)
    for name, (result, arguments) in bindings.items():
        function = getattr(kernel, name)
        function.restype, function.argtypes = result, arguments
    return kernel


def open_manager_capture_pair(sdk, api, kernel, pipes, descriptor_text):
    name = r"\\.\pipe\g2-native-manager-capture-" + os.urandom(16).hex()
    descriptor = ctypes.c_void_p()
    api.budget.charge("capture_pipe_descriptor_decode_and_release", calls=2)
    api.win(api.ConvertStringSecurityDescriptorToSecurityDescriptorW(
        descriptor_text, 1, ctypes.byref(descriptor), None), "capture pipe security descriptor")
    attributes = sdk.SecurityAttributes(ctypes.sizeof(sdk.SecurityAttributes), descriptor, False)
    try:
        api.budget.charge("CreateNamedPipeW_exclusive_local_capture")
        value = kernel.CreateNamedPipeW(name, 0x40080001, 8, 1, 0, 4096, 0, ctypes.byref(attributes))
        api.win(value not in (None, sdk.INVALID_HANDLE), "capture first local pipe instance")
        reader = sdk.OwnedHandle(api, value, "manager_capture_reader")
        pipes.append(reader)
    finally:
        api.LocalFree(descriptor)
    api.budget.charge("CreateFileW_capture_local_writer")
    value = api.CreateFileW(name, 0x40000000, 0, None, 3, 0, None)
    api.win(value not in (None, sdk.INVALID_HANDLE), "capture local writer")
    writer = sdk.OwnedHandle(api, value, "manager_capture_writer")
    pipes.append(writer)
    capture = OverlappedByteReader(sdk, api, reader, kernel)
    pipes.append(capture.event)
    connect = OverlappedPacket()
    connect.event = capture.event.value
    api.budget.charge("ConnectNamedPipe_capture_existing_client")
    ok = kernel.ConnectNamedPipe(reader.value, ctypes.byref(connect))
    status = 0 if ok else ctypes.get_last_error()
    if status == ERROR_IO_PENDING:
        capture.pending = (connect, None)
        api.budget.retained.append(capture)
        raise sdk.HostUnknown("MANAGEMENT_CAPTURE_CONNECT_PENDING")
    require(status in (0, 535), "MANAGEMENT_CAPTURE_CONNECT_STATUS")
    peer = wintypes.DWORD()
    api.budget.charge("GetNamedPipeClientProcessId_capture_local_writer", read=4)
    api.win(api.GetNamedPipeClientProcessId(reader.value, ctypes.byref(peer)), "capture original local peer")
    require(peer.value == os.getpid(), "MANAGEMENT_CAPTURE_LOCAL_PEER")
    api.inherited(writer)
    return capture, writer


def require_manager_capture_protection(sdk, api, pipe, ordinary):
    # A successful GetKernelObjectSecurity can leave the size output zero.
    needed = wintypes.DWORD()
    api.budget.charge("capture_descriptor_required_size", read=4)
    sized = api.GetKernelObjectSecurity(pipe.value, 7, None, 0, ctypes.byref(needed))
    require(not sized and ctypes.get_last_error()==122 and 20 <= needed.value <= 4096,
            "MANAGEMENT_CAPTURE_DESCRIPTOR_SIZE")
    raw = ctypes.create_string_buffer(needed.value)
    used = wintypes.DWORD()
    api.budget.charge("capture_descriptor_body", read=needed.value+4)
    api.win(api.GetKernelObjectSecurity(pipe.value, 7, raw, needed.value, ctypes.byref(used)), "capture descriptor body")
    owner = ctypes.c_void_p()
    defaulted = wintypes.BOOL()
    control, revision = wintypes.WORD(), wintypes.DWORD()
    api.budget.charge("capture_descriptor_owner_and_control", calls=4, read=6)
    api.win(api.GetSecurityDescriptorOwner(raw, ctypes.byref(owner), ctypes.byref(defaulted)), "capture descriptor owner")
    api.win(api.GetSecurityDescriptorControl(raw, ctypes.byref(control), ctypes.byref(revision)), "capture descriptor control")
    require(api.sid_text(owner) == "S-1-5-32-544" and control.value & 0x1000,
            "MANAGEMENT_CAPTURE_DESCRIPTOR_AUTHORITY")
    ordinary_mask = api.allowed_mask(raw.raw, ordinary)
    require(not ordinary_mask & 0xD0156, "MANAGEMENT_CAPTURE_ORDINARY_WRITE")


def settle_manager_pending_read(capture, adapter):
    """One original read, followed by ordinary tail reads. Never deliver late events."""
    api, sdk = adapter.api, adapter.sdk
    first = adapter.first_cutoff
    require(first is not None and adapter.pending is not None and capture.issue is not None,
            'CAPTURE_FIRST_CUTOFF_REQUIRED')
    require(adapter.late is None, 'CAPTURE_SETTLEMENT_SPENT')
    packet, buffer = adapter.pending
    require(first['packet'] is packet and first['buffer'] is buffer and first['pipe'] is adapter.pipe
            and first['event'] is adapter.event and packet.event == adapter.event.value
            and threading.get_native_id() == first['thread'] and capture.handle is adapter.pipe
            and sum(x is adapter for x in api.budget.retained) == 1, 'CAPTURE_ORIGINAL_READ_REQUIRED')
    require(not adapter.pipe.closed and not adapter.event.closed, 'CAPTURE_ORIGINAL_LANE_CLOSED')
    adapter.late = {'state':'UNKNOWN_NO_RETRY','first_issue':dict(capture.issue),
        'work_cutoff_ns':first['deadline_ns'],'observed_ns':first['observed_ns'],
        'issuing_thread':first['thread'],'prefix_bytes':len(capture.raw),
        'prefix_sha256':sha256(capture.raw).hexdigest(),'original_requested':len(buffer),
        'original_returned':None,'subsequent_reads':0,'EOF':False}
    row = adapter.late
    # Never reset the absolute budget. Only the already pending operation is queried.
    width = wintypes.DWORD()
    if first['completed'] is not None:
        ok, code, width.value = first['completed']
        row['result_source']='SAVED_COMPLETION'
    else:
        adapter.wait(tail=True)
        api.budget.charge('late_GetOverlappedResult_same_read',read=4,tail=True)
        ok = adapter.kernel.GetOverlappedResult(adapter.pipe.value, ctypes.byref(packet), ctypes.byref(width), False)
        code = 0 if ok else ctypes.get_last_error()
        row['result_source']='ORIGINAL_STILL_PENDING'
    require((ok and 0 < width.value <= len(buffer)) or
            (not ok and code == ERROR_BROKEN_PIPE and width.value == 0), 'CAPTURE_LATE_RESULT_UNCONFIRMED')
    body = bytes(buffer.raw[:width.value])
    row.update(original_returned=width.value,original_sha256=sha256(body).hexdigest(),
               result_ns=sdk.moment_ns())
    require(row['result_ns'] < api.budget.tail_until_ns,'CAPTURE_LATE_RESULT_DEADLINE')
    adapter.pending = None
    api.budget.retained.remove(adapter)
    while body:
        if len(capture.raw)+len(body)>capture.cap:
            adapter.unarchived = body
            raise ValueError('CAPTURE_LATE_RAW_LIMIT')
        capture.raw.extend(body)
        # Probe at most one byte beyond remaining room to distinguish EOF from overflow.
        request = min(512,capture.cap-len(capture.raw)+1)
        body = adapter.read(adapter.pipe,request,tail=True)
        row['subsequent_reads'] += 1
    end = sdk.moment_ns()
    require(end < api.budget.tail_until_ns,'CAPTURE_LATE_EOF_DEADLINE')
    row.update(EOF=True,completed_ns=end,bytes=len(capture.raw),sha256=sha256(capture.raw).hexdigest())


def drain_manager_capture_in_custody(capture, adapter):
    try:
        capture.drain()
        if adapter.first_cutoff is not None:
            settle_manager_pending_read(capture,adapter)
    except BaseException as error:
        adapter.late_error = type(error).__name__[:64]
    finally:
        # Keep the issuing thread alive if an operation is genuinely unresolved.
        if adapter.pending is not None:
            threading.Event().wait()


def archive_manager_failure_lanes(result,captures,adapters):
    """Failure-only archive. Leave the original error and every admission gate intact."""
    if len(captures)!=2 or len(adapters)!=2:
        return
    result['failure_capture']={'state':'UNKNOWN_NO_RETRY','lanes':{}}
    lanes=result['failure_capture']['lanes']
    for label,capture,adapter in zip(('stdout','stderr'),captures,adapters,strict=True):
        item={'state':'UNKNOWN_NO_RETRY','EOF':False}
        lanes[label]=item
        try:
            require(capture.thread.ident is not None,'CAPTURE_NOT_STARTED')
            # Divide only the time left before the existing five-second finalization reserve.
            left=remaining_seconds(150,tail=True)
            capture.thread.join(timeout=left/(2 if label=='stdout' else 1))
            require(not capture.thread.is_alive() and capture.done.is_set() and adapter.pending is None,
                    'CAPTURE_OWNER_RETAINED')
            require(capture.handle is adapter.pipe and adapter.late_error is None,'CAPTURE_LATE_INCOMPLETE')
            if adapter.first_cutoff is not None:
                require(adapter.late is not None and adapter.late['EOF'] and capture.issue is not None,
                        'CAPTURE_LATE_EOF_UNCONFIRMED')
                item['late']=dict(adapter.late)
            else:
                require(capture.eof,'CAPTURE_EOF_UNCONFIRMED')
            body=bytes(capture.raw)
            require(len(body)<=capture.cap,'CAPTURE_ARCHIVE_LIMIT')
            path=DIRECTORY/('management.observer.'+label+'.raw')
            # A prior completed or unconfirmed write must never be reissued.
            require(path.name.casefold() not in manager_retention.claimed,'CAPTURE_FILE_ALREADY_CLAIMED')
            original=persist_manager_file(path,body,report_identity=True)
            item.update(path=str(path),identity=original['identity'],bytes=len(body),sha256=sha256(body).hexdigest(),
                        EOF=True,archive_return_ns=sdk.moment_ns())
        except Exception as error:
            item['issue']=type(error).__name__[:64]


def close_manager_pipes(pipes, captures):
    require(all(capture.pending is None for capture in captures), "MANAGEMENT_CAPTURE_OPERATION_RETAINED")
    for handle in reversed(pipes):
        handle.close(tail=True)


def wait_tail(process,milliseconds):
    allowed=max(1,int(remaining_seconds(milliseconds/1000,tail=True)*1000))
    return api.wait(process,allowed,tail=True)

BOOT_RECIPE_LOADER='def valid_authority_endpoint(name):\n    prefix = r"\\\\.\\pipe\\g2-native-authority-v670-"\n    return (type(name) is str and name.startswith(prefix) and len(name) == len(prefix) + 32\n            and all(character in "0123456789abcdef" for character in name[len(prefix):]))\n\n\nimport sys\n\nboot_code_opens=[]\nboot_dll_requests=[]\nboot_audit_active=True\nboot_code_suffixes=(\'.py\',\'.pyc\',\'.pyd\',\'.dll\',\'.exe\')\n\n\ndef collect_bootstrap_source(event,args):\n    if not boot_audit_active or not args or not isinstance(args[0],str):\n        return\n    path=args[0]\n    if event==\'ctypes.dlopen\':\n        destination=boot_dll_requests\n    elif event==\'open\' and path.casefold().endswith(boot_code_suffixes):\n        destination=boot_code_opens\n    else:\n        return\n    if len(path)>1023 or len(destination)>=256:\n        raise ValueError(\'BOOT_RECIPE_SOURCE_AUDIT_CAP\')\n    destination.append(path)\n\n\nsys.addaudithook(collect_bootstrap_source)\n\n\nimport ctypes\nimport json\nimport msvcrt\nimport os\nimport sys\nfrom _sha2 import sha256\nfrom contextlib import ExitStack\n\n\ndef require_boot(condition,label):\n    if not condition:\n        raise ValueError(label)\n\n\n_boot_kernel=None\n_boot_file_info=None\n\n\ndef boot_kernel_library():\n    global _boot_kernel\n    if _boot_kernel is None:\n        _boot_kernel=ctypes.WinDLL(r\'C:\\Windows\\System32\\kernel32.dll\',use_last_error=True)\n    return _boot_kernel\n\n\ndef boot_file_id_function():\n    global _boot_file_info\n    if _boot_file_info is None:\n        _boot_file_info=boot_kernel_library().GetFileInformationByHandleEx\n        _boot_file_info.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_void_p,ctypes.c_uint32]\n        _boot_file_info.restype=ctypes.c_int\n    return _boot_file_info\n\n\ndef source_file_id(stream):\n    query=boot_file_id_function()\n    data=(ctypes.c_ubyte*24)()\n    h=msvcrt.get_osfhandle(stream.fileno())\n    require_boot(query(h,18,ctypes.byref(data),24),\'BOOT_RECIPE_FILE_ID_QUERY\')\n    raw=bytes(data)\n    return f\'{int.from_bytes(raw[:8],"little"):016x}\'+raw[8:].hex()\n\n\ndef original_bytes(stream,record):\n    before=source_file_id(stream)\n    require_boot(before==record[\'identity\'],\'BOOT_RECIPE_ORIGINAL_FILE_ID\')\n    size=record[\'bytes\']\n    require_boot(type(size) is int and 0<size<=131072,\'BOOT_RECIPE_SOURCE_WIDTH\')\n    raw=stream.read(size+1)\n    require_boot(len(raw)==size and sha256(raw).hexdigest()==record[\'sha256\'],\'BOOT_RECIPE_SOURCE_DIGEST\')\n    require_boot(source_file_id(stream)==before,\'BOOT_RECIPE_SOURCE_ID_CHANGED\')\n    return raw\n\n\ndef identify_bootstrap_dll(path,approved_paths,mapped_leaf_counts):\n    normalized=os.path.normcase(os.path.normpath(path))\n    if os.path.isabs(path):\n        return normalized in approved_paths\n    if not path or os.path.basename(normalized)!=normalized:\n        return False\n    if not os.path.splitext(normalized)[1]:\n        normalized+=\'.dll\'\n    return mapped_leaf_counts.get(normalized)==1\n\n\ndef bind_boot_image_backings(module_handles,images,plan,ntdll):\n    library=boot_kernel_library()\n    HANDLE=ctypes.c_void_p\n    DWORD=ctypes.c_uint32\n    pointer=ctypes.c_void_p\n\n    def function(module,name,result,*arguments):\n        value=getattr(module,name)\n        value.restype,value.argtypes=result,arguments\n        return value\n\n    open_file=function(library,\'CreateFileW\',HANDLE,ctypes.c_wchar_p,DWORD,DWORD,pointer,DWORD,DWORD,HANDLE)\n    make_map=function(library,\'CreateFileMappingW\',HANDLE,HANDLE,pointer,DWORD,DWORD,DWORD,ctypes.c_wchar_p)\n    view_file=function(library,\'MapViewOfFile\',pointer,HANDLE,DWORD,DWORD,DWORD,ctypes.c_size_t)\n    compare=function(ntdll,\'NtAreMappedFilesTheSame\',ctypes.c_long,pointer,pointer)\n    unmap=function(library,\'UnmapViewOfFile\',ctypes.c_int,pointer)\n    close=function(library,\'CloseHandle\',ctypes.c_int,HANDLE)\n    query=boot_file_id_function()\n    counts={}\n    requests=0\n    peak_objects=0\n\n    def call(api,*args,read=0):\n        nonlocal requests\n        counts[api.__name__]=counts.get(api.__name__,0)+1\n        requests+=read\n        return api(*args)\n\n    def facts(handle):\n        file_info,std=(ctypes.c_ubyte*24)(),(ctypes.c_ubyte*24)()\n        require_boot(call(query,handle,18,ctypes.byref(file_info),24,read=24),\'BOOT_MAPPED_FILE_ID\')\n        require_boot(call(query,handle,1,ctypes.byref(std),24,read=24),\'BOOT_MAPPED_FILE_STANDARD\')\n        identity=bytes(file_info)\n        shape=bytes(std)\n        links=int.from_bytes(shape[16:20],\'little\')\n        require_boot(links>0 and not any(shape[20:22]),\'BOOT_MAPPED_FILE_SHAPE\')\n        return (f\'{int.from_bytes(identity[:8],"little"):016x}\'+identity[8:].hex(),\n                int.from_bytes(shape[8:16],\'little\',signed=True))\n\n    catalogue={os.path.normcase(os.path.normpath(row[\'path\'])):row for row in plan[\'runtime_sources\']}\n    rows=[]\n    for base,path in zip(module_handles,images,strict=True):\n        known=catalogue[os.path.normcase(os.path.normpath(path))]\n        original=call(open_file,path,0x80020080,1,None,3,0x00200000,None)\n        require_boot(original and original!=ctypes.c_void_p(-1).value,\'BOOT_MAPPED_ORIGINAL_OPEN:\'+path)\n        peak_objects=max(peak_objects,1)\n        try:\n            before=facts(original)\n            require_boot(before==(known[\'identity\'],known[\'bytes\']) and before[1]>0,\n                         \'BOOT_MAPPED_CATALOGUE_FILE_ID_OR_LENGTH:\'+path)\n            section=call(make_map,original,None,2,0,0,None)\n            require_boot(section,\'BOOT_MAPPED_SECTION:\'+path)\n            peak_objects=max(peak_objects,2)\n            try:\n                width=min(4096,before[1])\n                window=call(view_file,section,4,0,0,width)\n                require_boot(window,\'BOOT_MAPPED_READ_WINDOW:\'+path)\n                try:\n                    status=call(compare,base,window)\n                    require_boot(status==0,\'BOOT_MAPPED_BACKING_UNCONFIRMED:\'+path+\':\'+str(status))\n                finally:\n                    require_boot(call(unmap,window),\'BOOT_MAPPED_UNMAP_UNCONFIRMED:\'+path)\n            finally:\n                require_boot(call(close,section),\'BOOT_MAPPED_SECTION_CLOSE_UNCONFIRMED:\'+path)\n            require_boot(facts(original)==before,\'BOOT_MAPPED_ORIGINAL_CHANGED:\'+path)\n        finally:\n            require_boot(call(close,original),\'BOOT_MAPPED_FILE_CLOSE_UNCONFIRMED:\'+path)\n        rows.append({\'path\':path,\'identity\':before[0],\'bytes\':before[1],\'same_ntstatus\':status,\n                     \'mapped_window_bytes\':width,\'file_and_section_closed\':True})\n    return {\'objects\':rows,\'selected_native_calls\':sum(counts.values()),\'api_calls\':counts,\n            \'metadata_requested_bytes\':requests,\'peak_query_and_section_handles\':peak_objects,\n            \'scope\':\'Live image and checked data view refer to the same observed backing object.\'}\n\n\ndef verify_bootstrap_sources(plan):\n    global boot_audit_active\n    stack=boot_kernel_library()\n    ntdll=ctypes.WinDLL(r\'C:\\Windows\\System32\\ntdll.dll\',use_last_error=True)\n    DWORD=ctypes.c_uint32\n    HANDLE=ctypes.c_void_p\n    current=stack.GetCurrentProcess\n    current.argtypes=[]\n    current.restype=HANDLE\n    enum=stack.K32EnumProcessModulesEx\n    enum.argtypes=[HANDLE,ctypes.POINTER(HANDLE),DWORD,ctypes.POINTER(DWORD),DWORD]\n    enum.restype=ctypes.c_int\n    get_name=stack.K32GetModuleFileNameExW\n    get_name.argtypes=[HANDLE,HANDLE,ctypes.POINTER(ctypes.c_wchar),DWORD]\n    get_name.restype=DWORD\n    process=current()\n    modules=(HANDLE*256)()\n    size=ctypes.c_uint32()\n    require_boot(enum(process,modules,ctypes.sizeof(modules),ctypes.byref(size),3),\'BOOT_RECIPE_MAPPED_ENUM\')\n    require_boot(0<size.value<=ctypes.sizeof(modules) and size.value%ctypes.sizeof(HANDLE)==0,\n                 \'BOOT_RECIPE_MAPPED_COUNT\')\n    num=size.value//ctypes.sizeof(HANDLE)\n    images=[]\n    for offset in range(num):\n        buffer=ctypes.create_unicode_buffer(1024)\n        width=get_name(process,modules[offset],buffer,len(buffer))\n        require_boot(0<width<len(buffer),\'BOOT_RECIPE_MAPPED_PATH_WIDTH\')\n        images.append(buffer.value)\n    boot_audit_active=False\n\n    def key(path):\n        return os.path.normcase(os.path.normpath(path))\n\n    allowed={key(row[\'path\']) for row in plan[\'runtime_sources\']}\n    require_boot(len(allowed)==167,\'BOOT_RECIPE_SOURCE_PATH_SET\')\n    for path in boot_code_opens:\n        require_boot(os.path.isabs(path) and key(path) in allowed,\'BOOT_RECIPE_UNLISTED_CODE_OPEN:\'+path)\n    for path in images:\n        require_boot(os.path.isabs(path) and key(path) in allowed,\'BOOT_RECIPE_UNLISTED_MAPPED_IMAGE:\'+path)\n    names={}\n    for path in images:\n        leaf=os.path.basename(key(path))\n        names[leaf]=names.get(leaf,0)+1\n    for path in boot_dll_requests:\n        require_boot(identify_bootstrap_dll(path,allowed,names),\'BOOT_RECIPE_DLL_REQUEST_UNRESOLVED:\'+path)\n    bindings=bind_boot_image_backings(modules[:num],images,plan,ntdll)\n    return {\'code_opens\':boot_code_opens,\'dll_request_labels\':boot_dll_requests,\'named_mapped_images\':images,\n            \'physical_backing_bindings\':bindings,\n            \'selected_native_calls\':2+num,\n            \'scope\':\'Observed code opens and named images after entry. Parent must hold approved sources before create.\'}\n\n\ndef require(value, issue):\n    if not value:\n        raise ValueError(issue)\n\ndef positive_hex(value, width):\n    return type(value) is str and len(value) == width and all(c in "0123456789abcdef" for c in value)\n\ndef positive_capsule(plan, dynamic):\n    names = ("directory", "private_sddl", "contract_ref", "ack_read_handle", "shared_deadline")\n    policy = ("schema", "observer_limits", "authority_birth", "authority_limits", "terminal_timeout_ms", "authority_endpoint")\n    handoff = ("authority_process_handle", "control_directory_reference")\n    require(type(dynamic) is dict and set(dynamic) == set(names) | {"positive_handoff"},\n            "POSITIVE_RECIPE_DYNAMIC_SHAPE")\n    formal = plan.get("native_positive")\n    require(type(formal) is dict and set(formal) == set(policy)\n            and formal["schema"] == "g2-native-positive-observer-capsule/2"\n            and valid_authority_endpoint(formal["authority_endpoint"]),\n            "POSITIVE_RECIPE_PINNED_POLICY_REQUIRED")\n    live = dynamic["positive_handoff"]\n    require(type(live) is dict and set(live) == set(handoff), "POSITIVE_RECIPE_HANDOFF_SHAPE")\n    handles = (dynamic["ack_read_handle"], live["authority_process_handle"])\n    require(all(type(handle) is int and 0 < handle < 2**64 for handle in handles)\n            and len(set(handles)) == 2, "POSITIVE_RECIPE_HANDOFF_HANDLES")\n    directory_reference = live["control_directory_reference"]\n    require(type(directory_reference) is dict and directory_reference.get("path") == dynamic["directory"]\n            and positive_hex(directory_reference.get("identity"), 48)\n            and positive_hex(directory_reference.get("descriptor_sha256"), 64)\n            and type(directory_reference.get("ordinary_maximum")) is int\n            and 0 <= directory_reference["ordinary_maximum"] <= 0xffffffff\n            and not directory_reference["ordinary_maximum"] & 0xD0156,\n            "POSITIVE_RECIPE_CONTROL_DIRECTORY")\n    native_positive = {key: formal[key] for key in policy}\n    native_positive.update({key: live[key] for key in handoff})\n    return {\n        "directory": dynamic["directory"], "private_sddl": dynamic["private_sddl"],\n        "source_records": plan["observer_source_records"], "runtime_sources": plan["runtime_sources"],\n        "contract_ref": dynamic["contract_ref"], "ack_read_handle": dynamic["ack_read_handle"],\n        "shared_deadline": dynamic["shared_deadline"], "native_positive": native_positive,\n    }\n\ndef read_bootstrap_recipe():\n    require_boot(len(sys.argv)==5,\'BOOT_RECIPE_ARGUMENTS\')\n    width,checksum=int(sys.argv[1]),sys.argv[2]\n    require_boot(0<width<=4096,\'BOOT_RECIPE_WIDTH\')\n    with ExitStack() as inputs:\n        originals=[]\n        for value in sys.argv[3:]:\n            handle=int(value)\n            descriptor=msvcrt.open_osfhandle(handle,os.O_RDONLY|os.O_BINARY)\n            try:\n                stream=os.fdopen(descriptor,\'rb\',buffering=0)\n            except BaseException:\n                os.close(descriptor)\n                raise\n            originals.append(inputs.enter_context(stream))\n        raw=sys.stdin.buffer.read(width+1)\n        require_boot(len(raw)==width and sha256(raw).hexdigest()==checksum,\'BOOT_RECIPE_WIRE_DIGEST\')\n        recipe=json.loads(raw)\n        require_boot(recipe[\'schema\']==\'g2-v671-observer-positive-bootstrap-recipe/1\',\'BOOT_RECIPE_SCHEMA\')\n        plan_bytes=original_bytes(originals[0],recipe[\'plan\'])\n        driver=original_bytes(originals[1],recipe[\'driver\'])\n    plan=json.loads(plan_bytes)\n    dynamic=recipe[\'dynamic\']\n    require_boot(plan[\'runtime_source_count\']==167 and len(plan[\'runtime_sources\'])==167,\'BOOT_RECIPE_SOURCE_COUNT\')\n    capsule=positive_capsule(plan,dynamic)\n    prefix=(\'CAPSULE = \'+repr(capsule)+\'\\n\').encode(\'utf-8\')\n    digest=sha256(prefix)\n    digest.update(driver)\n    size=len(prefix)+len(driver)\n    require_boot(size<=262144 and {\'bytes\':size,\'sha256\':digest.hexdigest()}==recipe[\'expanded\'],\n                 \'BOOT_RECIPE_EXPANDED_DIGEST\')\n    return capsule,driver,verify_bootstrap_sources(plan)\n\n\ncapsule,driver,footprint=read_bootstrap_recipe()\nexec(compile(driver,\'<v650-positive-bound-bootstrap>\',\'exec\'),{\'__name__\':\'__main__\',\'CAPSULE\':capsule,\'BOOTSTRAP_FOOTPRINT\':footprint})\n'


def require_bootstrap_source_path(path,size):
    require(path.is_relative_to(CODE) and '..' not in path.parts and type(size) is int and 0<size<=131072,
            'MANAGEMENT_BOOTSTRAP_PROTECTED_SOURCE')


def pinned_bootstrap_original(held,ordinary,path,size,expected_sha):
    require_bootstrap_source_path(path,size)
    original=held.enter_context(api.open(path,0x80020080,share=1,inherit=True))
    before=api.identity(original,path,require_unique_link=True)
    descriptor=api.descriptor(original)
    ordinary_mask=api.allowed_mask(descriptor['raw'],ordinary)
    require(before['bytes']==size and descriptor['owner'] in SD_OWNERS and
            descriptor['protected'] and not ordinary_mask&0xD0156,
            'MANAGEMENT_BOOTSTRAP_ORIGINAL_AUTHORITY')
    raw=api.read(original,size+1)
    require(len(raw)==size and sha256(raw).hexdigest()==expected_sha,'MANAGEMENT_BOOTSTRAP_ORIGINAL_DIGEST')
    api.source_end_identity(original,before)
    api.budget.charge('bootstrap_resolve_original_seek',calls=2)
    kernel=ctypes.WinDLL(r'C:\Windows\System32\kernel32.dll',use_last_error=True)
    rewind=kernel.SetFilePointerEx
    rewind.argtypes=[wintypes.HANDLE,ctypes.c_int64,ctypes.c_void_p,wintypes.DWORD]
    rewind.restype=wintypes.BOOL
    api.budget.charge('bootstrap_original_rewind')
    api.win(rewind(original.value,0,None,0),'bootstrap original rewind')
    return original,before,raw


def pin_bootstrap_inputs(held,ordinary):
    plan_original,plan_facts,plan_raw=pinned_bootstrap_original(held,ordinary,INPUTS,INPUT_BYTES,INPUT_SHA)
    driver_ref=plan['driver']
    driver_original,driver_facts,driver=pinned_bootstrap_original(
        held,ordinary,Path(driver_ref['path']),driver_ref['bytes'],driver_ref['sha256'])
    require(json.loads(plan_raw)==plan and plan_facts['identity']==INPUT_ID
            and driver_facts['identity']==driver_ref['identity'] and plan_facts['identity']!=driver_facts['identity'],
            'MANAGEMENT_BOOTSTRAP_ORIGINAL_JOIN')
    return (plan_original,driver_original),(plan_facts,driver_facts),driver


def positive_hex(value, width):
    return type(value) is str and len(value) == width and all(c in "0123456789abcdef" for c in value)

def valid_authority_endpoint(name):
    prefix = r"\\.\pipe\g2-native-authority-v670-"
    return (type(name) is str and name.startswith(prefix) and len(name) == len(prefix) + 32
            and all(character in "0123456789abcdef" for character in name[len(prefix):]))


def positive_capsule(plan, dynamic):
    names = ("directory", "private_sddl", "contract_ref", "ack_read_handle", "shared_deadline")
    policy = ("schema", "observer_limits", "authority_birth", "authority_limits", "terminal_timeout_ms", "authority_endpoint")
    handoff = ("authority_process_handle", "control_directory_reference")
    require(type(dynamic) is dict and set(dynamic) == set(names) | {"positive_handoff"},
            "POSITIVE_RECIPE_DYNAMIC_SHAPE")
    formal = plan.get("native_positive")
    require(type(formal) is dict and set(formal) == set(policy)
            and formal["schema"] == "g2-native-positive-observer-capsule/2"
            and valid_authority_endpoint(formal["authority_endpoint"]),
            "POSITIVE_RECIPE_PINNED_POLICY_REQUIRED")
    live = dynamic["positive_handoff"]
    require(type(live) is dict and set(live) == set(handoff), "POSITIVE_RECIPE_HANDOFF_SHAPE")
    handles = (dynamic["ack_read_handle"], live["authority_process_handle"])
    require(all(type(handle) is int and 0 < handle < 2**64 for handle in handles)
            and len(set(handles)) == 2, "POSITIVE_RECIPE_HANDOFF_HANDLES")
    directory_reference = live["control_directory_reference"]
    require(type(directory_reference) is dict and directory_reference.get("path") == dynamic["directory"]
            and positive_hex(directory_reference.get("identity"), 48)
            and positive_hex(directory_reference.get("descriptor_sha256"), 64)
            and type(directory_reference.get("ordinary_maximum")) is int
            and 0 <= directory_reference["ordinary_maximum"] <= 0xffffffff
            and not directory_reference["ordinary_maximum"] & 0xD0156,
            "POSITIVE_RECIPE_CONTROL_DIRECTORY")
    native_positive = {key: formal[key] for key in policy}
    native_positive.update({key: live[key] for key in handoff})
    return {
        "directory": dynamic["directory"], "private_sddl": dynamic["private_sddl"],
        "source_records": plan["observer_source_records"], "runtime_sources": plan["runtime_sources"],
        "contract_ref": dynamic["contract_ref"], "ack_read_handle": dynamic["ack_read_handle"],
        "shared_deadline": dynamic["shared_deadline"], "native_positive": native_positive,
    }

def positive_recipe(plan, dynamic, driver, catalogue_ref, driver_ref):
    """The parent has already read both protected source bodies on the same handles."""
    require(plan["driver"]["bytes"] == len(driver) == driver_ref["bytes"]
            and plan["driver"]["sha256"] == driver_ref["sha256"]
            and sha256(driver).hexdigest() == driver_ref["sha256"], "POSITIVE_RECIPE_DRIVER_BYTES")
    require(positive_hex(catalogue_ref.get("identity"), 48) and positive_hex(driver_ref.get("identity"), 48)
            and catalogue_ref["identity"] != driver_ref["identity"], "POSITIVE_RECIPE_SOURCE_IDENTITIES")
    capsule = positive_capsule(plan, dynamic)
    header = ("CAPSULE = " + repr(capsule) + "\n").encode("utf-8")
    require(len(header) + len(driver) <= 256 * 1024, "POSITIVE_RECIPE_EXPANDED_CAP")
    digest = sha256(header)
    digest.update(driver)
    recipe = {"schema": "g2-v671-observer-positive-bootstrap-recipe/1",
              "plan": catalogue_ref, "driver": driver_ref, "dynamic": dynamic,
              "expanded": {"bytes": len(header) + len(driver), "sha256": digest.hexdigest()}}
    wire = (json.dumps(recipe, ensure_ascii=True, separators=(",", ":"), allow_nan=False) + "\n").encode("ascii")
    require(len(wire) <= 4096, "POSITIVE_RECIPE_WIRE_CAP")
    return wire, recipe

def positive_launch_handles(launch_copies, boot_originals, authority_process_copy, dynamic):
    """Stdio/ACK, two protected source originals, and the original authority-process copy."""
    require(len(launch_copies) == 4 and len(boot_originals) == 2, "POSITIVE_LAUNCH_VECTOR_WIDTH")
    handles = [*launch_copies, *boot_originals, authority_process_copy]
    values = [handle.value for handle in handles]
    require(all(not handle.closed and type(handle.value) is int and handle.value > 0 for handle in handles)
            and len(set(values)) == len(values), "POSITIVE_LAUNCH_VECTOR_DISTINCT_OR_LIVE")
    require(values[3] == dynamic["ack_read_handle"]
            and values[-1] == dynamic["positive_handoff"]["authority_process_handle"],
            "POSITIVE_LAUNCH_VECTOR_HANDOFF_JOIN")
    return handles

def validate_admin_console(reference):
    image = Path(r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe")
    require(type(reference) is dict and set(reference) == {"pid", "created", "image"}
            and type(reference["pid"]) is int and 0 < reference["pid"] < 2**32
            and type(reference["created"]) is str and 1 <= len(reference["created"]) <= 20
            and reference["created"].isascii() and reference["created"].isdecimal()
            and 0 < int(reference["created"]) < 2**64
            and str(int(reference["created"])) == reference["created"]
            and type(reference["image"]) is str and Path(reference["image"]) == image,
            "MANAGEMENT_PROTECTED_CONSOLE_REFERENCE")
    return reference


def verify_admin_console(held, reference):
    expected = validate_admin_console(reference)
    pid = expected["pid"]
    require(os.getppid() == pid, "MANAGEMENT_EXISTING_CONSOLE_PARENT")
    api.budget.charge("OpenProcess_existing_console")
    console = held.enter_context(sdk.OwnedHandle(api, api.OpenProcess(0x101000, False, pid), "existing_console"))
    api.budget.charge("GetProcessId_existing_console", read=4)
    require(api.GetProcessId(console.value) == pid, "MANAGEMENT_CONSOLE_ORIGINAL_PID")
    actual = api.fingerprint(console, expected_pid=pid)
    require(str(actual["created"]) == expected["created"] and not actual["exited"] and not actual["in_job"]
            and Path(actual["image"]) == Path(expected["image"]), "MANAGEMENT_CONSOLE_IDENTITY")
    token = api.token(console)
    require(token["user_sid"] == sdk.OWNER_SID and token["type"] == 1 and token["elevated"] == 1
            and not token["appcontainer"], "MANAGEMENT_CONSOLE_PRIMARY_ADMIN")
    return actual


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


def register_issuer_witness(registrar, authority_original, authority_control, issuer_original, birth,
                            entry_original, entry_birth, formal, contract):
    witness = require_commit_witness_contract(contract, formal['authority_birth'])
    deadline = api.budget.work_until_ns
    require(sdk.moment_ns() < deadline, 'AUTHORITY_ISSUER_WITNESS_REGISTRATION_DEADLINE')
    receipt = registrar(authority_original=authority_original, authority_control=authority_control,
                        issuer_original=issuer_original, issuer_birth=birth.copy(),
                        entry_original=entry_original, entry_birth=entry_birth.copy(),
                        endpoint=witness["endpoint"], deadline_ns=deadline)
    require(receipt == {"state":"AUTHORITY_ISSUER_WITNESS_ORIGINAL_BOUND",
                        "authority_birth":formal['authority_birth'],"issuer_birth":birth,"entry_birth":entry_birth,
                        "endpoint":witness["endpoint"]}, 'AUTHORITY_ISSUER_WITNESS_REGISTRATION_UNKNOWN')
    require(sdk.moment_ns() < deadline, 'AUTHORITY_ISSUER_WITNESS_REGISTRATION_DEADLINE')
    verify_original_authority(authority_original,authority_control,formal['authority_birth'])


def manager_transport_budget(authority_original, authority_pipe, registrar):
    channel = getattr(registrar, 'channel', None)
    require(channel is not None and channel.authority is authority_original and channel.pipe is authority_pipe,
            'POSITIVE_MANAGER_BOUND_DEADLINE_CHANNEL')
    budget = channel.api.budget
    require(not budget.cleanup and channel.sdk.moment_ns() < budget.work_until_ns,
            'POSITIVE_MANAGER_BOUND_DEADLINE_EXPIRED')
    require(budget.role == MANAGER_TRANSPORT_OWNER and budget.role in budget.limits['R2']['owners'],
            'POSITIVE_MANAGER_TRANSPORT_R2_OWNER_REQUIRED')
    return budget


def require_manager_transport_reservation(selected, transport_budget):
    require(transport_budget.role == MANAGER_TRANSPORT_OWNER, "POSITIVE_MANAGER_TRANSPORT_R2_OWNER_REQUIRED")
    local = transport_budget.limits["R2"]["owners"].get(MANAGER_TRANSPORT_OWNER)
    reserved = selected["R2"]["owners"].get(MANAGER_TRANSPORT_OWNER)
    for row in (local, reserved):
        require(type(row) is dict and all(type(row.get(key)) is int and row[key] >= 0 for key in TRANSPORT_OWNER_FIELDS)
                and row["instances"] == 1 and row["starts"] == 0,
                "POSITIVE_MANAGER_TRANSPORT_RESERVATION_SHAPE")
    require(all(local[key] <= reserved[key] for key in TRANSPORT_OWNER_FIELDS),
            "POSITIVE_MANAGER_TRANSPORT_EXCEEDS_RESERVATION")


def named_capacity_proof(limit, owner_bytes, windows):
    """Use established owner bounds and windows; do not infer process lifetimes."""
    if type(limit) is not int or limit <= 0:
        raise ValueError("NATIVE_NAMED_LIMIT_REQUIRED")
    if (type(owner_bytes) is not dict or not owner_bytes or
            any(type(owner) is not str or not owner or type(bound) is not int or bound <= 0
                for owner, bound in owner_bytes.items())):
        raise ValueError("NATIVE_NAMED_OWNER_BOUNDS_REQUIRED")
    if type(windows) is not dict or not windows:
        raise ValueError("NATIVE_NAMED_WINDOWS_REQUIRED")

    planned = set(owner_bytes)
    covered = set()
    totals = {}
    for name, members in windows.items():
        if (type(name) is not str or not name or type(members) is not dict or not members
                or not members.keys() <= planned
                or any(type(instances) is not int or instances <= 0 for instances in members.values())):
            raise ValueError("NATIVE_NAMED_WINDOW_MEMBERS")
        covered.update(members)
        totals[name] = sum(owner_bytes[owner] * instances for owner, instances in members.items())
    if covered != planned:
        raise ValueError("NATIVE_NAMED_OWNER_WINDOW_MISSING")

    required = max(totals.values())
    return {"capacity_satisfied": required <= limit, "named_bytes_limit": limit,
            "required_named_bytes": required, "remaining_named_bytes": limit - required,
            "named_bytes_by_window": totals}

# Current build only. Reserve the four disjoint retained source views.
ACTIVE_BUILD_HASHES = {'S': '4f3c2a087b89130ac4998b9549aa999b596680c227da923dc3e175b5e57904ba', 'ROOT': '838476bddce40b7d10a02bf129c00aa934e52291bcf0c37c084a463fb6fbfdf5', 'Entry': '87d6071e2bf1de8a1c7dc9f3254bfb4997a8c77428d8e3ffcba33a4f827ca47f', 'issuer': 'e23a9ff316fdd86d8959ac0b13b9669299efc5408d2659fb7ef9239a637472a1', 'P': '7668a341d4ac3e6b716e8877342e809217a053cce5542d64848f205926529c63'}
ACTIVE_RESERVATION_FLOORS = {'S': 2201888, 'ROOT': 2209215, 'Entry': 2234152, 'issuer': 2378602, 'P': 4197170, 'H_s': 4197170, 'L_s': 4197170, 'W_s': 4197170}


def require_active_named_window(candidate, named):
    """Keep distinct per-process reservations together at the live worker barrier."""
    rows = candidate.get("protected_role_objects")
    require(type(rows) is list and all(type(row) is dict and type(row.get("role")) is str for row in rows),
            "NATIVE_ACTIVE_ROLE_BINDINGS")
    selected = {row["role"]: row for row in rows}
    require(len(selected) == len(rows) and all(selected.get(key, {}).get("sha256") == expected
            for key, expected in ACTIVE_BUILD_HASHES.items()), "NATIVE_ACTIVE_BUILD_BINDING")
    limits = named["owner_bytes"]
    require(all(type(limits.get(key)) is int and limits[key] >= width
                for key, width in ACTIVE_RESERVATION_FLOORS.items()), "NATIVE_ACTIVE_ROLE_BYTES")
    required = set(ACTIVE_RESERVATION_FLOORS) | {"manager", "observer", "authority"}
    require(any(required <= members.keys() for members in named["windows"].values()),
            "NATIVE_ACTIVE_BARRIER_WINDOW")


def require_positive_named_capacity(candidate, selected):
    named = candidate.get("native_named_data")
    require(type(named) is dict and set(named) == {"owner_bytes", "windows"},
            "POSITIVE_MANAGER_NAMED_PLAN_REQUIRED")
    limits = selected.get("R3")
    require(type(limits) is dict, "NATIVE_NAMED_LIMIT_REQUIRED")
    proof = named_capacity_proof(limits.get("named_bytes"), named["owner_bytes"], named["windows"])
    registration_owners = {"manager", "observer", "authority"}
    require(any(registration_owners <= members.keys() for members in named["windows"].values()),
            "POSITIVE_MANAGER_NAMED_REGISTRATION_WINDOW")
    require(proof["capacity_satisfied"], "POSITIVE_MANAGER_NAMED_JOINT_CAPACITY")
    require_active_named_window(candidate, named)
    return proof


def require_issuer_tail_room(offsets, contract):
    """Reject impossible relative windows. The issuer must still verify its exact local QPC bounds."""
    require(type(offsets) is dict and type(contract) is dict, "ISSUER_TAIL_SHAPE")
    local = tuple(contract.get(k) for k in ("work_ms", "end_ms", "tail_reserved_ms"))
    require(all(type(v) is int for v in local), "ISSUER_TAIL_LOCAL_LIMITS")
    work, end, tail = local
    require(0 < work <= 120000 and work < end <= 180000 and 0 < tail <= end - work,
            "ISSUER_TAIL_LOCAL_LIMITS")
    shared = tuple(offsets.get(k) for k in ("entry_hard_ms", "issuer_work_ms", "issuer_hard_ms"))
    require(all(type(v) is int for v in shared), "ISSUER_TAIL_ROLE_ORDER")
    entry_end, issuer_work, issuer_end = shared
    require(0 < entry_end < issuer_work < issuer_end, "ISSUER_TAIL_ROLE_ORDER")
    latest = min(issuer_work, issuer_end - tail)
    require(entry_end < latest, "ISSUER_TAIL_REMOVES_ENTRY_WINDOW")
    return latest - entry_end


def terminal_window_bound(offsets, r8, manager_limits, observer):
    """Check signed relative envelopes in milliseconds. Durations are not grants."""
    require(type(offsets) is dict and type(r8) is dict and type(manager_limits) is dict
            and type(observer) is dict, "TERMINAL_CLOCK_SHAPE")
    local = manager_limits.get("R8")
    child = observer.get("observer_limits")
    require(type(local) is dict and type(child) is dict and type(child.get("R8")) is dict,
            "TERMINAL_CLOCK_OWNERS")
    for key in ("work_seconds", "tail_seconds"):
        require(type(local.get(key)) is int and local[key] > 0
                and type(child["R8"].get(key)) is int and child["R8"][key] == local[key],
                "TERMINAL_CLOCK_OWNERS")
    work = 1000 * local["work_seconds"]
    hard = work + 1000 * local["tail_seconds"]
    require(hard <= 120000 and work < hard, "TERMINAL_ENVELOPE")
    # The normal wait remains capped at 60 s unless a signed R8 row explicitly replaces it.
    wait_limit = r8.get("manager_observer_wait_ms", 60000)
    require(type(wait_limit) is int and 0 < wait_limit <= 90000, "TERMINAL_MANAGER_WAIT_LIMIT")
    margins = r8.get("terminal_reserve_ms")
    fields = {"approval_to_subject_epoch", "clock_bridge", "observer_report",
              "earliest_finalize", "last_approval_to_finalize"}
    require(type(margins) is dict and set(margins) == fields and
            all(type(x) is int and 0 <= x < hard for x in margins.values()) and
            all(margins[k] > 0 for k in fields if k != "earliest_finalize"), "TERMINAL_COST_INPUTS")
    keys = ("commit_until_ms", "approval_until_ms", "supervisor_work_ms", "supervisor_hard_ms",
            "root_work_ms", "root_hard_ms", "entry_work_ms", "entry_hard_ms", "issuer_work_ms",
            "issuer_hard_ms", "outer_hard_ms")
    require(all(type(offsets.get(k)) is int and offsets[k] > 0 for k in keys)
            and all(offsets[x] < offsets[y] for x,y in zip(keys,keys[1:]))
            and offsets["outer_hard_ms"] <= hard and offsets["issuer_work_ms"] <= work,
            "TERMINAL_ROLE_ORDER")
    approval = offsets["approval_until_ms"]
    subject = approval + margins["approval_to_subject_epoch"] + margins["clock_bridge"] + 30000
    require(subject < offsets["supervisor_work_ms"], "TERMINAL_SUBJECT_CLEANUP_WINDOW")
    timeout = observer.get("terminal_timeout_ms")
    issuer = offsets["issuer_hard_ms"]
    first = margins["earliest_finalize"]
    last = approval + margins["last_approval_to_finalize"]
    require(type(timeout) is int and 0 < timeout < hard and first <= approval
            and first + timeout > issuer and last + timeout < hard - 5000,
            "TERMINAL_OBSERVER_WAIT_RANGE")
    # Two serial stream joins, each up to five seconds after the issuer wait.
    visible = issuer + 10000 + margins["observer_report"]
    fence = min(work, hard - 5000, wait_limit)
    require(visible < fence and visible < offsets["outer_hard_ms"], "TERMINAL_OBSERVER_STREAM_COVERAGE")
    return {"wait_ms":wait_limit, "P_cleanup_edge_ms":subject, "issuer_wait_earliest_end_ms":first + timeout,
            "issuer_wait_latest_end_ms":last + timeout, "observer_data_edge_ms":visible,
            "manager_fence_ms":fence, "manager_slack_ms":fence - visible}


def wait_observer_original(process, approved):
    """Single wait. Never restart, extend an expired wait or consume the final reserve."""
    limit = approved.get("manager_observer_wait_ms", 60000)
    require(type(limit) is int and 0 < limit <= 90000, 'TERMINAL_MANAGER_WAIT_LIMIT')
    start = sdk.moment_ns()
    stop = min(api.budget.work_until_ns, api.budget.tail_until_ns - 5 * NANOSECONDS,
               start + limit * 1000000)
    ms = (stop - start) // 1000000
    if ms < 1:
        return False
    returned = api.wait(process, ms, tail=True)
    return returned and sdk.moment_ns() < stop


def configure_positive_manager(protected_plan, transport_budget):
    global api, plan, DIRECTORY, INPUTS, INPUT_BYTES, INPUT_SHA, INPUT_ID
    require(plan is None, 'POSITIVE_MANAGER_CONFIGURATION_ONCE')
    INPUTS=Path(protected_plan['path'])
    INPUT_BYTES=protected_plan['bytes']
    INPUT_SHA=protected_plan['sha256']
    INPUT_ID=protected_plan['identity']
    require_bootstrap_source_path(INPUTS,INPUT_BYTES)
    require(positive_hex(INPUT_ID,48) and positive_hex(INPUT_SHA,64),'POSITIVE_MANAGER_APPROVED_PLAN_FILE_ID')
    candidate=json.loads(exact(INPUTS, INPUT_BYTES, INPUT_SHA, transport_budget,
                               "manager_bootstrap_plan_open_read_close"))
    require(candidate.get('scope')==ROLE_RUN and candidate.get('dispatch_enabled') is True
            and candidate.get('formal_native_starts')==0 and candidate.get('formal_native_remaining')==1
            and candidate.get('maximum_observer_starts')==1,'POSITIVE_MANAGER_APPROVED_PLAN_REQUIRED')
    validate_admin_console(candidate.get('admin_console'))
    resources=candidate.get('formal_approved_resources')
    require(type(resources) is dict and set(resources)=={f'R{i}' for i in range(1,9)}
            and all(value is not None for value in resources.values()),'POSITIVE_MANAGER_FORMAL_RESOURCES_REQUIRED')
    require(positive_hex(candidate['driver'].get('identity'),48)
            and candidate['driver']['sha256']=='b01ecd2cd2606cde90ce78f6b64d4370b636bddbdfef0d297322d1e851ebdde4'
            and next(row['sha256'] for row in candidate['observer_source_records'] if row['role']=='Observer')
                =='3522368f4a62129945823d7bcce2454d726e9d75cb71bcc28fc62431c1f2c8d8',
            'POSITIVE_MANAGER_EXACT_OBSERVER_PAIR')
    formal=candidate.get('native_positive')
    require(type(formal) is dict
            and set(formal)=={'schema','observer_limits','authority_birth','authority_limits','terminal_timeout_ms','authority_endpoint'}
            and formal['schema']=='g2-native-positive-observer-capsule/2'
            and valid_authority_endpoint(formal['authority_endpoint'])
            and all(value is not None for value in formal.values()),'POSITIVE_MANAGER_OBSERVER_PARAMETERS')
    selected=candidate['manager_limits']
    require(selected['R1']['automatic_reruns']==0 and selected['R2']['owners']['manager']['starts']==1,
            'POSITIVE_MANAGER_ONCE')
    directory=Path(candidate['run_directory'])
    prefix='G2_NATIVE_FORMAL_ATTEMPT_'
    suffix=directory.name.removeprefix(prefix)
    require(directory.parent==BASE and directory.name.startswith(prefix) and 1<=len(suffix)<=6
            and suffix.isascii() and suffix.isdecimal(),'POSITIVE_MANAGER_DIRECTORY_SCOPE')
    contract=candidate['issuer_formal_contract']
    require(contract.get('schema')=='g2-live-issuer-control-contract/1' and contract.get('state')=='APPROVED'
            and contract.get('formal_resources_approved') is True and contract.get('formal_P_creates_allowed')==1,
            'POSITIVE_MANAGER_ISSUER_CONTRACT_REQUIRED')
    require_commit_witness_contract(contract,formal['authority_birth'])
    require(all(selected['R8'][key] == transport_budget.limits['R8'][key]
                for key in ('work_seconds', 'tail_seconds')),
            'POSITIVE_MANAGER_SHARED_CLOCK_DOMAIN')
    shared_deadline = {'--work-until': str(transport_budget.work_until_ns),
                       '--tail-until': str(transport_budget.tail_until_ns)}
    require_manager_transport_reservation(selected, transport_budget)
    require_positive_named_capacity(candidate, selected)
    terminal_window_bound(candidate.get("r8_window_offsets_ms"), resources["R8"], selected, formal)
    require_issuer_tail_room(candidate.get("r8_window_offsets_ms"), contract)
    configured=sdk.Win32(sdk.new_budget(selected,role='manager',shared=shared_deadline))
    DIRECTORY,api,plan=directory,configured,candidate


def verify_original_authority(process, pipe, expected):
    require(process is not None and pipe is not None and not process.closed and not pipe.closed,
            'POSITIVE_MANAGER_ORIGINAL_AUTHORITY_REQUIRED')
    peer=wintypes.DWORD()
    api.budget.charge('Positive_original_authority_pipe_peer',read=4)
    api.win(api.GetNamedPipeServerProcessId(pipe.value,ctypes.byref(peer)),'positive authority pipe peer')
    api.budget.charge('Positive_original_authority_pid',read=4)
    pid=api.GetProcessId(process.value)
    actual=api.fingerprint(process,expected_pid=pid)
    token=api.token(process)
    require(actual==expected and pid==peer.value and pid!=os.getpid() and not actual['exited'] and not actual['in_job']
            and token['user_sid']==sdk.OWNER_SID and token['type']==1 and token['elevated']==1 and not token['appcontainer'],
            'POSITIVE_MANAGER_ORIGINAL_AUTHORITY_BINDING')


def copy_authority_process(held, process):
    own = api.GetCurrentProcess()
    linked = wintypes.HANDLE()
    api.budget.charge('DuplicateHandle_authority_process_launch_copy')
    api.win(api.DuplicateHandle(own, process.value, own, ctypes.byref(linked), 0x101000, True, 0),
            'authority original query/wait copy')
    return held.enter_context(sdk.OwnedHandle(api, linked.value, 'authority_process_launch_copy'))


def register_original_observer(registrar, authority_original, authority_control, observer_original, birth, formal, directory_reference):
    """Ask the qualified launcher to transfer this original to the independent listener."""
    deadline = api.budget.work_until_ns
    require(sdk.moment_ns() < deadline, 'AUTHORITY_OBSERVER_REGISTRATION_DEADLINE')
    registration = registrar(authority_original=authority_original, authority_control=authority_control,
                             observer_original=observer_original, observer_birth=birth.copy(),
                             endpoint=formal['authority_endpoint'], deadline_ns=deadline,
                             directory_reference=directory_reference.copy())
    require(registration == {'state':'AUTHORITY_OBSERVER_ORIGINAL_BOUND',
                             'observer_birth':birth,'authority_birth':formal['authority_birth'],
                             'endpoint':formal['authority_endpoint'], 'directory_reference':directory_reference},
            'AUTHORITY_OBSERVER_REGISTRATION_NOT_CONFIRMED')
    require(sdk.moment_ns() < deadline, 'AUTHORITY_OBSERVER_REGISTRATION_DEADLINE')
    verify_original_authority(authority_original, authority_control, formal['authority_birth'])


def positive_child_receipt(result, child):
    require(result['observer_exit']==result['issuer_exit']==result['entry_exit']==0
            and child['state']=='PASS_FORMAL_OBSERVER_ORIGINALS_ONLY'
            and type(child['original_entry_resumes']) is int and child['original_entry_resumes']==1
            and type(child['formal_native_starts']) is int and child['formal_native_starts']==1
            and child['entry_birth']==result['entry_birth'] and child['issuer_birth']==result['issuer_birth'],
            'POSITIVE_MANAGER_ORIGINAL_TERMINAL_JOIN')
    return 1


def run_positive_manager(protected_plan,authority_original,authority_pipe,authority_registrar,issuer_witness_registrar):
    global manager_retention
    require(authority_original is not None and authority_pipe is not None,'POSITIVE_MANAGER_AUTHORITY_REQUIRED')
    require(callable(authority_registrar) and callable(issuer_witness_registrar),
            'POSITIVE_MANAGER_BOTH_AUTHORITY_REGISTRARS_REQUIRED')
    transport_budget = manager_transport_budget(authority_original, authority_pipe, authority_registrar)
    load_manager_sdk(transport_budget, authority_registrar.channel.sdk)
    configure_positive_manager(protected_plan, transport_budget)
    manager_retention=manager_retention_for_plan(plan, api.budget.limits['R7']['retained_bytes'])
    window_raw=sample_manager_clock_window(plan.get('r8_window_offsets_ms'))
    result={'schema':'g2-v651-positive-management-originals/1','state':'UNKNOWN_NO_RETRY',
            'maximum_observer_starts':1,'formal_native_starts':0,'automatic_retries':0,
            'scope':ROLE_RUN,'management_host_pid':os.getpid(),'source_G4_complete':False}
    held=ExitStack();p=thread=None;issuer=entry=None;captures=[];pipes=[];source_rows=[];parent_rows=[];overlapped_captures=[]
    created=False;resumed=False;terminal=False;owned_tree_adopted=False;launch_copies=[]
    directory_created=False;control_guard=None
    release_step=None
    def retain_with_streams(reason,extra=None):
        failed=result if extra is None else extra
        try:
            archive_manager_failure_lanes(failed,captures,overlapped_captures)
        except Exception as problem:
            failed['failure_capture_error']=type(problem).__name__[:64]
        return retained_report(reason,failed)

    try:
        result['manager']=sdk.verified_admin(api,job_free=True)
        result['manager_console']=verify_admin_console(held,plan['admin_console'])
        ordinary=held.enter_context(api.linked_ordinary_token())
        require(not DIRECTORY.exists(),'MANAGEMENT_PREPARATION_ALREADY_PRESENT')
        require_bootstrap_source_path(INPUTS,INPUT_BYTES)
        driver_ref=plan['driver']
        require_bootstrap_source_path(Path(driver_ref['path']),driver_ref['bytes'])
        observer_rows = [row for row in plan['observer_source_records'] if row['role'] == 'Observer']
        require(len(observer_rows) == 1, 'MANAGEMENT_SINGLE_OBSERVER_SOURCE_REQUIRED')
        obs_ref = observer_rows[0]
        source_rows, parent_rows, codec_rows, obs_raw = pin_runtime_sources(held, ordinary, plan, obs_ref)
        boot_originals,boot_facts,driver=pin_bootstrap_inputs(held,ordinary)
        formal=plan['native_positive']
        verify_original_authority(authority_original,authority_pipe,formal['authority_birth'])
        authority_process_copy=copy_authority_process(held,authority_original)

        # Consume the preparation slot after both protected bootstrap originals
        # have been checked and joined to their inherited handles.
        api.create_directory(DIRECTORY,PRIVATE)
        directory_created=True
        guard=api.open(DIRECTORY,0x120081,directory=True,share=3);control_guard=guard
        before=api.identity(guard,DIRECTORY,directory=True)
        sd=api.descriptor(guard)
        ordinary_access=api.allowed_mask(sd['raw'],ordinary)
        require(sd['owner']=='S-1-5-32-544' and sd['protected'] and
                not ordinary_access&0xD0156,'MANAGEMENT_PRIVATE_CONTROL_DIRECTORY')
        parent_rows.insert(0,(guard,DIRECTORY,before))
        result['source_guard_before_observer_create']={'files':len(source_rows),'directories':len(parent_rows),
            'body_bytes':sum(row['bytes'] for _,row in source_rows),'private_code_set':True,
            'scope':'before private observer creation through actual terminal; trusted management bootstrap is separate',
            'authority_checked_source_objects':[row for _,row in codec_rows]}
        contract_ref=record(DIRECTORY/'issuer_control_contract.json',plan['issuer_formal_contract'],window_raw=window_raw)
        contract_actual,contract_bytes=api.file_bytes(DIRECTORY/'issuer_control_contract.json',8192)
        require(contract_actual['identity']==contract_ref['identity'] and
                len(contract_bytes)==contract_ref['bytes'] and sha256(contract_bytes).hexdigest()==contract_ref['sha256'],
                'MANAGEMENT_CONTRACT_ACTUAL_READBACK')
        contract_ref['readback_state']='PASS'
        # Hand off exactly one private ACK reader in addition to stdio.
        ack_reader,ack_writer=api.pipe(child_reads=True);pipes.extend((ack_reader,ack_writer))
        dynamic={'directory':str(DIRECTORY),'private_sddl':PRIVATE,'contract_ref':contract_ref,
                 'ack_read_handle':ack_reader.value,
                 'shared_deadline':{'--work-until':str(api.budget.work_until_ns),'--tail-until':str(api.budget.tail_until_ns)},
                 'positive_handoff':{'authority_process_handle':authority_process_copy.value,
                     'control_directory_reference':{'path':str(DIRECTORY),'identity':before['identity'],
                         'descriptor_sha256':sd['sha256'],'ordinary_maximum':ordinary_access}}}
        wire,recipe=positive_recipe(plan,dynamic,driver,
            {'bytes':INPUT_BYTES,'sha256':INPUT_SHA,'identity':boot_facts[0]['identity']},
            {'bytes':driver_ref['bytes'],'sha256':driver_ref['sha256'],'identity':boot_facts[1]['identity']})
        del driver
        bootstrap_ref=record(DIRECTORY/'bootstrap.frame.metadata.json',{'expanded':recipe['expanded'],
            'recipe_bytes':len(wire),'recipe_sha256':sha256(wire).hexdigest(),'driver':plan['driver'],
            'originals':list(boot_facts),'formal_native_starts':0})
        frame_path=DIRECTORY/'observer.bootstrap.recipe.json'
        persist_manager_file(frame_path,wire)
        stdin=held.enter_context(api.open(frame_path,0x80020080,share=1,inherit=True))
        api.inherited(stdin)
        kernel=ctypes.WinDLL(r'C:\Windows\System32\kernel32.dll',use_last_error=True)
        kernel.GetHandleInformation.argtypes=[wintypes.HANDLE,ctypes.POINTER(wintypes.DWORD)]
        kernel.GetHandleInformation.restype=wintypes.BOOL
        inherited_flags=wintypes.DWORD()
        api.budget.charge('GetHandleInformation_bootstrap_stdin',read=4)
        api.win(kernel.GetHandleInformation(stdin.value,ctypes.byref(inherited_flags)),'bootstrap inheritance readback')
        require(inherited_flags.value==1,'MANAGEMENT_BOOTSTRAP_STDIN_INHERITANCE')
        capture_kernel = bind_manager_capture_kernel(api)
        stdout_capture, stdout_writer = open_manager_capture_pair(sdk, api, capture_kernel, pipes, PRIVATE)
        overlapped_captures.append(stdout_capture)
        require_manager_capture_protection(sdk, api, stdout_capture.pipe, ordinary)
        stderr_capture, stderr_writer = open_manager_capture_pair(sdk, api, capture_kernel, pipes, PRIVATE)
        overlapped_captures.append(stderr_capture)
        require_manager_capture_protection(sdk, api, stderr_capture.pipe, ordinary)
        launch_copies=[stdin,stdout_writer,stderr_writer,ack_reader]
        # Code module for bounded concurrent events only, not a run entry.
        obs=types.ModuleType('_v577_management_events');obs.__file__=obs_ref['path'];sys.modules[obs.__name__]=obs
        exec(compile(obs_raw,obs_ref['path'],'exec'),obs.__dict__)
        del obs_raw
        captures = [obs.EventCapture(stdout_capture, stdout_capture.pipe, 32768, events=True),
                    obs.EventCapture(stderr_capture, stderr_capture.pipe, 8192)]
        for capture, adapter in zip(captures, overlapped_captures, strict=True):
            adapter.work_fence = api.budget.work_until_ns
            capture.thread = threading.Thread(target=drain_manager_capture_in_custody, args=(capture, adapter))
        notice=record(DIRECTORY/'management.create.intent.json',{'schema':'g2-v577-private-observer-intent/1',
            'frame':bootstrap_ref,'maximum_starts':1,'automatic_retries':0,'formal_native_starts':0})
        arguments=('-I','-S','-B','-u','-X','utf8','-c',BOOT_RECIPE_LOADER,
                   str(len(wire)),sha256(wire).hexdigest(),*(str(item.value) for item in boot_originals))
        inherited=positive_launch_handles(launch_copies,boot_originals,authority_process_copy,dynamic)
        attempted_bootstrap_inheritance = []
        try:
            for original in boot_originals:
                attempted_bootstrap_inheritance.append(original)
                api.inherited(original)
                flags = wintypes.DWORD()
                api.budget.charge("GetHandleInformation_bootstrap_original", read=4)
                api.win(kernel.GetHandleInformation(original.value, ctypes.byref(flags)), "bootstrap original inheritance readback")
                require(flags.value & 1, "MANAGEMENT_BOOTSTRAP_ORIGINAL_INHERITANCE")
            p,thread,pid=api.create_process(PYTHON,arguments,inherited,stdin,stdout_writer,
                                            stderr_writer,appcontainer=False)
            created=True
            launch_copies.append(authority_process_copy)
        finally:
            unclear_inheritance = []
            for original in attempted_bootstrap_inheritance:
                try:
                    api.budget.charge("clear_bootstrap_parent_inheritance", tail=not created)
                    api.win(api.SetHandleInformation(original.value,1,0), "clear bootstrap parent inheritance")
                except Exception:
                    unclear_inheritance.append(original)
            if unclear_inheritance:
                api.budget.retained.extend(unclear_inheritance)
                raise ValueError("MANAGEMENT_BOOTSTRAP_INHERITANCE_CLEAR_UNKNOWN")
        birth=api.fingerprint(p,expected_pid=pid);token=api.token(p);descriptor=api.descriptor(p)
        require(not birth['in_job'] and not birth['exited'] and token['elevated']==1 and token['type']==1 and
                descriptor['owner']=='S-1-5-32-544' and descriptor['protected'],'MANAGEMENT_PRIVATE_OBSERVER_BIRTH')
        result['observer_birth']=birth
        for h in launch_copies:h.close()
        recheck_runtime_sources(source_rows, parent_rows, codec_rows, ordinary)
        result['authority_observer_registration']='UNKNOWN'
        register_original_observer(authority_registrar,authority_original,authority_pipe,p,birth,formal,
                                   dynamic['positive_handoff']['control_directory_reference'])
        result['authority_observer_registration']='AUTHORITY_OBSERVER_ORIGINAL_BOUND'
        for capture in captures:capture.start()
        api.budget.charge('ResumeThread_private_observer_once');resumed=True
        result['formal_native_starts']=None
        require(api.ResumeThread(thread.value)==1,'MANAGEMENT_OBSERVER_RESUME');thread.close();thread=None
        offer=captures[0].event('OWNED_TREE_OFFER',seconds=remaining_seconds(45))
        issuer=duplicate_query(p,offer['issuer_original'],'management_original_issuer_query')
        entry=duplicate_query(p,offer['entry_query'],'management_original_entry_query')
        issuer_birth=api.fingerprint(issuer,expected_pid=offer['issuer_pid'])
        entry_birth=api.fingerprint(entry,expected_pid=offer['entry_pid'])
        require(str(issuer_birth['created'])==offer['issuer_created'] and not issuer_birth['exited'] and
                str(entry_birth['created'])==offer['entry_created'] and not entry_birth['exited'] and
                issuer_birth['image']==str(CODE/'g2_native_source_issuer_v971.exe') and
                entry_birth['image']==str(CODE/'g2_native_entry_authority_v971.exe'),'MANAGEMENT_ORIGINAL_TREE_JOIN')
        result['issuer_birth']=issuer_birth;result['entry_birth']=entry_birth
        owned_tree_adopted=True
        result['issuer_witness_registration']='UNKNOWN'
        register_issuer_witness(issuer_witness_registrar,authority_original,authority_pipe,
                                issuer,issuer_birth,entry,entry_birth,formal,plan['issuer_formal_contract'])
        result['issuer_witness_registration']='AUTHORITY_ISSUER_WITNESS_ORIGINAL_BOUND'
        api.write(ack_writer,b'A');ack_writer.close(tail=True)
        api.budget.cleanup=True
        if not wait_observer_original(p,plan['formal_approved_resources']['R8']):
            return retain_with_streams('OBSERVER_TERMINAL_TIMEOUT')
        terminal=True
        require(all(capture.done.wait(remaining_seconds(5,tail=True)) and capture.eof and not capture.issue for capture in captures),'MANAGEMENT_OBSERVER_DUAL_EOF')
        result['observer_terminal']=api.terminal_fingerprint(p,birth);result['observer_exit']=api.exit_code(p)
        try:
            measured=api.peak(p)
            result['R5_observer_observation']={'state':'OBSERVED','peak_working_set':measured['working_set'],
                'peak_pagefile_usage':measured['private_commit'],'scope':'original handle kernel counters; no hard R5 enforcement claim'}
        except OSError as error:
            result['R5_observer_observation']={'state':'UNKNOWN','winerror':error.winerror}
        result['issuer_terminal']=api.terminal_fingerprint(issuer,issuer_birth)
        result['entry_terminal']=api.terminal_fingerprint(entry,entry_birth)
        result['issuer_exit']=api.exit_code(issuer);result['entry_exit']=api.exit_code(entry)
        child_info,child_bytes=api.file_bytes(DIRECTORY/'observer.result.json',32768)
        child=json.loads(child_bytes)
        result['formal_native_starts']=positive_child_receipt(result,child)
        result['observer_result']={'path':str(DIRECTORY/'observer.result.json'),**child_info,'sha256':sha256(child_bytes).hexdigest()}
        for original,before in zip(boot_originals,boot_facts,strict=True):api.source_end_identity(original,before)
        recheck_runtime_sources(source_rows, parent_rows, codec_rows, ordinary)
        for name,capture in zip(('stdout','stderr'),captures,strict=True):
            raw=bytes(capture.raw);path=DIRECTORY/('management.observer.'+name+'.raw')
            identity=persist_manager_file(path,raw,report_identity=True)
            result[name]={'path':str(path),'identity':identity['identity'],'bytes':len(raw),'sha256':sha256(raw).hexdigest(),'EOF':True}
        # Both raw files and their EOF evidence have returned. Once a close
        # starts, no recovery path may assume those process handles remain usable.
        release_step='issuer'
        issuer.close(tail=True)
        issuer=None
        release_step='entry'
        entry.close(tail=True)
        entry=None
        release_step='observer'
        p.close(tail=True)
        p=None
        release_step='pipes'
        close_manager_pipes(pipes, overlapped_captures)
        release_step='sources'
        held.close()
        release_step='balance'
        require(not api.budget.retained and api.budget.live_handles==1,'MANAGEMENT_ONLY_CONTROL_GUARD_REMAINS')
        result['state']='PASS_POSITIVE_ORIGINALS_ONLY'
    except Exception as error:
        api.budget.cleanup=True
        if release_step is not None:
            # The primary exception remains in scope while awaiting custody.
            # Preserve the two committed raw references even on accounting errors.
            try:
                detail=str(error)[:192]
            except Exception:
                detail=None
            result['issue']={'type':type(error).__name__,'message':detail,'release_step':release_step}
            return retained_report('MANAGEMENT_HANDLE_RETURN_OR_CLOSE_UNKNOWN',result)
        result['issue']={'type':type(error).__name__,'message':str(error)[:192]}
        if created:
            if not resumed:
                api.budget.charge('stop_owned_never_resumed_observer_once',tail=True)
                api.win(api.TerminateProcess(p.value,96),'owned suspended observer disposition')
                terminal=wait_tail(p,5000)
                if not terminal:return retain_with_streams('OBSERVER_SUSPENDED_DISPOSITION_UNKNOWN',result)
                for h in launch_copies:h.close(tail=True)
                for capture in captures:
                    if capture.thread.ident is None:capture.start()
                if not all(capture.done.wait(remaining_seconds(3,tail=True)) and capture.eof and not capture.issue for capture in captures):
                    return retain_with_streams('SUSPENDED_OBSERVER_ACTUAL_EOF_UNKNOWN',result)
                result['state']='FAIL_PRIVATE_OBSERVER_BIRTH_ADMISSION'
            elif api.wait(p,0,tail=True) and all(capture.done.wait(remaining_seconds(3,tail=True)) and capture.eof and not capture.issue for capture in captures):
                terminal=True
                child_result=DIRECTORY/'observer.result.json'
                if child_result.is_file():
                    _,raw=api.file_bytes(child_result,32768);failure=json.loads(raw)
                    if failure.get('state') not in ('FAIL_ADMISSION_BEFORE_ENTRY','FAIL_OBSERVER_ADMISSION_BEFORE_CPP_CREATION'):
                        return retain_with_streams('MANAGEMENT_DOWNSTREAM_FAILURE_OWNERSHIP_UNKNOWN',result)
                    result['child_failure']={'state':failure['state'],'issue':failure.get('issue'),
                        'path':str(child_result),'bytes':len(raw),'sha256':sha256(raw).hexdigest()}
                    result['state']='FAIL_CANDIDATE_ADMISSION_BEFORE_ENTRY'
                    result['formal_native_starts']=0
                elif not (DIRECTORY/'create_intent.json').exists():
                    result['state']='FAIL_PRIVATE_OBSERVER_BEFORE_CPP_CREATION_INTENT'
                else:return retain_with_streams('MANAGEMENT_CPP_CREATION_OWNERSHIP_UNKNOWN',result)
            else:return retain_with_streams('MANAGEMENT_FIRST_FAILURE',result)
            result['observer_exit']=api.exit_code(p)
            if 'observer_birth' in result:result['observer_terminal']=api.terminal_fingerprint(p,result['observer_birth'])
            for name,capture in zip(('stdout','stderr'),captures,strict=True):
                raw=bytes(capture.raw);target_path=DIRECTORY/('management.observer.'+name+'.raw')
                identity=persist_manager_file(target_path,raw,report_identity=True)
                result[name]={'path':str(target_path),'identity':identity['identity'],'bytes':len(raw),'sha256':sha256(raw).hexdigest(),'EOF':True}
            if thread is not None:thread.close(tail=True);thread=None
            for query in (issuer,entry):
                if query is not None:
                    if not api.wait(query,0,tail=True):return retain_with_streams('MANAGEMENT_DERIVED_ORIGINAL_STILL_LIVE',result)
                    query.close(tail=True)
            issuer=entry=None
            if p is not None:p.close(tail=True);p=None
        if api.budget.retained:return retain_with_streams('MANAGEMENT_HANDLE_RETURN_OR_CLOSE_UNKNOWN',result)
        # Before creation there is no child to dispose; close only known input
        # handles. An admission/preparation failure never starts another child.
        close_manager_pipes(pipes, overlapped_captures)
        held.close()
    api.budget.cleanup=True
    result['owned_tree_adopted']=owned_tree_adopted
    result['meter_snapshot_before_final_record']=api.budget.snapshot()
    result['manager_R7_before_final_record']=manager_retention.snapshot()
    result['remaining_scope']='formal G4, R5 enforcement, current ROOT/S positive run and complete all-owner budgets remain OPEN'
    finalization_issue = 'MANAGEMENT_FINAL_RECORD_UNCONFIRMED'
    try:
        if directory_created:
            record(DIRECTORY/'management.result.json', result)
        finalization_issue = 'MANAGEMENT_FINAL_GUARD_CLOSE_UNCONFIRMED'
        if control_guard is not None:
            control_guard.close(tail=True)
        require(not api.budget.retained and api.budget.live_handles == 0, 'MANAGEMENT_FINAL_GUARD_CLOSE')
    except Exception as error:
        error_kind = 'Exception'
        native_error = None
        if isinstance(error, OSError):
            error_kind = 'OSError'
            native_error = error.winerror if getattr(error, 'winerror', None) is not None else error.errno
        elif isinstance(error, ValueError):
            error_kind = 'ValueError'
        if type(native_error) is not int or not 0 <= native_error <= 0xffffffff:
            native_error = None
        formal_starts = result.get('formal_native_starts')
        if type(formal_starts) is not int or formal_starts not in (0, 1):
            formal_starts = None
        return retained_report(finalization_issue, {'formal_native_starts': formal_starts,
                    'error_kind': error_kind, 'native_error': native_error})
    print(json.dumps(result,ensure_ascii=True),flush=True)
    return 0 if result['state'].startswith('PASS_') else 2

if __name__=='__main__':
    raise SystemExit('POSITIVE_MANAGER_REQUIRES_ADMITTED_LAUNCHER')
