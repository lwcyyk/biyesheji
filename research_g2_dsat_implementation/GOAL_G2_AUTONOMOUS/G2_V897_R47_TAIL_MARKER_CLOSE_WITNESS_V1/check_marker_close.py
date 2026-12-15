"""Exercise one ordinary writer and two fixed, non-authorizing marker files."""

import ctypes as ct
from contextlib import contextmanager
from ctypes import wintypes as wt
from hashlib import sha256
import json
from pathlib import Path
import queue
import subprocess
import sys
from threading import Thread
from time import perf_counter_ns, sleep


HERE = Path(__file__).resolve().parent
SAMPLE = HERE.parent / "G2_V856_R47_PROTECTED_MODEL_JOB_ARCHIVE_V1" / "archive.tail.actual.json"
SAMPLE_SHA = "822ab9785932b1e7e1cfabe3f768795369afd0ad4e79ef774218c5d5de89262b"
LABELS = ("early", "held_past_due")
READ, WRITE = 0x80000000, 0x40000000
kernel = ct.WinDLL("kernel32", use_last_error=True)


def api(name, result, *params):
    function = getattr(kernel, name)
    function.argtypes, function.restype = params, result
    return function


open_file = api("CreateFileW", wt.HANDLE, wt.LPCWSTR, wt.DWORD, wt.DWORD, wt.LPVOID,
                wt.DWORD, wt.DWORD, wt.HANDLE)
close_file = api("CloseHandle", wt.BOOL, wt.HANDLE)
info = api("GetFileInformationByHandleEx", wt.BOOL, wt.HANDLE, ct.c_int, wt.LPVOID, wt.DWORD)
read_file = api("ReadFile", wt.BOOL, wt.HANDLE, wt.LPVOID, wt.DWORD, ct.POINTER(wt.DWORD), wt.LPVOID)
write_file = api("WriteFile", wt.BOOL, wt.HANDLE, wt.LPVOID, wt.DWORD, ct.POINTER(wt.DWORD), wt.LPVOID)
flush_file = api("FlushFileBuffers", wt.BOOL, wt.HANDLE)


def require(condition, issue):
    if not condition:
        raise RuntimeError(issue)


def checked(ok):
    if not ok:
        raise ct.WinError(ct.get_last_error())


@contextmanager
def file_handle(path, access, share, disposition):
    handle = open_file(str(path), access, share, None, disposition, 0x80, None)
    checked(handle != ct.c_void_p(-1).value)
    try:
        yield handle
    finally:
        checked(close_file(handle))


def file_id(handle):
    identifier = (ct.c_ubyte * 24)()
    checked(info(handle, 18, identifier, len(identifier)))
    return bytes(identifier).hex()


def sample():
    data = SAMPLE.read_bytes()
    require(len(data) == 584 and sha256(data).hexdigest() == SAMPLE_SHA, "SAMPLE_PIN")
    return data


def writer(directory):
    data = sample()
    for label in LABELS:
        require(sys.stdin.buffer.readline() == b"prepare\n", "WRITER_PREPARE")
        with file_handle(directory / (label + ".json"), WRITE, 1, 1) as handle:
            count = wt.DWORD()
            checked(write_file(handle, ct.create_string_buffer(data), len(data), ct.byref(count), None))
            require(count.value == len(data), "WRITER_SHORT")
            checked(flush_file(handle))
            print(json.dumps({"prepared": label, "identity": file_id(handle)}), flush=True)
            require(sys.stdin.buffer.readline() == b"close\n", "WRITER_CLOSE")
        print(json.dumps({"closed": label, "writer_return_ns": str(perf_counter_ns())}), flush=True)
    require(sys.stdin.buffer.readline() == b"exit\n", "WRITER_EXIT")


def check_share_conflict(path):
    try:
        with file_handle(path, READ, 1, 3):
            pass
    except OSError as error:
        if error.winerror == 32:
            return perf_counter_ns(), error.winerror
        raise
    raise RuntimeError("EXPECTED_CONFLICTING_ORIGINAL")


def read_marker(path, share, identity, data):
    with file_handle(path, READ, share, 3) as handle:
        opened = perf_counter_ns()
        require(file_id(handle) == identity, "MARKER_IDENTITY")
        contents = ct.create_string_buffer(len(data) + 1)
        read = wt.DWORD()
        checked(read_file(handle, contents, len(contents), ct.byref(read), None))
        require(contents.raw[:read.value] == data, "MARKER_BYTES")
        checked(read_file(handle, contents, 1, ct.byref(read), None))
        require(read.value == 0, "MARKER_EOF")
    return {"identity": identity, "open_ns": str(opened), "read_close_ns": str(perf_counter_ns()),
            "bytes": len(data), "sha256": SAMPLE_SHA, "read_requests": len(data) + 2, "eof": True}


