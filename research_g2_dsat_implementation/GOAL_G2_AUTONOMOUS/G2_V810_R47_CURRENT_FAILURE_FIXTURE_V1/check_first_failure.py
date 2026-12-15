"""One current protected R47 first-failure ordinary fixture."""

import _winapi as win
from hashlib import sha256
import json
import msvcrt
import os
from pathlib import Path
import subprocess
import sys
from time import monotonic, sleep
from types import SimpleNamespace as Box

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PROTECTED = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R47_PY312_SOURCE_ONLY_V1")
RUNTIME = PROTECTED / "python.exe"
RUN = HERE / "fixture_output"
INTENT = HERE / "fixture.execution.intent.json"
POLICY = sha256(b"V810 ordinary first-failure fixture").hexdigest()
STDERR = b"fixture:\x00\xff\n"
CAPS = {"stdout": 1024, "stderr": 64}


def need(ok, issue):
    if not ok:
        raise RuntimeError(issue)


def definitions(path, length, digest, opener):
    with opener(path) as stream:
        data = stream.read(length + 1)
    need(len(data) == length and sha256(data).hexdigest() == digest, "V810_SOURCE:" + path.name)
    scope = {"__name__": "_v810_fixture_definitions", "__file__": str(path)}
    exec(compile(data, str(path), "exec", dont_inherit=True), scope)
    return scope


def protected_definitions(helper, kit, name, leaf):
    _, length, digest = helper["PINS"][name]
    return definitions(PROTECTED / "r47_code" / leaf, length, digest, kit["hold_read"])


class FailSecondSync:
    calls = 0

    def __getattr__(self, name):
        return getattr(os, name)

    def fsync(self, fd):
        self.calls += 1
        if self.calls == 2:
            raise OSError("V810_SECOND_SYNC_NOT_CONFIRMED")
        os.fsync(fd)


def child_fixture(helper, kit):
    need(Path(sys.executable) == RUNTIME and sys.version_info[:3] == (3, 12, 14)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.utf8_mode and sys.dont_write_bytecode,
         "V810_FIXED_RUNTIME")
    need(sys.stdin.buffer.read(1) == b"X" and sys.stdin.buffer.read(1) == b"", "V810_RELEASE")
    scope = protected_definitions(helper, kit, "writer", "run_dsat_poison28_supervisor_r792.py")
    injected = FailSecondSync()
    scope["os"] = injected
    birth = kit["native_stamp"](win.GetCurrentProcess())
    deadline = monotonic() + 6

    def admit(seconds=115, cleanup=False):
        need(monotonic() < deadline, "V810_WRITER_DEADLINE")

    io, api = scope["ExplicitIO"](), helper["PipeAPI"]()
    policy = {"_explicit_io": io, "_policy_sha256": POLICY, "output_root": str(RUN),
              "observer": {"pipe_buffer_bytes": 4096},
              "evidence": {"witness_bytes": 131072, "failure_reserve_bytes": 16384,
                           "max_record_bytes": 8192, "failure_stdout_bytes": CAPS["stdout"]}}
    output = scope["OutputController"](api, Box(admit=admit), policy)
    try:
        output.open()
        output.append("ADMITTED", {"PRE_QPC_COST": {"scope": "V810_ORDINARY_ONLY"}})
        try:
            output.append("T20_PHASE_READBACK", {"synthetic": True, "content": "x" * 256})
        except OSError as error:
            need(str(error) == "V810_SECOND_SYNC_NOT_CONFIRMED", "V810_FIRST_FAILURE")
        else:
            raise RuntimeError("V810_INJECTION_NOT_OBSERVED")
        try:
            output.append("FINAL_RECEIPT", {"scope": "fixture"}, final=True)
        except scope["AdmissionError"] as error:
            need(str(error) == "WITNESS_UNAVAILABLE", "V810_FINAL_REFUSAL")
        else:
            raise RuntimeError("V810_FINAL_UNEXPECTED")
    finally:
        output.close_pipes()
        output.close_file()

    need(output.file_close_returned and output.poisoned and not output.handles
         and not output.close_errors and output.sequence == 1, "V810_WRITER_CUSTODY")
    observer = Box(parent_pid=birth["pid"], parent_creation=int(birth["created"]))
    child = Box(pid=None, creation_time=None, exited=False)
    output.emit_failure_stdout(observer, child, None, False)
    try:
        output.emit_failure_stdout(observer, child, None, False)
    except scope["AdmissionError"] as error:
        need(str(error) == "FAILURE_STDOUT_ALREADY_SPENT", "V810_DUPLICATE_REFUSAL")
    else:
        raise RuntimeError("V810_DUPLICATE_EMITTED")
    msvcrt.setmode(2, os.O_BINARY)
    need(os.write(2, STDERR) == len(STDERR), "V810_TEST_STDERR")
    helper["document"](HERE / "fixture.writer.actual.json",
                       {"birth": birth, "sync_injection_calls": injected.calls,
                        "writer_io": io.snapshot(), "fixture_pipe_calls": api.calls,
                        "witness_close_returned": output.file_close_returned})
    return 1


