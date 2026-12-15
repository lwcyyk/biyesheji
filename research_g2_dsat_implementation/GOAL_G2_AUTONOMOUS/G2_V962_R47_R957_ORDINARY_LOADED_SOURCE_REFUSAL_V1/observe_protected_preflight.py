"""Observe one protected ordinary R47 refusal through final archive closure."""

from contextlib import ExitStack
import ctypes
from hashlib import sha256
import json
import msvcrt
from pathlib import Path
import subprocess
import sys
from time import monotonic_ns
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RUNTIME = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R47_PY312_SOURCE_ONLY_V1\python.exe")
CODE = RUNTIME.parent / "r47_code"
POLICY = Path('D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_V958_R47_R957_UNAPPROVED_HANDOFF_PREFLIGHT_V1\\supervisor.policy.r957.unapproved.json')
COLLECTOR = ROOT / "G2_V842_R47_LOCAL_ARCHIVE_PATH_CORRECTION_V1" / "check_committed_close.py"
ROUTER = ROOT / "G2_V850_R47_OUTER_TERMINAL_ARCHIVE_ROUTING_V1" / "terminal_archive.py"
WRITER = CODE / 'run_dsat_poison28_supervisor_r957.py'
ARCHIVE = CODE / "archive_receipt_r839.py"
PINS = {
    COLLECTOR: (12786, "d4fb62a5af7226da1679c95b15cdfee6217adde755920328f0e3a784a7e98283"),
    ROUTER: (4448, "76637655ce46acda3f1f987b1d2f16c1beb81344053c4b773d8fc4b3e30a0743"),
    POLICY: (4697, '5997776e559b9815a1b1f539fd3462db3a176de67fe679ab640c2cba3f29f22b'),
    WRITER: (109933, '58c270928f05632c1ec98010de4ed0d2dd994f7c8394162fc6507a25f30bc16d'),
    ARCHIVE: (15861, "72b747609516a39a8ab73bf789ce219f8b9780d0bd760046bd2512f27f35f908"),
}
OBJECTS = {
    WRITER: 'ea66413a6641093125cf1c00000001000000000000000000',
    ARCHIVE: "ea66413a66410931e2b51c00000001000000000000000000",
}
WINDOW_SECONDS = 12


def need(ok, issue):
    if not ok:
        raise ValueError(issue)


def read_exact(stream, pin):
    width, digest = pin
    body = stream.read(width + 1)
    need(len(body) == width and sha256(body).hexdigest() == digest, "V851_SOURCE_PIN")
    return body


def definitions(path, body):
    ns = {"__name__": "_v851_definitions", "__file__": str(path)}
    exec(compile(body, str(path), "exec"), ns)
    return ns


def qpc(dll, name):
    value = ctypes.c_int64()
    method = getattr(dll, name)
    method.argtypes, method.restype = [ctypes.POINTER(ctypes.c_int64)], ctypes.c_int
    need(method(ctypes.byref(value)) and value.value > 0, "V851_OUTER_QPC")
    return value.value


def identity(dll, stream):
    observed = (ctypes.c_ubyte * 24)()
    method = dll.GetFileInformationByHandleEx
    method.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_uint32]
    method.restype = ctypes.c_int
    need(method(msvcrt.get_osfhandle(stream.fileno()), 18, ctypes.byref(observed), len(observed)),
         "V851_FILE_ID_QUERY")
    raw = bytes(observed)
    return f"{int.from_bytes(raw[:8], 'little'):016x}" + raw[8:].hex()


def run_child(kit, start, rate):
    need(sys.stdin.buffer.read(1) == b"X" and sys.stdin.buffer.read(1) == b"", "V851_RELEASE")
    dll = ctypes.WinDLL("kernel32.dll", use_last_error=True, winmode=0x00000800)
    with kit["hold_read"](WRITER) as held:
        need(identity(dll, held) == OBJECTS[WRITER], "V851_CHILD_SUPERVISOR_ORIGINAL")
        writer = definitions(WRITER, read_exact(held, PINS[WRITER]))
        return writer["main"](["--policy", str(POLICY), "--outer-qpc-start", start,
                               "--outer-qpc-frequency", rate])


def absent_witness(path):
    raise ValueError("V851_WITNESS_ACCESS_ON_PREFLIGHT")


