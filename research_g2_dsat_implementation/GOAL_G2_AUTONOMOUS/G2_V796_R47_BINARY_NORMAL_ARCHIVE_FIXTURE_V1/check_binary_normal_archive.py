"""One ordinary CP312 writer and a real independent cold read, with synthetic lane bytes."""

import _winapi
import ast
import ctypes
from ctypes import wintypes
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from time import monotonic
from types import SimpleNamespace as Box


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RUN = HERE / "fixture_output"
WITNESS = RUN / "SUPERVISOR_WITNESS.jsonl"
RUNTIME = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R47_PY312_SOURCE_ONLY_V1\python.exe")
PINS = {
    "writer": ("G2_V792_R47_SUCCESS_WITNESS_IDENTITY_V1/run_dsat_poison28_supervisor_r792.py", 101857,
               "08576ae9a63b1135e95d23506afd4346d3560eae51aaafe0718eccde71c0405b"),
    "reader": ("G2_V793_R47_EXTERNAL_NORMAL_ARCHIVE_V1/archive_receipt.py", 14029,
               "ba9c078eefd90d8790b67e8c11ee095feaf2db51e313f7e5bf1c6a3b8dee630d"),
    "process": ("G2_V764_R47_SOURCE_ONLY_RUNTIME_CHECK_V1/run_once.py", 5945,
                "177440e6ecb3f2b4209f0ceb7c7b35aad3d958f335271964048335b47bdfbfe8"),
}
PAYLOAD = {"stdout": b"R47:\x00\xff\n", "stderr": b"\xe6\x94\xb6\xe5\xb0\xbe\n"}
POLICY = sha256(b"V796 ordinary fixture policy only").hexdigest()


def need(ok, issue):
    if not ok:
        raise ValueError(issue)


def read_exact(path, size, check):
    with path.open("rb", buffering=0) as stream:
        raw = stream.read(size + 1)
    need(len(raw) == size and sha256(raw).hexdigest() == check, "V796_PIN:" + path.name)
    return raw


def definitions(name):
    leaf, size, digest = PINS[name]
    path = ROOT / leaf
    body = read_exact(path, size, digest)
    namespace = {"__name__": "_v794_component_" + name, "__file__": str(path)}
    exec(compile(body, str(path), "exec", dont_inherit=True), namespace)
    return body, namespace


def record(path, raw):
    with path.open("xb", buffering=0) as out:
        need(out.write(raw) == len(raw), "V796_ARCHIVE_SHORT")
        os.fsync(out.fileno())
    return {"path": str(path), "bytes": len(raw), "sha256": sha256(raw).hexdigest()}


def document(path, value):
    return record(path, (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))


class PipeAPI:
    def __init__(self):
        self.kernel = ctypes.WinDLL(r"C:\Windows\System32\kernel32.dll", use_last_error=True)
        h, d, p = wintypes.HANDLE, wintypes.DWORD, ctypes.c_void_p
        signatures = {"CreatePipe": [p, p, p, d], "SetHandleInformation": [h, d, d],
                      "PeekNamedPipe": [h, p, d, p, p, p], "ReadFile": [h, p, d, p, p]}
        for name, signature in signatures.items():
            fn = getattr(self.kernel, name)
            fn.argtypes, fn.restype = signature, wintypes.BOOL
        self.calls = {}

    def call(self, name, *args):
        self.calls[name] = self.calls.get(name, 0) + 1
        ok = getattr(self.kernel, name)(*args)
        return bool(ok), ctypes.get_last_error() if not ok else 0

    def check(self, name, *args):
        ok, error = self.call(name, *args)
        if not ok:
            raise ctypes.WinError(error)
        return True

    def handle(self, name, path, access, share, security, disposition, flags, parent):
        need(name == "CreateFileW" and path == "NUL" and not parent, "V796_NULL_SCOPE")
        return _winapi.CreateFile(path, access, share, 0, disposition, flags, 0)

    def close(self, value):
        self.calls["CloseHandle"] = self.calls.get("CloseHandle", 0) + 1
        _winapi.CloseHandle(value)


