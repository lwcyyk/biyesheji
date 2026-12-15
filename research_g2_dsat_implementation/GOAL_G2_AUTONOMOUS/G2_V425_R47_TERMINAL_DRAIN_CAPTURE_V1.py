"""Validate only the terminal drain helper against one real owned child."""

import ast
import base64
import ctypes as c
from ctypes import wintypes as w
import hashlib
import json
import msvcrt
import os
from pathlib import Path
import subprocess
import sys
import time
import types

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "G2_V425_R47_TERMINAL_DRAIN_V1"
CANDIDATE = OUT / "run_dsat_poison28_supervisor_r51_terminal_drain.py"
EXPECTED_SHA = "20f4069ac806570276c281195ffff633fc7820a6b4de387443ccca686c0aacb0"
PYTHON = Path(r"C:\Program Files\Python314\python.exe")
PYTHON_SHA = "467014615a5255aca450ae88100dd2caf887da87657f00e3c2171ec44a685aec"
PAYLOAD = {"stdout": b"terminal-tail-stdout\r\n", "stderr": b"terminal-tail-stderr\r\n"}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def seal(path, value):
    raw = value if isinstance(value, bytes) else (json.dumps(value, indent=2) + "\n").encode()
    assert len(raw) <= 16384
    with path.open("xb", buffering=0) as f:
        assert f.write(raw) == len(raw)
        os.fsync(f.fileno())


def bind():
    data = CANDIDATE.read_bytes()
    assert sha(data) == EXPECTED_SHA
    eligible = {"AdmissionError", "require", "canonical", "OutputController"}
    tree = ast.parse(data)
    nodes = [node for node in tree.body if getattr(node, "name", None) in eligible]
    assert {node.name for node in nodes} == eligible
    env = {"ctypes": c, "DWORD": w.DWORD, "hashlib": hashlib, "json": json,
           "base64": base64, "os": os, "WORK_SECONDS": 90, "READ_SECONDS": 115, "HARD_SECONDS": 120}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(CANDIDATE), "exec"), env)
    return env


class Clock:
    def __init__(self, value):
        self.value = value

    def elapsed(self, cleanup=False):
        return self.value

    def admit(self, seconds=115, cleanup=False):
        assert self.value < seconds, "MODEL_SCOPE_EXPIRED"


class FileCalls:
    def __init__(self):
        self.calls = {}
        self.persisted_serialized = self.uncertain_serialized = 0
        self.read_bytes = self.write_bytes = 0

    def call(self, label, operation, function, *args, requested=0, direction=None, result_bytes=None):
        self.calls[label] = self.calls.get(label, 0) + 1
        if direction == "read":
            self.read_bytes += requested
        if direction == "write":
            self.write_bytes += requested
        return function(*args)