def drain(proc, deadline, lanes, meter):
    handles = {name: msvcrt.get_osfhandle(getattr(proc, name).fileno()) for name in lanes}
    terminal = False
    while not (terminal and all(lane["EOF"] for lane in lanes.values())):
        need(monotonic() < deadline and meter["rounds"] < 700, "V810_OUTER_DEADLINE")
        meter["rounds"] += 1
        for name, lane in lanes.items():
            if lane["EOF"]:
                continue
            lane["PeekNamedPipe"] += 1
            try:
                available, _ = win.PeekNamedPipe(handles[name], 0)
            except OSError as error:
                if error.winerror != 109:
                    raise
                lane["EOF"] = True
                continue
            if available:
                count = min(available, 256, CAPS[name] + 1 - len(lane["raw"]))
                need(count > 0, "V810_LANE_CAP")
                lane["ReadFile"] += 1
                lane["read_requested"] += count
                raw, status = win.ReadFile(handles[name], count)
                need(status == 0 and 0 < len(raw) <= count, "V810_LANE_READ")
                lane["raw"].extend(raw)
                need(len(lane["raw"]) <= CAPS[name], "V810_LANE_WIDTH")
        wait_ms = max(0, min(20, int((deadline - monotonic()) * 1000)))
        if terminal:
            if not all(lane["EOF"] for lane in lanes.values()):
                sleep(wait_ms / 1000)
        else:
            meter["WaitForSingleObject"] += 1
            terminal = win.WaitForSingleObject(proc._handle, wait_ms) == 0
    return win.GetExitCodeProcess(proc._handle)


def save_lanes(helper, proc, lanes, stem):
    raw, records = {}, {}
    for name, lane in lanes.items():
        raw[name] = bytes(lane.pop("raw"))
        getattr(proc, name).close()
        records[name] = helper["record"](HERE / f"{stem}.{name}.raw", raw[name])
        records[name + "_EOF"] = lane["EOF"]
    return raw, records