def fixture_child():
    need(Path(sys.executable) == RUNTIME and sys.version_info[:3] == (3, 12, 14) and sys.flags.isolated and
         sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode, "V796_FIXED_RUNTIME")
    need(sys.stdin.buffer.read(1) == b"X" and sys.stdin.buffer.read(1) == b"", "V796_ORIGINAL_RELEASE")
    source, module = definitions("writer")
    _, proc = definitions("process")
    birth = proc["native_stamp"](_winapi.GetCurrentProcess())
    started = monotonic()

    def admit(seconds=115, cleanup=False):
        need(monotonic() - started < min(seconds, 8), "V796_FIXTURE_DEADLINE")

    io = module["ExplicitIO"]()
    api = PipeAPI()
    policy = {"_explicit_io": io, "_policy_sha256": POLICY, "output_root": str(RUN),
              "observer": {"pipe_buffer_bytes": 4096, "max_drain_chunks": 20, "pipe_chunk_bytes": 2},
              "evidence": {"stdout_raw_bytes": 64, "stderr_raw_bytes": 64, "max_record_bytes": 8192,
                           "witness_bytes": 131072, "failure_reserve_bytes": 16384}}
    output = module["OutputController"](api, Box(admit=admit, elapsed=lambda: monotonic()-started), policy)
    try:
        output.open()
        output.append("ADMITTED", {"PRE_QPC_COST": {"scope": "V796_ORDINARY_COMPONENT_ONLY"}})
        for lane, raw in PAYLOAD.items():
            need(_winapi.WriteFile(output.handles[lane+"_write"], raw) == (len(raw), 0), "V796_COMPONENT_LANE_WRITE")
        output.release_child_ends()
        output.drain(Box(resumed=False, exited=True))
        need(all(output.eof.values()) and output.raw_counts == {key: len(raw) for key, raw in PAYLOAD.items()},
             "V796_COMPONENT_LANE_EOF")
        output.close_pipes()
        event = {"state": "ALL_EIGHT_T20_PHASE_FILES_READ_BACK", "fixture_model_only": True}
        output.append("T20_PHASE_READBACK", event)
        receipt = {"policy_digest": POLICY, "supervisor_pid": birth["pid"], "supervisor_creation_time": birth["created"],
                   "child_exit_code": 0, "termination_confirmed": True, "termination_requested": False,
                   "exit_status": "EXITED", "primary_error": None, "cleanup_errors": [],
                   "owned_api_cleanup_status": "CLEANUP_CONFIRMED", "T20_readback": event["state"],
                   "stdio_eof_confirmed": dict(output.eof), "fixture_inner_terminal_model_only": True,
                   "owned_handle_cleanup": {"job_closed": True, "process_close_confirmed": True,
                                            "thread_close_confirmed": True, "remaining_pipe_handles": [],
                                            "t20_reader": {"close_returns": 9, "pending": None}},
                   "output_bytes": {"charged_before_receipt": output.charged, "confirmed_before_receipt": output.confirmed,
                                    "child_stdio_raw": output.raw_counts}}
        # Reuse the exact witness fields of the current supervisor's final receipt.
        tree = ast.parse(source)
        main, = (node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "supervise")
        field, = (value for node in ast.walk(main) if isinstance(node, ast.Assign) and isinstance(node.value, ast.Dict)
                  and any(ast.unparse(target) == "receipt['accounting']" for target in node.targets)
                  for key, value in zip(node.value.keys, node.value.values, strict=True)
                  if isinstance(key, ast.Constant) and key.value == "witness_file")
        identity_fields = eval(compile(ast.Expression(field), "<r792-witness-file>", "eval"), {"output": output})
        receipt["accounting"] = {"run_id": POLICY, "receipt_id": POLICY + "/FINAL_RECEIPT/" + str(output.sequence+1),
                                 "witness_file": identity_fields, "raw_prefixes": output.prefix_snapshot(),
                                 "witness_prefix_before_receipt": {k: output.witness_prefix[k] for k in ("sequence", "bytes", "sha256")}}
        output.append("FINAL_RECEIPT", receipt, final=True)
    finally:
        output.close_pipes()
        output.close_file()
    need(output.file_close_returned and not output.handles and not output.close_errors, "V796_COMPONENT_CLOSE_UNKNOWN")
    document(HERE / "fixture.writer.actual.json", {"writer_sha256": sha256(source).hexdigest(), "original": birth,
             "system_pipe_calls": api.calls, "writer_io": io.snapshot(), "both_component_EOF": dict(output.eof),
             "witness_close_returned": True, "formal_starts": 0})


def bounded_lane(stream, cap):
    raw = stream.read(cap + 1)
    eof = len(raw) <= cap and stream.read(1) == b""
    return raw, eof


