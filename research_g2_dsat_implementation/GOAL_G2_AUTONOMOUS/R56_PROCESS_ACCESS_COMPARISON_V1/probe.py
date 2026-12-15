"""Compare ordinary process access without duplicating or modifying target handles."""
import ctypes
import datetime
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from ctypes import wintypes

HERE = Path(__file__).resolve().parent
for name in ("launch.slot", "actual.json", "child.stdout.raw", "child.stderr.raw"):
    assert not (HERE / name).exists()
kernel = ctypes.WinDLL("kernel32", use_last_error=True)
advapi = ctypes.WinDLL("advapi32", use_last_error=True)
kernel.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
kernel.OpenProcess.restype = wintypes.HANDLE
kernel.CloseHandle.argtypes = [wintypes.HANDLE]
kernel.CloseHandle.restype = wintypes.BOOL
kernel.GetCurrentProcess.restype = wintypes.HANDLE
kernel.GetCurrentThread.restype = wintypes.HANDLE
kernel.GetProcessTimes.argtypes = [wintypes.HANDLE] + [ctypes.POINTER(wintypes.FILETIME)] * 4
kernel.GetProcessTimes.restype = wintypes.BOOL
kernel.IsProcessInJob.argtypes = [wintypes.HANDLE, wintypes.HANDLE, ctypes.POINTER(wintypes.BOOL)]
kernel.IsProcessInJob.restype = wintypes.BOOL
kernel.LocalFree.argtypes = [ctypes.c_void_p]
kernel.LocalFree.restype = ctypes.c_void_p
advapi.OpenProcessToken.argtypes = [wintypes.HANDLE, wintypes.DWORD, ctypes.POINTER(wintypes.HANDLE)]
advapi.OpenProcessToken.restype = wintypes.BOOL
advapi.OpenThreadToken.argtypes = [wintypes.HANDLE, wintypes.DWORD, wintypes.BOOL, ctypes.POINTER(wintypes.HANDLE)]
advapi.OpenThreadToken.restype = wintypes.BOOL
advapi.GetTokenInformation.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p,
                                       wintypes.DWORD, ctypes.POINTER(wintypes.DWORD)]
advapi.GetTokenInformation.restype = wintypes.BOOL
advapi.ConvertSidToStringSidW.argtypes = [ctypes.c_void_p, ctypes.POINTER(wintypes.LPWSTR)]
advapi.ConvertSidToStringSidW.restype = wintypes.BOOL


def checked_close(handle):
    if not kernel.CloseHandle(handle):
        raise OSError(ctypes.get_last_error(), "CLOSE_UNKNOWN")


def facts(handle):
    values = [wintypes.FILETIME() for _ in range(4)]
    if not kernel.GetProcessTimes(handle, *map(ctypes.byref, values)):
        raise OSError(ctypes.get_last_error(), "PROCESS_TIMES")
    filetime = lambda x: str((x.dwHighDateTime << 32) | x.dwLowDateTime)
    job = wintypes.BOOL()
    if not kernel.IsProcessInJob(handle, None, ctypes.byref(job)):
        raise OSError(ctypes.get_last_error(), "PROCESS_JOB")
    return {"created": filetime(values[0]), "exited": filetime(values[1]), "in_job": bool(job.value)}


def token_facts(process):
    token = wintypes.HANDLE()
    if not advapi.OpenProcessToken(process, 8, ctypes.byref(token)):
        raise OSError(ctypes.get_last_error(), "OPEN_TOKEN")
    try:
        needed = wintypes.DWORD()
        advapi.GetTokenInformation(token, 1, None, 0, ctypes.byref(needed))
        if not 0 < needed.value <= 4096:
            raise RuntimeError("TOKEN_USER_LENGTH")
        buffer = ctypes.create_string_buffer(needed.value)
        if not advapi.GetTokenInformation(token, 1, buffer, needed.value, ctypes.byref(needed)):
            raise OSError(ctypes.get_last_error(), "TOKEN_USER")
        sid = ctypes.cast(buffer, ctypes.POINTER(ctypes.c_void_p))[0]
        text = wintypes.LPWSTR()
        if not advapi.ConvertSidToStringSidW(sid, ctypes.byref(text)):
            raise OSError(ctypes.get_last_error(), "SID_STRING")
        try:
            user = text.value
        finally:
            kernel.LocalFree(text)
        values = {}
        for kind, name in ((8, "type"), (20, "elevated")):
            value, size = wintypes.DWORD(), wintypes.DWORD()
            if not advapi.GetTokenInformation(token, kind, ctypes.byref(value), 4, ctypes.byref(size)):
                raise OSError(ctypes.get_last_error(), "TOKEN_FIELD")
            values[name] = value.value
        return {"sid": user, **values}
    finally:
        checked_close(token)


