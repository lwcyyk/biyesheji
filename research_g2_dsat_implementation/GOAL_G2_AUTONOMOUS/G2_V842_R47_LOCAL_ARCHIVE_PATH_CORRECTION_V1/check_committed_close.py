"""One ordinary R47 control with a committed witness and unconfirmed close."""

import _winapi as win
import ctypes
from hashlib import sha256
import json
import msvcrt
import os
from pathlib import Path
import subprocess
import sys
from time import monotonic_ns
from types import SimpleNamespace as Box

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RUN = HERE / "fixture_output"
RUNTIME = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R47_PY312_SOURCE_ONLY_V1\python.exe")
POLICY = sha256(b"V842 ordinary committed witness close control").hexdigest()
WINDOW_NS = 12_000_000_000
STDERR = b"V842:\x00\xff\n"
PINS = {
    "previous": ("G2_V810_R47_CURRENT_FAILURE_FIXTURE_V1/check_first_failure.py", 12334,
                 "8215bfaa486e332324e8aeedf88d038d46aa896755a0a8d59e621c7efb8353c8"),
    "helpers": ("G2_V796_R47_BINARY_NORMAL_ARCHIVE_FIXTURE_V1/check_binary_normal_archive.py", 13372,
                "4559eb153d898a30a7c0478f92415cc7a28f84bf8a7870bcff3ad7447c8f53dc"),
    "archive": ("G2_V839_R47_SINGLE_READ_ARCHIVE_JOIN_V1/archive_receipt.py", 15861,
                "72b747609516a39a8ab73bf789ce219f8b9780d0bd760046bd2512f27f35f908"),
    "writer": ("G2_V840_R47_FAILURE_DIAGNOSTIC_WIDTH_V1/run_dsat_poison28_supervisor_r840.py", 103635,
               "999cbc7daf0c645b893960ee2a4186382afbea510a06f532b6f91aa0101903ae"),
}


def need(condition, issue):
    if not condition:
        raise ValueError(issue)


def open_read(path):
    return path.open("rb", buffering=0)


def load_previous():
    rel, length, digest = PINS["previous"]
    path = ROOT / rel
    with open_read(path) as stream:
        body = stream.read(length + 1)
    need(len(body) == length and sha256(body).hexdigest() == digest, "V842_PREDECESSOR")
    scope = {"__name__": "_v841_prior", "__file__": str(path)}
    exec(compile(body, str(path), "exec", dont_inherit=True), scope)
    return scope


def pinned_definitions(prior, name, opener):
    rel, size, digest = PINS[name]
    return prior["definitions"](ROOT / rel, size, digest, opener)


class UnconfirmedClose:
    def __init__(self, stream):
        self.stream = stream
        self.close_calls = 0
        self.underlying_close_returned = False

    def __getattr__(self, name):
        return getattr(self.stream, name)

    def close(self):
        self.close_calls += 1
        self.stream.close()
        self.underlying_close_returned = True
        raise OSError("V842_CLOSE_CONFIRMATION_MISSING:" + "\U0001f600" * 4096)


def check_runtime():
    need(Path(sys.executable) == RUNTIME and sys.version_info[:3] == (3, 12, 14)
         and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode,
         "V842_RUNTIME")
    need(not ctypes.windll.shell32.IsUserAnAdmin(), "V842_ORDINARY_ROLE_REQUIRED")


