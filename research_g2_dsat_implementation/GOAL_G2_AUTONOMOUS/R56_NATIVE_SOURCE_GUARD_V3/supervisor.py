"""One nonformal protected-role binding while the native source guard is held."""
import ast
import ctypes
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time
from ctypes import wintypes

HERE = Path(__file__).resolve().parent
GOAL = HERE.parent
GUARD = HERE / "guard_fixture.exe"
TARGET = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V1\python.exe")
PAYLOAD = HERE / "worker_payload.py.txt"
SNAPSHOT_SOURCE = GOAL / "R56_ISSUER_PROTECTED_DEPS_IMPORT_FIXTURE_V1" / "supervisor_v2.py.txt"
build = json.loads((HERE / "build_actual.json").read_text(encoding="utf-8"))
assert hashlib.sha256(GUARD.read_bytes()).hexdigest() == build["binary_sha256"]
payload_raw = PAYLOAD.read_bytes()
assert hashlib.sha256(payload_raw).hexdigest() == build["worker_payload_sha256"]
assert hashlib.sha256(TARGET.read_bytes()).hexdigest() == "50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869"
raw = SNAPSHOT_SOURCE.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "22e31899ab42c762979a55887fc02c72ce7a89466619b4247f87abe1e9e8fd2b"
tree = ast.parse(raw)
snapshot_node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "snapshot")
condition_nodes = [n for n in ast.walk(tree) if isinstance(n, ast.Assign) and
                   ast.unparse(n.targets[0]) in ("terminal_image_ok", "result['same_original_identity']")]
assert len(condition_nodes) == 2
k = ctypes.WinDLL("kernel32", use_last_error=True)
k.GetProcessTimes.argtypes = [wintypes.HANDLE] + [ctypes.POINTER(wintypes.FILETIME)] * 4
k.GetProcessTimes.restype = wintypes.BOOL
k.QueryFullProcessImageNameW.argtypes = [wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR, ctypes.POINTER(wintypes.DWORD)]
k.QueryFullProcessImageNameW.restype = wintypes.BOOL
k.IsProcessInJob.argtypes = [wintypes.HANDLE, wintypes.HANDLE, ctypes.POINTER(wintypes.BOOL)]
k.IsProcessInJob.restype = wintypes.BOOL
exec(compile(ast.fix_missing_locations(ast.Module(body=[snapshot_node], type_ignores=[])), "<v2-snapshot>", "exec"))
condition_code = compile(ast.fix_missing_locations(ast.Module(body=condition_nodes, type_ignores=[])), "<v2-condition>", "exec")

def same(process, handle, initial, terminal, executable):
    environment = {"starts": initial, "ends": terminal, "process": process, "original_handle": handle,
                   "original_handle_value": int(handle), "PYTHON": executable, "result": {}}
    exec(condition_code, environment)
    return environment["result"]["same_original_identity"]

