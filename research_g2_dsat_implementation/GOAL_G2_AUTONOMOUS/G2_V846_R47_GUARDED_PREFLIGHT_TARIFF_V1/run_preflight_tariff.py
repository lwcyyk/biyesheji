"""Measure the R845 clock and file-I/O tariff over the frozen R47 comparison roster."""

import ctypes
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RUNTIME = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R47_PY312_SOURCE_ONLY_V1\python.exe")
PINS = {
    "supervisor": ("G2_V845_R47_PREFLIGHT_REFUSAL_RECEIPT_V1/run_dsat_poison28_supervisor_r845.py",
                   "b154a69b7d104f9c2e216106ac5ea5e26f038a39342882c87b3bf548b2c95931"),
    "catalogue": ("G2_V836_R47_CURRENT_POLICY_INPUTS_ACTUAL_V1.json",
                  "f49809ea455e65c61b038125340a21df5c944e3e4255dc4d285fd4a32d7ba441"),
    "prefix": ("G2_V826_R47_RUNTIME_AND_FIXED_READS_ACTUAL_V1.json",
                "c1a7e4637aca0272a311fb1fe8512da4c8482514fcf8339254ccd6d1d3bee54b"),
    "suffix": ("G2_V826_R47_REMAINING_FIXED_READS_ACTUAL_V1.json",
                "84a5a03af3e11ff13699ec74e1136566140631ebaebd3756fe47539fc418a5dc"),
}
CAPS = {"io_attempts": 6000, "read_requested_bytes": 50 * 1024 * 1024,
        "read_returned_bytes": 50 * 1024 * 1024, "runtime_files": 152,
        "runtime_source_bytes": 50 * 1024 * 1024}
NATIVE_CAP = 6000


def need(ok, issue):
    if not ok:
        raise ValueError(issue)


def pinned(name):
    rel, digest = PINS[name]
    path = ROOT / rel
    with path.open("rb", buffering=0) as stream:
        data = stream.read(262145)
    need(len(data) <= 262144 and sha256(data).hexdigest() == digest, "V846_PINNED_INPUT")
    return path, data


def stamp(path, value):
    data = (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    with path.open("xb", buffering=0) as stream:
        need(stream.write(data) == len(data), "V846_EVIDENCE_SHORT_WRITE")
        os.fsync(stream.fileno())


def qpc(dll, name):
    value = ctypes.c_int64()
    method = getattr(dll, name)
    method.argtypes, method.restype = [ctypes.POINTER(ctypes.c_int64)], ctypes.c_int
    need(method(ctypes.byref(value)) and value.value > 0, "V846_OUTER_QPC")
    return value.value


def run_roster(validator, runtime, fixed, supervisor_path, supervisor_digest):
    validator.require_runtime_read_floor(runtime)
    for entry in runtime:
        validator.verify_source_file(entry["path"], entry["sha256"], entry["bytes"])
    for entry in fixed[:3]:
        validator.read(entry["path"], entry["gate"]["sha256"])
    validator.read_pe_header()
    need(validator.source_reads[-1]["state"] == "PE_HEADER_VERIFIED_NOT_FULL_HASH", "V846_PE_HEADER")
    for entry in fixed[3:]:
        if entry["role"] == "Supervisor":
            validator.read(supervisor_path, supervisor_digest)
        else:
            validator.read(entry["path"], entry["gate"]["sha256"])


def main(expected_source):
    need(Path(sys.executable) == RUNTIME and sys.version_info[:3] == (3, 12, 14)
         and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode,
         "V846_FIXED_RUNTIME")
    own = Path(__file__).read_bytes()
    need(sha256(own).hexdigest() == expected_source, "V846_DIAGNOSTIC_SOURCE")
    supervisor_path, supervisor = pinned("supervisor")
    _, catalogue = pinned("catalogue")
    _, prefix = pinned("prefix")
    _, suffix = pinned("suffix")
    runtime = json.loads(catalogue)["runtime_file_catalogue_reconstructed"]
    fixed = json.loads(prefix)["fixed_observation"] + json.loads(suffix)["suffix_objects"]
    need(len(runtime) == len({entry["path"] for entry in runtime}) == 152 and len(fixed) == 13
         and sum(entry["role"] == "Supervisor" for entry in fixed) == 1, "V846_ROSTER")
    scope = {"__name__": "_v846_r845_definitions", "__file__": str(supervisor_path)}
    exec(compile(supervisor, str(supervisor_path), "exec"), scope)
    # These are only diagnostic ceilings. No policy resolver or supervisor entry is called.
    stamp(HERE / "diagnostic.intent.json", {"source_bytes": len(own), "source_sha256": expected_source,
          "pinned_inputs": PINS, "io_caps": CAPS, "native_api_cap": NATIVE_CAP,
          "diagnostic_attempts_max": 1, "formal_starts": 0, "automatic_retries": 0})
    dll = ctypes.WinDLL("kernel32.dll", use_last_error=True, winmode=0x00000800)
    frequency = qpc(dll, "QueryPerformanceFrequency")
    start = qpc(dll, "QueryPerformanceCounter")
    clock = scope["PreflightClockApi"]()
    deadline = scope["DeadlineController"](clock, start, frequency)
    validator = scope["PolicyValidator"](deadline)
    clock.configure(NATIVE_CAP)
    validator.io.configure(CAPS, {"pre_qpc_" + key: value for key, value in CAPS.items()})
    issue = None
    try:
        run_roster(validator, runtime, fixed, supervisor_path, PINS["supervisor"][1])
    except Exception as error:
        issue = scope["error_record"](error, "DIAGNOSTIC_ROSTER")
    finish = qpc(dll, "QueryPerformanceCounter")
    source_rows = validator.source_reads
    snapshot = validator.io.snapshot(pre_qpc=True)
    totals = snapshot["totals"]
    close_calls = sum(row["attempts"] for name, row in snapshot["callsites"].items()
                      if name in {"PRE_QPC_COST/source.close", "PRE_QPC_COST/pe.close"})
    all_verified = (len(source_rows) == 166 and all(row["close_status"] == "RETURNED_SUCCESS" and
                    (row["state"] == "PE_HEADER_VERIFIED_NOT_FULL_HASH" if row["kind"] == "pe" else
                     row["state"] == "VERIFIED" and row["hash_complete"] and row["eof"]) for row in source_rows))
    counter_match = (clock.counts.get("QueryPerformanceFrequency") == 1 and
                     clock.counts.get("QueryPerformanceCounter") == 1 + totals.get("attempts", 0) - close_calls)
    state = "PASS_GUARDED_R47_PREFLIGHT_TARIFF_ONLY" if issue is None and all_verified and counter_match else "UNKNOWN_NO_RETRY"
    stamp(HERE / "route.actual.json", {"state": state, "issue": issue, "start_qpc": str(start),
          "finish_before_evidence_write_qpc": str(finish), "frequency_hz": frequency, "qpc_calls": clock.counts,
          "verified_roster": all_verified, "counter_match": counter_match, "close_calls": close_calls,
          "source_rows": source_rows, "meter": snapshot, "diagnostic_attempts": 1,
          "G2_role_starts": 0, "formal_starts": 0, "automatic_retries": 0})
    print(state)
    return int(state != "PASS_GUARDED_R47_PREFLIGHT_TARIFF_ONLY")


if __name__ == "__main__":
    need(len(sys.argv) == 2, "V846_ARGUMENTS")
    raise SystemExit(main(sys.argv[1]))
