"""Non-formal positive component for actual ROOT Protection and fixed sources."""
import ast
import ctypes
import hashlib
import importlib.util
import json
import os
import sys
import threading
import time
import types
from pathlib import Path

here = Path(__file__).resolve().parent
output = here / "actual.json"
if output.exists():
    raise RuntimeError("SOURCE_GATE_FIXTURE_ALREADY_ATTEMPTED")
root = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_ROOT_SOURCE_V2")
python = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V1\python.exe")
sdk_path = Path(r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py")
project = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PROJECT_INPUTS_V1")
runtime_plan_path = here.parent / "R56_RUNTIME_PUBLICATION_V1" / "plan.json"
runtime_plan_raw = runtime_plan_path.read_bytes()
assert hashlib.sha256(runtime_plan_raw).hexdigest() == "1ae081f0af13dcfc8dded99302aefb8e1cb3e55ec9bcf1f9e2b08a43dcc4c00f"
runtime_plan = json.loads(runtime_plan_raw)
assert len(runtime_plan["source_files"]) == 88 and runtime_plan["payload_bytes"] == 9799773
source_rows = [
    (root / "root_provider.py", 58220, "281a3753d7f99f49c87f5d035dc0b9d9976e3fb14ae84d8c3b8a612cf4dec735"),
    (root / "trusted_h.py", 61521, "e5f4f11b36e6ff3a5980f85018d11ab8c7dc3535857627a5960033e8a70fd9af"),
    (root / "targeted_validator.py", 77488, "323592757dc9318fcde8d26249a09fe5c0a54a454d24c8e8a4b38b26aa3c4769"),
    (sdk_path, 187148, "1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d"),
    (python, 107312, "50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869"),
    (project / "tests" / "test_dsat_runner_poison_classification.py", 59734, "d578403369d3e65e8b0dec0748975f14cac9815cb4a80c856097fba269fbb238"),
    (project / "scripts" / "run_dsat_current_build_regressions.py", 125930, "245a35d4786fdf4e43b532d11a70a9db1b9be1d5d81d1f6a3f78e1ecfd96646f"),
    (project / "scripts" / "run_dsat_poison28_supervisor.py", 74737, "2bb2c5daeca2b668f756978aa93f1d1cccad909a40c79e3836677a266bbc2777"),
]
assert Path(sys.executable) == python and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode
raw = source_rows[0][0].read_bytes()
assert len(raw) == source_rows[0][1] and hashlib.sha256(raw).hexdigest() == source_rows[0][2]
spec = importlib.util.spec_from_file_location("_r56_elevated_gate_fixture", source_rows[0][0])
module = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = module
spec.loader.exec_module(module)
module.runtime()
limits = {key: 10000 for key in ("io", "win32", "clocks", "control", "directories", "pipe_hint")}
limits.update(read_bytes=33554432, payload=2097152, handles=119)
budget = module.RootBudget(limits, time.monotonic())
counter, events = {"calls": 0, "read_bytes": 0}, []
tree = ast.parse(raw)
main = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "main")
reader = next(node for node in main.body if isinstance(node, ast.FunctionDef) and node.name == "initial_read")
env = {"need": module.need, "counter": counter, "bootstrap_events": events,
       "bootstrap_budget": budget, "os": os}
exec(compile(ast.Module(body=[reader], type_ignores=[]), "<published initial_read>", "exec"), env)
authority = {"authority_mode": "ELEVATED_ADMIN_TCB", "trusted_principals": ["S-1-5-18", "S-1-5-32-544"],
             "parent_objects": {str(Path("D:/")): "ea66413a6641093105000000000005000000000000000000",
                                r"D:\G2-CC02-FormalHostCode-V1": "ea66413a66410931fc8a1b00000002000000000000000000",
                                str(root): "ea66413a664109317de81b00000001000000000000000000"}}
native = types.SimpleNamespace(handles=set(), calls={})
protection = module.Protection.__new__(module.Protection)
result = {"schema": "r56-elevated-runtime-pin-component/1", "state": "UNKNOWN", "pid": os.getpid(),
          "scope": "NONFORMAL_EIGHT_SOURCES_88_RUNTIME_AND_SIX_STANDINS", "sources": [],
          "runtime_sources": [], "synthetic_standins": [],
          "formal_native_starts": 0, "formal_r56_starts": 0, "credential_reads": 0,
          "jobs_created": 0, "target_processes_created": 0, "protected_writes": 0}
