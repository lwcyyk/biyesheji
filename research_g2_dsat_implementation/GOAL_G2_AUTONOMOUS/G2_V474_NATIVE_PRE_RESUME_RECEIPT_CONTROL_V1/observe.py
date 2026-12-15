"""One ordinary component control for the pre-resume custody receipt."""
import _winapi
import ctypes as c
from ctypes import wintypes as w
from contextlib import ExitStack
import hashlib
import json
import msvcrt
import os
from pathlib import Path
import queue
import subprocess
import sys
import threading
import time

HERE = Path(__file__).resolve().parent
IMAGE = HERE / "pre_resume_control.exe"
EXE_SHA = "44c355e7190ecfc50d4aaf9ff7ba47769d048ad21da6dd892d8b5742e2adaceb"
FRAME = HERE.parent / "G2_V463_INTEGRATED_BOUNDED_CUSTODY_CHECK_V1" / "normal.receipt.raw"
FRAME_SHA = "ca22ecdbfecf4aa2387cabf75fcf594dd88e2c8337799e9cbb4c5f17c7c9ff22"
QUERY_WAIT = 0x101000
LIMIT = 8192
INVALID = c.c_void_p(-1).value
kernel = c.WinDLL("kernel32", use_last_error=True)


def native(name, returned, *args):
    function = getattr(kernel, name)
    function.restype, function.argtypes = returned, args
    return function


def need(value, label):
    if not value:
        raise RuntimeError(label)


def win(value):
    if not value:
        raise c.WinError(c.get_last_error())


def sha(data):
    return hashlib.sha256(data).hexdigest()


pid_of = native("GetProcessId", w.DWORD, w.HANDLE)
times_of = native("GetProcessTimes", w.BOOL, w.HANDLE, *(c.POINTER(w.FILETIME),) * 4)
image_of = native("QueryFullProcessImageNameW", w.BOOL, w.HANDLE, w.DWORD, w.LPWSTR, c.POINTER(w.DWORD))
exit_of = native("GetExitCodeProcess", w.BOOL, w.HANDLE, c.POINTER(w.DWORD))
new_pipe = native("CreateNamedPipeW", w.HANDLE, w.LPCWSTR, *(w.DWORD,) * 6, c.c_void_p)
connect = native("ConnectNamedPipe", w.BOOL, w.HANDLE, c.c_void_p)
mode_of = native("SetNamedPipeHandleState", w.BOOL, w.HANDLE, c.POINTER(w.DWORD), c.c_void_p, c.c_void_p)
server_of = native("GetNamedPipeServerProcessId", w.BOOL, w.HANDLE, c.POINTER(w.ULONG))
client_of = native("GetNamedPipeClientProcessId", w.BOOL, w.HANDLE, c.POINTER(w.ULONG))


def write_new(path, data):
    with path.open("xb") as out:
        need(out.write(data) == len(data), "SEAL_SHORT_WRITE")
        out.flush()
        os.fsync(out.fileno())
    return {"path": str(path), "bytes": len(data), "sha256": sha(data)}


def json_new(path, data):
    return write_new(path, (json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))


def facts(handle):
    times = [w.FILETIME() for _ in range(4)]
    win(times_of(handle, *(c.byref(value) for value in times)))
    name = c.create_unicode_buffer(1024)
    width = w.DWORD(len(name))
    win(image_of(handle, 0, name, c.byref(width)))
    pid = pid_of(handle)
    stamps = [str((value.dwHighDateTime << 32) | value.dwLowDateTime) for value in times[:2]]
    need(pid and stamps[0] != "0" and Path(name.value) == IMAGE, "FIXTURE_PROCESS_IDENTITY")
    return {"pid": pid, "created": stamps[0], "exited": stamps[1], "image": name.value}


def terminal(handle, before):
    need(_winapi.WaitForSingleObject(handle, 0) == 0, "ORIGINAL_TERMINAL_UNCONFIRMED")
    after = facts(handle)
    need(all(after[key] == before[key] for key in ("pid", "created", "image"))
         and int(after["exited"]) >= int(after["created"]), "ORIGINAL_TERMINAL_MISMATCH")
    code = w.DWORD()
    win(exit_of(handle, c.byref(code)))
    return {**after, "exit": code.value}


class Capture:
    def __init__(self, stream, birth=None):
        self.raw = bytearray()
        self.eof = False
        self.calls = 0
        self.requested = 0
        self.issue = None
        self.thread = threading.Thread(target=self.drain, args=(stream, birth), daemon=True)
        self.thread.start()

    def drain(self, stream, birth):
        try:
            with stream:
                while len(self.raw) <= LIMIT:
                    ask = min(4096, LIMIT + 1 - len(self.raw))
                    self.calls += 1
                    self.requested += ask
                    part = stream.read(ask)
                    if not part:
                        self.eof = True
                        break
                    self.raw.extend(part)
                    if birth is not None and b"\n" in self.raw:
                        birth.put_nowait(bytes(self.raw).splitlines()[0])
                        birth = None
                if not self.eof:
                    self.issue = "STREAM_WIDTH"
        except Exception as error:
            self.issue = type(error).__name__
        finally:
            if birth is not None:
                birth.put_nowait(b"")

    def seal(self, case, name):
        self.thread.join(3)
        need(not self.thread.is_alive(), "ORIGINAL_STREAM_STILL_OPEN")
        return {**write_new(HERE / f"{case}.{name}.raw", bytes(self.raw)),
                "EOF": self.eof, "issue": self.issue, "calls": self.calls, "requested": self.requested}


