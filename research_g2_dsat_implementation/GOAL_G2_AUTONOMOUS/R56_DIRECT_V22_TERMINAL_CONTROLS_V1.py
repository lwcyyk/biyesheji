"""Exercise the staged terminal methods on bounded fixtures, without loading roles."""

import ast
import ctypes
from ctypes import wintypes
import hashlib
import json
import msvcrt
import os
from pathlib import Path
import subprocess
import sys
import time
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent
STAGED = ROOT / "R56_DIRECT_SOURCE_V22_TERMINAL_STAGING_V1"
RESULT = STAGED / "terminal_controls_actual.json"
SLOT = STAGED / "terminal_controls.slot"
STDOUT = b"fixed V22 stdout\r\n"
STDERR = b"fixed V22 stderr\r\n"
EXIT = 0xCC025505
PAIRS = (("stdout", "out"), ("stderr", "err"))


def need(value, code):
    if not value:
        raise RuntimeError(code)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def seal(path, data):
    with path.open("xb") as file:
        need(file.write(data) == len(data), "SHORT_SEAL")
        file.flush()
        os.fsync(file.fileno())


class FT(ctypes.Structure):
    _fields_ = [("low", wintypes.DWORD), ("high", wintypes.DWORD)]


class Ledger:
    def __init__(self, read_limit=65536):
        self.read_deadline = time.monotonic() + 10
        self.limits = {"raw_stream_bytes": 65536}
        self.read_limit, self.requested = read_limit, 0

    def take(self, kind, size):
        need(kind == "read_bytes" and self.requested + size <= self.read_limit, "READ_ACCOUNT")
        self.requested += size


class Observations:
    FT = FT

    def __init__(self):
        self.budget = Ledger()
        self.calls = []
        self.close_attempted = set()
        self.stream_eof, self.stream_requests = {}, {}
        self.handles = {42}


def extract():
    result = {"need": need, "require": need, "time": time, "ctypes": ctypes,
              "IO_STATE": {"read_bytes": 0}, "PRE_IO": {"read_bytes": 0}}
    record = json.loads((STAGED / "stage_actual.json").read_bytes())
    pins = {row["name"]: row for row in record["files"]}
    sources = {}
    for name in ("root_provider.py", "trusted_h.py", "targeted_validator.py"):
        raw = (STAGED / "fixture" / name).read_bytes()
        need(len(raw) == pins[name]["bytes"] and sha(raw) == pins[name]["sha256"], "SOURCE_PIN")
        sources[name] = ast.parse(raw)

    def load(name, members, cls=False):
        body = sources[name].body
        if cls:
            body = next(node.body for node in body if isinstance(node, ast.ClassDef) and node.name == "Native")
        chosen = [node for node in body if isinstance(node, ast.FunctionDef) and node.name in members]
        need(len(chosen) == len(members), "EXTRACTED_FUNCTIONS")
        exec(compile(ast.Module(body=chosen, type_ignores=[]), name, "exec"), result)

    load("root_provider.py", {"original_terminal", "final_tail"})
    load("trusted_h.py", {"observe_exit"})
    load("trusted_h.py", {"drain"}, cls=True)
    load("targeted_validator.py", {"observe_worker_exit"})
    return result


def expect_refusal(function, message):
    try:
        function()
    except RuntimeError as error:
        need(str(error) == message, "UNEXPECTED_ERROR:" + str(error))
        return
    raise RuntimeError("EXPECTED_REFUSAL")


