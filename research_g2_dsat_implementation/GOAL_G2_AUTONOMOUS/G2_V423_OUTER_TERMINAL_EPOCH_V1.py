"""Exercise the three deadline verdicts on retained original process handles."""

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

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "G2_V423_OUTER_TERMINAL_EPOCH_V1"
PYTHON = Path(r"C:\Program Files\Python314\python.exe")
PYTHON_SHA = "467014615a5255aca450ae88100dd2caf887da87657f00e3c2171ec44a685aec"
SCHEDULES = ("on_time", "proved_late", "first_terminal_seen_late")
BODY = {"stdout": b"fixed-terminal-stdout\r\n", "stderr": b"fixed-terminal-stderr\r\n"}
CHILD = (
    "import msvcrt,os\n"
    "msvcrt.setmode(1,os.O_BINARY)\n"
    "msvcrt.setmode(2,os.O_BINARY)\n"
    "assert os.write(1,b'fixed-terminal-stdout\\r\\n')==23\n"
    "assert os.write(2,b'fixed-terminal-stderr\\r\\n')==23\n"
    "assert os.read(0,1)==b'Q'\n"
)


def need(condition, reason):
    if not condition:
        raise RuntimeError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def seal(path, value):
    raw = value if isinstance(value, bytes) else (json.dumps(value, indent=2) + "\n").encode()
    need(len(raw) <= 16384, "FIXTURE_RECORD_CAP")
    with path.open("xb", buffering=0) as file:
        need(file.write(raw) == len(raw), "FIXTURE_SHORT_WRITE")
        os.fsync(file.fileno())
    return {"bytes": len(raw), "sha256": sha(raw)}


def classify(deadline, epoch, original, waits, evidence, exit_code):
    """Use conservative bounds. FILETIME supplies identity only."""
    if type(deadline) is not int or deadline <= 0 or not epoch or not original or not waits:
        return "UNKNOWN"
    previous = 0
    known_signaled = False
    for sample in waits:
        if sample["epoch"] != epoch or sample["original"] != original:
            return "UNKNOWN"
        if not previous <= sample["before"] <= sample["after"]:
            return "UNKNOWN"
        if sample["result"] not in (0, 258) or (known_signaled and sample["result"] != 0):
            return "UNKNOWN"
        previous = sample["after"]
        known_signaled |= sample["result"] == 0
    if any(sample["result"] == 258 and sample["before"] >= deadline for sample in waits):
        return "LATE_TERMINAL_PROVED"
    if (exit_code == 0 and any(sample["result"] == 0 and sample["after"] < deadline for sample in waits)
            and evidence.get("epoch") == epoch and evidence.get("original") == original
            and evidence.get("stdout_eof") is True and evidence.get("stderr_eof") is True
            and evidence.get("raw_identity_verified") is True
            and all(type(evidence.get(key)) is int and 0 < evidence[key] < deadline
                    for key in ("drained_upper", "raw_sealed_upper", "original_close_upper"))
            and evidence["drained_upper"] <= evidence["raw_sealed_upper"] <= evidence["original_close_upper"]):
        return "TIMELY_LOCAL_COMPLETION_OBSERVED"
    return "UNKNOWN"


