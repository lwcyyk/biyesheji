"""Run the frozen ordinary model with protected R845 and V839 in one observed window."""

from contextlib import ExitStack
import ctypes
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from time import monotonic_ns
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = HERE / "selected_sources.json"
MODEL = HERE / "scoped_model.py"
OUT = HERE / "supervisor_writes"
T20 = HERE / "phase_files" / "run"
POLICY = sha256(b"V997 ordinary R997 completed-failure frame and absolute cutoff").hexdigest()
PINS = {
    "selected": (56464, '90dcd58cd52adab24056c8d828cbabef00d0f823b7d83c9a49cf98a43c01c1d8'),
    "model": (7400, 'bf77217bb6511cd0e4634127097a152f2b2b0e1947ab5a6ec0f6ec7ee6d6651a'),
    "V834": (16244, "06271561d73c5564f08c99729c0cddea7161fb67db8d2ce3f9444db790e5abb5"),
    "V842": (12786, "d4fb62a5af7226da1679c95b15cdfee6217adde755920328f0e3a784a7e98283"),
    "V850": (4448, "76637655ce46acda3f1f987b1d2f16c1beb81344053c4b773d8fc4b3e30a0743"),
    "V855": (7923, "b44cca265763d592af144a9128482d39838a48f48defdb68a842e76e0945e30a"),
}
WINDOW = 120
RSS_BYTES = 256 * 1024 * 1024
API_CAP = 8192


def need(ok, issue):
    if not ok:
        raise ValueError(issue)


def read_exact(stream, pin):
    width, digest = pin
    raw = stream.read(width + 1)
    need(len(raw) == width and sha256(raw).hexdigest() == digest, "V856_PINNED_SOURCE")
    return raw


def defs(path, raw):
    ns = {"__name__": "_v856_definitions", "__file__": str(path)}
    exec(compile(raw, str(path), "exec"), ns)
    return ns


def pinned(path, name):
    with path.open("rb", buffering=0) as file:
        return read_exact(file, PINS[name])


def qpc(dll, name):
    value = ctypes.c_int64()
    method = getattr(dll, name)
    method.argtypes, method.restype = [ctypes.POINTER(ctypes.c_int64)], ctypes.c_int
    need(method(ctypes.byref(value)) and value.value > 0, "V856_OUTER_CLOCK")
    return value.value


