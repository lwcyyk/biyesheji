"""Private observer: one original Entry adoption and qualified positive continuation.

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


def valid_authority_endpoint(name):
    prefix = r"\\.\pipe\g2-native-authority-v670-"
    return (type(name) is str and name.startswith(prefix) and len(name) == len(prefix) + 32
            and all(character in "0123456789abcdef" for character in name[len(prefix):]))


IDENTIFICATION_ONLY = 0x00110000


def verify_original_peer(api, pipe, original, birth, *, server_end):
    """Compare the OS-reported pipe peer with the retained original handle."""
    require(type(birth) is dict and set(birth) == {"pid", "created", "exited", "image", "in_job"}
            and type(birth["pid"]) is int and birth["pid"] > 0
            and type(birth["created"]) is int and birth["created"] > 0
            and birth["exited"] == 0, "AUTHORITY_ENDPOINT_BIRTH")
    peer = wintypes.DWORD()
    query = api.GetNamedPipeClientProcessId if server_end else api.GetNamedPipeServerProcessId
    api.budget.charge("fresh_endpoint_peer_pid", read=4)
    api.win(query(pipe.value, ctypes.byref(peer)), "fresh authority pipe peer")
    api.budget.charge("fresh_endpoint_original_pid", read=4)
    require(peer.value == birth["pid"] == api.GetProcessId(original.value), "AUTHORITY_ENDPOINT_PEER_PID")
    actual = api.fingerprint(original, expected_pid=peer.value)
    require(actual == birth, "AUTHORITY_ENDPOINT_PEER_CHANGED")
    return actual


class ObserverAuthorityEndpoint:
    """One client open of the protected attempt's endpoint, with no wait/retry."""

    def __init__(self, sdk, api, endpoint):
        require(valid_authority_endpoint(endpoint),
                "AUTHORITY_ENDPOINT_NAME_SCOPE")
        self.sdk = sdk
        self.api = api
        self.endpoint = endpoint
        self.open_issued = False

    def connect(self, held, authority_original, authority_birth, deadline):
        api = self.api
        require(not self.open_issued, "AUTHORITY_ENDPOINT_OPEN_ALREADY_ISSUED")
        require(self.sdk.moment_ns() < deadline <= api.budget.work_until_ns,
                "AUTHORITY_ENDPOINT_CONNECT_DEADLINE")
        api.budget.charge("CreateFileW_observer_authority_once")
        self.open_issued = True
        value = api.CreateFileW(self.endpoint, 0xc0000000, 0, None, 3, IDENTIFICATION_ONLY, None)
        pipe = self.sdk.OwnedHandle(api, value, "observer_opened_authority_pipe")
        try:
            mode = wintypes.DWORD(1)
            api.budget.charge("SetNamedPipeHandleState_observer_authority_nowait")
            api.win(api.SetNamedPipeHandleState(pipe.value, ctypes.byref(mode), None, None),
                    "observer authority pipe mode")
            verify_original_peer(api, pipe, authority_original, authority_birth, server_end=False)
            require(self.sdk.moment_ns() < deadline, "AUTHORITY_ENDPOINT_CONNECT_DEADLINE")
        except BaseException:
            pipe.close(tail=True)
            raise
        return held.enter_context(pipe)


