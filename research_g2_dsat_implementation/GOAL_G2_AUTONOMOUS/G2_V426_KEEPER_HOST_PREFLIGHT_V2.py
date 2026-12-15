"""One source-only Keeper run from the existing verified administrator console."""

import ctypes as c
from ctypes import wintypes as w
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import types

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "G2_V417_KEEPER_PREFLIGHT_V1"
CODE = Path(r"D:\G2-CC02-FormalHostCode-V1")
KEEPER = CODE / "g2_native_source_keeper_v1.exe"
KEEPER_SHA = "ffa5cf1f9db0eac284b6630096c1b81d9be5213c28eabdc1a183fcbbffdf1201"
KEEPER_FILE_ID = "ea66413a664109312b041c00000001000000000000000000"
KEEPER_BYTES = 37376
CONSOLE = r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
CONSOLE_PID = 30756
CONSOLE_CREATED = "134406621264898708"
RUNTIME = CODE / "G2_PY312_MINZIP_V1"
SLOT = OUT / "outside_host_preflight.slot.json"
ACTUAL = OUT / "outside_host_preflight.actual.json"


def need(ok, why):
    if not ok:
        raise RuntimeError(why)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def seal(path, value):
    body = value if isinstance(value, bytes) else (json.dumps(value, indent=2) + "\n").encode()
    need(len(body) <= 65536, "RECEIPT_CAP")
    with path.open("xb", buffering=0) as out:
        need(out.write(body) == len(body), "SHORT_WRITE")
        os.fsync(out.fileno())
    return {"bytes": len(body), "sha256": sha(body)}


def load_sdk():
    path = CODE / "cc02_windows_host_1a8397bec67994ad.py"
    with path.open("rb", buffering=0) as stream:
        data = stream.read(262145)
    need(len(data) <= 262144 and sha(data) ==
         "1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d", "SDK_SOURCE")
    sdk = types.ModuleType("_v417_keeper_host_read_only")
    sdk.__file__ = str(path)
    sys.modules[sdk.__name__] = sdk
    exec(compile(data, str(path), "exec"), sdk.__dict__)
    limits = sdk.default_limits()
    limits["R2"].update(work_calls=256, tail_calls=64, work_read_bytes=262144, tail_read_bytes=32768)
    return sdk, sdk.Win32(sdk.new_budget(limits))