def child_fixture(prior, helpers, kit, deadline):
    need(sys.stdin.buffer.read(1) == b"X" and sys.stdin.buffer.read(1) == b"", "V842_RELEASE")
    writer = pinned_definitions(prior, "writer", kit["hold_read"])
    birth = kit["native_stamp"](win.GetCurrentProcess())

    def admit(seconds=115, cleanup=False):
        need(monotonic_ns() < deadline, "V842_CHILD_CUTOFF")

    io, api = writer["ExplicitIO"](), helpers["PipeAPI"]()
    policy = {"_explicit_io": io, "_policy_sha256": POLICY, "output_root": str(RUN),
              "observer": {"pipe_buffer_bytes": 4096},
              "evidence": {"witness_bytes": 524288, "failure_reserve_bytes": 98304,
                           "max_record_bytes": 98304, "failure_stdout_bytes": 1024}}
    output = writer["OutputController"](api, Box(admit=admit), policy)
    try:
        output.open()
        output.append("ADMITTED", {"scope": "ORDINARY_CLOSE_CONTROL"})
        output.append("FINAL_RECEIPT", {"scope": "ORDINARY_CLOSE_CONTROL", "terminal": "MODELED"}, final=True)
    finally:
        output.close_pipes()
    need(output.sequence == 2 and not output.poisoned and not output.handles and not output.close_errors,
         "V842_COMMITTED_PREFIX")
    confirmation = UnconfirmedClose(output.stream)
    output.stream = confirmation
    output.close_file()
    need(confirmation.close_calls == 1 and confirmation.underlying_close_returned and output.stream.closed
         and not output.file_close_returned and len(output.close_errors) == 1, "V842_CLOSE_CONTROL")
    error = output.close_errors[0]
    need(error["operation"] == "WITNESS_CLOSE" and len(error["message"]) == 128
         and error["limited_fields"] == ["message"], "V842_DIAGNOSTIC_LIMIT")

    observer = Box(parent_pid=birth["pid"], parent_creation=int(birth["created"]))
    modeled_child = Box(pid=None, creation_time=None, exited=False)
    output.emit_failure_stdout(observer, modeled_child, None, True)
    try:
        output.emit_failure_stdout(observer, modeled_child, None, True)
    except writer["AdmissionError"] as error:
        need(str(error) == "FAILURE_STDOUT_ALREADY_SPENT", "V842_FALLBACK_REFUSAL")
    else:
        raise ValueError("V842_DUPLICATE_FALLBACK")
    msvcrt.setmode(2, os.O_BINARY)
    need(os.write(2, STDERR) == len(STDERR), "V842_STDERR_WRITE")
    helpers["document"](HERE / "fixture.writer.actual.json", {
        "birth": birth, "deadline_ns": deadline, "witness_close_calls": confirmation.close_calls,
        "underlying_close_returned": confirmation.underlying_close_returned,
        "witness_close_returned": output.file_close_returned, "close_errors": output.close_errors,
        "witness_prefix": output.witness_prefix, "writer_io": io.snapshot(), "pipe_calls": api.calls})
    return 1


def archive_lanes(helpers, proc, lanes, directory, stem):
    raw = {name: bytes(lane["raw"]) for name, lane in lanes.items()}
    records = {}
    for name, data in raw.items():
        records[name] = helpers["record"](directory / f"{stem}.{name}.raw", data)
        records[name + "_EOF"] = lanes[name]["EOF"]
    for name in raw:
        getattr(proc, name).close()
    for name in raw:
        del lanes[name]["raw"]
    return raw, records


def finish_unknown(helpers, kit, proc, lanes, issue):
    original = proc._handle
    if not proc.stdin.closed:
        proc.stdin.close()
    helpers["document"](HERE / "fixture.unknown.actual.json", {
        "state": "UNKNOWN_NO_RETRY", "pid": proc.pid, "issue": type(issue).__name__,
        "raw_at_stop": {name: helpers["record"](HERE / f"unknown.{name}.prefix.raw", bytes(lane["raw"]))
                        for name, lane in lanes.items()}, "original_retained": True})
    if win.WaitForSingleObject(original, 0) != 0:
        try:
            proc.kill()
        except OSError:
            pass
    # Custody after a failed sample. This path carries no in-window timing credit.
    while win.WaitForSingleObject(original, 50) != 0:
        pass
    proc.returncode = win.GetExitCodeProcess(original)
    terminal = kit["native_stamp"](original)
    original.Close()
    _, records = archive_lanes(helpers, proc, lanes, HERE, "unknown.final")
    helpers["document"](HERE / "fixture.unknown_terminal.actual.json", {
        **records, "terminal": terminal, "exit_code": proc.returncode, "original_close_returned": True})


def collect_original(prior, helpers, kit, proc, deadline):
    original = proc._handle
    lanes = {name: {"raw": bytearray(), "EOF": False, "PeekNamedPipe": 0, "ReadFile": 0,
                    "read_requested": 0} for name in prior["CAPS"]}
    meter = {"rounds": 0, "WaitForSingleObject": 0}
    try:
        birth = kit["native_stamp"](original)
        image = kit["native_image"](original)
        need(birth["pid"] == proc.pid and birth["exited"] == "0" and image == RUNTIME, "V842_BIRTH")
        need(proc.stdin.write(b"X") == 1, "V842_RELEASE_WRITE")
        proc.stdin.close()
        exit_code = prior["drain"](proc, deadline / 1_000_000_000, lanes, meter)
        terminal = kit["native_stamp"](original)
        need(terminal["pid"] == birth["pid"] and terminal["created"] == birth["created"]
             and int(terminal["exited"]) >= int(birth["created"]), "V842_TERMINAL")
        raw, records = archive_lanes(helpers, proc, lanes, HERE, "fixture")
    except BaseException as issue:
        finish_unknown(helpers, kit, proc, lanes, issue)
        raise
    proc.returncode = exit_code
    original.Close()
    return raw, {**records, "birth": birth, "terminal": terminal, "image": str(image), "exit_code": exit_code,
                 "same_original_handle": True, "original_close_returned": True,
                 "outer_meter": {**meter, "lanes": lanes}}


