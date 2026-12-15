"""Create a noninheritable local pipe and send one bounded component receipt."""
import ctypes as c
from ctypes import wintypes as w
import json
import os
import sys

kernel = c.WinDLL("kernel32", use_last_error=True)
P = c.c_void_p


def native(name, returned, *args):
    function = getattr(kernel, name)
    function.restype, function.argtypes = returned, args
    return function


create = native("CreateNamedPipeW", w.HANDLE, w.LPCWSTR, *(w.DWORD,) * 6, P)
connect = native("ConnectNamedPipe", w.BOOL, w.HANDLE, P)
client_pid = native("GetNamedPipeClientProcessId", w.BOOL, w.HANDLE, c.POINTER(w.ULONG))
flags_of = native("GetHandleInformation", w.BOOL, w.HANDLE, c.POINTER(w.DWORD))
write = native("WriteFile", w.BOOL, w.HANDLE, P, w.DWORD, c.POINTER(w.DWORD), P)
close = native("CloseHandle", w.BOOL, w.HANDLE)


def check(value):
    if not value:
        raise c.WinError(c.get_last_error())


def main():
    if len(sys.argv) != 3:
        return 2
    name, expected_parent = sys.argv[1], int(sys.argv[2])
    if not name.startswith(r"\\.\pipe\g2-v489-") or expected_parent != os.getppid():
        return 3
    pipe = create(name, 0x80002, 0x0C, 1, 4096, 4096, 0, None)
    if pipe in (None, P(-1).value):
        raise c.WinError(c.get_last_error())
    live = True
    try:
        flags = w.DWORD()
        check(flags_of(pipe, c.byref(flags)))
        if flags.value & 3:
            raise ValueError("WRITER_HANDLE_FLAGS")
        print(json.dumps({"stage": "READY", "pid": os.getpid(), "handle_inheritable": False}), flush=True)
        if sys.stdin.buffer.read(1) != b"C":
            return 4
        if not connect(pipe, None) and c.get_last_error() != 535:
            raise c.WinError(c.get_last_error())
        client = w.ULONG()
        check(client_pid(pipe, c.byref(client)))
        if client.value != expected_parent:
            raise ValueError("CLIENT_PROCESS_MISMATCH")
        size_raw = sys.stdin.buffer.read(4)
        if len(size_raw) != 4:
            raise ValueError("FRAME_HEADER")
        size = int.from_bytes(size_raw, "little")
        if not 0 < size <= 2048:
            raise ValueError("FRAME_SIZE")
        data = sys.stdin.buffer.read(size)
        if len(data) != size:
            raise ValueError("FRAME_BODY")
        payload = c.create_string_buffer(data, size)
        count = w.DWORD()
        check(write(pipe, payload, size, c.byref(count), None))
        if count.value != size:
            raise ValueError("SHORT_WRITE")
        check(close(pipe))
        live = False
        print(json.dumps({"stage": "SENT", "pid": os.getpid(), "client_pid": client.value,
                          "bytes": count.value, "writer_closed": True}), flush=True)
        if sys.stdin.buffer.read(1) != b"F":
            return 5
        return 0
    finally:
        if live:
            close(pipe)


if __name__ == "__main__":
    raise SystemExit(main())