def main():
    # A tool process cannot substitute for the previously verified outside host.
    need(os.getppid() == CONSOLE_PID, "RUN_FROM_EXISTING_ADMIN_CONSOLE_30756")
    need(not SLOT.exists() and not ACTUAL.exists(), "PREFLIGHT_ALREADY_USED")
    sdk, api = load_sdk()
    own = sdk.verified_admin(api, job_free=True)
    api.budget.charge("open_bound_admin_console_query_wait")
    console = sdk.OwnedHandle(api, api.OpenProcess(0x101000, False, CONSOLE_PID), "admin_console_query_wait")
    try:
        facts = api.fingerprint(console, expected_pid=CONSOLE_PID)
        need(facts["image"].casefold() == CONSOLE.casefold() and str(facts["created"]) == CONSOLE_CREATED
             and facts["exited"] == 0 and not facts["in_job"], "CONSOLE_ORIGINAL_CHANGED")
    finally:
        console.close()
    guard, observed = sdk.hash_and_pin(api, KEEPER, KEEPER_SHA)
    k = c.WinDLL("kernel32", use_last_error=True)
    k.SetDllDirectoryW.argtypes, k.SetDllDirectoryW.restype = [w.LPCWSTR], w.BOOL
    k.GetDllDirectoryW.argtypes, k.GetDllDirectoryW.restype = [w.DWORD, w.LPWSTR], w.DWORD
    k.GetProcessTimes.argtypes, k.GetProcessTimes.restype = [w.HANDLE] + [w.LPFILETIME] * 4, w.BOOL
    k.IsProcessInJob.argtypes, k.IsProcessInJob.restype = [w.HANDLE, w.HANDLE, w.LPBOOL], w.BOOL
    k.K32GetProcessMemoryInfo.argtypes = [w.HANDLE, c.c_void_p, w.DWORD]
    k.K32GetProcessMemoryInfo.restype = w.BOOL

    def directory():
        p = c.create_unicode_buffer(1024)
        c.set_last_error(0)
        n = k.GetDllDirectoryW(len(p), p)
        need(n < len(p) and c.get_last_error() == 0, "PROCESS_LOCAL_DIRECTORY_QUERY")
        return p.value

    def stamp(handle):
        values = [w.FILETIME() for _ in range(4)]
        need(k.GetProcessTimes(handle, *map(c.byref, values)), "ORIGINAL_PROCESS_TIMES")
        return [str(v.dwLowDateTime + (v.dwHighDateTime << 32)) for v in values[:2]]

    def loadings(handle):
        raw = c.create_string_buffer(80)
        raw[:4] = (80).to_bytes(4, "little")
        if not k.K32GetProcessMemoryInfo(handle, raw, 80):
            return {"available": False, "win32": c.get_last_error()}
        return {"available": True, "peak_working": int.from_bytes(raw[8:16], "little"),
                "peak_pagefile": int.from_bytes(raw[64:72], "little")}

    output = {"state": "UNKNOWN_NO_RETRY", "parent_console": facts, "launcher": own,
              "FileID": KEEPER_FILE_ID, "keeper_sha256": KEEPER_SHA,
              "formal_issuer_qualified": False, "formal_quota_consumed": 0}
    child = original = None
    ended = False
    issued = False
    start = time.monotonic_ns()
    try:
        need(observed["identity"] == KEEPER_FILE_ID and observed["bytes"] == KEEPER_BYTES,
             "FILE_CUSTODY_MISMATCH")
        before = api.identity(guard, KEEPER)
        descriptor = api.descriptor(guard)
        need(descriptor["owner"] == "S-1-5-32-544" and descriptor["protected"], "CODE_DACL")
        need(directory() == "", "UNEXPECTED_LAUNCHER_DLL_DIRECTORY")
        seal(SLOT, {"source_only": True, "child_starts_max": 1,
                    "launcher_pid": os.getpid(), "keeper_sha": KEEPER_SHA, "FileID": KEEPER_FILE_ID,
                    "formal_native_starts_max": 0})
        try:
            need(k.SetDllDirectoryW(str(RUNTIME)) and directory() == str(RUNTIME), "EXACT_RUNTIME_DIRECTORY")
            issued = True
            child = subprocess.Popen([str(KEEPER), "--keeper-preflight", KEEPER_SHA],
                    cwd=OUT, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                    creationflags=subprocess.CREATE_NO_WINDOW)
            original = child._handle
            birth = stamp(original)
            job = w.BOOL()
            need(k.IsProcessInJob(original, None, c.byref(job)), "KEEPER_JOB_QUERY")
            output.update(keeper_pid=child.pid, keeper_birth=birth[0], keeper_in_job=bool(job.value))
        finally:
            output["launcher_DLL_directory_restored"] = bool(k.SetDllDirectoryW(None) and directory() == "")
        late = False
        while True:
            try:
                stdout, stderr = child.communicate(timeout=20)
                ended = True
                break
            except subprocess.TimeoutExpired:
                if not late:
                    seal(OUT / "outside_host_preflight.timeout.json",
                         {"state": "SAME_ORIGINAL_RETAINED_NO_RETRY", "pid": child.pid, "created": birth[0]})
                late = True
        terminal = stamp(original)
        output.update(keeper_terminal=terminal, keeper_exit=child.returncode,
            stdout=seal(OUT / "outside_host_preflight.stdout.raw", stdout),
            stderr=seal(OUT / "outside_host_preflight.stderr.raw", stderr), dual_eof=True,
            keeper_lifetime_peak=loadings(original), current_observer_timeout=late)
        need(api.identity(guard, KEEPER) == before and api.descriptor(guard)["sha256"] == descriptor["sha256"],
             "PROTECTED_KEEPER_ORIGINAL_FINAL")
        output["keeper_original_file_held_through_terminal"] = True
        need(not late and not stderr and not job.value and child.returncode == 0
             and terminal[0] == birth[0] and int(terminal[1]) > int(terminal[0]),
             "KEEPER_NOT_CONFIRMED")
        snapshot = output["keeper"] = json.loads(stdout)
        need(snapshot["state"] == "PASS_SOURCE_PREFLIGHT_ONLY" and snapshot["self_backing"]
             and snapshot["provider_count"] == 11 and snapshot["protected_chain_count"] == 3
             and snapshot["protected_chain_rechecked"] and snapshot["runtime_backing"]
             and snapshot["search_reset"] and snapshot["finals"]
             and snapshot["known_handles"] == snapshot["entry_starts"] == snapshot["formal_starts"] == 0
             and not snapshot["formal_issuer_qualified"] and snapshot["no_job"]
             and output["launcher_DLL_directory_restored"], "KEEPER_SCOPE_RECEIPT")
        output["state"] = "PASS_OUTSIDE_SOURCE_PREFLIGHT_ONLY"
    except Exception as error:
        output["issue"] = {"type": type(error).__name__, "message": str(error)[:512]}
    finally:
        output.update(keeper_launch_invocations=int(issued), elapsed_ns=time.monotonic_ns()-start,
                      formal_native_starts=0)
        if original is not None and not ended:
            seal(ACTUAL, output)
            while True:
                time.sleep(30)
        if original is not None:
            original.Close()
            output["original_process_dispose_returned"] = True
        guard.close()
        output["observer_meter"] = api.budget.snapshot()
        output["observer_live_handles"] = api.budget.live_handles
        need(output["observer_live_handles"] == 0, "OBSERVER_CLOSE_UNCONFIRMED")
        seal(ACTUAL, output)
    print(output["state"], flush=True)
    return 0 if output["state"].startswith("PASS_") else 2


if __name__ == "__main__":
    need(len(sys.argv) == 1, "NO_INPUT_ARGUMENTS")
    raise SystemExit(main())