def run_parent(collector, prior, helpers, kit, expected_fixture_sha):
    intent_path = HERE / "fixture.execution.intent.json"
    need(not intent_path.exists(), "V851_ALREADY_ATTEMPTED")
    dll = ctypes.WinDLL("kernel32.dll", use_last_error=True, winmode=0x00000800)
    frequency = qpc(dll, "QueryPerformanceFrequency")
    with ExitStack() as ownership:
        def opened(path):
            return ownership.enter_context(kit["hold_read"](path))

        read_exact(opened(RUNTIME), (107312, kit["EXE_SHA"]))
        read_exact(opened(RUNTIME.with_name("python312._pth")), (11, kit["PROFILE_SHA"]))
        observer_source = opened(ARCHIVE)
        supervisor_source = opened(WRITER)
        policy_file = opened(POLICY)
        names = {WRITER: supervisor_source, ARCHIVE: observer_source, POLICY: policy_file}
        before = {str(path): identity(dll, handle) for path, handle in names.items()}
        need(all(before[str(path)] == expected for path, expected in OBJECTS.items()), "V851_PROTECTED_INPUT_ID")
        read_exact(supervisor_source, PINS[WRITER])
        archive = SimpleNamespace(**definitions(ARCHIVE, read_exact(observer_source, PINS[ARCHIVE])))
        routing = definitions(ROUTER, read_exact(opened(ROUTER), PINS[ROUTER]))
        policy = json.loads(read_exact(policy_file, PINS[POLICY]))
        need(not policy["approved"] and not policy["execution_authorized"] and len(policy["resources"]) == 8
             and all(row["approved_maximum"] is None for row in policy["resources"])
             and policy["supervisor_sha256"] == PINS[WRITER][1], "V851_ONLY_UNAPPROVED_POLICY")
        own = opened(Path(__file__).resolve()).read(16385)
        need(len(own) <= 16384 and sha256(own).hexdigest() == expected_fixture_sha, "V851_FIXTURE_SOURCE")
        intent = helpers["document"](intent_path, {"maximum_ordinary_starts": 1, "formal_starts": 0,
                 "automatic_retries": 0, "fixture_bytes": len(own), "fixture_sha256": expected_fixture_sha,
                 "source_ids": before, "policy_sha256": PINS[POLICY][1], "clock_window_seconds": WINDOW_SECONDS})

        wall_deadline = monotonic_ns() + WINDOW_SECONDS * 1_000_000_000
        start = qpc(dll, "QueryPerformanceCounter")
        proc = subprocess.Popen([str(RUNTIME), "-I", "-S", "-B", "-u", "-X", "utf8", str(Path(__file__).resolve()),
                                 "--child", str(start), str(frequency)], cwd=HERE,
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                bufsize=0, close_fds=True, creationflags=subprocess.CREATE_NO_WINDOW)
        raw, terminal = collector["collect_original"](prior, helpers, kit, proc, wall_deadline)
        raw_end = qpc(dll, "QueryPerformanceCounter")
        terminal_ref = helpers["document"](HERE / "fixture.terminal.actual.json", {**terminal, "intent": intent})
        clocks = {"start_qpc": str(start), "frequency_hz": str(frequency), "after_raw_archive_qpc": str(raw_end)}
        result = routing["archive_original"](archive, terminal, raw["stdout"], raw["stderr"],
            policy_sha256=PINS[POLICY][1], supervisor_sha256=PINS[WRITER][1],
            witness_path=Path(policy["output_root"]) / "SUPERVISOR_WITNESS.jsonl", witness_cap=524288,
            record_cap=98304, stderr_cap=64, child_stream_caps={"stdout": 16384, "stderr": 8192},
            clock=clocks, hold_read=absent_witness)
        need(result["disposition"] == "REFUSED_BEFORE_SUPERVISION" and result["issue"] == "RESOURCE_LIMIT_NOT_APPROVED"
             and result["witness_read_requested"] == 0 and not result["full_formal_acceptance"] and raw["stderr"] == b"",
             "V851_PROTECTED_REFUSAL")
        after = {str(path): identity(dll, handle) for path, handle in names.items()}
        need(before == after and not Path(policy["output_root"]).exists(), "V851_SOURCE_OR_OUTPUT_CHANGED")
        summary_ref = helpers["document"](HERE / "archive.summary.actual.json", {
            "state": "PROTECTED_PREFLIGHT_REFUSAL_ARCHIVED", "terminal": terminal_ref,
            "routing": result, "raw_clock": clocks, "fixed_original_ids": after,
            "ordinary_starts": 1, "ordinary_remaining": 0, "G2_role_starts": 0,
            "formal_starts": 0, "automatic_retries": 0})

    # This timestamp is taken after the archive summary fsync/close and the held-source exits.
    closed = qpc(dll, "QueryPerformanceCounter")
    state = "PASS_R47_ORDINARY_PROTECTED_PRECHECK_ARCHIVE" if start <= raw_end <= closed < start + WINDOW_SECONDS * frequency else "UNKNOWN_NO_RETRY"
    helpers["document"](HERE / "archive.tail.actual.json", {
        "state": state, "archive_summary": summary_ref, "start_qpc": str(start),
        "raw_archive_qpc": str(raw_end), "after_archive_close_qpc": str(closed),
        "deadline_qpc": str(start + WINDOW_SECONDS * frequency), "frequency_hz": str(frequency),
        "guard_scope_returned": True, "original_close_returned": True,
        "scope": "The tail marker's own persistence follows the final sampled tick.",
        "ordinary_remaining": 0, "formal_starts": 0, "automatic_retries": 0})
    print(state)
    return int(state == "UNKNOWN_NO_RETRY")


if __name__ == "__main__":
    with COLLECTOR.open("rb", buffering=0) as stream:
        collector = definitions(COLLECTOR, read_exact(stream, PINS[COLLECTOR]))
    collector["check_runtime"]()
    prior = collector["load_previous"]()
    helpers = collector["pinned_definitions"](prior, "helpers", collector["open_read"])
    _, kit = helpers["definitions"]("process")
    if len(sys.argv) == 4 and sys.argv[1] == "--child":
        raise SystemExit(run_child(kit, sys.argv[2], sys.argv[3]))
    need(len(sys.argv) == 3 and sys.argv[1] == "--one-ordinary-fixture", "V851_ARGUMENTS")
    collector["HERE"] = HERE
    need(collector["collect_original"].__globals__["HERE"] == HERE, "V851_ARCHIVE_DIRECTORY")
    raise SystemExit(run_parent(collector, prior, helpers, kit, sys.argv[2]))