def supervisor_roster(model_tools, kit, inputs, start, rate):
    need(sys.stdin.buffer.read(1) == b"X" and sys.stdin.buffer.read(1) == b"", "V856_RELEASE")
    selected = inputs["detached_candidate"]
    writer_path = Path(selected["path"])
    with ExitStack() as held:
        guards = model_tools["hold_originals"](held, kit, [*inputs["runtime"], *inputs["fixed"]])
        writer_original, _ = guards[str(writer_path)]
        writer = defs(writer_path, read_exact(writer_original, (selected["bytes"], selected["sha256"])))
        need(Path(sys.executable) == writer["PYTHON"], "V856_FIXED_INTERPRETER")
        model_file = held.enter_context(kit["hold_read"](MODEL))
        read_exact(model_file, PINS["model"])
        selected_file = held.enter_context(kit["hold_read"](SOURCE))
        read_exact(selected_file, PINS["selected"])
        before = writer["PreflightClockApi"]()
        deadline = writer["DeadlineController"](before, start, rate)
        validator = writer["PolicyValidator"](deadline)
        caps = {"io_attempts": 8192, "read_requested_bytes": 64 * 1024 * 1024,
                "read_returned_bytes": 64 * 1024 * 1024, "runtime_files": 152,
                "runtime_source_bytes": 64 * 1024 * 1024}
        validator.io.configure(caps, {"pre_qpc_" + key: value for key, value in caps.items()})
        before.configure(API_CAP)
        validator.require_runtime_read_floor(inputs["runtime"])
        for entry in inputs["runtime"]:
            validator.verify_source_file(entry["path"], entry["sha256"], entry["bytes"])
        for index, entry in enumerate(inputs["fixed"]):
            if index == 3:
                validator.read_pe_header()
            validator.read(entry["path"], entry["sha256"])
        billed = validator.io.snapshot(pre_qpc=True)
        need(len(validator.source_reads) == 166 and billed["totals"]["read_requested"] == 48923204,
             "V856_FIXED_ROSTER")
        # This settings object is confined to the already pinned ordinary model child.
        policy = {"_fixture_only": True, "_explicit_io": validator.io, "_policy_sha256": POLICY,
                  "_source_lock_sha256": PINS["selected"][1], "_validated_reads": validator.read_bytes,
                  "_source_read_records": validator.source_reads, "_pre_qpc_cost": billed,
                  "_windows_build": sys.getwindowsversion().build, "_t20_driver_output_root": str(T20),
                  "output_root": str(OUT), "child_argv": [str(sys.executable), "-I", "-S", "-B", "-u", "-X", "utf8", str(MODEL)],
                  "observer": {"max_api_calls": API_CAP, "max_samples": 128, "poll_ms": 1000,
                               "attribute_buffer_bytes": 4096, "pipe_buffer_bytes": 8192,
                               "pipe_chunk_bytes": 4096, "max_drain_chunks": 16},
                  "evidence": {"witness_bytes": 524288, "failure_reserve_bytes": 98304,
                               "max_record_bytes": 98304, "stdout_raw_bytes": 16384,
                               "stderr_raw_bytes": 8192, "failure_stdout_bytes": 1024},
                  "job": {"commit_limits_enabled": True, "process_commit_bytes": RSS_BYTES,
                          "job_commit_bytes": RSS_BYTES},
                  "resources": [{}, {}, {}, {}, {"approved_maximum": {
                       "child_peak_working_set_bytes": RSS_BYTES, "supervisor_peak_working_set_bytes": RSS_BYTES}}],
                  "t20_parent_readback_limits": {"calls": 512, "read_requested_bytes": 131081}}
        model_tools["bind_job_member_observer"](writer)

        termination = {}
        native_clock = ctypes.WinDLL("kernel32.dll", use_last_error=True, winmode=0x00000800)
        terminate_once = writer["JobController"].terminate

        def observe_job_termination(job, exit_code):
            if job.termination_requested:
                return terminate_once(job, exit_code)
            need(not termination, "V993_JOB_TERMINATION_SINGLE_ATTEMPT")
            termination.update(entered_qpc=qpc(native_clock, "QueryPerformanceCounter"), requested_exit=exit_code)
            try:
                return terminate_once(job, exit_code)
            finally:
                termination.update(returned_qpc=qpc(native_clock, "QueryPerformanceCounter"),
                                   termination_api_confirmed=job.termination_api_confirmed)

        writer["JobController"].terminate = observe_job_termination
        code = writer["supervise"](policy, start, rate, dict(before.counts))
        fact = {"state":"V993_ORIGINAL_JOB_TERMINATION_DIAGNOSTIC","start_qpc":start,"frequency_hz":rate,
                "instrumentation_extra_native_qpc_calls":2 if termination else 0,"termination":termination,
                "supervisor_exit":code,"formal_R47_starts":0}
        with (HERE / "original_job_termination.actual.json").open("xb",buffering=0) as receipt:
            body=(json.dumps(fact,ensure_ascii=False,indent=2)+"\n").encode("utf-8")
            need(receipt.write(body)==len(body),"V993_TERMINATION_RECORD_SHORT_WRITE")
            __import__("os").fsync(receipt.fileno())

        need(all(model_tools["stamp"](stream) == stamp for stream, stamp in guards.values()),
             "V856_SOURCE_IDENTITY_CHANGED")
    return code