def positive_parameters(capsule, default_limits):
    formal = capsule.get("native_positive")
    require(type(formal) is dict and formal.get("schema") == "g2-native-positive-observer-capsule/2",
            "POSITIVE_CAPSULE_REQUIRED")
    owner_limits = formal.get("observer_limits")
    require(type(owner_limits) is dict and set(owner_limits) == set(default_limits)
            and all(type(owner_limits[name]) is dict and set(owner_limits[name]) == set(default_limits[name])
                    for name in default_limits), "POSITIVE_OBSERVER_LIMITS_REQUIRED")
    require(all(type(value) is int and value >= 0
                for name, row in owner_limits.items() for key, value in row.items() if key != "owners"),
            "POSITIVE_OBSERVER_LIMIT_VALUES")
    reservations = owner_limits["R2"]["owners"]
    require(type(reservations) is dict and type(reservations.get("observer")) is dict,
            "POSITIVE_OBSERVER_RESERVATION")
    selected = reservations["observer"]
    require(all(type(selected.get(key)) is int and selected[key] > 0
                for key in ("work_calls","tail_calls","work_read_bytes","tail_read_bytes","write_bytes"))
            and type(selected.get("starts")) is int and selected["starts"] == 1
            and owner_limits["R1"]["automatic_reruns"] == 0, "POSITIVE_OBSERVER_ONCE")
    require(type(formal.get("authority_birth")) is dict and type(formal.get("authority_limits")) is dict
            and type(formal.get("control_directory_reference")) is dict
            and type(formal.get("terminal_timeout_ms")) is int and formal["terminal_timeout_ms"] > 0,
            "POSITIVE_AUTHORITY_INPUT_REQUIRED")
    require(valid_authority_endpoint(formal.get("authority_endpoint")), "AUTHORITY_ENDPOINT_NAME_SCOPE")
    handles = (formal.get("authority_process_handle"), capsule.get("ack_read_handle"))
    require(all(type(handle) is int and 0 < handle < 2**64 for handle in handles)
            and len(set(handles)) == 2, "POSITIVE_INHERITED_HANDLES")
    return formal, owner_limits

FORMAL, limits = positive_parameters(CAPSULE, sdk.default_limits())
require(records["Observer"]["sha256"] == "c6f5b2d2826eabbe072d891ec25cb6025180fcc3a9dbc5271cb7fed2f3fe641b",
        "POSITIVE_V642_OBSERVER_REQUIRED")
api=sdk.Win32(sdk.new_budget(limits,role="observer",shared=CAPSULE['shared_deadline']))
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

    def archive_raw(self, path, body):
        # Use the same private CREATE_NEW writer as the observer checkpoints.
        return self.record(self.api, path, None, raw=body)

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
    started = sdk.moment_ns()
    deadline = min(api.budget.work_until_ns, started + 640_000_000)
    require(deadline > started, 'CPP_ACK_CONFIRMATION_WINDOW_EXPIRED')
    frame = session.captures[0].event('ENTRY_ORIGINAL_ACK_VERIFIED',
                                      seconds=(deadline - started) / 1_000_000_000)
    expected = {
        'event': 'ENTRY_ORIGINAL_ACK_VERIFIED',
        'issuer_pid': session.issuer_birth['pid'],
        'issuer_created': str(session.issuer_birth['created']),
        'entry_pid': session.entry_birth['pid'],
        'entry_created': str(session.entry_birth['created']),
    }
    require(type(frame.get('issuer_pid')) is int and type(frame.get('entry_pid')) is int and frame == expected,
            'CPP_ORIGINAL_ACK_EVENT_IDENTITY')
    require(not api.wait(session.process,0) and not api.wait(session.entry,0),
            'ACK_CONSUMPTION_LIVE_ORIGINALS')
    require(sdk.moment_ns() < deadline, 'CPP_ACK_CONFIRMATION_WINDOW_EXPIRED')
    return {'event': frame, 'scope': 'issuer confirms the validated ACK on its original stdout'}



SCENARIO = "R58-NQ-ONE-BARRIER-ANCESTOR-TERMINATE"

QUALIFICATION_FIELDS = ("full_G4", "full_B_H", "all_R1_R8", "remaining_one_attempt", "all_owners_priced")

def bound_reference(reference, directory, leaf, limit):
    require(type(reference) is dict and reference.get("path") == str(directory / leaf)
            and type(reference.get("bytes")) is int and 0 < reference["bytes"] <= limit
            and hex_field(reference.get("identity"), 48) and hex_field(reference.get("sha256"), 64),
            "POSITIVE_DOCUMENT_REFERENCE:" + leaf)
    return reference

def same_reference(received, held):
    return type(received) is dict and all(received.get(name) == held[name]
                                         for name in ("path", "identity", "bytes", "sha256"))

def same_birth(document, birth, pid_key, time_key):
    return (type(document) is dict and type(document.get(pid_key)) is int and document[pid_key] == birth["pid"]
            and document.get(time_key) == str(birth["created"]))