def fixture_parent():
    from concurrent.futures import ThreadPoolExecutor

    preflight_path = Path('D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_V795_R47_REPAIRED_IMPORT_PREFLIGHT_V1\\probe.actual.json')
    preflight = json.loads(read_exact(preflight_path, 776, 'ba1d33d12049b3ba2371198bf1b937b296ca2440c5e2d6042b61b3d32ad12af6'))
    need(preflight["outcome"]["state"] == "PASS_REPAIRED_CP312_IMPORT_ONLY" and
         preflight["outcome"]["writer_sha256"] == PINS["writer"][2] and
         preflight["outcome"]["reader_sha256"] == PINS["reader"][2], "V796_EXACT_IMPORT_PREFLIGHT_REQUIRED")

    intent = HERE / "fixture.execution.intent.json"
    need(not intent.exists() and not RUN.exists(), "V796_FIXTURE_ALREADY_ATTEMPTED")
    _, kit = definitions("process")
    _, archive = definitions("reader")
    with kit["hold_read"](RUNTIME) as exe, kit["hold_read"](RUNTIME.with_name("python312._pth")) as profile:
        binary, pth = exe.read(107313), profile.read(12)
        need(len(binary) == 107312 and sha256(binary).hexdigest() == kit["EXE_SHA"] and len(pth) == 11 and
             sha256(pth).hexdigest() == kit["PROFILE_SHA"], "V796_RUNTIME_PIN")
        slot = document(intent, {"scope": "ONE_ORDINARY_COMPONENT", "fixture_starts_max": 1,
                                 "automatic_retries": 0, "formal_starts": 0, "writer_sha256": PINS["writer"][2]})
        args = [str(RUNTIME), "-I", "-S", "-B", "-u", "-X", "utf8", str(Path(__file__).resolve()), "--child"]
        proc = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                cwd=HERE, close_fds=True, creationflags=subprocess.DETACHED_PROCESS,
                                env={"SystemRoot": r"C:\Windows", "WINDIR": r"C:\Windows"})
        handle = int(proc._handle)
        birth, image = kit["native_stamp"](handle), kit["native_image"](handle)
        with ThreadPoolExecutor(max_workers=2) as readers:
            out = readers.submit(bounded_lane, proc.stdout, 1024)
            err = readers.submit(bounded_lane, proc.stderr, 8192)
            release_returned = False
            try:
                if birth["exited"] == "0" and birth["pid"] == proc.pid and image == RUNTIME:
                    release_returned = proc.stdin.write(b"X") == 1
                    proc.stdin.flush()
            except BrokenPipeError:
                release_returned = False
            finally:
                proc.stdin.close()
            timed_out = False
            while True:
                try:
                    code = proc.wait(12)
                    break
                except subprocess.TimeoutExpired:
                    if not timed_out:
                        document(HERE / "fixture.wait_overrun.json", {"state": "LIVE_ORIGINAL_RETAINED", "birth": birth})
                    timed_out = True
            terminal = kit["native_stamp"](handle)
            proc._handle.Close()
            try:
                (stdout, stdout_eof), (stderr, stderr_eof) = out.result(5), err.result(5)
            except (OSError, ValueError, TimeoutError) as error:
                document(HERE / "fixture.unknown.actual.json", {"state": "UNKNOWN_NO_RETRY", "birth": birth,
                         "terminal": terminal, "exit_code": code, "issue": str(error)[:256]})
                raise
            finally:
                proc.stdout.close()
                proc.stderr.close()
    observation = {"birth": birth, "terminal": terminal, "image": str(image), "exit_code": code,
                   "same_original_handle": True, "original_close_returned": True,
                   "stdout_EOF": stdout_eof, "stderr_EOF": stderr_eof, "release_returned": release_returned,
                   "supervisor_source_sha256": PINS["writer"][2], "fixture_deadline_overrun": timed_out,
                   "stdout": record(HERE / "fixture.stdout.raw", stdout), "stderr": record(HERE / "fixture.stderr.raw", stderr),
                   "intent": slot}
    document(HERE / "fixture.terminal.actual.json", observation)
    need(not timed_out and release_returned and image == RUNTIME and code == 0, "V796_FIXTURE_TERMINAL_INCOMPLETE")
    verified = archive["verify_success"](observation, stdout, stderr, policy_sha256=POLICY,
        supervisor_sha256=PINS["writer"][2], witness_path=WITNESS, witness_cap=131072, record_cap=8192,
        stderr_cap=8192, child_stream_caps={"stdout": 64, "stderr": 64}, hold_read=kit["hold_read"])
    need(all(verified["child_raw_streams"][lane]["sha256"] == sha256(raw).hexdigest() for lane, raw in PAYLOAD.items()),
         "V796_RECONSTRUCTED_COMPONENT_RAW")
    document(HERE / "joined.actual.json", {"state": "PASS_ORDINARY_NORMAL_ARCHIVE_COMPONENT_ONLY", "outer": observation,
            "verified": verified, "fixture_starts": 1, "formal_starts": 0, "inner_result_fields_modeled": True,
            "protected_writes": 0, "automatic_retries": 0})
    print("PASS_ORDINARY_NORMAL_ARCHIVE_COMPONENT_ONLY")


if __name__ == "__main__":
    if sys.argv[1:] == ["--child"]:
        fixture_child()
    else:
        need(sys.argv[1:] == [], "V796_ARGUMENTS")
        fixture_parent()
