"""Read existing console token and duplicate the linked identification token."""
import ctypes
import datetime
import json
import os
from ctypes import wintypes as w
from pathlib import Path

root = Path(__file__).resolve().parent
out = root / "actual.json"
assert not out.exists()
k = ctypes.WinDLL("kernel32", use_last_error=True)
a = ctypes.WinDLL("advapi32", use_last_error=True)


def bind(lib, name, restype, *args):
    fn = getattr(lib, name)
    fn.restype, fn.argtypes = restype, list(args)
    return fn


op = bind(k, "OpenProcess", w.HANDLE, w.DWORD, w.BOOL, w.DWORD)
close = bind(k, "CloseHandle", w.BOOL, w.HANDLE)
times = bind(k, "GetProcessTimes", w.BOOL, w.HANDLE, *([ctypes.POINTER(w.FILETIME)] * 4))
wait = bind(k, "WaitForSingleObject", w.DWORD, w.HANDLE, w.DWORD)
image = bind(k, "QueryFullProcessImageNameW", w.BOOL, w.HANDLE, w.DWORD, w.LPWSTR, ctypes.POINTER(w.DWORD))
injob = bind(k, "IsProcessInJob", w.BOOL, w.HANDLE, w.HANDLE, ctypes.POINTER(w.BOOL))
open_token = bind(a, "OpenProcessToken", w.BOOL, w.HANDLE, w.DWORD, ctypes.POINTER(w.HANDLE))
info = bind(a, "GetTokenInformation", w.BOOL, w.HANDLE, ctypes.c_int, ctypes.c_void_p, w.DWORD, ctypes.POINTER(w.DWORD))
duplicate = bind(a, "DuplicateTokenEx", w.BOOL, w.HANDLE, w.DWORD, ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.POINTER(w.HANDLE))
equal = bind(a, "EqualSid", w.BOOL, ctypes.c_void_p, ctypes.c_void_p)
sid_from_text = bind(a, "ConvertStringSidToSidW", w.BOOL, w.LPCWSTR, ctypes.POINTER(ctypes.c_void_p))
local_free = bind(k, "LocalFree", ctypes.c_void_p, ctypes.c_void_p)


def fail(stage):
    raise OSError(ctypes.get_last_error(), stage)


def scalar(token, kind):
    value, size = w.DWORD(), w.DWORD()
    if not info(token, kind, ctypes.byref(value), ctypes.sizeof(value), ctypes.byref(size)):
        fail("GetTokenInformation_" + str(kind))
    if size.value != ctypes.sizeof(value):
        raise ValueError("TOKEN_SCALAR_SIZE")
    return int(value.value)


def token_user(token):
    size = w.DWORD()
    info(token, 1, None, 0, ctypes.byref(size))
    if not 0 < size.value <= 65536:
        fail("TokenUser_size")
    buffer, actual = ctypes.create_string_buffer(size.value), w.DWORD()
    if not info(token, 1, buffer, size.value, ctypes.byref(actual)):
        fail("TokenUser_data")
    sid = ctypes.cast(buffer, ctypes.POINTER(ctypes.c_void_p))[0]
    if not sid or actual.value > size.value:
        raise ValueError("TOKEN_USER_INVALID")
    return buffer, sid


result = {"schema": "r56-console-linked-duplicate/1", "at": datetime.datetime.now().astimezone().isoformat(),
          "pid": 7764, "expected_creation": "134401724923287145", "state": "UNKNOWN",
          "scope": "EXISTING_CONSOLE_TOKEN_DUPLICATION_ONLY", "formal_native_starts": 0,
          "credential_reads": 0, "impersonation_calls": 0, "new_processes": 0}