def open_carrier(case):
    name = rf"\\.\pipe\g2-v474-{os.getpid()}-{time.perf_counter_ns()}-{case}"
    sender = new_pipe(name, 0x80002, 0x0C, 1, 4096, 4096, 0, None)
    need(sender not in (None, INVALID), "CARRIER_CREATE")
    reader = None
    try:
        reader = _winapi.CreateFile(name, 0x80000100, 0, 0, 3, 0, 0)
        if not connect(sender, None):
            need(c.get_last_error() == 535, "CARRIER_CONNECT")
        mode = w.DWORD(3)
        win(mode_of(reader, c.byref(mode), None, None))
        creator, client = w.ULONG(), w.ULONG()
        win(server_of(reader, c.byref(creator)))
        win(client_of(sender, c.byref(client)))
        need(creator.value == client.value == os.getpid(), "CARRIER_ENDPOINT_ORIGIN")
        need(not os.get_handle_inheritable(sender), "WRITER_INHERITABILITY")
        os.set_handle_inheritable(reader, True)
        return reader, sender
    except BaseException:
        if reader is not None:
            _winapi.CloseHandle(reader)
        _winapi.CloseHandle(sender)
        raise


def run(case, control, report):
    reader, writer = open_carrier(case)
    writes = []
    captures = {}
    proc = None
    supervisor = None
    report.update(S_resume_expected=case == "match", receipt_writes=0, formal_starts=0)
    try:
        for name in ("S_stdout", "S_stderr"):
            rd, wr = _winapi.CreatePipe(None, 4096)
            writes.append(wr)
            os.set_handle_inheritable(wr, True)
            captures[name] = Capture(os.fdopen(msvcrt.open_osfhandle(rd, os.O_RDONLY | os.O_BINARY), "rb", buffering=0))
        startup = subprocess.STARTUPINFO(lpAttributeList={"handle_list": [reader, *writes]})
        report["root_create_issued"] = True
        proc = subprocess.Popen([str(IMAGE), "--fixture-root", str(reader), *map(str, writes)],
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                startupinfo=startup, close_fds=True, bufsize=0, cwd=HERE)
        original_root = int(proc._handle)
        root_birth = facts(original_root)
        need(root_birth["pid"] == proc.pid and root_birth["exited"] == "0", "ROOT_BIRTH")
        report["ROOT_birth"] = root_birth
        first = queue.Queue(maxsize=1)
        captures["ROOT_stdout"] = Capture(proc.stdout, first)
        captures["ROOT_stderr"] = Capture(proc.stderr)
        for handle in [reader, *writes]:
            _winapi.CloseHandle(handle)
        reader = None
        writes.clear()
        suspended = json.loads(first.get(timeout=4))
        need(suspended["stage"] == "S_SUSPENDED" and suspended["launch_copies_closed"], "ROOT_CREATE_RECEIPT")
        report["suspended_notice"] = suspended
        current = _winapi.GetCurrentProcess()
        supervisor = _winapi.DuplicateHandle(original_root, int(suspended["owner_process_handle"]),
                                            current, QUERY_WAIT, False, 0)
        supervisor_birth = facts(supervisor)
        report["S_birth"] = supervisor_birth
        need(supervisor_birth["pid"] == suspended["pid"] and supervisor_birth["created"] == suspended["created"]
             and supervisor_birth["exited"] == "0" and _winapi.WaitForSingleObject(supervisor, 0) == 258,
             "ORIGINAL_S_BIRTH_OR_WAIT")
        if case == "match":
            begin = time.perf_counter_ns()
            time.sleep(0.150)
            report["delay_before_receipt_ns"] = time.perf_counter_ns() - begin
            observer_time = [w.FILETIME() for _ in range(4)]
            win(times_of(current, *(c.byref(value) for value in observer_time)))
            born = observer_time[0]
            packet = {**control, "root_pid": root_birth["pid"], "root_created": root_birth["created"],
                      "supervisor_pid": supervisor_birth["pid"], "supervisor_created": supervisor_birth["created"],
                      "observer_pid": os.getpid(), "observer_created": str((born.dwHighDateTime << 32) | born.dwLowDateTime)}
            data = json.dumps(packet, separators=(",", ":")).encode("ascii")
            need(0 < len(data) <= 2048, "RECEIPT_WIDTH")
            report["receipt"] = write_new(HERE / f"{case}.receipt.raw", data)
            report["receipt_writes"] = 1
            written, status = _winapi.WriteFile(writer, data, False)
            need(written == len(data) and status == 0, "ONE_FRAME_WRITE")
        _winapi.CloseHandle(writer)
        writer = None
        report["writer_closed_before_ack"] = True
        ack = b"R" if case == "match" else b"X"
        need(proc.stdin.write(ack) == 1, "ACK_WIDTH")
        proc.stdin.close()
        report["ack"] = ack.decode("ascii")
        report["root_exit"] = proc.wait(timeout=12)
        report["ROOT_terminal"] = terminal(original_root, root_birth)
        report["S_terminal"] = terminal(supervisor, supervisor_birth)
    finally:
        if writer is not None:
            _winapi.CloseHandle(writer)
        if reader is not None:
            _winapi.CloseHandle(reader)
        for handle in writes:
            _winapi.CloseHandle(handle)
        if proc is not None:
            if not proc.stdin.closed:
                proc.stdin.close()
            try:
                proc.wait(timeout=12)
            except subprocess.TimeoutExpired:
                json_new(HERE / f"{case}.pending.json", report)
                proc.wait()
        try:
            report["streams"] = {name: capture.seal(case, name) for name, capture in captures.items()}
        finally:
            if supervisor is not None:
                _winapi.CloseHandle(supervisor)
                report["S_observer_copy_closed"] = True
            if proc is not None:
                proc._handle.Close()
                report["ROOT_original_closed"] = True

    rows = [json.loads(line) for line in bytes(captures["ROOT_stdout"].raw).splitlines()]
    need(len(rows) == 2, "ROOT_RAW_ROWS")
    final = rows[1]
    report["ROOT_final"] = final
    need(final["stage"] == "ROOT_FINAL" and report["root_exit"] == 0
         and all(final[key] for key in ("created", "ack", "terminal", "originals_closed", "launch_copies_closed"))
         and len(report["streams"]) == 4 and all(ref["EOF"] and ref["issue"] is None for ref in report["streams"].values())
         and all(not captures[key].raw for key in ("ROOT_stderr", "S_stderr"))
         and final["S_exited"] == report["S_terminal"]["exited"]
         and final["S_exit"] == report["S_terminal"]["exit"],
         "ORIGINALS_OR_STREAM_FINAL")
    if case == "match":
        ready, result = [json.loads(line) for line in bytes(captures["S_stdout"].raw).splitlines()]
        report["S_ready"], report["S_receipt_result"] = ready, result
        need(final["resumed"] and not final["terminated"] and final["S_exit"] == 0
             and ready["pid"] == report["S_birth"]["pid"] and ready["created"] == report["S_birth"]["created"]
             and ready["root_pid"] == root_birth["pid"] and ready["root_created"] == root_birth["created"]
             and ready["manifest"] == control["manifest_sha256"] and ready["joint"] == control["joint_proof_sha256"]
             and result["accepted"] and result["same_live_root_handle"] and result["query_handle_closed"]
             and result["receipt_pipe_closed"] and result["receipt_sha"] == report["receipt"]["sha256"]
             and result["receipt_bytes"] == report["receipt"]["bytes"],
             "S_RECEIPT_OR_TERMINAL")
    else:
        need(not final["resumed"] and final["terminated"] and final["S_exit"] == 86 and not captures["S_stdout"].raw
             and report["receipt_writes"] == 0,
             "FIRST_FAILURE_MUST_STAY_SUSPENDED")
    report["state"] = "PASS_COMPONENT"