def check_manifest(manifest, session):
    require(type(manifest) is dict and manifest.get("schema") == "g2-supervised-native-attempt/1"
            and manifest.get("approved") is True and manifest.get("runs") == 1
            and manifest.get("automatic_reruns") == 0
            and manifest.get("control_root") == str(session.directory)
            and same_birth(manifest.get("entry_authority"), session.entry_birth, "pid", "created")
            and same_birth(manifest.get("source_issuer_instance"), session.issuer_birth, "pid", "created"),
            "POSITIVE_MANIFEST_INSTANCE")

def check_plan(plan, session, manifest_reference, birth_reference):
    require(type(plan) is dict and plan.get("schema") == "g2-qualified-formal-execution-plan/1"
            and plan.get("approved") is True and plan.get("genuine_Grant_issued") is True
            and plan.get("runs") == 1 and plan.get("automatic_reruns") == 0
            and same_birth(plan.get("entry_authority"), session.entry_birth, "pid", "created"),
            "POSITIVE_PLAN_AUTHORITY")
    gates = plan.get("qualification")
    require(type(gates) is dict and all(gates.get(field) is True for field in QUALIFICATION_FIELDS),
            "POSITIVE_PLAN_QUALIFICATION")
    require(same_reference(plan.get("manifest"), manifest_reference)
            and same_reference(plan.get("independent_issuer_birth_receipt"), birth_reference),
            "POSITIVE_PLAN_BIRTH_RECEIPT_JOIN")

def check_commit(commit, session, plan_reference):
    require(type(commit) is dict and commit.get("schema") == "g2-live-issuer-commit/1"
            and commit.get("state") == "COMMITTED" and commit.get("plan_sha256") == plan_reference["sha256"]
            and same_birth(commit, session.entry_birth, "entry_pid", "entry_created")
            and same_birth(commit, session.issuer_birth, "issuer_pid", "issuer_created"),
            "POSITIVE_COMMIT_INSTANCE")

def continue_positive(session, observe_original_ack, documents, terminal_timeout_ms):
    """Consume a manifest, a post-birth commit bundle, then an independent decision.

    documents.manifest(issuer_birth, entry_birth, deadline_ns) returns (ref, body).
    documents.commit_bundle(manifest_ref, birth_ref, deadline_ns) returns
    (plan_ref, plan_body, commit_ref, commit_body).
    documents.start_decision(native_commit_event, deadline_ns) returns (ref, body).
    None of the methods are called until their preceding boundary has passed.
    """
    try:
        require(session.created and session.entry is not None and not session.pending and not session.committed
                and not getattr(session, "positive_continuation_entered", False),
                "POSITIVE_CONTINUATION_ALREADY_ENTERED_OR_UNBOUND")
        session.positive_continuation_entered = True
        deadline = min(session.approval_until_ns, session.api.budget.work_until_ns)
        commit_deadline = min(session.commit_until_ns, deadline)
        require(type(terminal_timeout_ms) is int and terminal_timeout_ms > 0
                and session.sdk.moment_ns() < commit_deadline, "POSITIVE_CONTINUATION_WINDOW")

        acknowledgment = observe_original_ack(session)
        event = acknowledgment.get("event") if type(acknowledgment) is dict else None
        require(type(event) is dict and event.get("event") == "ENTRY_ORIGINAL_ACK_VERIFIED"
                and same_birth(event, session.issuer_birth, "issuer_pid", "issuer_created")
                and same_birth(event, session.entry_birth, "entry_pid", "entry_created"),
                "POSITIVE_ORIGINAL_ACK_REQUIRED")
        manifest_ref, manifest = documents.manifest(session.issuer_birth, session.entry_birth, commit_deadline)
        bound_reference(manifest_ref, session.directory, "manifest.json", 32768)
        check_manifest(manifest, session)
        require(session.sdk.moment_ns() < commit_deadline, "POSITIVE_MANIFEST_DEADLINE")
        birth_ref = session.seal_birth_receipt(manifest_ref["sha256"], SCENARIO)
        bound_reference(birth_ref, session.directory, "issuer_birth_receipt.json", 8192)
        require(birth_ref["identity"] != manifest_ref["identity"], "POSITIVE_BIRTH_MANIFEST_ALIAS")

        plan_ref, plan, commit_ref, commit = documents.commit_bundle(manifest_ref, birth_ref, commit_deadline)
        bound_reference(plan_ref, session.directory, "execution_plan.json", 32768)
        bound_reference(commit_ref, session.directory, "issuer_commit.json", 8192)
        require(len({item["identity"] for item in (plan_ref, commit_ref, manifest_ref, birth_ref)}) == 4,
                "POSITIVE_PRECOMMIT_DOCUMENT_ALIAS")
        check_plan(plan, session, manifest_ref, birth_ref)
        check_commit(commit, session, plan_ref)
        require(session.sdk.moment_ns() < commit_deadline, "POSITIVE_PRECOMMIT_DEADLINE")
        observed = session.commit(plan_ref, commit_ref)
        require(type(observed) is dict and observed.get("event") == "COMMIT_OBSERVED"
                and type(observed.get("entry_resumes")) is int and observed["entry_resumes"] == 0
                and hex_field(observed.get("challenge"), 64) and observed["challenge"] == session.challenge
                and observed.get("commit_sha256") == commit_ref["sha256"]
                and session.commit_identity == commit_ref["identity"] and session.committed,
                "POSITIVE_NATIVE_COMMIT_REQUIRED")

        require(session.sdk.moment_ns() < deadline, "POSITIVE_DECISION_WINDOW")
        approval_ref, approval_body = documents.start_decision(observed, deadline)
        bound_reference(approval_ref, session.directory, "independent_start_approval.json", 8192)
        require(len({item["identity"] for item in (plan_ref, commit_ref, manifest_ref, birth_ref, approval_ref)}) == 5
                and session.sdk.moment_ns() < deadline, "POSITIVE_INDEPENDENT_DECISION_BOUNDARY")
        session.start_after_decision(approval_ref, approval_body)
        require(session.start_issued, "POSITIVE_START_NOT_ISSUED")
        session.api.budget.cleanup = True
        result = session.finalize(terminal_timeout_ms)
        require(session.terminal, "POSITIVE_ORIGINAL_TERMINAL_UNKNOWN")
        return result
    except Exception as error:
        if session.created:
            return session.retain_unknown("positive_continuation:" + type(error).__name__ + ":" + str(error)[:128])
        raise

