"""Compare two independent local named-pipe client access masks once each."""
import ctypes as c
from ctypes import wintypes as w
import json
import os
import struct
import time

kernel = c.WinDLL("kernel32", use_last_error=True)
advapi = c.WinDLL("advapi32", use_last_error=True)
ntdll = c.WinDLL("ntdll", use_last_error=True)
P = c.c_void_p
INVALID = P(-1).value
OWNER = "S-1-5-21-3999791725-3004789629-844009965-1001"


class SecurityAttributes(c.Structure):
    _fields_ = [("length", w.DWORD), ("descriptor", P), ("inherit", w.BOOL)]


def native(dll, name, result, *args):
    fn = getattr(dll, name)
    fn.restype, fn.argtypes = result, args
    return fn


convert = native(advapi, "ConvertStringSecurityDescriptorToSecurityDescriptorW", w.BOOL,
                 w.LPCWSTR, w.DWORD, c.POINTER(P), c.POINTER(w.DWORD))
free_local = native(kernel, "LocalFree", P, P)
create_pipe = native(kernel, "CreateNamedPipeW", w.HANDLE, w.LPCWSTR, *(w.DWORD,) * 6,
                     c.POINTER(SecurityAttributes))
open_file = native(kernel, "CreateFileW", w.HANDLE, w.LPCWSTR, w.DWORD, w.DWORD, P, w.DWORD, w.DWORD, w.HANDLE)
connect = native(kernel, "ConnectNamedPipe", w.BOOL, w.HANDLE, P)
set_mode = native(kernel, "SetNamedPipeHandleState", w.BOOL, w.HANDLE, c.POINTER(w.DWORD), P, P)
get_mode = native(kernel, "GetNamedPipeHandleStateW", w.BOOL, w.HANDLE, c.POINTER(w.DWORD), P, P, P, P, w.DWORD)
close = native(kernel, "CloseHandle", w.BOOL, w.HANDLE)
query_object = native(ntdll, "NtQueryObject", c.c_long, w.HANDLE, c.c_int, P, w.ULONG, c.POINTER(w.ULONG))


def observe(label, desired, descriptor):
    name = rf"\\.\pipe\g2-v523-{os.getpid()}-{time.perf_counter_ns()}-{label}"
    attrs = SecurityAttributes(c.sizeof(SecurityAttributes), descriptor, False)
    row = {"case": label, "desired_access": desired, "server_created": False,
           "client_opened": False, "set_issued": False, "server_closed": False, "client_closed": False}
    server = client = None
    try:
        c.set_last_error(0)
        server = create_pipe(name, 0x80002, 0x0C, 1, 4096, 4096, 0, c.byref(attrs))
        if server in (None, INVALID):
            row["issue"] = {"step": "CreateNamedPipeW", "win32": c.get_last_error()}
            server = None
            return row
        row["server_created"] = True
        c.set_last_error(0)
        client = open_file(name, desired, 0, None, 3, 0, None)
        if client in (None, INVALID):
            row["issue"] = {"step": "CreateFileW", "win32": c.get_last_error()}
            client = None
            return row
        row["client_opened"] = True
        c.set_last_error(0)
        connected = bool(connect(server, None))
        error = c.get_last_error()
        if not connected and error != 535:
            row["issue"] = {"step": "ConnectNamedPipe", "win32": error}
            return row
        info = (c.c_ubyte * 56)()
        width = w.ULONG()
        status = int(query_object(client, 0, info, c.sizeof(info), c.byref(width)))
        row["object_query"] = {"ntstatus": status, "bytes": width.value,
                               "granted_access": struct.unpack_from("<I", bytes(info), 4)[0] if status == 0 and width.value == 56 else None}
        mode = w.DWORD(3)
        row["set_issued"] = True
        c.set_last_error(0)
        row["set_returned"] = bool(set_mode(client, c.byref(mode), None, None))
        row["set_win32"] = c.get_last_error()
        observed = w.DWORD()
        c.set_last_error(0)
        row["readback_returned"] = bool(get_mode(client, c.byref(observed), None, None, None, None, 0))
        row["readback_win32"] = c.get_last_error()
        row["readback_mode"] = observed.value if row["readback_returned"] else None
        return row
    finally:
        if client is not None:
            row["client_closed"] = bool(close(client))
        if server is not None:
            row["server_closed"] = bool(close(server))


def main():
    descriptor = P()
    sddl = "D:P(A;;GA;;;SY)(A;;GA;;;" + OWNER + ")"
    if not convert(sddl, 1, c.byref(descriptor), None):
        print(json.dumps({"state": "UNKNOWN", "step": "SDDL", "win32": c.get_last_error()}))
        return 2
    try:
        rows = [observe("read_only", 0x80000000, descriptor),
                observe("read_plus_write_attributes", 0x80000100, descriptor)]
    finally:
        descriptor_freed = free_local(descriptor) is None
    comparable = all(r.get("set_issued") and r.get("client_closed") and r.get("server_closed") for r in rows)
    difference = (comparable and not rows[0]["set_returned"] and rows[0]["set_win32"] == 5 and
                  rows[1]["set_returned"] and rows[1]["readback_returned"] and rows[1]["readback_mode"] & 3 == 3)
    print(json.dumps({"schema": "g2-v523-pipe-mode-access/1", "state": "PASS_ACCESS_DIFFERENCE" if difference else "OBSERVED_OTHER",
                      "rows": rows, "descriptor_freed": descriptor_freed, "formal_starts": 0,
                      "V521_replayed": False, "V522_executed": False}, separators=(",", ":")))
    return 0 if comparable and descriptor_freed else 2


if __name__ == "__main__":
    raise SystemExit(main())