def check_model(join):
    suspended, terminal, t20 = (join[key] for key in ("child_suspended", "child_terminal_and_job", "T20"))
    child = join["child_original"]
    with (HERE / "fixture.actual.json").open("rb", buffering=0) as source:
        raw = source.read(32769)
    need(len(raw) <= 32768, "V856_MODEL_RECEIPT_WIDTH")
    model = json.loads(raw)
    need(model["state"] == "PASS_NONFORMAL_R47_MODEL_28_AND_54_WITH_BOUND_T20"
         and not model["process_dispatch_refusals"] and len(model["exact_ordered_tests"]) == 28
         and model["variant_count"] == 54 and len(t20["files"]) == 8
         and t20["state_witness_sha256"] == model["full_witness"]["sha256"], "V856_MODEL_ROSTER")
    need(suspended["child_pid"] == child["pid"] and suspended["child_creation_time"] == child["created"]
         and suspended["membership_confirmed"] and terminal["terminal_job_members_final"]["listed"] == 0,
         "V856_ORIGINAL_MODEL_AND_JOB")
    need(all(sample["aggregate"]["total_processes"] == 1 and
             set(sample["aggregate"]["actual_job_members"]["pids"]) <= {child["pid"]}
             for sample in join["all_continuous_job_samples"]), "V856_EXTRA_JOB_MEMBER")
    for name, facts in t20["files"].items():
        need(all(facts[key] == model["files"][name][key] for key in ("bytes", "sha256", "file_index")),
             "V856_T20_ORIGINAL")
    return model


def observe(model_tools, collector, prior, tools, kit, routing, inputs, expected_sha):
    intent_path = HERE / "fixture.execution.intent.json"
    need(not intent_path.exists() and not OUT.exists() and not T20.exists(), "V856_ALREADY_ATTEMPTED")
    raw_source = Path(__file__).read_bytes()
    need(sha256(raw_source).hexdigest() == expected_sha, "V856_FIXTURE_SOURCE")
    archive_file = inputs["archive"]
    dll = ctypes.WinDLL("kernel32.dll", use_last_error=True, winmode=0x00000800)
    rate = qpc(dll, "QueryPerformanceFrequency")
    memory = {}
    save = collector["archive_lanes"]

    def capture_memory(helpers, proc, lanes, output, stem):
        if stem == "fixture":
            memory.update(tools["process_memory"](proc._handle))
        return save(helpers, proc, lanes, output, stem)

    collector["archive_lanes"] = capture_memory
    with ExitStack() as held:
        interpreter = held.enter_context(kit["hold_read"](Path(sys.executable)))
        profile = held.enter_context(kit["hold_read"](Path(sys.executable).with_name("python312._pth")))
        read_exact(interpreter, (107312, kit["EXE_SHA"]))
        read_exact(profile, (11, kit["PROFILE_SHA"]))
        archive_original = held.enter_context(kit["hold_read"](Path(archive_file["path"])))
        archive_shape = model_tools["stamp"](archive_original)
        need(archive_shape[0] == archive_file["identity"], "V856_PROTECTED_ARCHIVE_ID")
        archive = SimpleNamespace(**defs(Path(archive_file["path"]), read_exact(archive_original,
                    (archive_file["bytes"], archive_file["sha256"]))))
        intent = tools["document"](intent_path, {"ordinary_supervisor_max": 1, "ordinary_model_child_max": 1,
            "formal_starts": 0, "automatic_retries": 0, "fixture_source_sha256": expected_sha,
            "supervisor_sha256": inputs["detached_candidate"]["sha256"], "selected_sha256": PINS["selected"][1],
            "archive_identity": archive_file["identity"], "outer_window_seconds": WINDOW})
        deadline = monotonic_ns() + WINDOW * 1_000_000_000
        start = qpc(dll, "QueryPerformanceCounter")
        proc = subprocess.Popen([str(Path(sys.executable)), "-I", "-S", "-B", "-u", "-X", "utf8", str(Path(__file__).resolve()),
                                 "--supervisor", str(start), str(rate)], cwd=HERE,
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                bufsize=0, close_fds=True, creationflags=subprocess.CREATE_NO_WINDOW)
        raw, terminal = collector["collect_original"](prior, tools, kit, proc, deadline)
        raw_done = qpc(dll, "QueryPerformanceCounter")
        terminal.update(supervisor_source_sha256=inputs["detached_candidate"]["sha256"], same_original_memory=memory)
        terminal_ref = tools["document"](HERE / "fixture.terminal.actual.json", {**terminal, "intent": intent})
        receipt = routing["archive_original"](archive, terminal, raw["stdout"], raw["stderr"],
            policy_sha256=POLICY, supervisor_sha256=terminal["supervisor_source_sha256"],
            witness_path=OUT / "SUPERVISOR_WITNESS.jsonl", witness_cap=524288, record_cap=98304,
            stderr_cap=64, child_stream_caps={"stdout": 16384, "stderr": 8192}, hold_read=kit["hold_read"],
            clock={"start_qpc": str(start), "frequency_hz": str(rate), "after_raw_archive_qpc": str(raw_done)},
            model_join_sample_limit=128)
        need(model_tools["stamp"](archive_original) == archive_shape, "V856_ARCHIVE_ORIGINAL_CHANGED")
        regular = receipt.get("state") == "SUCCESS_RECEIPT_AND_ORIGINAL_STREAMS_BOUND"
        model = check_model(receipt["model_join"]) if regular else None
        summary = tools["document"](HERE / "archive.summary.actual.json", {
            "state": "ORDINARY_MODEL_ARCHIVE_READY" if regular else "UNKNOWN_NO_RETRY", "terminal": terminal_ref,
            "receipt": receipt, "model": model, "start_qpc": str(start), "raw_archive_qpc": str(raw_done),
            "frequency_hz": rate, "formal_starts": 0, "automatic_retries": 0})
    closed = qpc(dll, "QueryPerformanceCounter")
    state = "PASS_PROTECTED_R957_ORDINARY_MODEL_JOB_ARCHIVE" if regular and closed < start + WINDOW * rate else "UNKNOWN_NO_RETRY"
    helper = HERE.parent / "archive_live_tail.py"
    with helper.open("rb",buffering=0) as source:
        helper_body=read_exact(source,(5838, 'cf12c927cac3af8f868da9523ae21fe22ff4a4b63c3bb4fcfe51d0eb3ec1175a'))
    marker={"state": state,"archive_summary": summary,"start_qpc": str(start),
            "after_archive_close_qpc": str(closed),"frequency_hz": rate,
            "tail_marker_own_close_included": False,"ordinary_supervisor_remaining": 0,
            "formal_starts": 0,"automatic_retries": 0}
    defs(helper,helper_body)["write_marker"](HERE,marker,receipt,raw_done,closed,start,rate)
    print(state)
    return int(state == "UNKNOWN_NO_RETRY")


