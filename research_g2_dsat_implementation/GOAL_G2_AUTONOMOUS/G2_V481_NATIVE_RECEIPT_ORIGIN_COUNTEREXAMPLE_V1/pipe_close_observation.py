"""Observe sender identity queries on one local message pipe across writer closure."""
import ctypes as c
from ctypes import wintypes as w
import json
import os
import time

kernel = c.WinDLL("kernel32", use_last_error=True)
P = c.c_void_p


def bind(name, restype, *types):
    fn = getattr(kernel, name)
    fn.restype, fn.argtypes = restype, types
    return fn


create_server = bind("CreateNamedPipeW", w.HANDLE, w.LPCWSTR, *(w.DWORD,) * 6, P)
create_client = bind("CreateFileW", w.HANDLE, w.LPCWSTR, w.DWORD, w.DWORD, P, w.DWORD, w.DWORD, w.HANDLE)
connect = bind("ConnectNamedPipe", w.BOOL, w.HANDLE, P)
server_pid = bind("GetNamedPipeServerProcessId", w.BOOL, w.HANDLE, c.POINTER(w.ULONG))
write = bind("WriteFile", w.BOOL, w.HANDLE, P, w.DWORD, c.POINTER(w.DWORD), P)
read = bind("ReadFile", w.BOOL, w.HANDLE, P, w.DWORD, c.POINTER(w.DWORD), P)
close = bind("CloseHandle", w.BOOL, w.HANDLE)


def must(value):
    if not value:
        raise c.WinError(c.get_last_error())


def query(handle):
    result = w.ULONG()
    c.set_last_error(0)
    ok = bool(server_pid(handle, c.byref(result)))
    return {"returned": ok, "pid": int(result.value) if ok else None, "error": 0 if ok else c.get_last_error()}


def main():
    name = rf"\\.\pipe\g2-v481-close-{os.getpid()}-{time.perf_counter_ns()}"
    invalid = P(-1).value
    server = client = None
    result = {"state": "UNKNOWN", "process": os.getpid(), "stage": "CREATE", "issue": None,
              "formal_starts": 0, "protected_writes": 0}
    try:
        server = create_server(name, 0x80002, 0x0C, 1, 4096, 4096, 0, None)
        if server in (None, invalid):
            raise c.WinError(c.get_last_error())
        client = create_client(name, 0x80000100, 0, None, 3, 0, None)
        if client in (None, invalid):
            client = None
            raise c.WinError(c.get_last_error())
        if not connect(server, None) and c.get_last_error() != 535:
            raise c.WinError(c.get_last_error())
        result["stage"] = "BEFORE_WRITE"
        result["before"] = query(client)
        payload = c.create_string_buffer(b"R478-ACK", 8)
        count = w.DWORD()
        must(write(server, payload, 8, c.byref(count), None))
        if count.value != 8:
            raise ValueError("SHORT_WRITE")
        result["stage"] = "WRITER_CLOSE"
        must(close(server))
        server = None
        result["after_writer_close"] = query(client)
        data = c.create_string_buffer(8)
        count = w.DWORD()
        must(read(client, data, 8, c.byref(count), None))
        if count.value != 8 or data.raw != b"R478-ACK":
            raise ValueError("FRAME_MISMATCH")
        result["frame_read"] = True
        result["after_frame"] = query(client)
        count = w.DWORD()
        c.set_last_error(0)
        ok = bool(read(client, data, 1, c.byref(count), None))
        result["eof"] = {"returned": ok, "error": 0 if ok else c.get_last_error(),
                         "bytes": count.value}
        result["state"] = "OBSERVED"
        result["stage"] = None
    except Exception as error:
        result["issue"] = {"type": type(error).__name__, "text": str(error)[:256]}
    finally:
        closures = []
        for handle in (client, server):
            if handle not in (None, invalid):
                closures.append(bool(close(handle)))
        result["remaining_handles_closed"] = all(closures)
    print(json.dumps(result, separators=(",", ":")))
    return 0 if result["state"] == "OBSERVED" and result["remaining_handles_closed"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
