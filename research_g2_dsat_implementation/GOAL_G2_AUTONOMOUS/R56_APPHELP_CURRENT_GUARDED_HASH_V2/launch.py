"""Single independent readback process; preserve unknown child ownership."""
import ctypes
import datetime
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time
from ctypes import wintypes

HERE = Path(__file__).resolve().parent
PLAN = json.loads((HERE / "stage_actual.json").read_bytes())
PROBE = HERE / "probe.py"
PYTHON = Path(r"C:\Users\a1887\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe")
assert hashlib.sha256(PROBE.read_bytes()).hexdigest() == PLAN["probe_sha256"]
for name in ("launch.slot", "launch.actual.json", "actual.json", "stdout.raw", "stderr.raw"):
    assert not (HERE / name).exists()
kernel = ctypes.WinDLL("kernel32", use_last_error=True)
kernel.GetProcessTimes.argtypes = [wintypes.HANDLE] + [ctypes.POINTER(wintypes.FILETIME)] * 4
kernel.GetProcessTimes.restype = wintypes.BOOL
kernel.QueryFullProcessImageNameW.argtypes = [wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR,
                                              ctypes.POINTER(wintypes.DWORD)]
kernel.QueryFullProcessImageNameW.restype = wintypes.BOOL


def snapshot(handle):
    values = [wintypes.FILETIME() for _ in range(4)]
    if not kernel.GetProcessTimes(handle, *map(ctypes.byref, values)):
        return {"ok": False, "error": ctypes.get_last_error()}
    number = lambda x: str((x.dwHighDateTime << 32) | x.dwLowDateTime)
    return {"ok": True, "created": number(values[0]), "exited": number(values[1])}


def image(handle):
    buffer = ctypes.create_unicode_buffer(512)
    length = wintypes.DWORD(512)
    return buffer.value if kernel.QueryFullProcessImageNameW(handle, 0, buffer, ctypes.byref(length)) else None


with (HERE / "launch.slot").open("xb") as stream:
    stream.write(b"ONE_INDEPENDENT_PROTECTED_GUARD_READBACK\n")
    stream.flush()
    os.fsync(stream.fileno())
result = {"schema": "r56-apphelp-current-guarded-hash-launch/1",
          "at": datetime.datetime.now().astimezone().isoformat(), "state": "UNKNOWN",
          "formal_native_starts": 0, "prior_unknown_retried": False}
process = None
creation_pending = False
try:
    creation_pending = True
    process = subprocess.Popen([str(PYTHON), "-I", "-S", "-B", "-X", "utf8", str(PROBE)],
                               stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               creationflags=subprocess.CREATE_NO_WINDOW)
    creation_pending = False
    result["pid"] = process.pid
    result["initial"] = snapshot(process._handle)
    result["image"] = image(process._handle)
    try:
        stdout, stderr = process.communicate(timeout=30)
    except subprocess.TimeoutExpired:
        result["timeout_observed"] = True
        print("UNKNOWN_READBACK_PROCESS_RETAINED", flush=True)
        stdout, stderr = process.communicate()
    result["terminal"] = snapshot(process._handle)
    result["exit"] = process.returncode
    result["both_streams_eof_via_communicate"] = True
    for name, data in (("stdout.raw", stdout), ("stderr.raw", stderr)):
        with (HERE / name).open("xb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        result[name] = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
    readback = (HERE / "actual.json").read_bytes()
    actual = json.loads(readback)
    result["readback_sha256"] = hashlib.sha256(readback).hexdigest()
    result["readback_state"] = actual["state"]
    same = (result["initial"].get("ok") and result["terminal"].get("ok")
            and result["initial"]["created"] == result["terminal"]["created"]
            and result["initial"]["exited"] == "0" and result["terminal"]["exited"] != "0")
    result["same_original_process"] = bool(same)
    if (not result.get("timeout_observed") and same and process.returncode == 0 and not stderr
            and result["image"] and result["image"].casefold() == str(PYTHON).casefold()
            and actual["state"] == "PASS_GUARDED_HASH_SAMPLE" and len(actual["objects"]) == 1):
        result["state"] = "PASS_SCOPED_READBACK"
    else:
        result["state"] = "UNKNOWN_OR_FAIL"
    process._handle.Close()
    result["original_process_handle_closed"] = True
    process = None
except BaseException as error:
    result.update(state="UNKNOWN_OR_FAIL", error_type=type(error).__name__, error=str(error)[:512])
    if creation_pending:
        print("UNKNOWN_READBACK_CREATION_RETAINED", flush=True)
        while True:
            time.sleep(30)
    if process is not None:
        print("UNKNOWN_READBACK_PROCESS_RETAINED", flush=True)
        process.communicate()
        process._handle.Close()
        result["original_process_handle_closed"] = True
finally:
    with (HERE / "launch.actual.json").open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, ensure_ascii=True, indent=2)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
print(json.dumps({"state": result["state"], "pid": result.get("pid"), "exit": result.get("exit")}))