def main():
    need(not c.WinDLL("shell32").IsUserAnAdmin(), "ORDINARY_TOOL_SESSION_REQUIRED")
    with FRAME.open("rb", buffering=0) as stream:
        template = stream.read(739)
    need(len(template) == 738 and sha(template) == FRAME_SHA, "CONTROL_FRAME_BYTES")
    with ExitStack() as held:
        handle = _winapi.CreateFile(str(IMAGE), 0x80000000, 1, 0, 3, 0x00200000, 0)
        binary = held.enter_context(os.fdopen(msvcrt.open_osfhandle(handle, os.O_RDONLY | os.O_BINARY), "rb", buffering=0))
        image = binary.read(1024 * 1024 + 1)
        need(len(image) <= 1024 * 1024 and sha(image) == EXE_SHA, "EXACT_CONTROL_EXECUTABLE")
        scope = {"schema": "g2-ordinary-pre-resume-receipt-controls/1", "formal_native_starts": 0,
                 "cases": ["match", "first_refusal"], "max_ordinary_ROOT_starts": 2,
                 "max_ordinary_S_creates": 2, "retries": 0, "protected_writes": 0, "image_sha256": EXE_SHA}
        slot = json_new(HERE / "attempt.slot.json", scope)
        report = {**scope, "slot": slot, "results": {}, "state": "UNKNOWN_NO_RETRY"}
        try:
            control = json.loads(template)
            for case in scope["cases"]:
                result = report["results"][case] = {}
                run(case, control, result)
            report["state"] = "PASS_ORDINARY_PRE_RESUME_RECEIPT_AND_FIRST_REFUSAL"
        except Exception as error:
            report["issue"] = {"type": type(error).__name__, "text": str(error)[:512]}
        finally:
            json_new(HERE / "fixture.actual.json", report)
        print(report["state"])
        return 0 if report["state"].startswith("PASS_") else 2


if __name__ == "__main__":
    raise SystemExit(main())
