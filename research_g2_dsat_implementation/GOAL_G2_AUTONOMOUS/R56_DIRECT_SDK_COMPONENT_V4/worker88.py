"""Hold and verify the recorded runtime-source set in one ordinary process."""
import hashlib
import json
from pathlib import Path
import sys
import threading
import types

HERE = Path(__file__).resolve().parent
GOAL = HERE.parent
ABI = GOAL / "R56_ABI_CREATEFILE_SDDL_COMPONENT_V1" / "build" / "g2_platform_abi.cp312-win_amd64.pyd"
PARSER = GOAL / "R56_DESCRIPTOR_PARSE_COMPONENT_V1" / "r56_descriptor.py"
FILE = GOAL / "R56_DIRECT_FILE_FACADE_COMPONENT_V2" / "file_facade.py"
PROCESS = GOAL / "R56_DIRECT_PROCESS_FACADE_COMPONENT_V2" / "process_facade.py"
ROOT = GOAL / "R56_DIRECT_ROOT_COMPONENT_V2" / "root_provider_direct_candidate.py"
CATALOG = GOAL / "R56_ELEVATED_RUNTIME_PIN_COMPONENT_V1" / "actual.json"
expected = {ABI: "d104522ffdd262ef27bbeb5fdf5d2374ae1ebe5e836256c80862cf9c23ec8ef0",
            PARSER: "95290cdefe2b8e1c0afb63248829ff27e69fc0767b119f9e7e8d77ce9a375aa9",
            FILE: "fcd8dda5b930d0112ccda586e148003020c8e859a11197372d1bd00f91e3c6f1",
            PROCESS: "56a1993721e5798059665d956266b1686e19e6e3572050a13c9728224519a479",
            ROOT: "4c7fdc7634ea95c2f9b95f4ab61ab6ce6953ad2237ea0e63748e7eb445662067",
            CATALOG: "3a7610fe08ba528ceb89ccf6b0e7583cb8808baf06c497bda20f03f8f5460012"}
for path, digest in expected.items():
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
catalog = json.loads(CATALOG.read_text(encoding="utf-8-sig"))
sources = catalog["runtime_sources"]
assert len(sources) == 88
sys.path[:0] = [str(HERE), str(ABI.parent), str(PARSER.parent), str(FILE.parent), str(PROCESS.parent)]
import g2_platform_abi as abi
from direct_sdk import Win32, OwnedHandle, hash_and_pin
from file_facade import FileFacade

root = types.ModuleType("_r56_direct_88_bridge")
root.__file__ = str(ROOT)
sys.modules[root.__name__] = root
exec(compile(ROOT.read_bytes(), str(ROOT), "exec"), root.__dict__)
root.threading = threading


class Budget:
    def __init__(self):
        self.used = {"io": 0, "win32": 0, "read_bytes": 0, "payload": 0}

    def io_admit(self, _):
        pass

    def take(self, name, amount=1):
        self.used[name] = self.used.get(name, 0) + amount
        limit = 33554432 if name == "read_bytes" else 10000 if name in ("io", "win32") else 2097152
        if self.used[name] > limit:
            raise RuntimeError("FIXTURE_BUDGET_REFUSED_" + name)


class Native:
    handles = ()


class ObservedFileFacade(FileFacade):
    def __init__(self, backend, budget):
        super().__init__(backend, budget)
        self.max_pending = 0

    def _call(self, op, args):
        result = super()._call(op, args)
        self.max_pending = max(self.max_pending, len(self.pending))
        return result


budget, counter = Budget(), {"calls": 0, "read_bytes": 0}
ledger = root.Bridge(budget, counter, Native(), {"handles": 140})
api = Win32(ledger, abi)
api.files = ObservedFileFacade(abi, ledger)
base_open = api.open


def guarded_open(*args, **kwargs):
    with ledger._lock:
        ledger.admit_native(1)
        return base_open(*args, **kwargs)


api.open = guarded_open
native_frames, pinned, rows = [], [], []
primary = subject = None
result = {"state": "UNKNOWN", "formal_native_starts": 0, "jobs_created": 0,
          "protected_writes": 0, "credential_reads": 0, "failures": []}