def put_new(path, data):
    with path.open("xb") as target:
        require(target.write(data) == len(data), "EVIDENCE_SHORT")


def observer():
    data = sample()
    self_sha = sha256(Path(__file__).read_bytes()).hexdigest()
    directory = HERE / "fixture"
    directory.mkdir()
    put_new(HERE / "fixture.intent.json", json.dumps({"source_sha256": self_sha, "sample_sha256": SAMPLE_SHA,
            "ordinary_writer_limit": 1, "formal_starts": 0, "automatic_retries": 0}).encode())
    report = {"schema": "g2-v897-r47-marker-close-fixture/1", "cases": {}, "source_sha256": self_sha,
              "formal_starts": 0, "automatic_retries": 0, "ordinary_writer_launches": 1,
              "historical_v857": "UNKNOWN_NO_RETRY", "state": "UNKNOWN_NO_RETRY"}
    writer_proc = subprocess.Popen([sys.executable, "-I", "-S", "-B", "-u", str(Path(__file__).resolve()),
                                    "--writer", str(directory)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, creationflags=subprocess.CREATE_NO_WINDOW)
    messages = queue.Queue()
    raw = {"stdout": bytearray(), "stderr": bytearray()}
    eof = {"stdout": False, "stderr": False}

    def collect(name, pipe):
        for line in iter(pipe.readline, b""):
            raw[name].extend(line)
            if name == "stdout":
                messages.put(line)
        eof[name] = True

    threads = [Thread(target=collect, args=(name, getattr(writer_proc, name)), daemon=True) for name in raw]
    for thread in threads:
        thread.start()

    def send(command):
        writer_proc.stdin.write(command + b"\n")
        writer_proc.stdin.flush()

    try:
        for label in LABELS:
            path = directory / (label + ".json")
            record = report["cases"][label] = {}
            send(b"prepare")
            receipt = json.loads(messages.get(timeout=5))
            require(receipt["prepared"] == label, "MARKER_PREPARE_ORDER")
            identity = receipt["identity"]
            held_read = read_marker(path, 3, identity, data)
            start = perf_counter_ns()
            early = label == "early"
            due = start + (3_000_000_000 if early else 100_000_000)
            record.update(due_ns=str(due), visible_while_open=held_read)
            if not early:
                sleep((due - start) / 1_000_000_000)
            fail_start = perf_counter_ns()
            conflict_tick, code = check_share_conflict(path)
            record.update(conflict_call_start_ns=str(fail_start), conflict_return_ns=str(conflict_tick), winerror=code)
            require(early or fail_start >= due, "LATE_CONFLICT_MUST_BEGIN_AFTER_DUE")
            send(b"close")
            ack = json.loads(messages.get(timeout=5))
            require(ack["closed"] == label, "MARKER_CLOSE_ORDER")
            closed_read = read_marker(path, 1, identity, data)
            alive = writer_proc.poll() is None
            record.update(writer_reported_close_ns=ack["writer_return_ns"], independent_read=closed_read,
                          writer_still_live_after_read=alive)
            require(alive and conflict_tick <= int(ack["writer_return_ns"]) <= int(closed_read["open_ns"]),
                    "CLOSE_OBSERVATION_ORDER")
            require(not early or int(closed_read["open_ns"]) < due, "EARLY_CLOSE_UPPER_BOUND")
            record["disposition"] = "CLOSE_BOUNDED_BEFORE_DUE" if early else "HELD_AT_OBSERVATION_AFTER_DUE"
        send(b"exit")
        require(writer_proc.wait(timeout=5) == 0, "WRITER_TERMINAL")
        report["state"] = "PASS_MARKER_CLOSE_FIXTURE_ONLY"
    except Exception as error:
        report["issue"] = {"type": type(error).__name__, "message": str(error)}
    finally:
        if writer_proc.poll() is None:
            writer_proc.kill()
            writer_proc.wait(timeout=5)
        for thread in threads:
            thread.join(timeout=5)
        report.update(writer_pid=writer_proc.pid, writer_exit=writer_proc.returncode, streams={})
        writer_proc.stdin.close()
        for name, contents in raw.items():
            getattr(writer_proc, name).close()
            put_new(HERE / ("writer." + name + ".raw"), contents)
            report["streams"][name] = {"eof": eof[name], "bytes": len(contents), "sha256": sha256(contents).hexdigest()}
        if not all(eof.values()):
            report["state"] = "UNKNOWN_NO_RETRY"
        put_new(HERE / "fixture.actual.json", (json.dumps(report, indent=2) + "\n").encode())
    print(report["state"])
    return 0 if report["state"] == "PASS_MARKER_CLOSE_FIXTURE_ONLY" else 2


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--writer":
        writer(Path(sys.argv[2]))
    else:
        sys.exit(observer())