def parent_fixture(prior, helpers, kit, fixture_sha):
    archive = pinned_definitions(prior, "archive", kit["hold_read"])
    with (kit["hold_read"](RUNTIME) as executable, kit["hold_read"](RUNTIME.with_name("python312._pth")) as cfg,
          kit["hold_read"](Path(__file__).resolve()) as source):
        binary, profile, code = executable.read(107313), cfg.read(12), source.read(16385)
        need(len(binary) == 107312 and sha256(binary).hexdigest() == kit["EXE_SHA"]
             and len(profile) == 11 and sha256(profile).hexdigest() == kit["PROFILE_SHA"]
             and 0 < len(code) <= 16384 and sha256(code).hexdigest() == fixture_sha, "V842_SOURCE")
        need(not RUN.exists(), "V842_ALREADY_ATTEMPTED")
        intent = helpers["document"](HERE / "fixture.execution.intent.json", {
            "formal_starts": 0, "automatic_retries": 0, "ordinary_starts_max": 1,
            "window_ns": WINDOW_NS, "fixture_source_bytes": len(code), "fixture_sha256": fixture_sha})
        start = monotonic_ns()
        deadline = start + WINDOW_NS
        proc = subprocess.Popen([str(RUNTIME), "-I", "-S", "-B", "-u", "-X", "utf8",
                                 str(Path(__file__).resolve()), "--child", str(deadline)], cwd=HERE,
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                bufsize=0, close_fds=True, creationflags=subprocess.CREATE_NO_WINDOW)
        raw, observation = collect_original(prior, helpers, kit, proc, deadline)

    terminal = helpers["document"](HERE / "fixture.terminal.actual.json", {**observation, "intent": intent})
    need(observation["exit_code"] == 1 and raw["stderr"] == STDERR, "V842_FAILURE_SHAPE")
    ledger = RUN / "SUPERVISOR_WITNESS.jsonl"
    need(monotonic_ns() < deadline, "V842_BEFORE_ARCHIVE_CUTOFF")
    result = archive["verify_failure"](observation, raw["stdout"], raw["stderr"], policy_sha256=POLICY,
                                       witness_path=ledger, witness_cap=524288, stderr_cap=64,
                                       hold_read=kit["hold_read"])
    writer_path = HERE / "fixture.writer.actual.json"
    with kit["hold_read"](writer_path) as reader:
        writer_raw = reader.read(32769)
    need(len(writer_raw) <= 32768, "V842_WRITER_RECEIPT_SIZE")
    writer = json.loads(writer_raw)
    emitted = json.loads(raw["stdout"])
    site = writer["writer_io"]["callsites"]["QPC_SCOPED_COST/failure.stdout.write"]
    need(writer["birth"] == observation["birth"] and writer["deadline_ns"] == deadline
         and writer["witness_prefix"]["sequence"] == 2
         and emitted["final_witness_committed"] and not emitted["witness_close_returned"]
         and result["disposition"] == "UNKNOWN_NO_RETRY" and not result["formal_completion"]
         and result["confirmed_prefix_bytes"] == result["charged_bytes"] == result["retained_bytes"]
         and result["retained_unconfirmed_suffix_bytes"] == 0
         and site["attempts"] == 1 and site["write_requested"] == len(raw["stdout"]), "V842_ARCHIVE_JOIN")
    finished = monotonic_ns()
    state = "PASS_COMMITTED_WITNESS_WITH_CLOSE_UNCONFIRMED" if finished < deadline else "UNKNOWN_NO_RETRY"
    helpers["document"](HERE / "joined.actual.json", {
        "state": state, "terminal": terminal, "verified_failure": result,
        "writer": {"path": str(writer_path), "bytes": len(writer_raw), "sha256": sha256(writer_raw).hexdigest()},
        "emitted_final_witness_committed": emitted["final_witness_committed"],
        "failure_stdout_bytes": len(raw["stdout"]), "start_ns": start, "deadline_ns": deadline,
        "archive_confirmed_ns": finished, "launches": 1, "remaining": 0,
        "formal_starts": 0, "protected_writes": 0, "automatic_retries": 0})
    print(state)


if __name__ == "__main__":
    check_runtime()
    prior = load_previous()
    helpers = pinned_definitions(prior, "helpers", open_read)
    _, kit = helpers["definitions"]("process")
    need(len(sys.argv) == 3, "V842_ARGUMENTS")
    if sys.argv[1] == "--child":
        raise SystemExit(child_fixture(prior, helpers, kit, int(sys.argv[2])))
    need(sys.argv[1] == "--one-ordinary-fixture", "V842_ARGUMENTS")
    parent_fixture(prior, helpers, kit, sys.argv[2])
