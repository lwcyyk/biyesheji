"""Read one required privilege on the immutable existing console identity."""

import ctypes as ct
from ctypes import wintypes as wt
from hashlib import sha256
import json
import os
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
k32 = ct.WinDLL("kernel32.dll", use_last_error=True)
advapi = ct.WinDLL("advapi32.dll", use_last_error=True)


def call(dll, name, args, returns):
    fn = getattr(dll, name)
    fn.argtypes = args
    fn.restype = returns
    return fn


def exact(path, expected):
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == expected
    return json.loads(raw), {"path":str(path),"bytes":len(raw),"sha256":expected}


native, nv_ref = exact(ROOT / "G2_V973_NATIVE_V971_SEVEN_OBJECT_PUBLICATION_V1" / "package.frozen.json",
                       "5715007f8023e326cc32c3650362f66615a202c9ca75089f951a4ea7807c7968")
r47, r47_ref = exact(ROOT / "G2_V998_R47_R997_ONE_SOURCE_PROTECTED_PUBLICATION_V1" / "package.frozen.json",
                    "050643df96c16f93e17d1b81646b3c36e585117a44dd1f6365f50be9de21a9da")
expected = native["host"]
assert expected == r47["host"] and expected["pid"] == 14520
open_process = call(k32,"OpenProcess",[wt.DWORD,wt.BOOL,wt.DWORD],wt.HANDLE)
close = call(k32,"CloseHandle",[wt.HANDLE],wt.BOOL)
get_times = call(k32,"GetProcessTimes",[wt.HANDLE,*([ct.POINTER(wt.FILETIME)]*4)],wt.BOOL)
image_name = call(k32,"QueryFullProcessImageNameW",[wt.HANDLE,wt.DWORD,wt.LPWSTR,ct.POINTER(wt.DWORD)],wt.BOOL)
is_in_job = call(k32,"IsProcessInJob",[wt.HANDLE,wt.HANDLE,ct.POINTER(wt.BOOL)],wt.BOOL)
wait = call(k32,"WaitForSingleObject",[wt.HANDLE,wt.DWORD],wt.DWORD)
open_token = call(advapi,"OpenProcessToken",[wt.HANDLE,wt.DWORD,ct.POINTER(wt.HANDLE)],wt.BOOL)
token_info = call(advapi,"GetTokenInformation",[wt.HANDLE,ct.c_int,wt.LPVOID,wt.DWORD,ct.POINTER(wt.DWORD)],wt.BOOL)


class Luid(ct.Structure):
    _fields_ = [("low",wt.DWORD),("high",wt.LONG)]


class Privilege(ct.Structure):
    _fields_ = [("luid",Luid),("attributes",wt.DWORD)]


lookup = call(advapi,"LookupPrivilegeValueW",[wt.LPCWSTR,wt.LPCWSTR,ct.POINTER(Luid)],wt.BOOL)
privilege_name = "SeIncreaseBasePriorityPrivilege"


def check(ok, stage):
    if not ok:
        raise OSError(ct.get_last_error(),stage)


def timestamp(process):
    values = [wt.FILETIME() for _ in range(4)]
    check(get_times(process, *(ct.byref(item) for item in values)), "GetProcessTimes")
    return [int(item.dwLowDateTime) + (int(item.dwHighDateTime) << 32) for item in values[:2]]


def integer_token_field(token, field, name):
    value, used = wt.DWORD(), wt.DWORD()
    check(token_info(token, field, ct.byref(value), ct.sizeof(value), ct.byref(used)), name)
    assert used.value == 4
    return value.value


def privilege(token):
    need, mapped = wt.DWORD(), Luid()
    check(lookup(None, privilege_name, ct.byref(mapped)), "LookupPrivilegeValueW")
    token_info(token,3,None,0,ct.byref(need))
    assert 4 <= need.value <= 8192
    buffer = ct.create_string_buffer(need.value)
    check(token_info(token,3,buffer,need.value,ct.byref(need)), "GetTokenInformation:TokenPrivileges")
    count = wt.DWORD.from_buffer_copy(buffer.raw,0).value
    assert 4 + count * ct.sizeof(Privilege) <= need.value
    matches = []
    for i in range(count):
        row = Privilege.from_buffer_copy(buffer.raw,4+i*ct.sizeof(Privilege))
        if (row.luid.low,row.luid.high) == (mapped.low,mapped.high):
            matches.append(row.attributes)
    assert len(matches) <= 1
    return {"name":privilege_name,"present":bool(matches),"enabled":bool(matches and matches[0]&2)}


actual = {}
process = token = None
issue = None
closes = {"process":None,"token":None}
try:
    process = open_process(0x101000,False,expected["pid"])
    check(process,"OpenProcess:query_and_wait")
    first = timestamp(process)
    assert first == [int(expected["created"]),0] and wait(process,0) == 258
    actual["pid"],actual["created"] = expected["pid"],str(first[0])
    name, count = ct.create_unicode_buffer(1024), wt.DWORD(1024)
    check(image_name(process,0,name,ct.byref(count)), "QueryFullProcessImageNameW")
    assert count.value < 1024 and name.value.casefold() == expected["image"].casefold()
    actual["image"] = name.value
    inside = wt.BOOL()
    check(is_in_job(process,None,ct.byref(inside)), "IsProcessInJob")
    actual["in_job"] = bool(inside.value)
    query = wt.HANDLE()
    check(open_token(process,8,ct.byref(query)), "OpenProcessToken:TOKEN_QUERY")
    token = query.value
    actual["token_type"] = integer_token_field(token,8,"GetTokenInformation:TokenType")
    actual["elevated"] = integer_token_field(token,20,"GetTokenInformation:TokenElevation")
    actual["required_privilege"] = privilege(token)
    actual["same_original_alive"] = wait(process,0) == 258 and timestamp(process) == first
    assert actual["same_original_alive"]
except OSError as error:
    issue = {"operation":error.strerror,"winerror":error.errno}
finally:
    if token is not None:
        closes["token"] = bool(close(token))
    if process:
        closes["process"] = bool(close(process))

out = {
    "schema":"g2-v1009-bound-console-R5-readonly/1",
    "state":"BOUND_CONSOLE_TOKEN_PRIVILEGE_READ_ONLY_VERIFIED" if issue is None else "UNKNOWN_READ_ONLY",
    "sources":[nv_ref,r47_ref],"expected":expected,"observed":actual,"read_issue":issue,"close_returns":closes,
    "formal_role_token_qualified":False,"formal_R5_approved":None,"formal_native_starts":0,"formal_native_remaining":1,
    "protected_writes":0,"token_modifications":0,"role_starts":0,
}
assert all(value is not False for value in closes.values())
with (HERE/"host_R5_readonly.actual.json").open("xb") as stream:
    stream.write((json.dumps(out,ensure_ascii=False,indent=2)+"\n").encode("utf-8"))
    stream.flush()
    os.fsync(stream.fileno())
print(json.dumps({"state":out["state"],"observed":actual,"issue":issue},ensure_ascii=False))