def logic_controls(code):
    frame = {"pid": 400, "creation_ticks": 20}
    proof = []

    class Model(Observations):
        def good(self, name, handle, *args, cleanup=False):
            self.calls.append((name, handle, cleanup))
            if name == "GetProcessId":
                return 400
            if name == "GetProcessTimes":
                args[0]._obj.low = 20
                args[1]._obj.low = 30
            else:
                args[0]._obj.value = 7
            return 1

        def drain(self, handle, data, cleanup=False):
            self.calls.append(("drain", handle, cleanup))
            if handle == 10:
                data.extend(b"prefix")
                raise RuntimeError("FIRST_STREAM_READ")
            data.extend(b"other")
            self.stream_eof[handle] = True
            return False

    native = Model()
    state = {"process": 42, "terminal_signaled": True}
    terminal = code["original_terminal"]
    need(terminal(native, state, frame, cleanup=True) == 7, "EXIT")
    native_calls = list(native.calls)
    need(terminal(native, state, frame, cleanup=True) == 7 and native.calls == native_calls, "DUPLICATE")
    need(len(native_calls) == 3 and native.budget.requested == 40, "TERMINAL_TARIFF")
    proof.append("original terminal and no second query")

    native = Model()
    state = {"process": 42, "terminal_signaled": True}
    expect_refusal(lambda: terminal(native, state, {**frame, "creation_ticks": 21}), "ORIGINAL_TERMINAL_UNKNOWN")
    need(len(native.calls) == 3 and not state["terminal"]["birth_match"], "BAD_BIRTH")
    expect_refusal(lambda: terminal(native, state, frame), "PRIOR_TERMINAL_UNKNOWN")
    need(len(native.calls) == 3, "FORBIDDEN_RETRY")
    proof.append("mismatched birth remains unknown")

    native = Model()
    native.policy = {"_successor_helper": SimpleNamespace(original_terminal=terminal)}
    state = {"process": 42, "terminal_signaled": True, "child": frame}
    code["observe_worker_exit"](native, state, cleanup=True)
    need(state["exit_confirmed"] and state["exit_code"] == 7 and native.budget.requested == 0
         and code["PRE_IO"]["read_bytes"] == 40, "LAUNCHER_TERMINAL_ACCOUNT")
    proof.append("launcher charges its own read account and records termination")

    native = Model()
    native.budget = Ledger(39)
    expect_refusal(lambda: terminal(native, {"process": 42, "terminal_signaled": True}, frame), "READ_ACCOUNT")
    need(not native.calls, "OVER_BUDGET_API_ISSUED")
    expect_refusal(lambda: terminal(native, {"process": 42}, frame), "TERMINAL_SIGNAL_REQUIRED")
    native.close_attempted.add(42)
    expect_refusal(lambda: terminal(native, {"process": 42, "terminal_signaled": True}, frame),
                   "ORIGINAL_TERMINAL_HANDLE_REQUIRED")
    need(not native.calls, "UNQUALIFIED_TERMINAL_API_ISSUED")
    proof.append("budget, signal and ownership refusal precede native calls")

    native = Model()
    state = {"out": 10, "err": 11, "process": 42}
    buffers = {name: bytearray() for name, _ in PAIRS}
    tail = code["final_tail"]
    expect_refusal(lambda: tail(native, state, buffers, PAIRS), "TAIL_EOF_UNKNOWN")
    need(state["tail_streams"] == {"stdout": "READ_FAILED", "stderr": "EOF"}, "STREAM_ATTRIBUTION")
    need(buffers == {"stdout": b"prefix", "stderr": b"other"} and len(native.calls) == 2, "LOST_PREFIX")
    expect_refusal(lambda: tail(native, state, buffers, PAIRS), "PRIOR_TAIL_UNKNOWN")
    need(len(native.calls) == 2, "TAIL_RETRY")
    proof.append("first stream failure preserves both prefixes and second EOF")

    native = Model()
    native.budget.read_deadline = time.monotonic() - 1
    expect_refusal(lambda: tail(native, {"out": 10, "err": 11}, buffers, PAIRS), "TAIL_EOF_UNKNOWN")
    need(not native.calls, "EXPIRED_READ_DISPATCH")
    need(not native.stream_eof, "FALSE_EOF")
    proof.append("expired deadline prevents both reads")

    native = Model()
    state = {"process": 42, "err": 11}
    expect_refusal(lambda: tail(native, state, buffers, PAIRS), "TAIL_EOF_UNKNOWN")
    need(state["tail_streams"] == {"stdout": "MISSING", "stderr": "EOF"}, "MISSING_STREAM")
    proof.append("missing reader of a created process remains incomplete")
    return proof


