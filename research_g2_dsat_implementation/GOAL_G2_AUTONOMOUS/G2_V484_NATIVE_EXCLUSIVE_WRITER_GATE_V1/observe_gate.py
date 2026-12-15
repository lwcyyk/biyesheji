"""One component proving the V484 exclusive-writer gate remains closed."""
import _winapi
import ctypes as c
from ctypes import wintypes as w
import hashlib
import json
import os
from pathlib import Path
import queue
import subprocess
import threading
import time

HERE = Path(__file__).resolve().parent
BINARY = HERE / "control.exe"
HISTORY = HERE.parent / "G2_V463_INTEGRATED_BOUNDED_CUSTODY_CHECK_V1/normal.receipt.raw"
P = c.c_void_p
kernel = c.WinDLL("kernel32", use_last_error=True)


def native(name, result, *types):
    method = getattr(kernel, name)
    method.restype, method.argtypes = result, types
    return method


server_create = native("CreateNamedPipeW", w.HANDLE, w.LPCWSTR, *(w.DWORD,) * 6, P)
connect = native("ConnectNamedPipe", w.BOOL, w.HANDLE, P)
set_mode = native("SetNamedPipeHandleState", w.BOOL, w.HANDLE, c.POINTER(w.DWORD), P, P)
times = native("GetProcessTimes", w.BOOL, w.HANDLE, *(c.POINTER(w.FILETIME),) * 4)
pid_of = native("GetProcessId", w.DWORD, w.HANDLE)
INVALID = P(-1).value


def need(value, reason):
    if not value:
        raise ValueError(reason)


def checked(value):
    if not value:
        raise c.WinError(c.get_last_error())


def fingerprint(handle):
    values = [w.FILETIME() for _ in range(4)]
    checked(times(handle, *(c.byref(value) for value in values)))
    stamps = [str((item.dwHighDateTime << 32) | item.dwLowDateTime) for item in values[:2]]
    return {"pid": pid_of(handle), "created": stamps[0], "exited": stamps[1]}


