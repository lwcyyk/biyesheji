"""Single-use local supervisor for the synthetic synchronous-I/O control."""
import ctypes
import datetime
import hashlib
import json
import os
from pathlib import Path
import subprocess
from ctypes import wintypes

HERE = Path(__file__).resolve().parent
BUILD = json.loads((HERE / "build_actual.json").read_bytes())
PROGRAM = HERE / "control.exe"
assert BUILD["state"] == "BUILT_NOT_RUN"
assert hashlib.sha256(PROGRAM.read_bytes()).hexdigest() == BUILD["binary_sha256"]
for name in ("launch.slot", "actual.json", "stdout.raw", "stderr.raw"):
    assert not (HERE / name).exists()

kernel = ctypes.WinDLL("kernel32", use_last_error=True)
kernel.GetProcessTimes.argtypes = [wintypes.HANDLE] + [ctypes.POINTER(wintypes.FILETIME)] * 4
kernel.GetProcessTimes.restype = wintypes.BOOL
kernel.QueryFullProcessImageNameW.argtypes = [wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR, ctypes.POINTER(wintypes.DWORD)]
kernel.QueryFullProcessImageNameW.restype = wintypes.BOOL


def snapshot(handle):
    times = [wintypes.FILETIME() for _ in range(4)]
    ok = kernel.GetProcessTimes(handle, *map(ctypes.byref, times))
    number = lambda value: str((value.dwHighDateTime << 32) | value.dwLowDateTime)
    return {"ok": bool(ok), "created": number(times[0]) if ok else None,
            "exited": number(times[1]) if ok else None}


def image(handle):
    data = ctypes.create_unicode_buffer(512)
    length = wintypes.DWORD(512)
    ok = kernel.QueryFullProcessImageNameW(handle, 0, data, ctypes.byref(length))
    return data.value if ok else None


with (HERE / "launch.slot").open("xb") as stream:
    stream.write(b"ONE_SYNTHETIC_SYNC_CANCEL_CONTROL\n")
    stream.flush()
    os.fsync(stream.fileno())

result = {"schema": "r56-synthetic-sync-cancel-supervision/1",
          "at": datetime.datetime.now().astimezone().isoformat(), "state": "UNKNOWN",
          "formal_native_starts": 0, "historical_unknown_retried": False,
          "scope": "single nonformal synthetic process; no credential or project input"}
process = None
try:
    process = subprocess.Popen([str(PROGRAM)], stdin=subprocess.DEVNULL,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               creationflags=subprocess.CREATE_NO_WINDOW)
    original = process._handle
    result["pid"] = process.pid
    result["original_handle_value"] = str(int(original))
    result["initial"] = snapshot(original)
    result["initial_image"] = image(original)
    try:
        stdout, stderr = process.communicate(timeout=10)
    except subprocess.TimeoutExpired:
        result["timeout_observed"] = True
        print("UNKNOWN_CONTROL_PROCESS_RETAINED", flush=True)
        stdout, stderr = process.communicate()
    result["terminal"] = snapshot(original)
    result["exit_code"] = process.returncode
    result["both_streams_eof_via_communicate"] = True
    result["same_original_process"] = bool(
        result["initial"]["ok"] and result["terminal"]["ok"]
        and result["initial"]["created"] == result["terminal"]["created"]
        and result["initial"]["exited"] == "0"
        and result["terminal"]["exited"] not in ("0", None)
    )
    for name, data in (("stdout.raw", stdout), ("stderr.raw", stderr)):
        with (HERE / name).open("xb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        result[name] = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
    messages = [json.loads(line) for line in stdout.splitlines()]
    result["messages"] = messages
    if (not result.get("timeout_observed") and result["same_original_process"]
            and result["initial_image"] is not None
            and result["initial_image"].casefold() == str(PROGRAM).casefold()
            and process.returncode == 0 and not stderr and len(messages) == 3
            and messages[-1].get("state") == "PASS_SCOPED_CONTROL"):
        result["state"] = "PASS_SCOPED_CONTROL"
    else:
        result["state"] = "UNKNOWN_OR_FAIL"
    original.Close()
    result["original_handle_close_returned"] = True
    process = None
except BaseException as error:
    result["error_type"] = type(error).__name__
    result["error"] = str(error)[:512]
    if process is not None:
        print("UNKNOWN_CONTROL_PROCESS_RETAINED", flush=True)
        process.communicate()
        result["terminal"] = snapshot(process._handle)
        process._handle.Close()
        result["original_handle_close_returned"] = True
        process = None
finally:
    with (HERE / "actual.json").open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, indent=2, ensure_ascii=True)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
print(json.dumps({"state": result["state"], "pid": result.get("pid"), "exit": result.get("exit_code")}))