def stage(schedule, expected_source):
    need(schedule in SCHEDULES and len(expected_source) == 64, "EXPLICIT_SCOPE")
    need(sha(Path(__file__).read_bytes()) == expected_source, "FIXTURE_SOURCE")
    need(sha(PYTHON.read_bytes()) == PYTHON_SHA, "FIXTURE_RUNTIME")
    if not OUT.exists():
        OUT.mkdir()
    slot = OUT / (schedule + ".slot")
    target = OUT / (schedule + ".actual.json")
    need(not slot.exists() and not target.exists(), "NO_RETRY")
    for earlier in SCHEDULES[:SCHEDULES.index(schedule)]:
        prior = json.loads((OUT / (earlier + ".actual.json")).read_bytes())
        need(prior["state"] == "PASS_SCOPED", "PREVIOUS_SCHEDULE_UNCONFIRMED")

    kernel = c.WinDLL("kernel32", use_last_error=True)
    kernel.QueryPerformanceCounter.argtypes = [c.POINTER(c.c_longlong)]
    kernel.QueryPerformanceCounter.restype = w.BOOL
    kernel.QueryPerformanceFrequency.argtypes = [c.POINTER(c.c_longlong)]
    kernel.QueryPerformanceFrequency.restype = w.BOOL
    kernel.GetProcessTimes.argtypes = [w.HANDLE] + [w.LPFILETIME] * 4
    kernel.GetProcessTimes.restype = w.BOOL
    kernel.WaitForSingleObject.argtypes, kernel.WaitForSingleObject.restype = [w.HANDLE, w.DWORD], w.DWORD
    kernel.PeekNamedPipe.argtypes = [w.HANDLE, w.LPVOID, w.DWORD, w.LPDWORD, w.LPDWORD, w.LPDWORD]
    kernel.PeekNamedPipe.restype = w.BOOL
    frequency = c.c_longlong()
    need(kernel.QueryPerformanceFrequency(c.byref(frequency)) and frequency.value > 999, "QPC_FREQUENCY")

    def qpc():
        value = c.c_longlong()
        need(kernel.QueryPerformanceCounter(c.byref(value)), "QPC")
        return value.value

    def times(handle):
        values = [w.FILETIME() for _ in range(4)]
        need(kernel.GetProcessTimes(handle, *map(c.byref, values)), "ORIGINAL_PROCESS_TIMES")
        return [str(t.dwLowDateTime + (t.dwHighDateTime << 32)) for t in values[:2]]

    def available(consumer):
        count = w.DWORD()
        handle = msvcrt.get_osfhandle(consumer.fileno())
        need(kernel.PeekNamedPipe(handle, None, 0, None, c.byref(count), None), "RAW_PREFIX_PEEK")
        return count.value

    seal(slot, {"case": schedule, "one_start": True, "source_sha256": expected_source,
                "fixture_runtime_sha256": PYTHON_SHA, "child_source_sha256": sha(CHILD.encode()),
                "formal_native_starts": 0, "retry": False})
    result = {"state": "UNKNOWN_NO_RETRY", "schedule": schedule, "actual_starts": 0,
              "formal_native_starts": 0, "waits": [], "FILETIME_used_for_identity_only": True}
    proc = handle = None
    terminal = False
    release_issued = False
    try:
        proc = subprocess.Popen([str(PYTHON), "-I", "-S", "-B", "-u", "-X", "utf8", "-c", CHILD],
                                cwd=OUT, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                creationflags=subprocess.CREATE_NO_WINDOW)
        handle = proc._handle
        birth = times(handle)
        start = qpc()
        deadline = start + 2 * frequency.value
        epoch = f"fixture-observer:{os.getpid()}:{start}:{frequency.value}"
        original = f"{proc.pid}:{birth[0]}"
        result.update(actual_starts=1, original=original, pid=proc.pid, birth=birth,
                      qpc_epoch=epoch, qpc_frequency=frequency.value, cutoff=deadline)

        def observe_wait():
            before = qpc()
            status = kernel.WaitForSingleObject(handle, 0)
            after = qpc()
            result["waits"].append({"epoch": epoch, "original": original,
                                    "before": before, "after": after, "result": status})
            need(status in (0, 258), "NATIVE_WAIT_UNKNOWN")
            return status

        def pause_to(target_tick):
            while qpc() < target_tick:
                time.sleep(.005)

        while qpc() < deadline:
            seen = {"stdout": available(proc.stdout), "stderr": available(proc.stderr)}
            tick = qpc()
            if all(seen[k] == len(v) for k, v in BODY.items()):
                result["complete_nonconsuming_peek"] = {"upper": tick, "bytes": seen}
                break
            time.sleep(.002)
        need(result.get("complete_nonconsuming_peek", {}).get("upper", deadline) < deadline,
             "FIXTURE_OUTPUT_NOT_AVAILABLE_BEFORE_CUTOFF")
        if schedule == "first_terminal_seen_late":
            release_issued = True
            need(proc.stdin.write(b"Q") == 1, "RELEASE_SHORT_WRITE")
            proc.stdin.flush()
            proc.stdin.close()
            proc.stdin = None
            result["release_upper_qpc"] = qpc()
            pause_to(deadline + frequency.value // 5)
            need(observe_wait() == 0, "FIRST_OBSERVATION_NOT_TERMINAL")
            command = None
        else:
            if schedule == "proved_late":
                pause_to(deadline + frequency.value // 5)
                need(observe_wait() == 258, "EXPECTED_ORIGINAL_NOT_TERMINAL")
            command = b"Q"
        observed_late = False
        while True:
            try:
                if command is not None:
                    release_issued = True
                out, err = proc.communicate(input=command, timeout=8)
                terminal = True
                break
            except subprocess.TimeoutExpired:
                command = None
                if not observed_late:
                    seal(OUT / (schedule + ".timeout.json"),
                         {"state": "SAME_ORIGINAL_RETAINED_NO_RETRY", "original": original})
                observed_late = True
        drained = qpc()
        need(observe_wait() == 0, "ORIGINAL_NOT_TERMINAL_AFTER_COMMUNICATE")
        end = times(handle)
        result.update(exit=proc.returncode, terminal=end, timeout=observed_late,
                      stdout=seal(OUT / (schedule + ".stdout.raw"), out),
                      stderr=seal(OUT / (schedule + ".stderr.raw"), err),
                      drained_upper=drained, stdout_eof=True, stderr_eof=True)
        need((OUT / (schedule + ".stdout.raw")).read_bytes() == out
             and (OUT / (schedule + ".stderr.raw")).read_bytes() == err, "RAW_READBACK")
        result["raw_sealed_upper"] = qpc()
        need(end[0] == birth[0] and int(end[1]) > int(end[0]) and proc.returncode == 0
             and not observed_late and out == BODY["stdout"] and err == BODY["stderr"], "EXACT_TERMINAL_AND_STREAMS")
        handle.Close()
        handle = None
        result["original_close_upper"] = qpc()
        evidence = {"epoch": epoch, "original": original, "stdout_eof": True, "stderr_eof": True,
                    "raw_identity_verified": True, "drained_upper": drained,
                    "raw_sealed_upper": result["raw_sealed_upper"],
                    "original_close_upper": result["original_close_upper"]}
        verdict = classify(deadline, epoch, original, result["waits"], evidence, result["exit"])
        need(classify(deadline, epoch, "different", result["waits"], evidence, 0) == "UNKNOWN",
             "WRONG_ORIGINAL_MUST_NOT_COUNT")
        need(classify(deadline, epoch+"other", original, result["waits"], evidence, 0) == "UNKNOWN",
             "OTHER_CLOCK_EPOCH_MUST_NOT_COUNT")
        expect = {"on_time": "TIMELY_LOCAL_COMPLETION_OBSERVED",
                  "proved_late": "LATE_TERMINAL_PROVED",
                  "first_terminal_seen_late": "UNKNOWN"}[schedule]
        result["verdict"] = verdict
        need(verdict == expect, "DIFFERENT_CONTROL_VERDICT")
        result["state"] = "PASS_SCOPED"
    except Exception as error:
        result["issue"] = {"type": type(error).__name__, "message": str(error)[:512]}
        if handle is not None and not terminal:
            try:
                command = None if release_issued else b"Q"
                recovered_stdout, recovered_stderr = proc.communicate(input=command, timeout=8)
                terminal = True
                result["failure_terminal"] = times(handle)
                result["failure_exit"] = proc.returncode
                seal(OUT / (schedule + ".failure.stdout.raw"), recovered_stdout)
                seal(OUT / (schedule + ".failure.stderr.raw"), recovered_stderr)
            except Exception as cleanup_error:
                result["cleanup_issue"] = str(cleanup_error)[:256]
    finally:
        if handle is not None and terminal:
            handle.Close()
            result["failure_original_closure_returned"] = True
            handle = None
        seal(target, result)
        if handle is not None:
            while True:
                time.sleep(30)
    print(json.dumps({"schedule": schedule, "state": result["state"], "verdict": result.get("verdict"),
                      "exit": result.get("exit"), "issue": result.get("issue")}))
    return 0 if result["state"] == "PASS_SCOPED" else 2


if __name__ == "__main__":
    need(len(sys.argv) == 3, "SCHEDULE_AND_SHA")
    raise SystemExit(stage(sys.argv[1], sys.argv[2]))
