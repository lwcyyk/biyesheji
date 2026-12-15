"""One read-only linked-token classification from the existing admin console."""
import ctypes
import datetime
import json
import os
from pathlib import Path
import time
from ctypes import wintypes

HERE = Path(__file__).resolve().parent
for name in ("launch.slot", "actual.json"):
    assert not (HERE / name).exists()
kernel = ctypes.WinDLL("kernel32", use_last_error=True)
advapi = ctypes.WinDLL("advapi32", use_last_error=True)
kernel.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
kernel.OpenProcess.restype = wintypes.HANDLE
kernel.GetProcessTimes.argtypes = [wintypes.HANDLE] + [ctypes.POINTER(wintypes.FILETIME)] * 4
kernel.GetProcessTimes.restype = wintypes.BOOL
kernel.IsProcessInJob.argtypes = [wintypes.HANDLE, wintypes.HANDLE, ctypes.POINTER(wintypes.BOOL)]
kernel.IsProcessInJob.restype = wintypes.BOOL
kernel.CloseHandle.argtypes = [wintypes.HANDLE]
kernel.CloseHandle.restype = wintypes.BOOL
kernel.LocalFree.argtypes = [ctypes.c_void_p]
kernel.LocalFree.restype = ctypes.c_void_p
advapi.OpenProcessToken.argtypes = [wintypes.HANDLE, wintypes.DWORD, ctypes.POINTER(wintypes.HANDLE)]
advapi.OpenProcessToken.restype = wintypes.BOOL
advapi.GetTokenInformation.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p,
                                       wintypes.DWORD, ctypes.POINTER(wintypes.DWORD)]
advapi.GetTokenInformation.restype = wintypes.BOOL
advapi.ConvertSidToStringSidW.argtypes = [ctypes.c_void_p, ctypes.POINTER(wintypes.LPWSTR)]
advapi.ConvertSidToStringSidW.restype = wintypes.BOOL


def facts(handle):
    values = [wintypes.FILETIME() for _ in range(4)]
    if not kernel.GetProcessTimes(handle, *map(ctypes.byref, values)):
        raise OSError(ctypes.get_last_error(), "PROCESS_TIMES")
    number = lambda x: str((x.dwHighDateTime << 32) | x.dwLowDateTime)
    job = wintypes.BOOL()
    if not kernel.IsProcessInJob(handle, None, ctypes.byref(job)):
        raise OSError(ctypes.get_last_error(), "PROCESS_JOB")
    return {"created": number(values[0]), "exited": number(values[1]), "in_job": bool(job.value)}


def scalar(token, kind):
    value, size = wintypes.DWORD(), wintypes.DWORD()
    if not advapi.GetTokenInformation(token, kind, ctypes.byref(value), 4, ctypes.byref(size)):
        raise OSError(ctypes.get_last_error(), "TOKEN_FIELD_" + str(kind))
    if size.value != 4:
        raise RuntimeError("TOKEN_FIELD_SIZE")
    return value.value


def user_sid(token):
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
        return text.value
    finally:
        if kernel.LocalFree(text) is not None:
            raise RuntimeError("SID_STRING_FREE_UNKNOWN")


def token_facts(token):
    result = {"sid": user_sid(token), "type": scalar(token, 8), "elevated": scalar(token, 20),
              "appcontainer": scalar(token, 29)}
    if result["type"] == 2:
        result["impersonation_level"] = scalar(token, 9)
    return result


with (HERE / "launch.slot").open("xb") as stream:
    stream.write(b"ONE_READ_ONLY_EXISTING_CONSOLE_LINKED_TOKEN_CLASSIFICATION\n")
    stream.flush()
    os.fsync(stream.fileno())
result = {"schema": "r56-linked-token-type-readonly/1", "at": datetime.datetime.now().astimezone().isoformat(),
          "state": "UNKNOWN", "pid": 7764, "expected_created": "134401724923287145",
          "formal_native_starts": 0, "credential_reads": 0, "token_duplicate_calls": 0,
          "prior_unknown_retried": False, "closes": []}
process = primary = linked = None
linked_unknown = False
try:
    process = kernel.OpenProcess(0x1000, False, result["pid"])
    if not process:
        raise OSError(ctypes.get_last_error(), "PROCESS_OPEN")
    before = facts(process)
    if before["created"] != result["expected_created"] or before["exited"] != "0" or before["in_job"]:
        raise RuntimeError("CONSOLE_IDENTITY_UNCONFIRMED")
    primary = wintypes.HANDLE()
    if not advapi.OpenProcessToken(process, 8, ctypes.byref(primary)):
        primary = None
        raise OSError(ctypes.get_last_error(), "PRIMARY_TOKEN_OPEN")
    result["primary"] = token_facts(primary)
    slot, returned = wintypes.HANDLE(), wintypes.DWORD()
    if not advapi.GetTokenInformation(primary, 19, ctypes.byref(slot), ctypes.sizeof(slot), ctypes.byref(returned)):
        linked_unknown = True
        raise OSError(ctypes.get_last_error(), "LINKED_TOKEN_QUERY_UNKNOWN")
    linked = slot.value
    if not linked or returned.value != ctypes.sizeof(slot):
        linked_unknown = True
        raise RuntimeError("LINKED_TOKEN_SLOT_UNKNOWN")
    result["linked"] = token_facts(linked)
    result["same_user_sid"] = result["primary"]["sid"] == result["linked"]["sid"]
    after = facts(process)
    result["before"], result["after"] = before, after
    result["state"] = ("PASS_SCOPED_CLASSIFICATION" if before == after and result["same_user_sid"]
                       and result["primary"]["type"] == 1 and result["primary"]["elevated"] == 1
                       and result["linked"]["elevated"] == 0 and result["linked"]["appcontainer"] == 0
                       else "UNKNOWN_OR_FAIL")
except BaseException as error:
    result.update(state="UNKNOWN_OR_FAIL", error_type=type(error).__name__, error=str(error)[:512])
    if linked_unknown:
        print("UNKNOWN_LINKED_TOKEN_SLOT_RETAINED", flush=True)
        while True:
            time.sleep(30)
finally:
    for name, handle in (("linked", linked), ("primary", primary), ("process", process)):
        if handle:
            ok = bool(kernel.CloseHandle(handle))
            result["closes"].append({"name": name, "returned": ok, "error": None if ok else ctypes.get_last_error()})
            if not ok:
                result["state"] = "UNKNOWN_CLOSE"
    with (HERE / "actual.json").open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, ensure_ascii=True, indent=2)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
print(json.dumps({"state": result["state"], "primary": result.get("primary"), "linked": result.get("linked")}))