if __name__ == "__main__":
    model_path = ROOT / "G2_V834_R47_DETACHED_CONSOLE_JOB_CONTROL_V1" / "check_detached_job.py"
    model_tools = defs(model_path, pinned(model_path, "V834"))
    guard_path = ROOT / "G2_V855_R47_NONINTRUSIVE_TOKEN_IMAGE_OBSERVATION_V1" / "guard_without_shell.py"
    definitions = defs(guard_path, pinned(guard_path, "V855"))
    definitions["check_ordinary_primary"](model_tools["collector"]()["RUNTIME"])
    inputs = json.loads(pinned(SOURCE, "selected"))
    need(inputs["ordinary_only"] is True and inputs["model"]["path"] == str(MODEL), "V856_MODEL_SCOPE")
    tools = model_tools["collector"]()
    _, kit = tools["definitions"]("process")
    if len(sys.argv) == 4 and sys.argv[1] == "--supervisor":
        raise SystemExit(supervisor_roster(model_tools, kit, inputs, int(sys.argv[2]), int(sys.argv[3])))
    need(len(sys.argv) == 3 and sys.argv[1] == "--one-ordinary-fixture", "V856_ARGUMENTS")
    collector_path = ROOT / "G2_V842_R47_LOCAL_ARCHIVE_PATH_CORRECTION_V1" / "check_committed_close.py"
    collector = defs(collector_path, pinned(collector_path, "V842"))
    prior = collector["load_previous"]()
    drain_path=HERE.parent / "scoped_collector_drain.py"
    with drain_path.open("rb",buffering=0) as source:
        scoped_drain=read_exact(source,(1598,"f1c5e53ad1209892a43a6551c25278859d45c66ab03a5c6d0c3e82ceb2392b40"))
    exec(compile(scoped_drain,str(drain_path),"exec"),prior)
    collector["HERE"] = HERE
    route_path = ROOT / "G2_V850_R47_OUTER_TERMINAL_ARCHIVE_ROUTING_V1" / "terminal_archive.py"
    raise SystemExit(observe(model_tools, collector, prior, tools, kit, defs(route_path, pinned(route_path, "V850")),
                             inputs, sys.argv[2]))