def unique_members(items):
    value = dict(items)
    require(len(value) == len(items), "DOCUMENT_INTAKE_DUPLICATE_MEMBER")
    return value

class ProtectedDocumentIntake:
    """Adapt separately offered references to the V643 document methods.

    supplier.manifest_ref(issuer_birth, entry_birth, deadline_ns) returns one reference.
    supplier.commit_refs(manifest_ref, birth_ref, deadline_ns) returns two references.
    supplier.start_decision(commit_event, deadline_ns) returns a reference and the
    independent decision body. V642 performs the actual same-handle START read.
    """

    def __init__(self, session, supplier, directory_reference):
        self.session = session
        self.supplier = supplier
        self.directory_reference = directory_reference
        self.phase = "manifest"
        self.file_ids = set()

    def advance(self, expected, next_phase, deadline):
        require(self.phase == expected, "DOCUMENT_INTAKE_ORDER")
        self.phase = next_phase
        self.require_time(deadline)

    def require_time(self, deadline):
        require(self.session.sdk.moment_ns() < deadline <= self.session.approval_until_ns,
                "DOCUMENT_INTAKE_DEADLINE")

    def inspect_access(self, handle):
        descriptor = self.session.api.descriptor(handle)
        ordinary = self.session.api.allowed_mask(descriptor["raw"], self.session.ordinary)
        require(descriptor["protected"] and descriptor["owner"] in ("S-1-5-32-544", "S-1-5-18")
                and not ordinary & 0xD0156, "DOCUMENT_INTAKE_PROTECTION")
        return descriptor, ordinary

    def pin_directory(self):
        reference = self.directory_reference
        path = Path(self.session.directory)
        require(reference.get("path") == str(path) and hex_field(reference.get("identity"), 48)
                and hex_field(reference.get("descriptor_sha256"), 64), "DOCUMENT_INTAKE_DIRECTORY_REFERENCE")
        api = self.session.api
        handle = self.session.held.enter_context(api.open(path, 0x120081, directory=True, share=3))
        actual = api.identity(handle, path, directory=True)
        descriptor, ordinary = self.inspect_access(handle)
        require(actual["identity"] == reference["identity"] and descriptor["sha256"] == reference["descriptor_sha256"]
                and ordinary == reference.get("ordinary_maximum"), "DOCUMENT_INTAKE_DIRECTORY_ORIGINAL")
        self.session.namespace_pins.append((handle, {
            "path": str(path), "identity": actual["identity"],
            "descriptor_sha256": descriptor["sha256"], "ordinary_maximum": ordinary,
        }))
        self.file_ids.add(actual["identity"])

    def file_reference(self, reference, leaf, maximum):
        path = Path(self.session.directory) / leaf
        size = reference.get("bytes")
        identity = reference.get("identity")
        digest = reference.get("sha256")
        require(reference.get("path") == str(path) and type(size) is int and 0 < size <= maximum
                and hex_field(identity, 48) and hex_field(digest, 64) and identity not in self.file_ids,
                "DOCUMENT_INTAKE_FILE_REFERENCE:" + leaf)
        return {"path": str(path), "identity": identity, "bytes": size, "sha256": digest}

    def read_file(self, offered, leaf, maximum, deadline):
        self.require_time(deadline)
        reference = self.file_reference(offered, leaf, maximum)
        path = Path(reference["path"])
        api = self.session.api
        handle = self.session.held.enter_context(api.open(path, 0x80020080, share=1))
        actual = api.identity(handle, path, require_unique_link=True)
        self.inspect_access(handle)
        require(actual["identity"] == reference["identity"] and actual["bytes"] == reference["bytes"],
                "DOCUMENT_INTAKE_FILE_ORIGINAL:" + leaf)
        raw = api.read(handle, reference["bytes"])
        require(len(raw) == reference["bytes"] and not api.read(handle, 1)
                and sha256(raw).hexdigest() == reference["sha256"], "DOCUMENT_INTAKE_FILE_BYTES:" + leaf)
        api.source_end_identity(handle, actual)
        body = json.loads(raw, object_pairs_hook=unique_members)
        require(type(body) is dict, "DOCUMENT_INTAKE_OBJECT_REQUIRED:" + leaf)
        self.require_time(deadline)
        self.session.pins.append((handle, actual))
        self.file_ids.add(actual["identity"])
        return reference, body

    def manifest(self, issuer_birth, entry_birth, deadline_ns):
        self.advance("manifest", "commit", deadline_ns)
        require(issuer_birth == self.session.issuer_birth and entry_birth == self.session.entry_birth,
                "DOCUMENT_INTAKE_LIVE_BIRTH_REFERENCES")
        self.pin_directory()
        offered = self.supplier.manifest_ref(issuer_birth, entry_birth, deadline_ns)
        return self.read_file(offered, "manifest.json", 32768, deadline_ns)

    def commit_bundle(self, manifest_ref, birth_ref, deadline_ns):
        self.advance("commit", "start", deadline_ns)
        birth_id = birth_ref.get("identity")
        require(manifest_ref.get("identity") in self.file_ids and hex_field(birth_id, 48)
                and birth_id not in self.file_ids, "DOCUMENT_INTAKE_BIRTH_REFERENCE")
        self.file_ids.add(birth_id)
        plan, commit = self.supplier.commit_refs(manifest_ref, birth_ref, deadline_ns)
        plan_ref, plan_body = self.read_file(plan, "execution_plan.json", 32768, deadline_ns)
        commit_ref, commit_body = self.read_file(commit, "issuer_commit.json", 8192, deadline_ns)
        return plan_ref, plan_body, commit_ref, commit_body

    def start_decision(self, native_commit, deadline_ns):
        self.advance("start", "closed", deadline_ns)
        session = self.session
        require(session.committed and session.commit_identity in self.file_ids
                and native_commit.get("event") == "COMMIT_OBSERVED"
                and type(native_commit.get("entry_resumes")) is int and native_commit["entry_resumes"] == 0
                and native_commit.get("commit_sha256") == session.commit_sha
                and hex_field(native_commit.get("challenge"), 64)
                and native_commit["challenge"] == session.challenge, "DOCUMENT_INTAKE_ACTUAL_COMMIT")
        reference, body = self.supplier.start_decision(native_commit, deadline_ns)
        reference = self.file_reference(reference, "independent_start_approval.json", 8192)
        self.require_time(deadline_ns)
        return reference, body