def save_raw(name, data):
    with (HERE / name).open("xb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}

for name in ("launch.slot", "events.jsonl", "actual.json", "guard.ready.raw", "guard.stdout.raw", "guard.stderr.raw"):
    assert not (HERE / name).exists()
with (HERE / "launch.slot").open("xb") as slot:
    slot.write(b"ONE_GUARD_AND_FOUR_ROLE_FIXTURE_ATTEMPT\n")
    slot.flush()
    os.fsync(slot.fileno())
events = (HERE / "events.jsonl").open("x", encoding="utf-8", newline="\n")
def event(stage, **details):
    row = {"stage": stage, "monotonic_ns": time.monotonic_ns(), **details}
    events.write(json.dumps(row, ensure_ascii=True, separators=(",", ":")) + "\n")
    events.flush()
    os.fsync(events.fileno())

result = {"schema": "r56-native-guard-v3-role-fixture/1", "state": "UNKNOWN", "guard_starts": 0,
          "formal_native_starts": 0, "formal_admission_calls": 0, "historical_w_workload_retried": False,
          "roles": {}, "issues": []}
guard = child = None
guard_handle = None
ready = False
try:
    event("GUARD_CREATE_ISSUED")
    result["guard_starts"] = 1
    guard = subprocess.Popen([str(GUARD), "--fixture-only"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE, close_fds=True)
    guard_handle = guard._handle
    guard_initial = snapshot(guard)
    result["guard_initial"] = guard_initial
    event("GUARD_CREATED", pid=guard.pid, created=guard_initial.get("created"))
    line = guard.stdout.readline(4097)
    result["guard_ready_raw"] = save_raw("guard.ready.raw", line)
    ready_object = json.loads(line)
    ready = ready_object == {"phase": "GUARDS_HELD", "verified": 92} and guard.poll() is None
    result["guard_ready"] = ready_object
    if not ready:
        raise RuntimeError("GUARD_READY_UNKNOWN")
    event("GUARDS_HELD", verified=92)
    payload = payload_raw.decode("utf-8")
    for role in ("ROOT", "H", "L", "W"):
        if guard.poll() is not None:
            raise RuntimeError("GUARD_TERMINATED_DURING_FIXTURE")
        event("ROLE_CREATE_ISSUED", role=role)
        child = subprocess.Popen([str(TARGET), "-I", "-S", "-B", "-X", "utf8", "-c", payload, role],
                                 stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, close_fds=True)
        handle = child._handle
        initial = snapshot(child)
        event("ROLE_CREATED", role=role, pid=child.pid, created=initial.get("created"))
        timed_out = False
        try:
            stdout, stderr = child.communicate(b"G", timeout=30)
        except subprocess.TimeoutExpired:
            timed_out = True
            child.terminate()
            stdout, stderr = child.communicate()
        terminal = snapshot(child)
        role_identity = same(child, handle, initial, terminal, TARGET)
        row = {"pid": child.pid, "initial": initial, "terminal": terminal, "same_original_identity": role_identity,
               "exit": child.returncode, "timeout": timed_out, "both_streams_eof": True,
               "stdout": save_raw(role + ".stdout.raw", stdout), "stderr": save_raw(role + ".stderr.raw", stderr),
               "guard_live_after_role": guard.poll() is None}
        try:
            row["worker"] = json.loads(stdout)
        except (ValueError, UnicodeDecodeError) as error:
            row["worker"] = {"state": "UNKNOWN", "issue": repr(error)}
        handle.Close()
        row["original_handle_closed"] = True
        result["roles"][role] = row
        event("ROLE_TERMINAL", role=role, pid=child.pid, exit=row["exit"], same=role_identity)
        child = None
        worker = row["worker"]
        if not (row["exit"] == 0 and not timed_out and not stderr and role_identity and row["guard_live_after_role"]
                and worker.get("state") == "PASS_SCOPED_PROTECTED_BINDING" and worker.get("role") == role
                and worker.get("loader_default_closed") is True and worker.get("parser_intercepted") is True
                and worker.get("formal_admission_called") is False and worker.get("ctypes_loaded") is False):
            raise RuntimeError("ROLE_BINDING_UNKNOWN_OR_FAIL:" + role)
    event("ALL_ROLES_TERMINAL")
except BaseException as error:
    result["issues"].append({"type": type(error).__name__, "message": str(error)[:1024]})
finally:
    if child is not None:
        if child.poll() is None:
            try:
                child.terminate()
                emergency_out, emergency_err = child.communicate()
                result["emergency_stdout"] = save_raw("emergency.stdout.raw", emergency_out)
                result["emergency_stderr"] = save_raw("emergency.stderr.raw", emergency_err)
            except BaseException as error:
                result["issues"].append({"stage": "EMERGENCY_CHILD", "type": type(error).__name__})
                while child.poll() is None:
                    time.sleep(30)
        if child.poll() is not None:
            child._handle.Close()
            result["emergency_child_handle_closed"] = True
    if guard is not None:
        try:
            if ready and guard.poll() is None:
                event("GUARD_RELEASE_ISSUED")
                remaining, err = guard.communicate(b"G", timeout=35)
            else:
                remaining, err = guard.communicate(timeout=35)
            result["guard_stdout"] = save_raw("guard.stdout.raw", remaining)
            result["guard_stderr"] = save_raw("guard.stderr.raw", err)
            result["guard_terminal"] = snapshot(guard)
            result["guard_exit"] = guard.returncode
            result["guard_both_streams_eof"] = True
            result["guard_same_original_identity"] = same(guard, guard_handle, guard_initial, result["guard_terminal"], GUARD)
            try:
                result["guard_final"] = json.loads(remaining)
            except (ValueError, UnicodeDecodeError) as error:
                result["guard_final"] = {"state": "UNKNOWN", "issue": repr(error)}
        except subprocess.TimeoutExpired:
            event("GUARD_TERMINAL_UNKNOWN_SAME_HANDLE_RETAINED")
            remaining, err = guard.communicate()
            result["guard_stdout"] = save_raw("guard.stdout.raw", remaining)
            result["guard_stderr"] = save_raw("guard.stderr.raw", err)
            result["issues"].append({"stage": "GUARD_WAIT", "state": "UNKNOWN"})
        except BaseException as error:
            result["issues"].append({"stage": "GUARD_FINAL", "type": type(error).__name__, "message": str(error)[:1024]})
            while guard.poll() is None:
                time.sleep(30)
        if guard.poll() is not None:
            guard_handle.Close()
            result["guard_original_handle_closed"] = True
    final = result.get("guard_final", {})
    if (not result["issues"] and len(result["roles"]) == 4 and result.get("guard_exit") == 0
            and result.get("guard_same_original_identity") and result.get("guard_both_streams_eof")
            and result.get("guard_original_handle_closed") and final.get("state") == "PASS_SCOPED"
            and final.get("security_first") == final.get("security_final") == final.get("closed") == 92):
        result["state"] = "PASS_SCOPED_GUARD_AND_ROLE_BINDING"
    else:
        result["state"] = "UNKNOWN_OR_FAIL"
    event("SUPERVISION_TERMINAL", state=result["state"], roles=len(result["roles"]))
    events.close()
    with (HERE / "actual.json").open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, ensure_ascii=True, indent=2)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
print(json.dumps({"state": result["state"], "roles": len(result["roles"]), "guard_exit": result.get("guard_exit"),
                  "guard_same_original_identity": result.get("guard_same_original_identity"), "issues": result["issues"]}), flush=True)
