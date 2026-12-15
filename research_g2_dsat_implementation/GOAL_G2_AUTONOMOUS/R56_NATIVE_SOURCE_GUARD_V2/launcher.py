"""Launch one native source-guard fixture and retain the original process handle."""
import ast
import ctypes
import hashlib
import json
from pathlib import Path
import subprocess
from ctypes import wintypes

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "R56_ISSUER_PROTECTED_DEPS_IMPORT_FIXTURE_V1" / "supervisor_v2.py.txt"
PYTHON = HERE / "guard_fixture.exe"  # Name retained for the extracted V2 identity expression.
EXPECTED_EXECUTABLE = "722bcb8dd342538df88b59784b4ade16874df9a8cf06c67207190e99aa4be7a1"
raw = SOURCE.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "22e31899ab42c762979a55887fc02c72ce7a89466619b4247f87abe1e9e8fd2b"
assert hashlib.sha256(PYTHON.read_bytes()).hexdigest() == EXPECTED_EXECUTABLE
tree = ast.parse(raw)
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
with (HERE / "launch.slot").open("xb") as stream:
    stream.write(b"ONE_NATIVE_SOURCE_GUARD_FIXTURE_ATTEMPT\n")
    stream.flush()

result = {"schema": "r56-native-source-guard-supervision/1", "state": "UNKNOWN", "guard_process_starts": 0,
          "formal_native_starts": 0, "formal_target_launches": 0, "historical_w_workload_retried": False,
          "source_executable_sha256": EXPECTED_EXECUTABLE}
process = None
try:
    result["guard_process_starts"] = 1
    process = subprocess.Popen([str(PYTHON), "--fixture-only"], stdin=subprocess.DEVNULL,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    original_handle = process._handle
    original_handle_value = int(original_handle)
    starts = snapshot(process)
    result["initial_identity"] = starts
    try:
        stdout, stderr = process.communicate(timeout=150)
        result["slow_wait"] = False
    except subprocess.TimeoutExpired:
        result["slow_wait"] = True
        print("NATIVE_GUARD_STILL_LIVE_SAME_HANDLE", flush=True)
        stdout, stderr = process.communicate()
    ends = snapshot(process)
    result.update(terminal_identity=ends, exit=process.returncode, both_streams_eof=True)
    for name, data in (("stdout.raw", stdout), ("stderr.raw", stderr)):
        with (HERE / name).open("xb") as stream:
            stream.write(data)
        result[name] = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
    logic = {"starts": starts, "ends": ends, "process": process, "original_handle": original_handle,
             "original_handle_value": original_handle_value, "PYTHON": PYTHON, "result": {}}
    exec(condition_code, logic)
    result["same_original_identity"] = logic["result"]["same_original_identity"]
    try:
        guard = json.loads(stdout)
    except (ValueError, UnicodeDecodeError) as error:
        guard = {"state": "UNKNOWN", "issue": repr(error)}
    result["guard"] = guard
    result["state"] = "PASS_SCOPED_FIXTURE" if (
        result["same_original_identity"] and starts.get("exited") == "0" and process.returncode == 0
        and not stderr and guard.get("state") == "PASS_SCOPED" and guard.get("opened") == 92
        and guard.get("verified") == guard.get("final_verified") == guard.get("closed") == 92
        and guard.get("formal_native_starts") == guard.get("target_launches") == 0
        and guard.get("security_first") == guard.get("security_final") == 92
    ) else "UNKNOWN_OR_FAIL"
except BaseException as error:
    result.update(state="UNKNOWN_OR_FAIL", issue=repr(error))
finally:
    if process is not None and process.poll() is not None:
        process._handle.Close()
        result["original_process_handle_closed"] = True
    else:
        result["original_process_handle_closed"] = False
    with (HERE / "actual.json").open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, ensure_ascii=True, indent=2)
        stream.write("\n")
print(json.dumps({k: result.get(k) for k in ("state", "guard_process_starts", "same_original_identity", "exit", "both_streams_eof", "original_process_handle_closed", "issue")}), flush=True)