handles, owner_sid = [], ctypes.c_void_p()
try:
    process = op(0x101000, False, result["pid"])
    if not process:
        fail("OpenProcess")
    handles.append((process, "process"))
    result["wait_before"] = int(wait(process, 0))
    values = [w.FILETIME() for _ in range(4)]
    if not times(process, *(ctypes.byref(item) for item in values)):
        fail("GetProcessTimes")
    result["creation"] = str(values[0].dwLowDateTime | values[0].dwHighDateTime << 32)
    if result["creation"] != result["expected_creation"] or result["wait_before"] != 258:
        raise ValueError("PROCESS_IDENTITY_OR_LIFETIME")
    name, length = ctypes.create_unicode_buffer(32768), w.DWORD(32768)
    if not image(process, 0, name, ctypes.byref(length)):
        fail("QueryFullProcessImageNameW")
    result["image"] = name.value
    job = w.BOOL()
    if not injob(process, None, ctypes.byref(job)):
        fail("IsProcessInJob")
    result["in_job"] = bool(job.value)
    primary = w.HANDLE()
    if not open_token(process, 8, ctypes.byref(primary)):
        fail("OpenProcessToken")
    handles.append((primary, "primary"))
    result["primary"] = {"type": scalar(primary, 8), "elevation": scalar(primary, 20),
                         "appcontainer": scalar(primary, 29)}
    linked, returned = w.HANDLE(), w.DWORD()
    if not info(primary, 19, ctypes.byref(linked), ctypes.sizeof(linked), ctypes.byref(returned)):
        fail("TokenLinkedToken")
    if not linked.value or returned.value != ctypes.sizeof(linked):
        raise ValueError("LINKED_TOKEN_INVALID")
    handles.append((linked, "linked"))
    result["linked"] = {"type": scalar(linked, 8), "elevation": scalar(linked, 20),
                        "appcontainer": scalar(linked, 29)}
    duplicate_token = w.HANDLE()
    result["duplicate_parameters"] = {"desired_access": 8, "impersonation_level": 1, "token_type": 2}
    if not duplicate(linked, 8, None, 1, 2, ctypes.byref(duplicate_token)):
        fail("DuplicateTokenEx")
    handles.append((duplicate_token, "duplicate"))
    result["duplicate"] = {"type": scalar(duplicate_token, 8), "elevation": scalar(duplicate_token, 20),
                           "appcontainer": scalar(duplicate_token, 29), "impersonation_level": scalar(duplicate_token, 9)}
    first_buffer, first_sid = token_user(primary)
    second_buffer, second_sid = token_user(linked)
    third_buffer, third_sid = token_user(duplicate_token)
    if not sid_from_text("S-1-5-21-3999791725-3004789629-844009965-1001", ctypes.byref(owner_sid)):
        fail("ConvertStringSidToSidW")
    result["same_user_sid"] = bool(equal(first_sid, second_sid)) and bool(equal(first_sid, third_sid))
    result["owner_sid_matches_sdk"] = bool(equal(first_sid, owner_sid))
    result["wait_after"] = int(wait(process, 0))
    result["state"] = ("PASS" if result["image"].lower() == r"c:\windows\system32\windowspowershell\v1.0\powershell.exe"
                       and not result["in_job"] and result["primary"] == {"type": 1, "elevation": 1, "appcontainer": 0}
                       and result["linked"]["elevation"] == 0 and result["linked"]["appcontainer"] == 0
                       and result["duplicate"] == {"type": 2, "elevation": 0, "appcontainer": 0, "impersonation_level": 1}
                       and result["same_user_sid"] and result["owner_sid_matches_sdk"] and result["wait_after"] == 258
                       else "FAIL_CONDITION")
except BaseException as error:
    result["issue"] = {"type": type(error).__name__, "message": str(error), "winerror": getattr(error, "winerror", None)}
finally:
    if owner_sid.value:
        result["owner_sid_free_returned"] = not bool(local_free(owner_sid))
    result["closed"] = []
    for handle, name in reversed(handles):
        ok = bool(close(handle))
        result["closed"].append({"name": name, "returned": ok, "error": None if ok else ctypes.get_last_error()})
    if any(not row["returned"] for row in result["closed"]) or result.get("owner_sid_free_returned") is False:
        result["state"] = "UNKNOWN_CLOSE"
with out.open("x", encoding="utf-8", newline="\n") as stream:
    json.dump(result, stream, indent=2)
    stream.flush()
    os.fsync(stream.fileno())
print(json.dumps(result, separators=(",", ":")))
