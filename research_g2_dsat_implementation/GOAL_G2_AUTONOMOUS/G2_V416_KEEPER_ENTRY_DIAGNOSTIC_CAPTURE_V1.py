"""Capture one fixed positive or wrong-frame control without losing terminal receipts."""

import ctypes
from ctypes import wintypes
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "G2_V416_KEEPER_ENTRY_DIAGNOSTIC_V1"
RUNTIME = r"D:\G2-CC02-FormalHostCode-V1\G2_PY312_MINZIP_V1"
KEEPER_SHA = "b62e4788d19f498a12c2d26aead799d35407d3018075141f3733710348bca6c8"
ENTRY_SHA = "e05dd7d6728f39b3e5126dfa31596894b43def5ec1c15c5ba4b8aaa223f5495e"


def need(value, why):
    if not value:
        raise RuntimeError(why)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(data):
    return (json.dumps(data, indent=2) + "\n").encode()


def seal(path, raw):
    with path.open("xb", buffering=0) as file:
        need(file.write(raw) == len(raw), "CAPTURE_SHORT_WRITE")
        os.fsync(file.fileno())
    return {"bytes": len(raw), "sha256": sha(raw)}


def main(mode):
    need(mode in ("good", "bad"), "FIXED_DIAGNOSTIC_CASE")
    receipt = OUT / f"{mode}.terminal.json"
    slot = OUT / f"{mode}.slot.json"
    files = [OUT / f"{mode}{separator}{tag}.raw"
             for separator in (".", "-entry-") for tag in ("stdout", "stderr")]
    need(not any(path.exists() for path in (slot, receipt, *files)), "CASE_ALREADY_USED")
    if mode == "bad":
        need(json.loads((OUT / "good.terminal.json").read_bytes())["state"] == "PASS_SCOPED_GOOD",
             "PRIOR_GOOD_CASE_REQUIRED")
    build = json.loads((OUT / "build.json").read_bytes())
    issuer, receiver = build["binary"], build["entry_diagnostic"]
    need(issuer["sha256"] == KEEPER_SHA and receiver["sha256"] == ENTRY_SHA, "FROZEN_BINARIES")
    for image in (issuer, receiver):
        raw = Path(image["path"]).read_bytes()
        need(len(raw) == image["bytes"] and sha(raw) == image["sha256"], "EXACT_DIAGNOSTIC_IMAGE")
    need(not Path(build["synthetic_frame_only_path"]).exists(), "FRAME_NAME_MUST_REMAIN_SYNTHETIC")

    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.SetDllDirectoryW.argtypes, k.SetDllDirectoryW.restype = [wintypes.LPCWSTR], wintypes.BOOL
    k.GetDllDirectoryW.argtypes = [wintypes.DWORD, wintypes.LPWSTR]
    k.GetDllDirectoryW.restype = wintypes.DWORD
    k.GetProcessTimes.argtypes = [wintypes.HANDLE] + [ctypes.POINTER(wintypes.FILETIME)] * 4
    k.GetProcessTimes.restype = wintypes.BOOL

    def times(handle):
        values = [wintypes.FILETIME() for _ in range(4)]
        if not k.GetProcessTimes(handle, *map(ctypes.byref, values)):
            raise ctypes.WinError(ctypes.get_last_error())
        return [str(v.dwLowDateTime + (v.dwHighDateTime << 32)) for v in values[:2]]

    def directory():
        buf = ctypes.create_unicode_buffer(1024)
        ctypes.set_last_error(0)
        count = k.GetDllDirectoryW(len(buf), buf)
        need(count < len(buf) and ctypes.get_last_error() == 0, "PROCESS_DIRECTORY_QUERY")
        return buf.value

    out = {"schema": "g2-v416-keeper-current-entry-diagnostic/1", "mode": mode,
           "state": "UNKNOWN_NO_RETRY", "formal_native_starts": 0, "entry_release_runs": 0}
    process = original = None
    terminal = False
    late = False
    seal(slot, encode({"keeper": issuer, "entry": receiver, "mode": mode, "max_starts": 1,
                       "protected_binary_starts": 0, "formal_quota_consumed": 0}))
    try:
        need(directory() == "" and k.SetDllDirectoryW(RUNTIME) and directory() == RUNTIME,
             "FIXED_DIAGNOSTIC_RUNTIME")
        try:
            process = subprocess.Popen([issuer["path"], f"--keeper-entry-{mode}", ENTRY_SHA],
                cwd=OUT, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                creationflags=subprocess.CREATE_NO_WINDOW)
            original = process._handle
            birth = times(original)
            out.update(keeper_starts=1, keeper_pid=process.pid, keeper_birth=birth)
        finally:
            out["launcher_directory_reset"] = bool(k.SetDllDirectoryW(None) and directory() == "")
        while True:
            try:
                stdout, stderr = process.communicate(timeout=20)
                terminal = True
                break
            except subprocess.TimeoutExpired:
                late = True
                mark = OUT / (mode + ".observation_timeout.json")
                if not mark.exists():
                    seal(mark, encode({"state": "ORIGINAL_RETAINED_NO_RETRY", "pid": process.pid, "birth": birth}))
                    print("KEEPER_ORIGINAL_RETAINED_NO_RETRY", flush=True)
        end = times(original)
        out.update(keeper_terminal=end, keeper_exit=process.returncode, keeper_stdout_eof=True,
                   keeper_stderr_eof=True, keeper_stdout=seal(files[0], stdout), keeper_stderr=seal(files[1], stderr),
                   observation_timeout=late)
        need(out["launcher_directory_reset"] and not late and not stderr and process.returncode == 0
             and end[0] == birth[0] and int(end[1]) > int(end[0]), "KEEPER_TERMINAL")
        actual = out["keeper"] = json.loads(stdout)
        need(actual["state"] == "PASS_COMPONENT" and actual["provider_count"] == 11 and actual["finals"]
             and actual["self_backing"] and actual["runtime_backing"] and actual["search_reset"]
             and not actual["formal_issuer_qualified"] and not actual["no_job"]
             and actual["entry_starts"] == 1 and actual["entry_terminal"] and actual["entry_launch_copies_closed"]
             and int(actual["entry_exited"]) > int(actual["entry_created"]) >= int(birth[0])
             and int(actual["entry_exited"]) <= int(end[1]) and actual["known_handles"] == 0
             and actual["formal_starts"] == 0 and actual["source_requests"] <= 16777216,
             "KEEPER_OBSERVATION")
        out["entry_files"] = {}
        for label, file in zip(("stdout", "stderr"), files[2:]):
            data = file.read_bytes()
            need(actual[label + "_eof"] and len(data) == actual[label + "_bytes"]
                 and sha(data) == actual[label + "_sha"], "ENTRY_ORIGINAL_STREAM_SEAL")
            out["entry_files"][label] = {"path": str(file), "bytes": len(data), "sha256": sha(data)}
        need(not files[3].read_bytes(), "ENTRY_STDERR")
        child = out["entry_diagnostic"] = json.loads(files[2].read_bytes())
        need(actual["entry_pe_extent"] == build["entry_pe_extent"]
             and actual["plan_peers_matched"] and actual["plan_sender_closed"]
             and actual["plan_writes"] == 1 and 0 < actual["plan_bytes"] <= 4096
             and not Path(build["synthetic_frame_only_path"]).exists(), "SYNTHETIC_FRAME_BOUND")
        need(child["issuer_pid"] == process.pid and child["issuer_created"] == birth[0]
             and child["frame_received"] and not child["issuer_authority_qualified"]
             and child["source_requests"] == 4096 and child["pending_count"] == 25
             and child["pending_closed"] == 25 and child["pending_unresolved"] == 0
             and child["known_handles"] == 0 and child["formal_starts"] == 0,
             "DIAGNOSTIC_CHILD_OBSERVATION")
        if mode == "good":
            need(actual["entry_exit"] & 0xFF000000 == 0x47000000 and child["state"] == "PASS"
                 and child["frame_bound"] and child["parent_checked"] and child["issuer_live_after"]
                 and int(child["observed_parent_pid"]) == process.pid
                 and child["unadopted_by_provider"] == 0 and child["provider_mask"] & (1 << 11),
                 "MATCHED_BIRTH_AND_PROVIDERS")
        else:
            need(actual["entry_exit"] == 4 and child["state"] == "INCOMPLETE" and not child["frame_bound"]
                 and child["issue"] == "JOINT_SYNTHETIC_BIRTH_DIGEST_MISMATCH"
                 and not child["parent_checked"] and child["unadopted_by_provider"] == 25,
                 "MISMATCH_CLOSED_BEFORE_ADOPTION")
        out["state"] = "PASS_SCOPED_" + mode.upper()
    except Exception as error:
        out["issue"] = {"type": type(error).__name__, "message": str(error)[:512]}
    finally:
        if original is not None and terminal:
            original.Close()
            out["original_keeper_handle_closed"] = True
        seal(receipt, encode(out))
        if original is not None and not terminal:
            import time
            while True:
                time.sleep(30)
    print(json.dumps({"state": out["state"], "issue": out.get("issue"), "keeper_exit": out.get("keeper_exit"),
                      "entry_exit": out.get("keeper", {}).get("entry_exit")}))
    return 0 if out["state"].startswith("PASS") else 2


if __name__ == "__main__":
    need(len(sys.argv) == 2, "EXPLICIT_MODE")
    raise SystemExit(main(sys.argv[1]))
