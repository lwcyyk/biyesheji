"""Compare live Job limits and close per-original R47 memory evidence from V979."""

import ctypes
from hashlib import sha256
import json
import os
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CODE = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R47_PY312_SOURCE_ONLY_V1\r47_code")


def ref(path, raw):
    return {"path": str(path), "bytes": len(raw), "sha256": sha256(raw).hexdigest()}


def exact(path, digest):
    raw = path.read_bytes()
    datum = ref(path, raw)
    assert datum["sha256"] == digest, path
    return raw, datum


def definitions(path, digest):
    raw, datum = exact(path, digest)
    value = {"__name__": "_v981_readonly_definitions", "__file__": str(path)}
    exec(compile(raw, str(path), "exec"), value)
    return value, datum


def astext(path, digest):
    body, datum = exact(path, digest)
    return json.loads(body), datum


r957, writer = definitions(CODE / "run_dsat_poison28_supervisor_r957.py",
                            "58c270928f05632c1ec98010de4ed0d2dd994f7c8394162fc6507a25f30bc16d")
archive, archive_ref = definitions(CODE / "archive_receipt_r839.py",
                                   "72b747609516a39a8ab73bf789ce219f8b9780d0bd760046bd2512f27f35f908")
PROCESS_MEMORY, JOB_MEMORY, WORKING_SET = 0x100, 0x200, 0x1
COMMIT = 256 * 1024 * 1024


def check_job(enabled):
    api = r957["WindowsApi"](256)
    selected = {"CreateJobObjectW", "SetInformationJobObject", "QueryInformationJobObject", "CloseHandle"}
    api.functions = {name: api.functions[name] for name in selected}
    job = r957["JobController"](api)
    try:
        applied = job.create({"commit_limits_enabled": enabled,
                              "process_commit_bytes": COMMIT, "job_commit_bytes": COMMIT})
        current = r957["JOBOBJECT_EXTENDED_LIMIT_INFORMATION"]()
        api.check("QueryInformationJobObject", job.handle, 9, ctypes.byref(current), ctypes.sizeof(current), None)
        memory = job.accounting()
        assert memory["active_processes"] == memory["total_processes"] == 0
        bits = current.BasicLimitInformation.LimitFlags
        assert bits == applied.BasicLimitInformation.LimitFlags
        assert bool(bits & PROCESS_MEMORY) == bool(bits & JOB_MEMORY) == enabled
        assert not bits & WORKING_SET and current.BasicLimitInformation.ActiveProcessLimit == 1
        assert (current.ProcessMemoryLimit, current.JobMemoryLimit) == ((COMMIT, COMMIT) if enabled else (0, 0))
        values = {
            "commit_requested": enabled, "readback_flags": f"0x{bits:x}", "active_processes_limit": 1,
            "private_process_commit_limit_bytes": current.ProcessMemoryLimit,
            "job_commit_limit_bytes": current.JobMemoryLimit, "working_set_limit_flag": False,
            "active_and_total_processes_at_readback": 0,
        }
    finally:
        job.close()
    assert job.closed_confirmed and job.handle is None
    assert set(api.counts) <= selected
    return {**values, "calls": api.counts, "original_job_handle_closed": True}


v979 = ROOT / "G2_V979_R47_R957_CURRENT_MODEL_LIVE_TAIL_MARKERS_V1"
fixture, fixture_ref = astext(v979 / "fixture.frozen.json", "83da2a2b81c1b9324fdd9f4527ee061cad522280cfe81218b79b14739cb4ca6f")
assert fixture["formal_R47_starts"] == 0 and fixture["automatic_retries"] == 0
terminal_pins = {
    "normal": "ee8cef57bec679efef9abe17d0951067001f184f4adde92ecc57c0389c93975f",
    "first_failure": "04d273936722a8b6b49a84a77518e9ef104051edb04dc03b1bf6a1255050b38e",
}
summary_pins = {
    "normal": "5a60257d0f84946c2d4f82feb96c91ecb1f8a649924b65e1d4296c565d502662",
    "first_failure": "2493e7791d552dbb9c8074d3869491de4ae475cf30359f4ab9a57d8043946e43",
}