def parent_fixture(helper, kit):
    archive = protected_definitions(helper, kit, "reader", "archive_receipt_r793.py")
    with (kit["hold_read"](RUNTIME) as executable, kit["hold_read"](RUNTIME.with_name("python312._pth")) as cfg,
          kit["hold_read"](Path(__file__).resolve()) as source):
        binary, pth, code = executable.read(107313), cfg.read(12), source.read(16385)
        need(len(binary) == 107312 and sha256(binary).hexdigest() == kit["EXE_SHA"]
             and len(pth) == 11 and sha256(pth).hexdigest() == kit["PROFILE_SHA"]
             and 0 < len(code) <= 16384, "V810_PARENT_SOURCE")
        need(not RUN.exists() and not INTENT.exists(), "V810_FIXTURE_ALREADY_ATTEMPTED")
        intent = helper["document"](INTENT, {"formal_starts": 0, "automatic_retries": 0, "starts_max": 1,
                                             "fixture_bytes": len(code), "fixture_sha256": sha256(code).hexdigest()})
        deadline = monotonic() + 12
        proc = subprocess.Popen([str(RUNTIME), "-I", "-S", "-B", "-u", "-X", "utf8",
                                 str(Path(__file__).resolve()), "--child"], cwd=HERE,
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                bufsize=0, close_fds=True, creationflags=subprocess.CREATE_NO_WINDOW)
        original = proc._handle
        lanes = {name: {"raw": bytearray(), "EOF": False, "PeekNamedPipe": 0, "ReadFile": 0,
                        "read_requested": 0} for name in CAPS}
        meter = {"rounds": 0, "WaitForSingleObject": 0}
        try:
            birth = kit["native_stamp"](original)
            image = kit["native_image"](original)
            need(birth["pid"] == proc.pid and birth["exited"] == "0" and image == RUNTIME, "V810_ORIGINAL_BIRTH")
            need(proc.stdin.write(b"X") == 1, "V810_RELEASE_WRITE")
            proc.stdin.close()
            exit_code = drain(proc, deadline, lanes, meter)
            terminal = kit["native_stamp"](original)
            need(terminal["pid"] == birth["pid"] and terminal["created"] == birth["created"]
                 and int(terminal["exited"]) > 0, "V810_ORIGINAL_TERMINAL")
        except Exception as error:
            if not proc.stdin.closed:
                proc.stdin.close()
            unknown = {"state": "UNKNOWN_NO_RETRY", "intent": intent, "original_pid": proc.pid,
                       "issue": str(error)[:256], "meter": meter}
            helper["document"](HERE / "fixture.unknown.actual.json", unknown)
            # The failed collector remains the owner until the existing handle signals.
            win.WaitForSingleObject(original, win.INFINITE)
            proc.returncode = win.GetExitCodeProcess(original)
            final_identity = kit["native_stamp"](original)
            original.Close()
            _, lane_records = save_lanes(helper, proc, lanes, "unknown")
            helper["document"](HERE / "fixture.unknown_terminal.actual.json",
                               {**unknown, **lane_records, "terminal": final_identity,
                                "exit_code": proc.returncode, "original_close_returned": True, "lanes": lanes})
            raise
        proc.returncode = exit_code
        original.Close()
        raw, records = save_lanes(helper, proc, lanes, "fixture")

    observation = {**records, "birth": birth, "terminal": terminal, "image": str(image),
                   "exit_code": exit_code, "same_original_handle": True, "original_close_returned": True,
                   "intent": intent, "outer_meter": {**meter, "lanes": lanes}}
    terminal_ref = helper["document"](HERE / "fixture.terminal.actual.json", observation)
    need(exit_code == 1 and raw["stderr"] == STDERR, "V810_EXPECTED_EXIT_AND_STDERR")
    result = archive["verify_failure"](observation, raw["stdout"], raw["stderr"], policy_sha256=POLICY,
                                       witness_path=RUN / "SUPERVISOR_WITNESS.jsonl", witness_cap=131072,
                                       stderr_cap=CAPS["stderr"], hold_read=kit["hold_read"])
    need(result["disposition"] == "UNKNOWN_NO_RETRY" and result["confirmed_prefix_bytes"] > 0
         and result["retained_unconfirmed_suffix_bytes"] > 0 and result["witness_close_returned"]
         and result["formal_completion"] is False, "V810_FAILURE_ARCHIVE")
    writer = json.loads((HERE / "fixture.writer.actual.json").read_bytes())
    site = writer["writer_io"]["callsites"]["QPC_SCOPED_COST/failure.stdout.write"]
    need(writer["birth"] == birth and writer["sync_injection_calls"] == 2 and site["attempts"] == 1
         and site["write_requested"] == len(raw["stdout"]), "V810_ONE_BOUND_FAILURE_REPORT")
    helper["document"](HERE / "joined.actual.json",
                       {"state": "PASS_CURRENT_BUILD_ORDINARY_FAILURE_ARCHIVE_ONLY",
                        "terminal": terminal_ref, "verified_failure": result, "outer_meter": observation["outer_meter"],
                        "writer": writer, "fixture_starts": 1, "fixture_remaining": 0,
                        "formal_native_starts": 0, "formal_R56_starts": 0, "formal_28_54_starts": 0,
                        "protected_writes": 0, "automatic_retries": 0})
    print("PASS_CURRENT_BUILD_ORDINARY_FAILURE_ARCHIVE_ONLY")


if __name__ == "__main__":
    prior = ROOT / "G2_V796_R47_BINARY_NORMAL_ARCHIVE_FIXTURE_V1" / "check_binary_normal_archive.py"
    helpers = definitions(prior, 13372, "4559eb153d898a30a7c0478f92415cc7a28f84bf8a7870bcff3ad7447c8f53dc",
                          lambda path: path.open("rb", buffering=0))
    _, process_kit = helpers["definitions"]("process")
    if sys.argv[1:] == ["--child"]:
        raise SystemExit(child_fixture(helpers, process_kit))
    need(sys.argv[1:] == ["--one-ordinary-fixture"], "V810_ARGUMENTS")
    parent_fixture(helpers, process_kit)