def probe(pid, expected_created=None):
    query = kernel.OpenProcess(0x1000, False, pid)
    if not query:
        return {"pid": pid, "state": "UNKNOWN", "open_error": ctypes.get_last_error()}
    try:
        before = facts(query)
        token = token_facts(query)
        if expected_created is not None and before["created"] != expected_created:
            raise RuntimeError("CREATION_MISMATCH")
        observations = []
        for name, mask in (("query_limited", 0x1000), ("duplicate_handle", 0x40),
                           ("vm_write_operation", 0x28), ("write_dacl", 0x40000)):
            ctypes.set_last_error(0)
            handle = kernel.OpenProcess(mask, False, pid)
            error = 0 if handle else ctypes.get_last_error()
            closed = None
            if handle:
                checked_close(handle)
                closed = True
            observations.append({"name": name, "mask": mask, "opened": bool(handle),
                                 "error": error, "handle_closed": closed})
        after = facts(query)
        stable = before == after and before["exited"] == "0"
        result = {"pid": pid, "state": "OBSERVED" if stable else "UNKNOWN", "before": before,
                  "after": after, "token": token, "access": observations}
    finally:
        checked_close(query)
    result["query_handle_close_returned"] = True
    return result


with (HERE / "launch.slot").open("xb") as stream:
    stream.write(b"ONE_ORDINARY_VS_ELEVATED_PROCESS_ACCESS_OBSERVATION\n")
    stream.flush()
    os.fsync(stream.fileno())

result = {"schema": "r56-process-access-comparison/1", "at": datetime.datetime.now().astimezone().isoformat(),
          "state": "UNKNOWN", "formal_native_starts": 0, "credential_reads": 0,
          "handles_duplicated": 0, "memory_writes": 0, "dacl_changes": 0}
child = None
creation_pending = False
try:
    current = token_facts(kernel.GetCurrentProcess())
    thread_token = wintypes.HANDLE()
    ctypes.set_last_error(0)
    has_thread_token = bool(advapi.OpenThreadToken(kernel.GetCurrentThread(), 8, True, ctypes.byref(thread_token)))
    thread_error = 0 if has_thread_token else ctypes.get_last_error()
    if has_thread_token:
        checked_close(thread_token)
    if current["type"] != 1 or current["elevated"] != 0 or has_thread_token or thread_error != 1008:
        raise RuntimeError("ORDINARY_PRIMARY_TOKEN_REQUIRED")
    result["current"] = {**current, "thread_impersonation_token": False}
    creation_pending = True
    child = subprocess.Popen([sys.executable, "-I", "-S", "-B", "-c",
                              "import sys; sys.stdin.buffer.read(1)"], stdin=subprocess.PIPE,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                             creationflags=subprocess.CREATE_NO_WINDOW)
    creation_pending = False
    initial = facts(child._handle)
    result["ordinary_child"] = probe(child.pid, initial["created"])
    result["ordinary_child"]["same_user"] = result["ordinary_child"].get("token", {}).get("sid") == current["sid"]
    result["elevated_consoles"] = [probe(14132, "134401493420937842"), probe(7764, "134401724923287145")]
    for row in result["elevated_consoles"]:
        row["same_user"] = row.get("token", {}).get("sid") == current["sid"]
    try:
        stdout, stderr = child.communicate(b"G", timeout=15)
    except subprocess.TimeoutExpired:
        result["timeout_observed"] = True
        print("UNKNOWN_CHILD_RETAINED", flush=True)
        stdout, stderr = child.communicate()
    terminal = facts(child._handle)
    result["ordinary_child_terminal"] = {"initial": initial, "terminal": terminal, "exit": child.returncode,
                                         "both_eof_via_communicate": True,
                                         "same_original_process": initial["created"] == terminal["created"] and terminal["exited"] != "0"}
    for name, data in (("child.stdout.raw", stdout), ("child.stderr.raw", stderr)):
        with (HERE / name).open("xb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        result[name] = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
    child._handle.Close()
    result["original_child_handle_closed"] = True
    child = None
    result["state"] = "PASS_SCOPED_OBSERVATION" if (
        not result.get("timeout_observed") and result["ordinary_child_terminal"]["same_original_process"]
        and result["ordinary_child_terminal"]["exit"] == 0 and not stderr
        and result["ordinary_child"]["state"] == "OBSERVED" and result["ordinary_child"]["same_user"]
        and result["ordinary_child"]["token"]["type"] == 1 and result["ordinary_child"]["token"]["elevated"] == 0
        and all(row["state"] == "OBSERVED" and row["same_user"] and row["token"]["type"] == 1
                and row["token"]["elevated"] == 1 and not row["before"]["in_job"]
                for row in result["elevated_consoles"])
    ) else "UNKNOWN_OR_FAIL"
except BaseException as error:
    result.update(state="UNKNOWN_OR_FAIL", error_type=type(error).__name__, error=str(error)[:512])
    if creation_pending:
        print("UNKNOWN_CREATION_RETAINED", flush=True)
        while True:
            import time
            time.sleep(30)
    if child is not None:
        print("UNKNOWN_CHILD_RETAINED", flush=True)
        if child.stdin is not None:
            child.stdin.close()
            child.stdin = None
        child.communicate()
        child._handle.Close()
        result["original_child_handle_closed"] = True
finally:
    with (HERE / "actual.json").open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, ensure_ascii=True, indent=2)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
print(json.dumps({"state": result["state"], "ordinary_child": result.get("ordinary_child"),
                  "elevated_consoles": result.get("elevated_consoles")}))