def seal(path, data):
    with path.open("xb", buffering=0) as stream:
        need(stream.write(data) == len(data), "SEAL_SHORT")
        os.fsync(stream.fileno())
    return {"path": str(path), "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def json_seal(path, value):
    return seal(path, (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode())


def make_pipe(label):
    name = rf"\\.\pipe\g2-v482-{os.getpid()}-{time.perf_counter_ns()}-{label}"
    writer = server_create(name, 0x80002, 0x0C, 1, 4096, 4096, 0, None)
    if writer in (None, INVALID):
        raise c.WinError(c.get_last_error())
    reader = None
    try:
        reader = _winapi.CreateFile(name, 0x80000100, 0, 0, 3, 0, 0)
        if not connect(writer, None):
            need(c.get_last_error() == 535, "PIPE_CONNECT")
        mode = w.DWORD(3)
        checked(set_mode(reader, c.byref(mode), None, None))
        os.set_handle_inheritable(reader, True)
        need(not os.get_handle_inheritable(writer), "PIPE_WRITER_INHERITED")
        return writer, reader
    except BaseException:
        if reader is not None:
            _winapi.CloseHandle(reader)
        _winapi.CloseHandle(writer)
        raise


def observe(label, template, report):
    writer, reader = make_pipe(label)
    current = _winapi.GetCurrentProcess()
    observer = _winapi.DuplicateHandle(current, current, current, 0x101000, True, 0)
    process = None
    received = queue.Queue(maxsize=1)
    first_line = b""
    try:
        startup = subprocess.STARTUPINFO(lpAttributeList={"handle_list": [reader, observer]})
        report["create_issued"] = True
        process = subprocess.Popen([str(BINARY), "--unbound" if label == "unbound" else "--bound",
                                    str(reader), str(observer)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, startupinfo=startup, close_fds=True, bufsize=0)
        original = int(process._handle)
        birth = fingerprint(original)
        need(birth["pid"] == process.pid and birth["exited"] == "0", "CHILD_BIRTH")
        report["birth"] = birth
        _winapi.CloseHandle(reader)
        reader = None
        _winapi.CloseHandle(observer)
        observer = None

        def ready():
            try:
                received.put(process.stdout.readline(4097))
            except BaseException:
                received.put(b"")
        waiter = threading.Thread(target=ready, daemon=True)
        waiter.start()
        first_line = received.get(timeout=5)
        need(0 < len(first_line) <= 4096, "READY_WIDTH")
        start = json.loads(first_line)
        need(start["stage"] == "READY" and start["pid"] == process.pid and
             start["created"] == birth["created"] and start["observer_pid"] == os.getpid(), "READY_IDENTITY")
        receipt = {**template, "root_pid": start["root_pid"], "root_created": start["root_created"],
                   "supervisor_pid": start["pid"], "supervisor_created": start["created"],
                   "observer_pid": 4294967294 if label == "forged_pid" else start["observer_pid"],
                   "observer_created": start["observer_created"], "manifest_sha256": start["manifest"],
                   "joint_proof_sha256": start["joint"]}
        body = json.dumps(receipt, ensure_ascii=True, separators=(",", ":")).encode()
        need(0 < len(body) <= 2048, "BODY_WIDTH")
        report["receipt"] = seal(HERE / (label + ".receipt.raw"), body)
        written, status = _winapi.WriteFile(writer, body, False)
        need(written == len(body) and status == 0, "FRAME_WRITE")
        _winapi.CloseHandle(writer)
        writer = None
        report["writer_closed_before_ack"] = True
        need(process.stdin.write(b"R") == 1, "ACK_WRITE")
        process.stdin.close()
        process.stdin = None
        try:
            rest, stderr = process.communicate(timeout=8)
        except subprocess.TimeoutExpired:
            json_seal(HERE / (label + ".pending.json"), {"state": "ORIGINAL_RETAINED", "pid": process.pid})
            rest, stderr = process.communicate()
            raise ValueError("CHILD_TIMEOUT")
        terminal = fingerprint(original)
        need(terminal["pid"] == birth["pid"] and terminal["created"] == birth["created"] and
             int(terminal["exited"]) >= int(birth["created"]), "CHILD_ORIGINAL_TERMINAL")
        report.update(terminal=terminal, exit=process.returncode)
        stdout = first_line + rest
        report["stdout"] = {**seal(HERE / (label + ".stdout.raw"), stdout), "EOF": True}
        report["stderr"] = {**seal(HERE / (label + ".stderr.raw"), stderr), "EOF": True}
        lines = stdout.splitlines()
        need(len(lines) == 2 and not stderr and process.returncode == 0, "CHILD_OUTPUT")
        final = json.loads(lines[1])
        report["result"] = final
        need(final["stage"] == "RESULT" and final["pipe_closed"] and final["observer_closed"], "CHILD_CLOSE")
        if label == "good":
            need(final["bound"] and not final["accepted"] and final["issue"] == "S_EXCLUSIVE_WRITER_CUSTODY_PENDING" and
                 final["receipt_bytes"] == len(body), "VALID_SENDER_REJECTED")
        elif label == "forged_pid":
            need(final["bound"] and not final["accepted"] and
                 final["issue"] == "S_DETACHED_ROOT_CUSTODY_MISMATCH", "FORGED_SENDER_ACCEPTED")
        else:
            need(not final["bound"] and not final["accepted"] and
                 final["issue"] == "S_RECEIPT_SENDER_RECHECK" and final["receipt_bytes"] == 0,
                 "UNBOUND_SENDER_ACCEPTED")
        report["state"] = "PASS"
    finally:
        for handle in (reader, observer, writer):
            if handle is not None:
                _winapi.CloseHandle(handle)
        if process is not None:
            if process.stdin is not None:
                process.stdin.close()
            if process.poll() is None:
                try:
                    process.wait(timeout=8)
                except subprocess.TimeoutExpired:
                    json_seal(HERE / (label + ".cleanup_pending.json"),
                              {"state": "ORIGINAL_RETAINED", "pid": process.pid})
                    process.wait()
            process._handle.Close()
            report["original_process_handle_closed"] = True


def main():
    source = (HERE / "supervisor_candidate.c").read_bytes()
    control = (HERE / "sender_binding_control.c").read_bytes()
    binary = BINARY.read_bytes()
    old = HISTORY.read_bytes()
    need(hashlib.sha256(old).hexdigest() == "ca22ecdbfecf4aa2387cabf75fcf594dd88e2c8337799e9cbb4c5f17c7c9ff22",
         "HISTORICAL_FRAME_CHANGED")
    slot = {"schema": "g2-sender-binding-ordinary-components/1", "source_sha256": hashlib.sha256(source).hexdigest(),
            "control_sha256": hashlib.sha256(control).hexdigest(), "binary_sha256": hashlib.sha256(binary).hexdigest(),
            "cases": ["good"], "max_receiver_creates": 1,
            "formal_starts": 0, "protected_writes": 0, "automatic_retries": 0}
    json_seal(HERE / "fixture.slot.json", slot)
    report = {**slot, "state": "UNKNOWN_NO_RETRY", "results": {}}
    try:
        template = json.loads(old)
        for label in slot["cases"]:
            case = report["results"][label] = {}
            observe(label, template, case)
        report["state"] = "PASS_EXCLUSIVE_WRITER_UNPROVED_REFUSED"
    except Exception as error:
        report["issue"] = {"type": type(error).__name__, "message": str(error)[:512]}
    json_seal(HERE / "fixture.actual.json", report)
    print(report["state"])
    return 0 if report["state"].startswith("PASS_") else 2


if __name__ == "__main__":
    raise SystemExit(main())