class AuthorityReferenceChannel:
    """Borrow the qualified pipe and original authority handle from caller custody.

    The caller supplies the actual approved actor, the original handles and
    admitted numeric limits. This class neither opens a process by PID nor
    grants the authority or creates approval documents.
    """

    def __init__(self, sdk, api, pipe, original_authority, authority_birth, *,
                 maximum_request, maximum_response, maximum_polls, interval_ns):
        require(type(maximum_request) is int and 4 < maximum_request <= sdk.MAX_RECORD
                and type(maximum_response) is int and 0 < maximum_response <= 1024 * 1024
                and type(maximum_polls) is int and maximum_polls > 0
                and type(interval_ns) is int and interval_ns > 0, "AUTHORITY_REFERENCE_LIMITS")
        require(type(authority_birth.get("pid")) is int and authority_birth["pid"] > 0
                and type(authority_birth.get("created")) is int and authority_birth["created"] > 0
                and not authority_birth["exited"] and not authority_birth["in_job"],
                "AUTHORITY_REFERENCE_QUALIFIED_BIRTH_REQUIRED")
        self.sdk, self.api, self.pipe = sdk, api, pipe
        self.authority, self.birth = original_authority, authority_birth.copy()
        self.maximum_request = maximum_request
        self.maximum_response = maximum_response
        self.maximum_polls = maximum_polls
        self.interval_ns = interval_ns
        self.phase = "manifest_ref"
        self.sequence = 0
        api.budget.charge("reference_channel_mode_resolve", calls=2)
        kernel = ctypes.WinDLL(r"C:\Windows\System32\kernel32.dll", use_last_error=True)
        self.pipe_state = kernel.GetNamedPipeHandleStateW
        self.pipe_state.argtypes = (wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD),
                                    ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p,
                                    ctypes.c_void_p, wintypes.DWORD)
        self.pipe_state.restype = wintypes.BOOL

    def check_time(self, deadline):
        require(self.sdk.moment_ns() < deadline <= self.api.budget.work_until_ns, "AUTHORITY_REFERENCE_DEADLINE")

    def verify_endpoint(self):
        peer = wintypes.DWORD()
        self.api.budget.charge("reference_channel_server_pid", read=4)
        self.api.win(self.api.GetNamedPipeServerProcessId(self.pipe.value, ctypes.byref(peer)), "reference authority peer")
        self.api.budget.charge("reference_channel_original_pid", read=4)
        require(peer.value == self.birth["pid"] == self.api.GetProcessId(self.authority.value),
                "AUTHORITY_REFERENCE_PEER")
        actual = self.api.fingerprint(self.authority, expected_pid=self.birth["pid"])
        require(actual["created"] == self.birth["created"] and not actual["exited"] and not actual["in_job"]
                and Path(actual["image"]) == Path(self.birth["image"]), "AUTHORITY_REFERENCE_ORIGINAL_LIVENESS")
        mode = wintypes.DWORD()
        self.api.budget.charge("reference_channel_byte_nowait_mode", read=4)
        self.api.win(self.pipe_state(self.pipe.value, ctypes.byref(mode), None, None, None, None, 0),
                     "reference channel mode")
        require(mode.value & 3 == 1, "AUTHORITY_REFERENCE_BYTE_NOWAIT_REQUIRED")

    def read_exact(self, width, deadline):
        data = bytearray()
        while len(data) < width:
            self.check_time(deadline)
            require(self.polls_left > 0, "AUTHORITY_REFERENCE_POLL_BOUND")
            self.polls_left -= 1
            available = wintypes.DWORD()
            self.api.budget.charge("reference_channel_peek", read=4)
            self.api.win(self.api.PeekNamedPipe(self.pipe.value, None, 0, None, ctypes.byref(available), None),
                         "reference frame peek")
            if available.value:
                amount = min(width - len(data), available.value)
                require(amount <= self.bytes_left, "AUTHORITY_REFERENCE_REQUESTED_READ_BOUND")
                self.bytes_left -= amount
                part = self.api.read(self.pipe, amount)
                require(0 < len(part) <= amount, "AUTHORITY_REFERENCE_SHORT_OR_EOF")
                data.extend(part)
            else:
                left = deadline - self.sdk.moment_ns()
                require(left > 0, "AUTHORITY_REFERENCE_DEADLINE")
                time.sleep(min(self.interval_ns, left) / 1_000_000_000)
        return bytes(data)

    def exchange(self, action, next_phase, value, deadline):
        require(self.phase == action, "AUTHORITY_REFERENCE_ORDER")
        # Spend the phase before I/O so an uncertain send can never be retried.
        self.phase = None
        self.check_time(deadline)
        self.verify_endpoint()
        request = self.sdk.wire({"sequence": self.sequence + 1, "action": action, "value": value})
        require(len(request) <= self.maximum_request, "AUTHORITY_REFERENCE_REQUEST_BOUND")
        self.check_time(deadline)
        self.api.write(self.pipe, request)
        self.sequence += 1
        self.polls_left = self.maximum_polls
        self.bytes_left = self.maximum_response + 4
        width = int.from_bytes(self.read_exact(4, deadline), "little")
        require(0 < width <= self.maximum_response, "AUTHORITY_REFERENCE_RESPONSE_BOUND")
        raw = self.read_exact(width, deadline)
        envelope = json.loads(raw)
        require(type(envelope) is dict and self.sdk.canonical(envelope) == raw
                and type(envelope.get("sequence")) is int and envelope["sequence"] == self.sequence
                and envelope.get("action") == action and envelope.get("status") == "CONFIRMED"
                and type(envelope.get("value")) is dict, "AUTHORITY_REFERENCE_RESPONSE")
        self.verify_endpoint()
        self.check_time(deadline)
        self.phase = next_phase
        return envelope["value"]

    def manifest_ref(self, issuer_birth, entry_birth, deadline_ns):
        return self.exchange("manifest_ref", "commit_refs", {"issuer": issuer_birth, "entry": entry_birth},
                             deadline_ns)["manifest"]

    def commit_refs(self, manifest_ref, birth_ref, deadline_ns):
        response = self.exchange("commit_refs", "start_decision", {"manifest": manifest_ref, "birth_receipt": birth_ref},
                                 deadline_ns)
        return response["plan"], response["commit"]

    def start_decision(self, native_commit, deadline_ns):
        require(native_commit.get("event") == "COMMIT_OBSERVED"
                and type(native_commit.get("entry_resumes")) is int and native_commit["entry_resumes"] == 0,
                "AUTHORITY_REFERENCE_NATIVE_COMMIT_REQUIRED")
        response = self.exchange("start_decision", None, {"observed_commit": native_commit}, deadline_ns)
        return response["approval"], response["body"]

