"""Supervise exactly one protected-dependency import fixture."""
import ctypes
import hashlib
import json
from pathlib import Path
import subprocess
import time
from ctypes import wintypes

HERE = Path(__file__).resolve().parent
PYTHON = Path(r"C:\Users\a1887\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe")
PARENT = HERE / "parent.py"
PLAN = json.loads((HERE / "plan.json").read_text(encoding="utf-8"))
assert hashlib.sha256(PARENT.read_bytes()).hexdigest() == PLAN["parent_sha256"]
assert not any((HERE / n).exists() for n in ("actual.json", "parent.stdout.raw", "parent.stderr.raw", "launch.slot"))
with (HERE / "launch.slot").open("xb") as slot:
    slot.write(b"ONE_ATTEMPT_DISPATCHING\n")
    slot.flush()

k = ctypes.WinDLL("kernel32", use_last_error=True)
k.GetProcessTimes.argtypes = [wintypes.HANDLE] + [ctypes.POINTER(wintypes.FILETIME)] * 4
k.GetProcessTimes.restype = wintypes.BOOL
k.QueryFullProcessImageNameW.argtypes = [wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR, ctypes.POINTER(wintypes.DWORD)]
k.QueryFullProcessImageNameW.restype = wintypes.BOOL
k.IsProcessInJob.argtypes = [wintypes.HANDLE, wintypes.HANDLE, ctypes.POINTER(wintypes.BOOL)]
k.IsProcessInJob.restype = wintypes.BOOL

def snapshot(process):
    handle = wintypes.HANDLE(int(process._handle))
    created, exited, kernel, user = (wintypes.FILETIME() for _ in range(4))
    if not k.GetProcessTimes(handle, ctypes.byref(created), ctypes.byref(exited), ctypes.byref(kernel), ctypes.byref(user)):
        raise OSError(ctypes.get_last_error(), "GetProcessTimes")
    width = wintypes.DWORD(32768)
    image = ctypes.create_unicode_buffer(width.value)
    if not k.QueryFullProcessImageNameW(handle, 0, image, ctypes.byref(width)):
        raise OSError(ctypes.get_last_error(), "QueryFullProcessImageNameW")
    in_job = wintypes.BOOL()
    if not k.IsProcessInJob(handle, None, ctypes.byref(in_job)):
        raise OSError(ctypes.get_last_error(), "IsProcessInJob")
    ticks = lambda ft: (ft.dwHighDateTime << 32) | ft.dwLowDateTime
    return {"pid": process.pid, "created": str(ticks(created)), "exited": str(ticks(exited)),
            "image": image.value, "in_job": bool(in_job.value)}

result = {"schema": "r56-protected-deps-import-fixture-actual/1", "state": "UNKNOWN", "launch_calls": 0,
          "formal_native_starts": 0, "failed_w_workload_rerun": False, "scope": PLAN["scope"]}
process = None
stdout = stderr = b""
try:
    result["launch_calls"] = 1
    process = subprocess.Popen([str(PYTHON), "-I", "-S", "-B", str(PARENT)],
                               stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    result["parent_pid"] = process.pid
    try:
        result["initial_identity"] = snapshot(process)
    except Exception as error:
        result["identity_issue"] = repr(error)
    try:
        stdout, stderr = process.communicate(timeout=45)
        result["slow_wait"] = False
    except subprocess.TimeoutExpired:
        result["slow_wait"] = True
        print("SAME_KEEPER_STILL_LIVE", flush=True)
        stdout, stderr = process.communicate()
    result.update(exit=process.returncode, both_streams_eof=True, stdout_bytes=len(stdout), stderr_bytes=len(stderr))
    try:
        result["terminal_identity"] = snapshot(process)
    except Exception as error:
        result["terminal_identity_issue"] = repr(error)
    for name, raw in (("parent.stdout.raw", stdout), ("parent.stderr.raw", stderr)):
        with (HERE / name).open("xb") as stream:
            stream.write(raw)
    try:
        parent = json.loads(stdout)
    except (ValueError, UnicodeDecodeError) as error:
        parent = {"state": "UNKNOWN", "parse_issue": repr(error)}
    result["parent"] = parent
    result["parent_sha256"] = hashlib.sha256(PARENT.read_bytes()).hexdigest()
    starts = result.get("initial_identity", {})
    ends = result.get("terminal_identity", {})
    result["same_original_identity"] = bool(starts and ends and starts.get("pid") == ends.get("pid")
                                           and starts.get("created") == ends.get("created")
                                           and starts.get("image") == ends.get("image")
                                           and int(ends.get("exited", "0")) > 0)
    result["state"] = "PASS_SCOPED_COMPONENT" if (
        process.returncode == 0 and not stderr and result["same_original_identity"]
        and parent.get("state") == "PASS_SCOPED_COMPONENT" and len(parent.get("keeper_module_origins", [])) == 4
        and len(parent.get("sources", [])) == 19 and len(parent.get("additional_sources", [])) == 74
        and parent.get("additional_sources_held_through_all_children") is True
        and set(parent.get("children", {})) == {"ROOT", "H", "L", "W"}
        and parent.get("live_after") == parent.get("retained") == parent.get("file_pending") == 0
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
print(json.dumps({key: result.get(key) for key in ("state", "launch_calls", "parent_pid", "exit", "same_original_identity", "both_streams_eof", "original_handle_closed", "issue")}), flush=True)