def live_control(code):
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    H, D, P, B = wintypes.HANDLE, wintypes.DWORD, ctypes.c_void_p, wintypes.BOOL
    functions = {
        "GetProcessId": (D, [H]), "GetProcessTimes": (B, [H, P, P, P, P]),
        "GetExitCodeProcess": (B, [H, P]), "WaitForSingleObject": (D, [H, D]),
        "PeekNamedPipe": (B, [H, P, D, P, P, P]), "ReadFile": (B, [H, P, D, P, P]),
        "TerminateProcess": (B, [H, D]),
    }
    for name, (result, args) in functions.items():
        function = getattr(kernel, name)
        function.restype, function.argtypes = result, args

    class Real(Observations):
        drain = code["drain"]

        def call(self, name, handle, *args, cleanup=False):
            need(len(self.calls) < 256, "CONTROL_API_LIMIT")
            ctypes.set_last_error(0)
            event = [name, cleanup, None, None]
            self.calls.append(event)
            result = getattr(kernel, name)(handle, *args)
            event[2:] = [result, ctypes.get_last_error()]
            return result, event[3]

        def good(self, name, handle, *args, cleanup=False):
            result, error = self.call(name, handle, *args, cleanup=cleanup)
            need(result, f"{name}_{error}")
            return result

    native = Real()
    child = ("import os,msvcrt\n"
             "msvcrt.setmode(1,os.O_BINARY)\nmsvcrt.setmode(2,os.O_BINARY)\n"
             f"assert os.write(1,{STDOUT!r})=={len(STDOUT)}\n"
             f"assert os.write(2,{STDERR!r})=={len(STDERR)}\n"
             "os.read(0,1)\n")
    seal(SLOT, b"ONE_FIXED_CHILD_EXPLICIT_ORIGINAL_HANDLE_NO_RETRY\n")
    start = time.monotonic_ns()
    process = subprocess.Popen(
        [sys.executable, "-I", "-S", "-B", "-u", "-c", child],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        creationflags=subprocess.CREATE_NO_WINDOW, bufsize=0,
    )
    handle = int(process._handle)
    native.handles = {handle}
    streams = {name: bytearray() for name, _ in PAIRS}
    state = {"process": handle, "out": msvcrt.get_osfhandle(process.stdout.fileno()),
             "err": msvcrt.get_osfhandle(process.stderr.fileno())}
    issue = None
    stop_requested = False
    try:
        times = [FT() for _ in range(4)]
        native.good("GetProcessTimes", handle, *(ctypes.byref(value) for value in times))
        born = times[0].low + (times[0].high << 32)
        state["launcher_identity"] = {"pid": process.pid, "creation_ticks": born}
        need(born > 0 and native.call("WaitForSingleObject", handle, 0)[0] == 258, "INITIAL_LIVE")
        for _ in range(40):
            available = [D(), D()]
            for key, count in zip(("out", "err"), available):
                native.good("PeekNamedPipe", state[key], None, 0, None, ctypes.byref(count), None)
            if [value.value for value in available] == [len(STDOUT), len(STDERR)]:
                break
            time.sleep(0.05)
        else:
            raise RuntimeError("READY_TIMEOUT")
        stop_requested = True
        native.good("TerminateProcess", handle, EXIT, cleanup=True)
        need(native.call("WaitForSingleObject", handle, 2000, cleanup=True)[0] == 0, "TERMINAL_WAIT")
        code["observe_exit"](native, state, cleanup=True, signaled=True,
                             terminal_reader=code["original_terminal"])
        code["final_tail"](native, state, streams, PAIRS)
        need(state["launcher_exit"] == EXIT and state["streams_complete"], "STOP_OR_EOF")
        need(streams == {"stdout": STDOUT, "stderr": STDERR}, "RAW_MISMATCH")
    except Exception as error:
        issue = str(error)[:128]
        if not stop_requested:
            native.call("TerminateProcess", handle, EXIT, cleanup=True)
        settled = native.call("WaitForSingleObject", handle, 2000, cleanup=True)[0] == 0
        if not settled:
            seal(RESULT, (json.dumps({"state": "UNKNOWN_CUSTODY_RETAINED", "pid": process.pid,
                                     "issue": issue, "calls": native.calls}) + "\n").encode())
            while True:
                time.sleep(30)
    for name, stream in streams.items():
        seal(STAGED / ("terminal_controls." + name + ".raw"), bytes(stream))
    terminal_before_close = state.get("terminal")
    process.stdin.close()
    process.stdout.close()
    process.stderr.close()
    process._handle.Close()
    process.returncode = terminal_before_close["exit"] if terminal_before_close else 2
    return {"state": "PASS_SCOPED" if issue is None else "UNKNOWN_NO_RETRY",
            "issue": issue, "creation_calls": 1, "original_terminal": terminal_before_close,
            "stream_status": state.get("tail_streams"), "same_handle_released": True,
            "terminal_and_tail_read_requests": native.budget.requested,
            "native_calls": native.calls, "elapsed_ns": time.monotonic_ns() - start,
            "raw_sha256": {name: sha(value) for name, value in streams.items()},
            "source_scope": "local Python test runtime, four AST-extracted staged functions"}


if __name__ == "__main__":
    need(not RESULT.exists() and not SLOT.exists(), "ATTEMPT_ALREADY_CLAIMED")
    extracted = extract()
    logic = logic_controls(extracted)
    actual = live_control(extracted)
    evidence = {"state": actual["state"], "logic_controls": logic, "live": actual,
                "formal_runs": 0, "V3_replays": 0}
    seal(RESULT, (json.dumps(evidence, indent=2) + "\n").encode())
    print(json.dumps({"state": actual["state"], "logic_controls": len(logic),
                      "actual_child_starts": actual["creation_calls"],
                      "terminal": actual["original_terminal"], "streams": actual["stream_status"]}))
    sys.exit(0 if actual["state"] == "PASS_SCOPED" else 2)
