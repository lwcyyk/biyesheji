"""Replay the two fixed R47 archives with a live, independent marker reader."""

import ctypes as ct
from hashlib import sha256
import json
from pathlib import Path
from queue import Queue
import subprocess
import sys
from threading import Thread
from types import SimpleNamespace


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
V884 = BASE / "G2_V884_R47_FAILURE_RECORD_CAP_BEFORE_ALLOCATION_V1"
V897 = BASE / "G2_V897_R47_TAIL_MARKER_CLOSE_WITNESS_V1"
ROUTES = ("V856", "V857")


def digest(data):
    return sha256(data).hexdigest()


def canonical(record):
    return (json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n").encode("ascii")


def pin_code(path, expected_sha=None):
    source = path.read_bytes()
    if expected_sha is not None:
        assert digest(source) == expected_sha, path.name
    namespace = {"__name__": "_known_archive_component", "__file__": str(path)}
    exec(compile(source, str(path), "exec", dont_inherit=True), namespace)
    return SimpleNamespace(**namespace)


def clock(io):
    def read_counter(name):
        function = io.api(name, io.wt.BOOL, ct.POINTER(ct.c_longlong))
        def value():
            stamp = ct.c_longlong()
            io.checked(function(ct.byref(stamp)))
            return stamp.value
        return value
    return read_counter("QueryPerformanceCounter"), read_counter("QueryPerformanceFrequency")()


def write_marker(io, path, raw):
    with io.file_handle(path, io.WRITE, 1, 1) as handle:
        count = io.wt.DWORD()
        io.checked(io.write_file(handle, ct.create_string_buffer(raw), len(raw), ct.byref(count), None))
        io.require(count.value == len(raw), "MARKER_SHORT_WRITE")
        io.checked(io.flush_file(handle))
        identity = io.file_id(handle)
    return {"identity": identity, "bytes": len(raw), "sha256": digest(raw)}


def inspect_marker(io, path, expected, epoch, qpc):
    size = expected["bytes"]
    io.require(type(size) is int and 0 < size <= 2048, "MARKER_INPUT_CAP")
    with io.file_handle(path, io.READ, 1, 3) as handle:
        opened = qpc()
        identity = io.file_id(handle)
        count = io.wt.DWORD()
        contents = ct.create_string_buffer(size)
        io.checked(io.read_file(handle, contents, size, ct.byref(count), None))
        io.require(count.value == size, "MARKER_SHORT_READ")
        raw = contents.raw
        io.checked(io.read_file(handle, contents, 1, ct.byref(count), None))
        io.require(count.value == 0, "MARKER_EXPECTED_EOF")
    closed = qpc()
    evidence = {k: epoch[k] for k in ("start_qpc", "frequency_hz")}
    evidence.update(identity=identity, bytes=size, sha256=digest(raw), eof=True, close_returned=True,
                    independent_open_qpc=opened, independent_close_qpc=closed,
                    file_calls=5, requested_marker_bytes=size + 1, qpc_calls=2)
    return evidence, json.loads(raw)


def replay(directory, io, qpc, rate):
    definitions = pin_code(V884 / "check_before_record_slice.py", "b43a2531c29cb2da2ce54fba2c8699918aef2bafd5d47f4d055ec68258cc7f93")
    archive = pin_code(V884 / "archive_receipt_r884.py", "fa787e683fe553ef3c700ea3f06dd3b8fc097f5fa5eb60ab653b4a077b0428cf")
    router = pin_code(V884 / "terminal_archive_v884.py", "fca8be11653ffda12e24be9ba7c02d483640addb527dd921bfa2f83c463b749e")
    for revision in ROUTES:
        start = qpc()
        outcome = definitions.replay(vars(archive), vars(router), revision)
        raw_archive = qpc()
        selected = {key: outcome[key] for key in ("state", "disposition", "witness_bytes", "retained_bytes",
                   "retained_unconfirmed_suffix_bytes", "witness_read_requested", "witness_requested") if key in outcome}
        summary = canonical({"scope": "R47_ARCHIVE_REPLAY_ONLY", "historical_run": revision, "archive": selected})
        io.put_new(directory / (revision + "_summary.json"), summary)
        meters = {"start_qpc": start, "frequency_hz": rate, "after_raw_archive_qpc": raw_archive,
                  "after_summary_close_qpc": qpc()}
        marker = {"revision": revision, "summary_sha256": digest(summary), "clock": meters}
        expected = write_marker(io, directory / (revision + "_marker.json"), canonical(marker))
        print(json.dumps({"marker": marker, "reference": expected}), flush=True)
    assert sys.stdin.buffer.readline() == b"finished\n"


def check(directory, io, qpc, rate):
    marker_gate = pin_code(HERE / "archive_marker_gate.py")
    cases, controls, issue = {}, {}, None
    writer = subprocess.Popen([sys.executable, "-I", "-S", "-B", "-u", str(Path(__file__).resolve()),
                               "--writer", str(directory)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, creationflags=subprocess.CREATE_NO_WINDOW)
    messages = Queue()
    raw = {"stdout": bytearray(), "stderr": bytearray()}
    eof = {"stdout": False, "stderr": False}

    def collect(name, pipe):
        for line in iter(lambda: pipe.readline(2049), b""):
            raw[name].extend(line)
            if name == "stdout":
                messages.put(line)
        eof[name] = True

    lanes = [Thread(target=collect, args=(name, getattr(writer, name)), daemon=True) for name in raw]
    for lane in lanes:
        lane.start()
    try:
        for revision in ROUTES:
            line = messages.get(timeout=10)
            assert len(line) <= 2048 and line.endswith(b"\n")
            frame = json.loads(line)
            marker, expected = frame["marker"], frame["reference"]
            assert marker["revision"] == revision and marker["clock"]["frequency_hz"] == rate
            with (directory / (revision + "_summary.json")).open("rb", buffering=0) as archive:
                summary = archive.read(2049)
                assert len(summary) <= 2048 and archive.read(1) == b""
            assert digest(summary) == marker["summary_sha256"]
            selected = json.loads(summary)
            assert selected["historical_run"] == revision and selected["scope"] == "R47_ARCHIVE_REPLAY_ONLY"
            observed, body = inspect_marker(io, directory / (revision + "_marker.json"), expected, marker["clock"], qpc)
            assert body == marker and writer.poll() is None
            result = marker_gate.assess_marker(selected["archive"], marker["clock"], expected, observed)
            cases[revision] = {"replayed_archive": selected["archive"], "clock": marker["clock"], "marker": expected,
                               "inspect": observed, "classification": result, "writer_still_live": True,
                               "summary_read_requested": 2050}
        early, late = (cases[key] for key in ROUTES)
        assert early["classification"]["disposition"] == "OBSERVED_ARCHIVE_AND_MARKER_CLOSE_BEFORE_DUE"
        assert late["classification"]["marker_read_close_before_hard_due"]
        assert late["classification"]["disposition"] == "UNKNOWN_NO_RETRY"
        inspect, epoch = early["inspect"], early["clock"]
        exactly_due = {**inspect, "independent_close_qpc": epoch["start_qpc"] + 120 * rate}
        def assess(observation):
            return marker_gate.assess_marker(early["replayed_archive"], epoch, early["marker"], observation)
        controls["exact_hard_cutoff"] = assess(exactly_due)["disposition"]
        assert controls["exact_hard_cutoff"] == "UNKNOWN_NO_RETRY"
        for name, observation, expected in (
            ("other_original", {**inspect, "identity": late["inspect"]["identity"]}, "R47_MARKER_ORIGINAL"),
            ("other_epoch", {**inspect, "start_qpc": epoch["start_qpc"] + 1}, "R47_MARKER_EPOCH"),
        ):
            try:
                assess(observation)
            except ValueError as error:
                assert str(error) == expected
                controls[name] = str(error)
            else:
                raise AssertionError(name)
        writer.stdin.write(b"finished\n")
        writer.stdin.close()
        assert writer.wait(timeout=10) == 0
    except Exception as error:
        issue = {"type": type(error).__name__, "detail": str(error)}
        if writer.poll() is None:
            writer.kill()
            writer.wait(timeout=10)
    finally:
        writer.stdin.close()
        for lane in lanes:
            lane.join(timeout=10)
        for name in raw:
            getattr(writer, name).close()
            io.put_new(HERE / ("writer." + name + ".raw"), raw[name])
    if issue is None and (not all(eof.values()) or not messages.empty() or raw["stderr"]):
        issue = {"type": "STREAMS", "detail": "WRITER_STREAM_COMPLETION"}
    state = "PASS_R47_ROUTED_ARCHIVE_AND_MARKER_GATE" if issue is None else "UNKNOWN_NO_RETRY"
    io.put_new(HERE / "routed_archive.controls.actual.json", canonical({
        "schema": "g2-v899-r47-routed-archive-marker/1", "state": state, "issue": issue,
        "cases": cases, "controls": controls, "writer_pid": writer.pid, "writer_exit": writer.returncode,
        "writer_stdout_eof": eof["stdout"], "writer_stderr_eof": eof["stderr"], "ordinary_replay_starts": 1,
        "formal_native_starts": 0, "formal_R47_starts": 0, "automatic_retries": 0,
        "scope": "Archive replay clock only; historical Supervisor and model run precede these epochs."}))
    print(state)
    return 0 if issue is None else 2


if __name__ == "__main__":
    io = pin_code(V897 / "check_marker_close.py", "abcf0924947c790f0cec540767ad335dbdc94bda10d63fb4de21f89e639de6f8")
    qpc, rate = clock(io)
    if len(sys.argv) == 3 and sys.argv[1] == "--writer":
        replay(Path(sys.argv[2]), io, qpc, rate)
    else:
        out = HERE / "fixture"
        out.mkdir()
        sys.exit(check(out, io, qpc, rate))
