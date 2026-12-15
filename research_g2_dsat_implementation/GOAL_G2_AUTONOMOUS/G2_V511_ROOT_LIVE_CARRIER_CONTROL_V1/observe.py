"""One ROOT carrier component; no formal ROOT/S process is launched."""
import _winapi
import ctypes as c
from ctypes import wintypes as w
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time

HERE = Path(__file__).resolve().parent
kernel = c.WinDLL("kernel32", use_last_error=True)
P = c.c_void_p


def native(name, result, *args):
    fn = getattr(kernel, name)
    fn.restype, fn.argtypes = result, args
    return fn


create = native("CreateNamedPipeW", w.HANDLE, w.LPCWSTR, *(w.DWORD,) * 6, P)
connect = native("ConnectNamedPipe", w.BOOL, w.HANDLE, P)
set_mode = native("SetNamedPipeHandleState", w.BOOL, w.HANDLE, c.POINTER(w.DWORD), P, P)
times = native("GetProcessTimes", w.BOOL, w.HANDLE, *(c.POINTER(w.FILETIME),) * 4)


def seal(path, value):
    with path.open("xb", buffering=0) as stream:
        if stream.write(value) != len(value):
            raise OSError("SHORT_SEAL")
        os.fsync(stream.fileno())


def fingerprint(process):
    values = [w.FILETIME() for _ in range(4)]
    if not times(int(process._handle), *(c.byref(x) for x in values)):
        raise c.WinError(c.get_last_error())
    return {"pid": process.pid, "created": str((values[0].dwHighDateTime << 32) | values[0].dwLowDateTime),
            "exited": str((values[1].dwHighDateTime << 32) | values[1].dwLowDateTime)}


def main():
    binary = HERE / "control_v2.exe"
    slot = {"schema": "g2-v511-live-carrier-slot/1", "binary_sha256": hashlib.sha256(binary.read_bytes()).hexdigest(),
            "max_creates": 1, "automatic_retries": 0, "formal_starts": 0,
            "scope": "synthetic creator process and ROOT carrier admission only"}
    seal(HERE / "fixture.slot.json", (json.dumps(slot, indent=2) + "\n").encode())
    record = {"state": "UNKNOWN_NO_RETRY", "formal_starts": 0, "create_issued": False,
              "issuer_qualified": False, "creator_pid": os.getpid()}
    owned, server, proc, first = [], None, None, b""
    try:
        name = rf"\\.\pipe\g2-v511-{os.getpid()}-{time.perf_counter_ns()}"
        server = create(name, 0x80002, 0x0C, 1, 4096, 4096, 0, None)
        if server in (None, P(-1).value):
            raise c.WinError(c.get_last_error())
        reader = _winapi.CreateFile(name, 0x80000100, 0, 0, 3, 0, 0)
        owned.append(reader)
        if not connect(server, None) and c.get_last_error() != 535:
            raise c.WinError(c.get_last_error())
        mode = w.DWORD(3)
        if not set_mode(reader, c.byref(mode), None, None):
            raise c.WinError(c.get_last_error())
        os.set_handle_inheritable(reader, True)
        current = _winapi.GetCurrentProcess()
        dummy = []
        for _ in range(39):
            duplicate = _winapi.DuplicateHandle(current, reader, current, 0, True, _winapi.DUPLICATE_SAME_ACCESS)
            owned.append(duplicate)
            dummy.append(duplicate)
        observer = _winapi.DuplicateHandle(current, current, current, 0x101000, True, 0)
        owned.append(observer)
        handles = [*dummy, reader, observer]
        startup = subprocess.STARTUPINFO(lpAttributeList={"handle_list": handles})
        record["create_issued"] = True
        proc = subprocess.Popen([str(binary), *(str(x) for x in handles)], stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, startupinfo=startup,
                                close_fds=True, bufsize=0, creationflags=subprocess.CREATE_NO_WINDOW)
        record["birth"] = fingerprint(proc)
        first = proc.stdout.readline(1025)
        ready = json.loads(first)
        if ready != {"stage": "READY", "pid": proc.pid} or record["birth"]["exited"] != "0":
            raise ValueError("READY_OR_ORIGINAL_BIRTH")
        for handle in owned:
            _winapi.CloseHandle(handle)
        owned.clear()
        record["parent_launch_copies_closed"] = True
        if proc.stdin.write(b"G") != 1:
            raise OSError("ACK_SHORT")
        proc.stdin.close()
        proc.stdin = None
        rest, stderr = proc.communicate(timeout=10)
        record["terminal"] = fingerprint(proc)
        record["exit"] = proc.returncode
        record["stdout_eof"] = record["stderr_eof"] = True
        stdout = first + rest
        seal(HERE / "stdout.raw", stdout)
        seal(HERE / "stderr.raw", stderr)
        result = json.loads(rest)
        record["observed"] = result
        if (proc.returncode == 0 and not stderr and record["birth"]["created"] == record["terminal"]["created"]
                and int(record["terminal"]["exited"]) > 0 and result["captured_41"]
                and result["creator_bound"] and result["all_41_closed"] and not result["issuer_qualified"]):
            record["state"] = "PASS_COMPONENT"
    except Exception as error:
        record["issue"] = {"type": type(error).__name__, "message": str(error)[:300]}
        if proc is not None and proc.poll() is None:
            if proc.stdin is not None:
                proc.stdin.close()
                proc.stdin = None
            proc.wait()
            record["terminal_after_error"] = fingerprint(proc)
    finally:
        for handle in owned:
            _winapi.CloseHandle(handle)
        if server is not None:
            _winapi.CloseHandle(server)
        if proc is not None:
            proc._handle.Close()
            record["original_process_handle_closed"] = True
        seal(HERE / "fixture.actual.json", (json.dumps(record, indent=2) + "\n").encode())
    print(record["state"])
    return 0 if record["state"] == "PASS_COMPONENT" else 2


if __name__ == "__main__":
    raise SystemExit(main())