def main():
    target = OUT / "fixture.actual.json"
    slot = OUT / "fixture.slot.json"
    assert not target.exists() and not slot.exists()
    assert sha(PYTHON.read_bytes()) == PYTHON_SHA
    env = bind()
    k = c.WinDLL("kernel32", use_last_error=True)
    k.PeekNamedPipe.argtypes = [w.HANDLE, w.LPVOID, w.DWORD, w.LPDWORD, w.LPDWORD, w.LPDWORD]
    k.PeekNamedPipe.restype = w.BOOL
    k.ReadFile.argtypes = [w.HANDLE, w.LPVOID, w.DWORD, w.LPDWORD, w.LPVOID]
    k.ReadFile.restype = w.BOOL
    k.WaitForSingleObject.argtypes, k.WaitForSingleObject.restype = [w.HANDLE, w.DWORD], w.DWORD
    k.GetExitCodeProcess.argtypes, k.GetExitCodeProcess.restype = [w.HANDLE, w.LPDWORD], w.BOOL
    k.GetProcessTimes.argtypes = [w.HANDLE] + [w.LPFILETIME] * 4
    k.GetProcessTimes.restype = w.BOOL

    class Api:
        def __init__(self):
            self.calls, self.positive_read = {}, []

        def call(self, name, *args):
            assert name == "PeekNamedPipe"
            self.calls[name] = self.calls.get(name, 0) + 1
            c.set_last_error(0)
            ret = k.PeekNamedPipe(*args)
            return bool(ret), c.get_last_error()

        def check(self, name, *args):
            assert name == "ReadFile"
            self.calls[name] = self.calls.get(name, 0) + 1
            self.positive_read.append(args[2])
            if not k.ReadFile(*args):
                raise c.WinError(c.get_last_error())

    def stamp(handle):
        values = [w.FILETIME() for _ in range(4)]
        assert k.GetProcessTimes(handle, *map(c.byref, values))
        return [str(v.dwLowDateTime + (v.dwHighDateTime << 32)) for v in values[:2]]

    def visible():
        bytes_seen = {}
        for label, pipe in pipes.items():
            size = w.DWORD()
            assert k.PeekNamedPipe(pipe, None, 0, None, c.byref(size), None)
            bytes_seen[label] = size.value
        return bytes_seen

    def controller():
        api, files, deadline = Api(), FileCalls(), Clock(110)
        policy = {"_explicit_io": files, "observer": {"max_drain_chunks": 2, "pipe_chunk_bytes": 64},
                  "evidence": {"stdout_raw_bytes": 64, "stderr_raw_bytes": 64, "max_record_bytes": 1024,
                               "witness_bytes": 4096, "failure_reserve_bytes": 512}}
        value = env["OutputController"](api, deadline, policy)
        value.handles = {name + "_read": handle for name, handle in pipes.items()}
        return value

    arm = ("import msvcrt,os\n"
           "msvcrt.setmode(1,os.O_BINARY);msvcrt.setmode(2,os.O_BINARY)\n"
           f"assert os.write(1,{PAYLOAD['stdout']!r})=={len(PAYLOAD['stdout'])}\n"
           f"assert os.write(2,{PAYLOAD['stderr']!r})=={len(PAYLOAD['stderr'])}\n"
           "assert os.read(0,1)==b'Q'\n")
    seal(slot, {"max_starts": 1, "formal_R47_starts": 0, "child_sha256": sha(arm.encode())})
    proc = subprocess.Popen([str(PYTHON), "-I", "-S", "-B", "-u", "-X", "utf8", "-c", arm],
                            cwd=OUT, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            creationflags=subprocess.CREATE_NO_WINDOW)
    original = proc._handle
    pipes = {tag: msvcrt.get_osfhandle(getattr(proc, tag).fileno()) for tag in PAYLOAD}
    output = {"state": "UNKNOWN_NO_RETRY", "original_pid": proc.pid, "child_starts": 1,
              "formal_R47_starts": 0, "baseline_loaded_as_module": False, "refusals": []}
    released = terminal = False
    try:
        initial = stamp(original)
        output["original_initial"] = initial
        target_lengths = {k: len(v) for k, v in PAYLOAD.items()}
        until = time.monotonic() + 4
        while time.monotonic() < until:
            if visible() == target_lengths:
                break
            time.sleep(.005)
        else:
            raise RuntimeError("FIXED_OUTPUT_NOT_READY")
        assert kernel.WaitForSingleObject(original, 0) == 258
        child = types.SimpleNamespace(process=int(original), resumed=True, exited=False)

        def refused(label, model):
            prior = visible()
            value = controller()
            if model == "after_cutoff":
                value.deadline.value = 115
            if model == "pending_prefix":
                value.raw_prefixes["stdout"]["pending"] = {"fixture_state_only": True}
            file = OUT / (label + ".empty_witness")
            with file.open("xb", buffering=0) as stream:
                value.stream = stream
                value.drain_terminal_once(child)
            later = visible()
            assert prior == later == target_lengths and not value.api.calls and not value.io.calls
            assert file.stat().st_size == 0
            output["refusals"].append({"case": label, "pipe_bytes_before_after": [prior, later],
                                      "peek_or_read_calls": 0, "witness_io_calls": 0})

        refused("original_still_running", "actual_child_state")
        assert proc.stdin.write(b"Q") == 1
        released = True
        proc.stdin.flush()
        proc.stdin.close()
        assert kernel.WaitForSingleObject(original, 8000) == 0
        terminal = True
        exit_code = w.DWORD()
        assert kernel.GetExitCodeProcess(original, c.byref(exit_code))
        end = stamp(original)
        assert end[0] == initial[0] and int(end[1]) > int(end[0]) and exit_code.value == 0
        output.update(original_terminal=end, exit=exit_code.value)
        child.exited = True
        refused("closed_read_window", "after_cutoff")
        refused("uncommitted_prefix", "pending_prefix")

        witness = OUT / "terminal.witness.jsonl"
        value = controller()
        with witness.open("xb", buffering=0) as stream:
            value.stream = stream
            value.drain_terminal_once(child)
        data = witness.read_bytes()
        records = [json.loads(line) for line in data.splitlines()]
        head = "0" * 64
        assert len(records) == 2
        for index, label in enumerate(("stdout", "stderr")):
            record = records[index]
            digest = record.pop("sha256")
            assert sha(env["canonical"](record)) == digest and record["previous_sha256"] == head
            assert record["seq"] == index + 1 and record["stage"] == "CHILD_" + label.upper()
            assert base64.b64decode(record["value"]["base64"], validate=True) == PAYLOAD[label]
            assert value.raw_prefixes[label]["persisted_bytes"] == len(PAYLOAD[label])
            assert value.raw_prefixes[label]["pending"] is None and value.eof[label]
            head = digest
        assert value.raw_counts == target_lengths
        assert value.api.positive_read == [len(PAYLOAD["stdout"]), len(PAYLOAD["stderr"])]
        output.update(state="PASS_SCOPED_REAL_TERMINAL_TAIL", eof=value.eof,
                      exact_payload_read=value.raw_counts, witness={"bytes": len(data), "sha256": sha(data)},
                      native_calls=value.api.calls, metered_file_calls=value.io.calls,
                      transactional_bytes_persisted=value.io.persisted_serialized)
    except Exception as error:
        output["issue"] = {"type": type(error).__name__, "message": str(error)[:512]}
        if not terminal:
            try:
                if not released and not proc.stdin.closed:
                    proc.stdin.write(b"Q")
                    proc.stdin.flush()
                if not proc.stdin.closed:
                    proc.stdin.close()
                terminal = kernel.WaitForSingleObject(original, 5000) == 0
                if terminal:
                    output["failure_original_terminal"] = stamp(original)
            except Exception as recovery_error:
                output["failure_close_issue"] = str(recovery_error)[:256]
    finally:
        if terminal:
            if not proc.stdin.closed:
                proc.stdin.close()
            proc.stdout.close()
            proc.stderr.close()
            original.Close()
            proc.returncode = output.get("exit", 2)
            output["original_and_read_end_closures_returned"] = True
        seal(target, output)
        if not terminal:
            while True:
                time.sleep(30)
    print(json.dumps({"state": output["state"], "refusals": len(output["refusals"]),
                      "eof": output.get("eof"), "reads": output.get("exact_payload_read")}))
    return 0 if output["state"] == "PASS_SCOPED_REAL_TERMINAL_TAIL" else 2


if __name__ == "__main__":
    assert len(sys.argv) == 1
    raise SystemExit(main())
