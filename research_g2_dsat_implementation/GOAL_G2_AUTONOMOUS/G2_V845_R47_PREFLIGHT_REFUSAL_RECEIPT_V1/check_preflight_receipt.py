"""Observe one ordinary preflight refusal with the V842 original-process collector."""

import ctypes
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from time import monotonic_ns

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RUNTIME = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R47_PY312_SOURCE_ONLY_V1\python.exe")
POLICY = ROOT.parent / "2026-12-08_r836" / "supervisor.policy.unapproved.json"
POLICY_PIN = (4422, "fb4076d9d8fcd6f201930e124d521433d2fec7ecb16d4ccbcdf97415fe7d7a72")
WRITER = HERE / "run_dsat_poison28_supervisor_r845.py"
WRITER_PIN = (109933, "b154a69b7d104f9c2e216106ac5ea5e26f038a39342882c87b3bf548b2c95931")
COLLECTOR = ROOT / "G2_V842_R47_LOCAL_ARCHIVE_PATH_CORRECTION_V1" / "check_committed_close.py"
COLLECTOR_PIN = (12786, "d4fb62a5af7226da1679c95b15cdfee6217adde755920328f0e3a784a7e98283")


def need(ok, issue):
    if not ok:
        raise ValueError(issue)


def read_pinned(stream, pin):
    width, digest = pin
    body = stream.read(width + 1)
    need(len(body) == width and sha256(body).hexdigest() == digest, "V845_PINNED_SOURCE")
    return body


def definitions(path, body):
    namespace = {"__name__": "_v845_definitions", "__file__": str(path)}
    exec(compile(body, str(path), "exec"), namespace)
    return namespace


def clock_value(dll, name):
    value = ctypes.c_int64()
    method = getattr(dll, name)
    method.argtypes, method.restype = [ctypes.POINTER(ctypes.c_int64)], ctypes.c_int
    need(method(ctypes.byref(value)) and value.value > 0, "V845_OUTER_QPC")
    return value.value


def child(kit, start, frequency):
    need(sys.stdin.buffer.read(1) == b"X" and sys.stdin.buffer.read(1) == b"", "V845_RELEASE")
    with kit["hold_read"](WRITER) as stream:
        writer = definitions(WRITER, read_pinned(stream, WRITER_PIN))
        return writer["main"](["--policy", str(POLICY), "--outer-qpc-start", start,
                               "--outer-qpc-frequency", frequency])


def parent(collector, prior, helpers, kit, source_digest):
    intent_path = HERE / "fixture.execution.intent.json"
    need(not intent_path.exists(), "V845_ALREADY_ATTEMPTED")
    dll = ctypes.WinDLL("kernel32.dll", use_last_error=True, winmode=0x00000800)
    frequency = clock_value(dll, "QueryPerformanceFrequency")
    with (kit["hold_read"](RUNTIME) as interpreter, kit["hold_read"](RUNTIME.with_name("python312._pth")) as profile,
          kit["hold_read"](POLICY) as policy, kit["hold_read"](WRITER) as writer,
          kit["hold_read"](Path(__file__).resolve()) as fixture):
        read_pinned(interpreter, (107312, kit["EXE_SHA"]))
        read_pinned(profile, (11, kit["PROFILE_SHA"]))
        read_pinned(writer, WRITER_PIN)
        fields = json.loads(read_pinned(policy, POLICY_PIN))["resources"]
        need(len(fields) == 8 and all(row["approved_maximum"] is None for row in fields), "V845_UNAPPROVED_ONLY")
        body = fixture.read(16385)
        need(len(body) <= 16384 and sha256(body).hexdigest() == source_digest, "V845_FIXTURE_SOURCE")
        intent = helpers["document"](intent_path, {"fixture_sha256": source_digest, "fixture_bytes": len(body),
                    "writer_sha256": WRITER_PIN[1], "unapproved_policy_sha256": POLICY_PIN[1],
                    "ordinary_starts_max": 1, "formal_starts": 0, "automatic_retries": 0})
        wall_deadline = monotonic_ns() + 12_000_000_000
        start = clock_value(dll, "QueryPerformanceCounter")
        proc = subprocess.Popen([str(RUNTIME), "-I", "-S", "-B", "-u", "-X", "utf8", str(Path(__file__).resolve()),
                                 "--child", str(start), str(frequency)], cwd=HERE,
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                bufsize=0, close_fds=True, creationflags=subprocess.CREATE_NO_WINDOW)
        raw, terminal = collector["collect_original"](prior, helpers, kit, proc, wall_deadline)
    observed = clock_value(dll, "QueryPerformanceCounter")
    terminal_ref = helpers["document"](HERE / "fixture.terminal.actual.json", {**terminal, "intent": intent})
    need(terminal["exit_code"] == 1 and terminal["same_original_handle"] and terminal["original_close_returned"]
         and terminal["stdout_EOF"] and terminal["stderr_EOF"] and raw["stderr"] == b"", "V845_ORIGINAL_REFUSAL")
    need(len(raw["stdout"]) <= 1024 and raw["stdout"].count(b"\n") == 1, "V845_REFUSAL_FRAME")
    frame = json.loads(raw["stdout"])
    expected_io = {"attempts": 40, "read_requested": 4424, "read_returned": 4422,
                   "files_opened": 1, "refusals": 0, "close_returns": 1}
    need(frame["schema"] == "r47-preflight-refusal/1" and frame["state"] == "REFUSED_BEFORE_SUPERVISION"
         and frame["issue"] == "RESOURCE_LIMIT_NOT_APPROVED" and frame["pid"] == terminal["birth"]["pid"]
         and frame["outer_start"] == str(start) and frame["frequency_hz"] == str(frequency)
         and start <= int(frame["preflight_begin"]) <= observed and frame["explicit_io"] == expected_io
         and frame["clock_calls"] == {"QueryPerformanceFrequency": 1, "QueryPerformanceCounter": 40},
         "V845_REFUSAL_BINDING")
    helpers["document"](HERE / "joined.actual.json", {
        "state": "PASS_ORDINARY_EXTERNAL_PREFLIGHT_REFUSAL", "terminal": terminal_ref,
        "refusal": frame, "start_qpc": str(start), "observed_after_archive_qpc": str(observed),
        "frequency_hz": str(frequency), "remaining_ordinary": 0, "ordinary_starts": 1,
        "G2_role_starts": 0, "formal_starts": 0, "automatic_retries": 0})
    print("PASS_ORDINARY_EXTERNAL_PREFLIGHT_REFUSAL")


if __name__ == "__main__":
    with COLLECTOR.open("rb", buffering=0) as stream:
        collector = definitions(COLLECTOR, read_pinned(stream, COLLECTOR_PIN))
    collector["check_runtime"]()
    prior = collector["load_previous"]()
    helpers = collector["pinned_definitions"](prior, "helpers", collector["open_read"])
    _, kit = helpers["definitions"]("process")
    if len(sys.argv) == 4 and sys.argv[1] == "--child":
        raise SystemExit(child(kit, sys.argv[2], sys.argv[3]))
    need(len(sys.argv) == 3 and sys.argv[1] == "--one-ordinary-fixture", "V845_ARGUMENTS")
    collector["HERE"] = HERE
    need(collector["collect_original"].__globals__["HERE"] == HERE, "V845_ARCHIVE_DIRECTORY")
    parent(collector, prior, helpers, kit, sys.argv[2])
