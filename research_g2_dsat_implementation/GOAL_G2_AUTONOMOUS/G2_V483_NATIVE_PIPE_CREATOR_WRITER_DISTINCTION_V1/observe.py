"""Observe a single synthetic writer using an inherited named-pipe server handle."""
import _winapi
import ctypes as c
from ctypes import wintypes as w
import hashlib
import json
import os
from pathlib import Path
import queue
import subprocess
import sys
import threading
import time

HERE = Path(__file__).resolve().parent
WRITER = HERE / "writer.py"
P = c.c_void_p
kernel = c.WinDLL("kernel32", use_last_error=True)


def bind(name, returned, *args):
    method = getattr(kernel, name)
    method.restype, method.argtypes = returned, args
    return method


create = bind("CreateNamedPipeW", w.HANDLE, w.LPCWSTR, *(w.DWORD,) * 6, P)
connect = bind("ConnectNamedPipe", w.BOOL, w.HANDLE, P)
query = bind("GetNamedPipeServerProcessId", w.BOOL, w.HANDLE, c.POINTER(w.ULONG))
getpid = bind("GetProcessId", w.DWORD, w.HANDLE)
gettimes = bind("GetProcessTimes", w.BOOL, w.HANDLE, *(c.POINTER(w.FILETIME),) * 4)
INVALID = P(-1).value


def need(value, text):
    if not value:
        raise ValueError(text)


def seal(path, body):
    with path.open("xb", buffering=0) as stream:
        need(stream.write(body) == len(body), "SHORT_SEAL")
        os.fsync(stream.fileno())
    return {"path": str(path), "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()}


def json_seal(path, value):
    return seal(path, (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode())


def fingerprint(handle):
    stamps = [w.FILETIME() for _ in range(4)]
    if not gettimes(handle, *(c.byref(stamp) for stamp in stamps)):
        raise c.WinError(c.get_last_error())
    return {"pid": getpid(handle),
            "created": str((stamps[0].dwHighDateTime << 32) | stamps[0].dwLowDateTime),
            "exited": str((stamps[1].dwHighDateTime << 32) | stamps[1].dwLowDateTime)}


def server_pid(reader):
    value = w.ULONG()
    if not query(reader, c.byref(value)):
        raise c.WinError(c.get_last_error())
    return int(value.value)


def main():
    raw = WRITER.read_bytes()
    import ast
    ast.parse(raw)
    json_seal(HERE / "fixture.slot.json", {"schema": "g2-pipe-creator-writer/1",
        "writer_sha256": hashlib.sha256(raw).hexdigest(), "writer_creates_max": 1,
        "formal_starts": 0, "protected_writes": 0, "automatic_retries": 0})
    name = rf"\\.\pipe\g2-v483-{os.getpid()}-{time.perf_counter_ns()}"
    server = reader = None
    child = None
    report = {"state": "UNKNOWN_NO_RETRY", "creator_pid": os.getpid(),
              "formal_starts": 0, "protected_writes": 0}
    try:
        server = create(name, 0x80002, 0x0C, 1, 4096, 4096, 0, None)
        if server in (None, INVALID):
            server = None
            raise c.WinError(c.get_last_error())
        reader = _winapi.CreateFile(name, 0x80000000, 0, 0, 3, 0, 0)
        if not connect(server, None):
            need(c.get_last_error() == 535, "CONNECT_FAILED")
        os.set_handle_inheritable(server, True)
        startup = subprocess.STARTUPINFO(lpAttributeList={"handle_list": [server]})
        report["child_create_issued"] = True
        child = subprocess.Popen([sys.executable, "-I", "-S", "-B", "-u", str(WRITER), str(server)],
                                 stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                 startupinfo=startup, close_fds=True, bufsize=0)
        original = int(child._handle)
        report["writer_birth"] = fingerprint(original)
        need(report["writer_birth"]["pid"] == child.pid and report["writer_birth"]["exited"] == "0",
             "ORIGINAL_WRITER_BIRTH")
        _winapi.CloseHandle(server)
        server = None
        report["creator_closed_server_before_write"] = True
        ready_queue = queue.Queue(maxsize=1)
        def wait_line():
            ready_queue.put(child.stdout.readline(1025))
        thread = threading.Thread(target=wait_line, daemon=True)
        thread.start()
        first = ready_queue.get(timeout=5)
        ready = json.loads(first)
        need(ready == {"stage": "READY", "writer_pid": child.pid}, "WRITER_READY")
        report["server_pid_while_other_process_holds_writer"] = server_pid(reader)
        need(child.stdin.write(b"R") == 1, "ACK_SHORT")
        child.stdin.close()
        child.stdin = None
        try:
            rest, stderr = child.communicate(timeout=8)
        except subprocess.TimeoutExpired:
            json_seal(HERE / "pending.json", {"state": "ORIGINAL_RETAINED", "pid": child.pid})
            rest, stderr = child.communicate()
            raise ValueError("WRITER_TIMEOUT")
        report["writer_terminal"] = fingerprint(original)
        report["writer_exit"] = child.returncode
        need(report["writer_terminal"]["pid"] == report["writer_birth"]["pid"] and
             report["writer_terminal"]["created"] == report["writer_birth"]["created"] and
             int(report["writer_terminal"]["exited"]) >= int(report["writer_birth"]["created"]),
             "ORIGINAL_WRITER_TERMINAL")
        report["server_pid_after_writer_close"] = server_pid(reader)
        body, status = _winapi.ReadFile(reader, 32, False)
        need(body == b"synthetic" and status == 0 and not stderr and child.returncode == 0, "FIXED_FRAME")
        try:
            more, code = _winapi.ReadFile(reader, 1, False)
            report["EOF"] = {"bytes": len(more), "error": code}
        except OSError as error:
            report["EOF"] = {"bytes": 0, "error": error.winerror}
        need(report["EOF"] == {"bytes": 0, "error": 109}, "PIPE_EOF")
        stdout = first + rest
        lines = [json.loads(line) for line in stdout.splitlines()]
        need(len(lines) == 2 and lines[1] == {"stage": "SENT", "writer_pid": child.pid, "bytes": 9},
             "WRITER_FRAME")
        report["writer_stdout"] = {**seal(HERE / "writer.stdout.raw", stdout), "EOF": True}
        report["writer_stderr"] = {**seal(HERE / "writer.stderr.raw", stderr), "EOF": True}
        report["frame"] = seal(HERE / "frame.raw", body)
        need(report["server_pid_while_other_process_holds_writer"] == os.getpid() and
             report["server_pid_after_writer_close"] == os.getpid() and child.pid != os.getpid(),
             "CREATOR_WRITER_COMPARISON")
        report["state"] = "PASS_CREATOR_PID_DIFFERS_FROM_ACTUAL_WRITER"
    except Exception as error:
        report["issue"] = {"type": type(error).__name__, "text": str(error)[:512]}
    finally:
        for handle in (reader, server):
            if handle not in (None, INVALID):
                _winapi.CloseHandle(handle)
        if child is not None:
            if child.stdin is not None:
                child.stdin.close()
            if child.poll() is None:
                try:
                    child.wait(timeout=8)
                except subprocess.TimeoutExpired:
                    json_seal(HERE / "cleanup.pending.json", {"state": "ORIGINAL_RETAINED", "pid": child.pid})
                    child.wait()
            child._handle.Close()
            report["original_handle_closed"] = True
    json_seal(HERE / "fixture.actual.json", report)
    print(report["state"])
    return 0 if report["state"].startswith("PASS_") else 2


if __name__ == "__main__":
    raise SystemExit(main())
