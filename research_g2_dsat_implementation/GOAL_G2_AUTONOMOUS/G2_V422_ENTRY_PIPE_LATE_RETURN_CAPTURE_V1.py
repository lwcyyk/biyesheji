"""Observe actual pipe backpressure, one attempt per declared schedule."""

import ctypes as c
from ctypes import wintypes as w
import hashlib
import json
import msvcrt
import os
from pathlib import Path
import queue
import subprocess
import sys
import threading
import time

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "G2_V422_ENTRY_PIPE_LATE_RETURN_V1"
BINARY_SHA = "e2548ae00613626b9b30277c20419229d84c833be6f1d1ca130142f8d94b7680"
LOGICAL = 196608


def need(condition, why):
    if not condition:
        raise RuntimeError(why)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def seal(path, value):
    raw = value if isinstance(value, bytes) else (json.dumps(value, indent=2) + "\n").encode()
    with path.open("xb", buffering=0) as file:
        need(file.write(raw) == len(raw), "SHORT_SEAL")
        os.fsync(file.fileno())
    return {"bytes": len(raw), "sha256": sha(raw)}


def main(schedule):
    modes = ("drain_immediately", "drain_after_cutoff")
    need(schedule in modes, "FROZEN_SCHEDULE")
    delayed = schedule == modes[1]
    if delayed:
        saved = json.loads((OUT / (modes[0] + ".actual.json")).read_bytes())
        need(saved["state"] == "PASS_SCOPED", "EARLY_CASE_REQUIRED")
    build = json.loads((OUT / "build.json").read_bytes())
    exe = Path(build["binary"]["path"])
    body = exe.read_bytes()
    need(len(body) == build["binary"]["bytes"] and sha(body) == build["binary"]["sha256"] == BINARY_SHA,
         "FROZEN_PROBE")
    wire = bytes(10 if i % 4096 == 4095 else 65 + i % 26 for i in range(LOGICAL)).replace(b"\n", b"\r\n")
    need(len(wire) == build["output_bound"] == 196656, "FROZEN_PAYLOAD_LENGTH")
    receipt = OUT / (schedule + ".actual.json")
    slot = OUT / (schedule + ".slot")
    need(not slot.exists() and not receipt.exists(), "NO_RETRY")

    k = c.WinDLL("kernel32", use_last_error=True)
    k.QueryPerformanceCounter.argtypes = [c.POINTER(c.c_longlong)]
    k.QueryPerformanceCounter.restype = w.BOOL
    k.QueryPerformanceFrequency.argtypes = [c.POINTER(c.c_longlong)]
    k.QueryPerformanceFrequency.restype = w.BOOL
    k.PeekNamedPipe.argtypes = [w.HANDLE, w.LPVOID, w.DWORD, w.LPDWORD, w.LPDWORD, w.LPDWORD]
    k.PeekNamedPipe.restype = w.BOOL
    k.GetProcessTimes.argtypes = [w.HANDLE] + [w.LPFILETIME] * 4
    k.GetProcessTimes.restype = w.BOOL
    k.WaitForSingleObject.argtypes, k.WaitForSingleObject.restype = [w.HANDLE, w.DWORD], w.DWORD

    def ticks():
        value = c.c_longlong()
        need(k.QueryPerformanceCounter(c.byref(value)), "PARENT_QPC")
        return value.value

    def identity(handle):
        times = [w.FILETIME() for _ in range(4)]
        need(k.GetProcessTimes(handle, *map(c.byref, times)), "ORIGINAL_PROCESS_TIMES")
        return [str(x.dwLowDateTime + (x.dwHighDateTime << 32)) for x in times[:2]]

    def visible(pipe):
        n = w.DWORD()
        ok = k.PeekNamedPipe(pipe, None, 0, None, c.byref(n), None)
        return {"win32": 0 if ok else c.get_last_error(), "bytes": n.value}

    result = {"state": "UNKNOWN_NO_RETRY", "schedule": schedule, "actual_starts": 0,
              "formal_native_starts": 0, "expected_physical_bytes": len(wire), "expected_stdout_sha256": sha(wire)}
    seal(slot, {"schedule": schedule, "max_starts": 1, "binary": build["binary"],
                "formal_native_starts": 0})
    proc = original = None
    terminal = False
    armed_raw = b""
    phase_error = None
    try:
        proc = subprocess.Popen([str(exe)], cwd=OUT, stdin=subprocess.DEVNULL,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               creationflags=subprocess.CREATE_NO_WINDOW)
        original = proc._handle
        birth = identity(original)
        result.update(actual_starts=1, pid=proc.pid, created=birth[0])
        supply = queue.Queue(maxsize=1)

        def await_arm():
            try:
                supply.put(proc.stderr.readline(4096))
            except Exception as error:
                supply.put(error)

        arm_reader = threading.Thread(target=await_arm, daemon=True)
        arm_reader.start()
        try:
            while True:
                try:
                    delivered = supply.get(timeout=4)
                    break
                except queue.Empty:
                    # No second consumer or launch while this actual reader is in flight.
                    if not (OUT / (schedule + ".await_arm.json")).exists():
                        seal(OUT / (schedule + ".await_arm.json"),
                             {"state": "SAME_CHILD_AND_ARM_READER_RETAINED", "pid": proc.pid})
        finally:
            arm_reader.join()
        if isinstance(delivered, Exception):
            raise delivered
        armed_raw = delivered
        try:
            armed = result["armed"] = json.loads(armed_raw)
            frequency = c.c_longlong()
            need(k.QueryPerformanceFrequency(c.byref(frequency)), "PARENT_FREQUENCY")
            cutoff = armed["cutoff"]
            need(armed["state"] == "ARMED" and armed["qpc_frequency"] == frequency.value
                 and armed["physical_bytes"] == len(wire) and armed["logical_bytes"] == LOGICAL,
                 "SAME_QPC_AND_PAYLOAD")
            pipe = msvcrt.get_osfhandle(proc.stdout.fileno())
            while ticks() < cutoff:
                sample = visible(pipe)
                after = ticks()
                if sample["bytes"]:
                    result["first_nonconsuming_prefix"] = {"qpc_after": after, **sample}
                    break
                if sample["win32"] != 0:
                    break
                time.sleep(.001)
            need("first_nonconsuming_prefix" in result
                 and result["first_nonconsuming_prefix"]["qpc_after"] < cutoff, "NO_PREFIX_BEFORE_CUTOFF")
            if delayed:
                target = cutoff + frequency.value // 5
                while ticks() < target:
                    time.sleep(.005)
            result["before_drain"] = {"qpc": ticks(), "wait": k.WaitForSingleObject(original, 0),
                                      **visible(pipe)}
        except Exception as error:
            phase_error = {"type": type(error).__name__, "message": str(error)[:512]}
        observed_timeout = False
        while True:
            try:
                stdout, stderr = proc.communicate(timeout=8)
                terminal = True
                break
            except subprocess.TimeoutExpired:
                if not observed_timeout:
                    seal(OUT / (schedule + ".wait.json"),
                         {"state": "SAME_ORIGINAL_RETAINED_NO_RETRY", "pid": proc.pid, "created": birth[0]})
                observed_timeout = True
        t = identity(original)
        result.update(terminal=t, exit=proc.returncode, stdout_eof=True, stderr_eof=True,
                      stdout=seal(OUT / (schedule + ".stdout.raw"), stdout),
                      stderr=seal(OUT / (schedule + ".stderr.raw"), armed_raw + stderr))
        need(not phase_error and not observed_timeout and t[0] == birth[0] and int(t[1]) > int(t[0]),
             "TIMING_AND_ORIGINAL_TERMINAL")
        facts = result["write_observation"] = json.loads(stderr)
        need(facts["state"] == "OBSERVED" and facts["timings_known"] and facts["win32_returned"]
             and facts["native_writes"] == 1 and facts["requested"] == facts["returned"] == len(wire)
             and facts["charged_requested"] == facts["known_returned"] == len(wire)
             and stdout == wire and facts["before"] < cutoff, "NATIVE_WRITE_AND_EXACT_PAYLOAD")
        prior = result["before_drain"]
        if delayed:
            need(prior["qpc"] >= cutoff and prior["wait"] == 258 and 0 < prior["bytes"] < len(wire)
                 and facts["after"] >= prior["qpc"] and not facts["entry_accepted"]
                 and facts["issue"] == "ENTRY_STDOUT_DEADLINE" and proc.returncode == 2,
                 "DELAYED_NATIVE_COMPLETION")
        else:
            need(prior["qpc"] < cutoff and facts["after"] < cutoff and facts["entry_accepted"]
                 and not facts["issue"] and proc.returncode == 0, "EARLY_NATIVE_COMPLETION")
        result["state"] = "PASS_SCOPED"
    except Exception as error:
        result["issue"] = {"type": type(error).__name__, "message": str(error)[:512], "arm_scope": phase_error}
    finally:
        if original is not None and terminal:
            original.Close()
            result["original_closed"] = True
        seal(receipt, result)
        if original is not None and not terminal:
            while True:
                time.sleep(30)
    print(json.dumps({"state": result["state"], "schedule": schedule, "exit": result.get("exit"),
                      "bytes": result.get("stdout", {}).get("bytes"), "issue": result.get("issue")}))
    return 0 if result["state"] == "PASS_SCOPED" else 2


if __name__ == "__main__":
    need(len(sys.argv) == 2, "SCHEDULE_ARGUMENT")
    raise SystemExit(main(sys.argv[1]))
