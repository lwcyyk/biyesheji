"""Exercise V2 snapshot with one harmless, independently created process."""
import ast
import ctypes
import hashlib
import json
from pathlib import Path
import subprocess
from ctypes import wintypes

HERE = Path(__file__).resolve().parent
GOAL = HERE.parent
SOURCE = GOAL / "R56_ISSUER_PROTECTED_DEPS_IMPORT_FIXTURE_V1" / "supervisor_v2.py.txt"
PYTHON = Path(r"C:\Users\a1887\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe")
raw = SOURCE.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "22e31899ab42c762979a55887fc02c72ce7a89466619b4247f87abe1e9e8fd2b"
tree = ast.parse(raw)
snapshot_node = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "snapshot")
conditions = []
for node in ast.walk(tree):
    if isinstance(node, ast.Assign) and ast.unparse(node.targets[0]) in ("terminal_image_ok", "result['same_original_identity']"):
        conditions.append(node)
assert len(conditions) == 2

k = ctypes.WinDLL("kernel32", use_last_error=True)
k.GetProcessTimes.argtypes = [wintypes.HANDLE] + [ctypes.POINTER(wintypes.FILETIME)] * 4
k.GetProcessTimes.restype = wintypes.BOOL
k.QueryFullProcessImageNameW.argtypes = [wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR, ctypes.POINTER(wintypes.DWORD)]
k.QueryFullProcessImageNameW.restype = wintypes.BOOL
k.IsProcessInJob.argtypes = [wintypes.HANDLE, wintypes.HANDLE, ctypes.POINTER(wintypes.BOOL)]
k.IsProcessInJob.restype = wintypes.BOOL
exec(compile(ast.fix_missing_locations(ast.Module(body=[snapshot_node], type_ignores=[])), "<v2-snapshot>", "exec"))
condition_code = compile(ast.fix_missing_locations(ast.Module(body=conditions, type_ignores=[])), "<v2-condition>", "exec")
for name in ("actual.json", "stdout.raw", "stderr.raw", "launch.slot"):
    assert not (HERE / name).exists()
with (HERE / "launch.slot").open("xb") as stream:
    stream.write(b"ONE_HARMLESS_CHILD_DISPATCH\n")
    stream.flush()

result = {"schema": "r56-supervisor-same-handle-diagnostic/1", "state": "UNKNOWN", "starts": 0,
          "formal_native_starts": 0, "previous_fixture_retried": False, "snapshot_source_sha256": hashlib.sha256(raw).hexdigest()}
process = None
try:
    code = "import sys; sys.stdin.buffer.read(1); sys.stdout.buffer.write(b'fixture-ok\\n'); sys.stdout.buffer.flush(); sys.stderr.buffer.write(b'fixture-eof\\n'); sys.stderr.buffer.flush()"
    result["starts"] = 1
    process = subprocess.Popen([str(PYTHON), "-I", "-S", "-B", "-c", code], stdin=subprocess.PIPE,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    original_handle = process._handle
    original_handle_value = int(original_handle)
    starts = snapshot(process)
    result["initial"] = starts
    try:
        stdout, stderr = process.communicate(b"x", timeout=30)
        result["timeout"] = False
    except subprocess.TimeoutExpired:
        result["timeout"] = True
        process.terminate()
        stdout, stderr = process.communicate()
    ends = snapshot(process)
    result["terminal"] = ends
    result["both_streams_eof"] = True
    result["exit"] = process.returncode
    for name, data in (("stdout.raw", stdout), ("stderr.raw", stderr)):
        with (HERE / name).open("xb") as stream:
            stream.write(data)
        result[name] = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
    logic = {"starts": starts, "ends": ends, "process": process, "original_handle": original_handle,
             "original_handle_value": original_handle_value, "PYTHON": PYTHON, "result": {}}
    exec(condition_code, logic)
    result["v2_same_identity"] = logic["result"]["same_original_identity"]
    result["initial_live"] = starts.get("exited") == "0" and int(starts.get("created", "0")) > 0
    result["named_observation_calls"] = {"GetProcessTimes": 2, "QueryFullProcessImageNameW": 2, "IsProcessInJob": 2}
    result["state"] = "PASS_SCOPED_COMPONENT" if (
        not result["timeout"] and result["exit"] == 0 and result["initial_live"]
        and result["v2_same_identity"] and stdout == b"fixture-ok\n" and stderr == b"fixture-eof\n"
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
print(json.dumps(result, ensure_ascii=True), flush=True)