def owned_op(op, args, label):
    frame = abi.Frame()
    record = {"operation": op, "state": "CALL_DISPATCHING", "frame": frame}
    native_frames.append(record)
    abi.invoke(frame, op, args)
    saved = frame.snapshot()
    record["saved"] = saved
    if saved["stage"] != 2 or saved["effect"] != 2:
        raise RuntimeError("SUBJECT_HANDLE_UNKNOWN")
    record["state"] = "ADOPTING"
    owned = OwnedHandle(api, saved["handle0"], label)
    record["state"] = "ACK_PENDING"
    frame.ack()
    record["state"] = "OWNED"
    return owned


try:
    current = types.SimpleNamespace(value=(1 << 64) - 1)
    token = api.token(current)
    assert token["type"] == 1 and token["elevated"] == 0 and not token["appcontainer"]
    ledger.charge("fixture_open_ordinary_subject")
    primary = owned_op(28, (current.value, 0x0A, bytearray(8)), "fixture_primary")
    ledger.charge("fixture_duplicate_identification_subject")
    subject = owned_op(42, (primary.value,), "fixture_identification")
    primary.close()
    for row in sources:
        ref = row["reference"]
        path = Path(ref["path"])
        with ledger._lock:
            handle, facts = hash_and_pin(api, path, ref["sha256"])
            pinned.append(handle)
        protected_facts = api.identity(handle, path)
        descriptor = api.descriptor(handle)
        mask = api.allowed_mask(handle, descriptor["raw"], subject)
        assert facts["bytes"] == ref["bytes"] and facts["identity"] == row["observed"]["identity"]
        assert protected_facts["identity"] == facts["identity"]
        assert descriptor["owner"] in ("S-1-5-18", "S-1-5-32-544")
        assert descriptor["protected"] and not (mask & 0xD0156)
        assert not api.files.pending
        rows.append({"path": str(path), "bytes": facts["bytes"], "identity": facts["identity"],
                     "sha256": facts["sha256"], "owner": descriptor["owner"], "ordinary_mask": mask})
    assert len(pinned) == 88 and ledger.live_handles == 89
    concurrent_token = api.token(current)
    assert concurrent_token == token and ledger.live_handles == 89 and ledger.peak_handles == 90
    assert sum(api.files.completed.values()) == 1353 and api.files.max_pending == 1
    assert not api.files.pending and "ctypes" not in sys.modules
    result.update(state="PASS_SCOPED_COMPONENT", token=token, pinned_count=len(pinned),
                  live_before_close=ledger.live_handles, concurrent_token_peak=ledger.peak_handles,
                  file_completed=dict(api.files.completed),
                  file_completed_total=sum(api.files.completed.values()),
                  file_pending_at_boundary=len(api.files.pending), file_pending_peak=api.files.max_pending,
                  descriptor_recheck_requested_bytes=88 * 4096, rows=rows)
except BaseException as error:
    result["failures"].append({"type": type(error).__name__, "message": str(error),
                               "completed_sources": len(rows)})
finally:
    for handle in reversed(list(api.owned.values())):
        if not handle.closed and not handle.close_attempted:
            try:
                handle.close(tail=True)
            except BaseException as error:
                result["failures"].append({"stage": "close", "type": type(error).__name__, "message": str(error)})
    result["live_after_close"] = ledger.live_handles
    result["retained_unknown"] = len(ledger.retained)
    result["file_pending_after"] = len(api.files.pending)
    result["process_pending_states"] = [row["state"] for row in api.process.pending]
    result["native_frame_states"] = [row["state"] for row in native_frames]
    result["counter"] = counter
    result["budget"] = budget.used
    result["peak_handles"] = ledger.peak_handles
    result["ctypes_loaded"] = "ctypes" in sys.modules
    if ledger.live_handles or ledger.retained or api.files.pending or result["failures"]:
        result["state"] = "UNKNOWN_OR_FAIL"
result["scope_limit"] = "ordinary process; mock time limits, self-subject token and external source loading; no formal ROOT or elevated role"
print(json.dumps(result, ensure_ascii=True), flush=True)
