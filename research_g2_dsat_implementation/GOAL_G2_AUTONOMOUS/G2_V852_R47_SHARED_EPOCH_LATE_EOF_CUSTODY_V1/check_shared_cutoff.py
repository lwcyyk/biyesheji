"""Observe one delayed-EOF original under two cutoffs from the same QPC start."""

import _winapi as win
from contextlib import ExitStack
import ctypes
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
BASELINE = HERE.parent / "G2_V830_R47_EOF_STOP_CONTRACT_REBIND_V1" / "check_delayed_eof.py"
BASELINE_SHA = "7568f51c112b8bbbada3fd1358f7be0088763ad0e768e14a79d29e36784d72f5"


def need(ok, issue):
    if not ok:
        raise ValueError(issue)


class Clock:
    def __init__(self):
        self.dll = ctypes.WinDLL("kernel32.dll", use_last_error=True, winmode=0x00000800)
        self.calls = 0
        self.frequency = self.query("QueryPerformanceFrequency")

    def query(self, name):
        value = ctypes.c_int64()
        method = getattr(self.dll, name)
        method.argtypes, method.restype = [ctypes.POINTER(ctypes.c_int64)], ctypes.c_int
        self.calls += 1
        need(method(ctypes.byref(value)) and value.value > 0, "V852_QPC")
        return value.value

    def now(self):
        return self.query("QueryPerformanceCounter")

    def seconds(self):
        return self.now() / self.frequency


def baseline_definitions():
    with BASELINE.open("rb", buffering=0) as stream:
        source = stream.read(8522)
    need(len(source) == 8521 and sha256(source).hexdigest() == BASELINE_SHA, "V852_BASELINE_PIN")
    scope = {"__name__": "_v852_prior", "__file__": str(BASELINE)}
    exec(compile(source, str(BASELINE), "exec"), scope)
    return scope


def lane_snapshot(lanes):
    return {name: {key: value for key, value in lane.items() if key != "raw"} for name, lane in lanes.items()}


def finish_abnormal(collector, kit, process, original, lanes, error):
    if not process.stdin.closed:
        process.stdin.close()
    collector["document"](HERE / "abnormal.actual.json", {
        "state": "UNKNOWN_NO_RETRY", "issue": type(error).__name__, "lanes": lane_snapshot(lanes),
        "raw_prefixes": {name: collector["record"](HERE / f"{name}.abnormal.raw", bytes(lane["raw"]))
                         for name, lane in lanes.items()}, "original_retained": True})
    if win.WaitForSingleObject(original, 0) != 0:
        try:
            process.kill()
        except OSError:
            pass
    # This is retained custody after a failed sample, outside the measured completion claim.
    while win.WaitForSingleObject(original, 50) != 0:
        pass
    terminal = kit["native_stamp"](original)
    process.returncode = win.GetExitCodeProcess(original)
    original.Close()
    collector["document"](HERE / "abnormal.terminal.actual.json", {
        "state": "UNKNOWN_NO_RETRY", "terminal": terminal, "exit_code": process.returncode,
        "original_closed": True})


def observe(prior, collector, kit, clock, start, work, hard, process, view, out_writer, intent):
    original = process._handle
    lanes = {name: {"raw": bytearray(), "EOF": False, "PeekNamedPipe": 0, "ReadFile": 0,
                    "read_requested": 0} for name in prior["CAPS"]}
    normal = {"rounds": 0, "WaitForSingleObject": 0}
    tail = {"rounds": 0, "WaitForSingleObject": 0}
    try:
        birth = kit["native_stamp"](original)
        need(birth["pid"] == process.pid and birth["exited"] == "0"
             and kit["native_image"](original) == collector["RUNTIME"], "V852_ORIGINAL_BIRTH")
        need(process.stdin.write(b"X") == 1, "V852_RELEASE")
        process.stdin.close()
        prior["capture_stop"](collector, view, work / clock.frequency, lanes, normal)
        observed = clock.now()
        need(work <= observed < hard and win.WaitForSingleObject(original, 0) == 0 and not original.closed,
             "V852_ORIGINAL_AT_CUTOFF")
        at_cutoff = kit["native_stamp"](original)
        need(at_cutoff["pid"] == birth["pid"] and at_cutoff["created"] == birth["created"]
             and int(at_cutoff["exited"]) > int(birth["created"]) and win.GetExitCodeProcess(original) == 37,
             "V852_KNOWN_EXIT")
        raw = {name: collector["record"](HERE / f"{name}.cutoff.raw", bytes(lane["raw"]))
               for name, lane in lanes.items()}
        first = lane_snapshot(lanes)
        cutoff = collector["document"](HERE / "cutoff.actual.json", {
            "state": "UNKNOWN_NO_RETRY", "intent": intent, "birth": birth, "terminal": at_cutoff,
            "exit_code": 37, "original_retained": True, "stdout_writer_retained": not out_writer.closed,
            "start_qpc": str(start), "work_due_qpc": str(work), "observed_qpc": str(observed),
            "hard_due_qpc": str(hard), "frequency": clock.frequency, "work_meter": normal,
            "lanes": first, "raw": raw})
        after_cutoff_archive = clock.now()
        need(after_cutoff_archive < hard, "V852_CUTOFF_ARCHIVE_OVERRAN_TAIL")
        out_writer.close()
        exit_code = collector["drain"](view, hard / clock.frequency, lanes, tail)
        terminal = kit["native_stamp"](original)
        need(terminal == at_cutoff and exit_code == 37 and all(row["EOF"] for row in lanes.values()),
             "V852_TAIL_SAME_ORIGINAL_AND_EOF")
        need(all(bytes(row["raw"]) == prior["PAYLOAD"][name] and row["ReadFile"] == first[name]["ReadFile"]
                 for name, row in lanes.items()), "V852_TAIL_ORIGINAL_PAYLOAD")
        process.returncode = exit_code
        original.Close()
    except BaseException as error:
        finish_abnormal(collector, kit, process, original, lanes, error)
        raise
    return {"cutoff": cutoff, "after_first_cutoff_archive_qpc": str(after_cutoff_archive), "birth": birth,
            "terminal": terminal, "exit_code": exit_code, "original_closed": original.closed,
            "test_writer_closed": out_writer.closed, "tail_meter": tail, "final_lanes": lane_snapshot(lanes)}