def positive_authority_intake(session, formal):
    original = session.held.enter_context(sdk.OwnedHandle(
        api, formal['authority_process_handle'], 'positive_authority_original'))
    token = api.token(original)
    require(token['user_sid'] == sdk.OWNER_SID and token['type'] == 1 and token['elevated'] == 1
            and not token['appcontainer'], 'POSITIVE_ACTUAL_AUTHORITY_TOKEN')
    birth = formal['authority_birth']
    require(birth['exited'] == 0 and not birth['in_job'], 'AUTHORITY_REFERENCE_QUALIFIED_BIRTH_REQUIRED')
    endpoint = ObserverAuthorityEndpoint(sdk, api, formal['authority_endpoint'])
    pipe = endpoint.connect(session.held, original, birth, api.budget.work_until_ns)
    channel = AuthorityReferenceChannel(sdk, api, pipe, original, birth, **formal['authority_limits'])
    channel.verify_endpoint()
    session.bind_witness_authority(original,birth)
    return ProtectedDocumentIntake(session, channel, formal['control_directory_reference'])


def positive_observer_terminal(session,terminal_record):
    native=json.loads(bytes(session.captures[0].raw).splitlines()[-1])
    require(session.terminal and session.start_issued and native['state']=='LIVE_CONTROLLER_TERMINAL'
            and type(native['entry_resumes']) is int and native['entry_resumes']==1
            and native['entry_terminal'] is True and native['entry_exit']==0 and native['committed'] is True
            and native['post_commit_start_approved'] is True and native['closed'] is True
            and native.get('commit_witness_write_issued') is True
            and native.get('commit_witness_write_returned') is True
            and native.get('commit_witness_written') == 211,
            'POSITIVE_OBSERVER_ORIGINAL_TERMINAL_REQUIRED')
    return {'terminal_receipt':terminal_record,'original_entry_resumes':native['entry_resumes'],
            'formal_native_starts':1,'commit_messages':1,'start_messages':1}