constructed = False
try:
    module.Protection.__init__(protection, env["initial_read"], budget, counter, native, authority)
    constructed = True
    # These four slots are a local fixture reservation; this component issues
    # no remote duplication, target process creation, or export operation.
    protection.ledger.pending_remote = 4
    result["synthetic_remote_slots_reserved"] = 4
    result["actor"] = protection.actor
    protection.ancestors(root)
    root_handle, _ = protection.pin_directory(root)
    result["root_directory"] = protection.protected(root_handle, root, True)
    for path, size, digest in source_rows:
        ref = {"path": str(path), "bytes": size, "sha256": digest}
        observed = protection.pin_source(ref)
        result["sources"].append({"reference": ref, "observed": observed,
                                  "protection": dict(protection.records[-1])})
    runtime_root = python.parent
    for row in runtime_plan["source_files"]:
        path = Path(row["target"])
        if not path.is_relative_to(runtime_root):
            raise RuntimeError("RUNTIME_PLAN_PATH_SCOPE")
        ref = {"path": str(path), "bytes": row["bytes"], "sha256": row["sha256"]}
        observed = protection.pin_source(ref)
        result["runtime_sources"].append({"reference": ref, "observed": observed,
                                         "protection": dict(protection.records[-1])})
    # Six known protected files stand in for not-yet-created manifest,
    # entry, digest guard, proof, master, and approval handles.
    for path, size, digest in source_rows[:6]:
        ref = {"path": str(path), "bytes": size, "sha256": digest}
        observed = protection.pin_source(ref)
        result["synthetic_standins"].append({"reference": ref, "observed": observed})
    result["known_handles_before_close"] = protection.ledger.live_handles
    result["joint_handles_and_reservations"] = protection.ledger.live_handles + protection.ledger.pending_remote
    if result["joint_handles_and_reservations"] != 110:
        raise RuntimeError("SOURCE_GATE_COMBINED_HANDLE_LIMIT")
    protection.ledger.limits["handles"] = 118
    try:
        protection.ledger.admit_native(9)
    except RuntimeError as error:
        result["cap118_refusal"] = str(error)
    else:
        raise RuntimeError("CAP118_UNEXPECTEDLY_ACCEPTED")
    protection.ledger.limits["handles"] = 119
    protection.ledger.admit_native(9)
    result["cap119_accepted"] = True
    result["state"] = ("PASS_COMPONENT" if len(result["sources"]) == 8 and
                       len(result["runtime_sources"]) == 88 and len(result["synthetic_standins"]) == 6 and
                       result["cap118_refusal"] == "ROOT_JOINT_NATIVE_SLOTS" else "INCOMPLETE")
except BaseException as error:
    result["issue"] = {"type": type(error).__name__, "message": str(error)[:1024]}
finally:
    result["close_issue"] = None
    if constructed:
        try:
            # The component never issued a remote operation, so these four
            # fixture-only reservations can be released before close.
            result["synthetic_remote_slots_released_without_dispatch"] = protection.ledger.pending_remote
            protection.ledger.pending_remote = 0
            protection.close()
        except BaseException as error:
            result["close_issue"] = {"type": type(error).__name__, "message": str(error)[:1024]}
    ledger = getattr(protection, "ledger", None)
    result["tracked_handles_after"] = getattr(ledger, "live_handles", None)
    result["retained_unknown_objects"] = len(getattr(ledger, "retained", [])) if ledger is not None else None
    result["budget"] = dict(budget.used)
    result["counter"] = dict(counter)
    result["bootstrap_events"] = events
    sdk_events = list(getattr(ledger, "events", [])) if ledger is not None else []
    event_raw = (json.dumps(sdk_events, ensure_ascii=True, separators=(",", ":")) + "\n").encode()
    if len(event_raw) > 1048576:
        result["state"] = "UNKNOWN_EVIDENCE_CAP"
    else:
        with (here / "sdk_events.json").open("xb", buffering=0) as event_stream:
            if event_stream.write(event_raw) != len(event_raw):
                raise RuntimeError("SDK_EVENT_PARTIAL")
            os.fsync(event_stream.fileno())
        result["sdk_events"] = {"path": str(here / "sdk_events.json"), "bytes": len(event_raw),
                                "sha256": hashlib.sha256(event_raw).hexdigest(), "rows": len(sdk_events)}
    if result["close_issue"] or (ledger is not None and (ledger.live_handles or ledger.retained)):
        result["state"] = "UNKNOWN_CUSTODY"
with output.open("x", encoding="utf-8", newline="\n") as stream:
    json.dump(result, stream, indent=2, ensure_ascii=True)
    stream.flush()
    os.fsync(stream.fileno())
if result["state"] == "UNKNOWN_CUSTODY":
    threading.Event().wait()
raise SystemExit(0 if result["state"] == "PASS_COMPONENT" else 1)