def main(expected_sha):
    prior = baseline_definitions()
    collector = prior["load_collector"]()
    _, kit = collector["definitions"]("process")
    runtime = collector["RUNTIME"]
    need(Path(sys.executable) == runtime and sys.version_info[:3] == (3, 12, 14)
         and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode,
         "V852_FIXED_RUNTIME")
    need(not ctypes.windll.shell32.IsUserAnAdmin(), "V852_ORDINARY_ROLE_REQUIRED")
    clock = Clock()
    intent_path = HERE / "fixture.execution.intent.json"
    need(not intent_path.exists(), "V852_ALREADY_ATTEMPTED")
    own = Path(__file__).read_bytes()
    need(sha256(own).hexdigest() == expected_sha, "V852_SOURCE_PIN")
    with ExitStack() as held:
        exe = held.enter_context(kit["hold_read"](runtime))
        profile = held.enter_context(kit["hold_read"](runtime.with_name("python312._pth")))
        body, pth = exe.read(107313), profile.read(12)
        need(len(body) == 107312 and sha256(body).hexdigest() == kit["EXE_SHA"] and len(pth) == 11
             and sha256(pth).hexdigest() == kit["PROFILE_SHA"], "V852_RUNTIME_SOURCE")
        intent = collector["document"](intent_path, {"ordinary_starts_max": 1, "formal_starts": 0,
            "automatic_retries": 0, "fixture_source_bytes": len(own), "fixture_sha256": expected_sha,
            "work_milliseconds": 1250, "hard_milliseconds": 3250, "baseline_sha256": BASELINE_SHA})
        stdout_reader, stdout_writer = prior["make_pipe"](held)
        stderr_reader, stderr_writer = prior["make_pipe"](held)
        collector["monotonic"] = clock.seconds
        start = clock.now()
        work = start + clock.frequency * 1250 // 1000
        hard = start + clock.frequency * 3250 // 1000
        process = subprocess.Popen([str(runtime), "-I", "-S", "-B", "-u", "-X", "utf8", "-c", prior["CHILD"]],
            cwd=HERE, stdin=subprocess.PIPE, stdout=stdout_writer, stderr=stderr_writer,
            creationflags=subprocess.CREATE_NO_WINDOW, close_fds=True, bufsize=0)
        stderr_writer.close()
        view = SimpleNamespace(_handle=process._handle, stdout=stdout_reader, stderr=stderr_reader)
        result = observe(prior, collector, kit, clock, start, work, hard, process, view, stdout_writer, intent)
    need(stdout_reader.closed and stderr_reader.closed and stdout_writer.closed and stderr_writer.closed,
         "V852_PIPE_CUSTODY")
    summary = collector["document"](HERE / "archive.summary.actual.json", {**result,
         "state_at_work_cutoff": "UNKNOWN_NO_RETRY", "pipe_handles_closed": True,
         "start_qpc": str(start), "work_due_qpc": str(work), "hard_due_qpc": str(hard),
         "frequency": clock.frequency, "qpc_queries_before_summary": clock.calls,
         "ordinary_starts": 1, "formal_starts": 0, "automatic_retries": 0})
    closed = clock.now()
    state = "PASS_ORDINARY_SHARED_EPOCH_LATE_EOF_CUSTODY" if closed < hard else "UNKNOWN_NO_RETRY"
    collector["document"](HERE / "archive.tail.actual.json", {"state": state, "summary": summary,
         "after_archive_close_qpc": str(closed), "qpc_queries_through_archive_close": clock.calls,
         "ordinary_remaining": 0, "tail_marker_own_close_included": False, "automatic_retries": 0})
    print(state)
    return int(state == "UNKNOWN_NO_RETRY")


if __name__ == "__main__":
    need(len(sys.argv) == 2, "V852_ARGUMENTS")
    raise SystemExit(main(sys.argv[1]))