def main():
    session=None
    result={'schema':'g2-v649-positive-observer-originals/1','state':'UNKNOWN_NO_RETRY',
            'formal_native_starts':0,'automatic_retries':0,'formal_G4_qualified':False}
    try:
        result['host']=sdk.verified_admin(api,job_free=True)
        own=types.SimpleNamespace(value=api.GetCurrentProcess())
        descriptor=api.descriptor(own)
        require(descriptor['owner']=='S-1-5-32-544' and descriptor['protected'],'DRIVER_PRIVATE_HOST')
        result['command_codec_preflight']=check_command_codec(CAPSULE['runtime_sources'],_code_open_events)
        session=CandidateObserver(sdk,api,record,DIRECTORY,CAPSULE['source_records'],CAPSULE['contract_ref'],
                                  reservation=observer_retention)
        documents=positive_authority_intake(session,FORMAL)
        birth=session.start_birth()
        result['entry_birth']=birth
        result['issuer_birth']=session.issuer_birth
        print(json.dumps({'event':'OWNED_TREE_OFFER','issuer_pid':session.issuer_birth['pid'],
            'issuer_created':str(session.issuer_birth['created']),'issuer_original':str(session.process.value),
            'entry_pid':birth['pid'],'entry_created':str(birth['created']),'entry_query':str(session.entry.value)},
            ensure_ascii=True),flush=True)
        wait_management_ack()
        terminal_record=continue_positive(session,observe_ack_consumed,documents,FORMAL['terminal_timeout_ms'])
        result.update(positive_observer_terminal(session,terminal_record))
        require(not api.budget.live_handles and not api.budget.retained,'POSITIVE_OBSERVER_CLOSE_REQUIRED')
        result['state']='PASS_FORMAL_OBSERVER_ORIGINALS_ONLY'
    except KnownTerminalFailure as error:
        api.budget.cleanup=True
        result['state']='FAIL_ADMISSION_BEFORE_ENTRY'
        result['issue']={'type':type(error).__name__,'message':str(error)[:160]}
        for name,capture in zip(('stdout','stderr'),session.captures,strict=True):
            result['issuer_'+name]={**session.archive_raw(
                DIRECTORY/('observer.issuer.'+name+'.raw'),bytes(capture.raw)),'EOF':True}
        close_known(session)
        require(not api.budget.live_handles and not api.budget.retained,'POSITIVE_KNOWN_CLOSE_REQUIRED')
    except Exception as error:
        api.budget.cleanup=True
        result['issue']={'type':type(error).__name__,'message':str(error)[:192]}
        if session is None:
            management_ack.close(tail=True)
        elif session.creation_observation()['state']=='NATIVE_CREATE_NOT_REACHED':
            close_known(session)
        else:
            return retain('POSITIVE_OBSERVER_OWNERSHIP_OR_START_UNKNOWN:'+type(error).__name__)
        require(not api.budget.retained and not api.budget.live_handles,'POSITIVE_OBSERVER_PRECREATE_CLOSE')
        result['state']='FAIL_OBSERVER_ADMISSION_BEFORE_CPP_CREATION'
    api.budget.cleanup=True
    result['observer_R7_before_final_record']=observer_retention.snapshot()
    result['meter_snapshot_before_final_record']=api.budget.snapshot()
    result['final_record_suffix']={'record_file':1,'scope':'independent manager confirms actual exit and EOF'}
    record(api,DIRECTORY/'observer.result.json',result)
    print(json.dumps({'state':result['state'],'path':str(DIRECTORY/'observer.result.json')},ensure_ascii=True),flush=True)
    return 0 if result['state'].startswith('PASS_') else 2


if __name__=='__main__':
    try:raise SystemExit(main())
    finally:
        if api.budget.live_handles or api.budget.retained:retain('POSITIVE_OBSERVER_FINAL_CLOSE_UNKNOWN')
