"""Observe one H runtime before admission; no target work is invoked."""
import ast
import ctypes
import hashlib
import json
from pathlib import Path
import subprocess
from ctypes import wintypes

HERE = Path(__file__).resolve().parent
GOAL = HERE.parent
TARGET = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V2\python.exe")
PLAN = json.loads((HERE / "plan.json").read_text(encoding="utf-8"))
payload = (HERE / "worker_payload.py.txt").read_bytes()
assert hashlib.sha256(payload).hexdigest() == PLAN["worker_payload_sha256"]
assert hashlib.sha256(TARGET.read_bytes()).hexdigest() == "50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869"
source = (GOAL / "R56_ISSUER_PROTECTED_DEPS_IMPORT_FIXTURE_V1" / "supervisor_v2.py.txt").read_bytes()
assert hashlib.sha256(source).hexdigest() == "22e31899ab42c762979a55887fc02c72ce7a89466619b4247f87abe1e9e8fd2b"
tree = ast.parse(source)
node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "snapshot")
conditions = [n for n in ast.walk(tree) if isinstance(n, ast.Assign) and
              ast.unparse(n.targets[0]) in ("terminal_image_ok", "result['same_original_identity']")]
assert len(conditions) == 2
k = ctypes.WinDLL("kernel32", use_last_error=True)
k.GetProcessTimes.argtypes = [wintypes.HANDLE] + [ctypes.POINTER(wintypes.FILETIME)] * 4
k.GetProcessTimes.restype = wintypes.BOOL
k.QueryFullProcessImageNameW.argtypes = [wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR, ctypes.POINTER(wintypes.DWORD)]
k.QueryFullProcessImageNameW.restype = wintypes.BOOL
k.IsProcessInJob.argtypes = [wintypes.HANDLE, wintypes.HANDLE, ctypes.POINTER(wintypes.BOOL)]
k.IsProcessInJob.restype = wintypes.BOOL
exec(compile(ast.fix_missing_locations(ast.Module(body=[node], type_ignores=[])), "<v2-snapshot>", "exec"))
condition_code = compile(ast.fix_missing_locations(ast.Module(body=conditions, type_ignores=[])), "<v2-condition>", "exec")
for name in ("actual.json", "launch.slot", "stdout.raw", "stderr.raw"):
    assert not (HERE / name).exists()
with (HERE / "launch.slot").open("xb") as slot:
    slot.write(b"ONE_H_PRE_ADMISSION_ORIGIN_ATTEMPT\n")
    slot.flush()

result = {"schema": "r56-h-pre-admission-origins/1", "state": "UNKNOWN", "starts": 0,
          "formal_native_starts": 0, "formal_admission_calls": 0}
process = None
try:
    result["starts"] = 1
    process = subprocess.Popen([str(TARGET), "-I", "-S", "-B", "-X", "utf8", "-c", payload.decode("utf-8"), "H"],
                               stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, close_fds=True)
    original_handle = process._handle
    original_handle_value = int(original_handle)
    starts = snapshot(process)
    result["initial"] = starts
    try:
        stdout, stderr = process.communicate(b"G", timeout=30)
        result["timeout"] = False
    except subprocess.TimeoutExpired:
        result["timeout"] = True
        process.terminate()
        stdout, stderr = process.communicate()
    ends = snapshot(process)
    result.update(terminal=ends, both_streams_eof=True, exit=process.returncode)
    for name, data in (("stdout.raw", stdout), ("stderr.raw", stderr)):
        with (HERE / name).open("xb") as stream:
            stream.write(data)
        result[name] = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
    logic = {"starts": starts, "ends": ends, "process": process, "original_handle": original_handle,
             "original_handle_value": original_handle_value, "PYTHON": TARGET, "result": {}}
    exec(condition_code, logic)
    result["same_original_identity"] = logic["result"]["same_original_identity"]
    try:
        worker = json.loads(stdout)
    except (ValueError, UnicodeDecodeError) as error:
        worker = {"state": "UNKNOWN", "issue": repr(error)}
    result["worker"] = worker
    result["state"] = "PASS_SCOPED_H_PRE_ADMISSION_SNAPSHOT" if (
        not result["timeout"] and result["exit"] == 0 and starts.get("exited") == "0"
        and result["same_original_identity"] and not stderr
        and worker.get("state") == "PASS_SCOPED_PROTECTED_BINDING" and worker.get("role") == "H"
        and worker.get("formal_admission_called") is False and worker.get("loader_default_closed") is True
        and type(worker.get("pre_origins")) is list
    ) else "UNKNOWN_OR_FAIL"
except BaseException as error:
    result.update(state="UNKNOWN_OR_FAIL", issue=repr(error))
finally:
    if process is not None and process.poll() is not None:
        process._handle.Close()
        result["original_handle_closed"] = True
    else:
        result["original_handle_closed"] = False
    with (HERE / "actual.json").open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, ensure_ascii=True, indent=2)
        stream.write("\n")
print(json.dumps({key: result.get(key) for key in ("state", "starts", "exit", "same_original_identity", "both_streams_eof", "original_handle_closed", "issue")}), flush=True)