def measured(case):
    folder = v979 / case
    terminal, terminal_ref = astext(folder / "fixture.terminal.actual.json", terminal_pins[case])
    summary, summary_ref = astext(folder / "archive.summary.actual.json", summary_pins[case])
    audit, witness_ref = exact(folder / "supervisor_writes" / "SUPERVISOR_WITNESS.jsonl", summary["receipt"]["witness_sha256"])
    assert terminal["supervisor_source_sha256"] == writer["sha256"]
    assert terminal["same_original_handle"] and terminal["original_close_returned"] and terminal["stdout_EOF"] and terminal["stderr_EOF"]
    assert terminal["terminal"]["pid"] == terminal["birth"]["pid"] and terminal["terminal"]["created"] == terminal["birth"]["created"]
    assert int(terminal["terminal"]["exited"]) > int(terminal["birth"]["created"])
    if case == "normal":
        final = json.loads(audit.splitlines()[-1])
        marker = {"bytes": len(audit), "sequence": final["seq"], "sha256": final["sha256"]}
        assert archive["verify_prefix"](audit, marker) == "FINAL_RECEIPT"
    else:
        stdout, _ = exact(folder / "fixture.stdout.raw", terminal["stdout"]["sha256"])
        frame = json.loads(stdout)
        assert frame["child_terminal"] and frame["final_witness_committed"] is False
        marker = frame["prefix"]
        assert archive["verify_prefix"](audit, marker) != "FINAL_RECEIPT"
    events = [json.loads(line) for line in audit[:marker["bytes"]].splitlines()]
    joined = {stage: [event["value"] for event in events if event["stage"] == stage]
              for stage in ("ADMITTED", "CHILD_SUSPENDED", "RESOURCE_AFTER_EXIT")}
    admitted, = joined["ADMITTED"]
    created, = joined["CHILD_SUSPENDED"]
    stopped, = joined["RESOURCE_AFTER_EXIT"]
    assert admitted["supervisor_pid"] == terminal["birth"]["pid"]
    assert str(admitted["supervisor_creation_time"]) == terminal["birth"]["created"]
    assert created["membership_confirmed"] is True and stopped["after_confirmed_exit"] is True
    assert stopped["SIMULTANEOUS_TREE_PEAK"] == "UNKNOWN"
    job = stopped["JOB_AGGREGATE_IO"]
    assert job["active_processes"] == job["actual_job_members"]["listed"] == 0 and job["total_processes"] == 1
    assert job["memory_units"] == "COMMITTED_BYTES"
    if case == "normal":
        assert final["value"]["child_pid"] == created["child_pid"]
        assert final["value"]["child_creation_time"] == created["child_creation_time"]
    else:
        assert frame["child_pid"] == created["child_pid"] and frame["child_created"] == str(created["child_creation_time"])
        assert frame["supervisor_pid"] == terminal["birth"]["pid"] and frame["supervisor_created"] == terminal["birth"]["created"]
    parent = terminal["same_original_memory"]
    child = stopped["CHILD_PROCESS_IO"]["memory"]
    earlier_parent = stopped["SUPERVISOR_PROCESS_IO"]["memory"]
    assert parent["state"] == "KERNEL_COUNTERS_RETURNED"
    assert parent["peak_ws"] >= earlier_parent["PeakWorkingSetSize"] and parent["peak_commit"] >= earlier_parent["PeakPagefileUsage"]
    assert child["PeakPagefileUsage"] <= job["JobPeakMemoryUsage"]
    per_process = [parent["peak_ws"], child["PeakWorkingSetSize"]]
    assert all(isinstance(value, int) and value > 0 for value in per_process)
    return {"terminal": terminal_ref, "summary": summary_ref, "witness": witness_ref,
            "supervisor_peak_working_set_bytes": parent["peak_ws"],
            "child_peak_working_set_bytes": child["PeakWorkingSetSize"],
            "sum_working_set_peak_lower_bytes": max(per_process),
            "sum_working_set_peak_upper_bytes": sum(per_process),
            "supervisor_peak_commit_bytes": parent["peak_commit"], "child_peak_commit_bytes": child["PeakPagefileUsage"],
            "job_peak_commit_bytes": job["JobPeakMemoryUsage"], "simultaneous_sum_exact": "UNKNOWN",
            "child_original": {"pid": created["child_pid"], "created": created["child_creation_time"]},
            "observed_job_total_processes": 1, "scope": "One supervisor through original terminal and one model child."}


trials = {case: measured(case) for case in terminal_pins}
assert trials["normal"]["sum_working_set_peak_upper_bytes"] == 94035968
assert trials["first_failure"]["sum_working_set_peak_upper_bytes"] == 93691904
checks = {key: check_job(enabled) for key, enabled in (("enabled", True), ("disabled", False))}
assert checks["enabled"]["readback_flags"] == "0x2308" and checks["disabled"]["readback_flags"] == "0x2008"
result = {
    "schema": "g2-v981-r47-current-R5-enforcement-scope/1",
    "state": "EMPTY_JOB_LIMIT_READBACK_AND_CURRENT_MODEL_WORKING_SET_ENVELOPE",
    "sources": [writer, archive_ref, fixture_ref], "trials": trials, "live_empty_job_control": checks,
    "R5_actual_contract_difference": "The optional Job fields are child-side commit limits. Neither profile sets JOB_OBJECT_LIMIT_WORKINGSET; the separately observed supervisor is outside that Job.",
    "observed_working_set_scope": "Max of lifetime maxima lower-bounds the peak sum; sum of lifetime maxima upper-bounds it for these two originals. No synchronized peak value was measured.",
    "remaining": ["formal supervisor and driver readiness/caps", "external archive owner memory", "approved formal R5"],
    "formal_R5_approved": None, "formal_R47_starts": 0, "formal_native_starts": 0, "formal_native_remaining": 1,
    "new_child_starts": 0, "protected_writes": 0, "automatic_retries": 0,
}
with (HERE / "R5_enforcement_scope.actual.json").open("xb") as output:
    output.write((json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    output.flush()
    os.fsync(output.fileno())
print(json.dumps({"state": result["state"], "normal_upper": 94035968, "failure_upper": 93691904,
                  "job_flags": [checks["enabled"]["readback_flags"], checks["disabled"]["readback_flags"]]}))
