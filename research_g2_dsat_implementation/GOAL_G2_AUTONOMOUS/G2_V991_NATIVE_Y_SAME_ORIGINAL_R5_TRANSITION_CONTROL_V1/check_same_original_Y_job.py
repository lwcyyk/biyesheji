"""Observe whether the live empty Y Job keeps its commit limits after a working-set request."""

import ctypes
from hashlib import sha256
import json
import os
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def record(name, value):
    path = HERE / name
    raw = (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    return {"path": str(path), "bytes": len(raw), "sha256": sha256(raw).hexdigest()}


prior_dir = ROOT / "G2_V990_NATIVE_V971_R5_Y_SCOPE_AND_CURRENT_KERNEL_CONTROL_V1"
prior_source = prior_dir / "check_current_native_Y_R5.py"
prior_raw = prior_source.read_bytes()
assert sha256(prior_raw).hexdigest() == "ed5c9932bdfe947430a700c214d0e510b727a5bff2aac159f3c73b27f9b26dc8"
stop_path = prior_dir / "first_stop.actual.json"
stop = json.loads(stop_path.read_bytes())
assert stop["state"] == "UNKNOWN_NO_RETRY" and stop["full_Y_result"] == "UNKNOWN"

# Reuse the pinned source and actor checks, with neither older Job probe.
limit = prior_raw.index(b"\n\ndef probe(")
ns = {"__name__": "_v991_pinned_Y_definitions", "__file__": str(prior_source)}
exec(compile(prior_raw[:limit], str(prior_source), "exec"), ns)
win, abi = ns["win"], ns["api_source"]["JOBOBJECT_EXTENDED_LIMIT_INFORMATION"]
limits = ns["limits"]
actor = {"pid": os.getpid(), "windows_build": sys.getwindowsversion().build,
         "ordinary": ns["is_admin"] == 0, "in_job": bool(ns["in_job"].value)}
first_record = record("ordinary_actor.actual.json", actor)


def request(job, phase, working_set):
    settings = abi()
    bits = settings.BasicLimitInformation
    bits.LimitFlags = 0x308 | int(working_set)
    bits.ActiveProcessLimit = limits["ACTIVE_LIMIT"]
    bits.MinimumWorkingSetSize = limits["WS_MIN"] if working_set else 0
    bits.MaximumWorkingSetSize = limits["WS_MAX"] if working_set else 0
    settings.ProcessMemoryLimit = limits["PROCESS_COMMIT"]
    settings.JobMemoryLimit = limits["TREE_COMMIT"]
    returned, error = win.call("SetInformationJobObject", job, 9, ctypes.byref(settings), ctypes.sizeof(settings))
    issued = record(phase + ".set.actual.json", {"phase": phase, "requested_limit_flags": bits.LimitFlags,
                                               "returned": bool(returned), "winerror": int(error)})
    saved = abi()
    win.check("QueryInformationJobObject", job, 9, ctypes.byref(saved), ctypes.sizeof(saved), None)
    counts = ns["api_source"]["JOBOBJECT_BASIC_ACCOUNTING_INFORMATION"]()
    win.check("QueryInformationJobObject", job, 1, ctypes.byref(counts), ctypes.sizeof(counts), None)
    assert counts.TotalProcesses == counts.ActiveProcesses == 0
    actual = {"flags": saved.BasicLimitInformation.LimitFlags,
              "active_process_limit": saved.BasicLimitInformation.ActiveProcessLimit,
              "minimum_working_set_bytes": saved.BasicLimitInformation.MinimumWorkingSetSize,
              "maximum_working_set_bytes": saved.BasicLimitInformation.MaximumWorkingSetSize,
              "process_commit_bytes": saved.ProcessMemoryLimit,
              "job_commit_bytes": saved.JobMemoryLimit}
    result = {"set_return": issued, "returned": bool(returned), "winerror": int(error),
              "readback": actual, "active_and_total_processes": 0}
    return result, record(phase + ".readback.actual.json", result)


job = win.handle("CreateJobObjectW", None, None)
try:
    before, before_record = request(job, "commit_only_baseline", False)
    assert before["returned"] and before["readback"]["flags"] == 0x308
    assert before["readback"]["process_commit_bytes"] == limits["PROCESS_COMMIT"]
    assert before["readback"]["job_commit_bytes"] == limits["TREE_COMMIT"]
    after, after_record = request(job, "add_Y_working_set", True)
    if after["returned"]:
        assert after["readback"] == {**before["readback"], "flags": 0x309,
                                     "minimum_working_set_bytes": limits["WS_MIN"],
                                     "maximum_working_set_bytes": limits["WS_MAX"]}
        transition = "WORKING_SET_BITS_APPLIED"
    elif after["readback"] == before["readback"]:
        transition = "WORKING_SET_REQUEST_REFUSED_AND_PRIOR_COMMIT_LIMITS_RETAINED"
    else:
        transition = "WORKING_SET_REQUEST_REFUSED_WITH_DIFFERENT_READBACK"
finally:
    win.close(job)

result = {
    "schema": "g2-v991-native-Y-R5-same-empty-original/1",
    "state": "ORDINARY_Y_JOB_TRANSITION_OBSERVED_AND_ORIGINAL_CLOSED",
    "bound_native_build": ns["build_ref"], "uncompleted_V990_control": stop["entry"],
    "previous_stop": {"path": str(stop_path), "sha256": sha256(stop_path.read_bytes()).hexdigest()},
    "actor": first_record, "same_unnamed_job": True, "job_stayed_empty": True, "original_closed": True,
    "commit_baseline": before_record, "working_set_change": after_record, "transition": transition,
    "working_set_returned": after["returned"], "working_set_winerror": after["winerror"],
    "selected_api_calls": win.counts, "source_Y_limits": limits,
    "scope": "A fresh empty Job using the current ordinary process. Neither privilege adjustment nor substantive role creation was attempted.",
    "current_source_scope": {
        "ROOT": "Y creation-time membership and verified hard working set before resume",
        "S": "original Y member checked and working set re-read before resume",
        "outside_Y": ["Entry", "issuer", "Observer"],
        "guardian": "P-side settings separately verified by S, not part of the ordinary empty Job transition",
    },
    "formal_R5_approved": None, "formal_native_starts": 0, "formal_native_remaining": 1,
    "new_child_starts": 0, "protected_writes": 0, "automatic_retries": 0,
}
record("native_Y_same_original.actual.json", result)
print(json.dumps({"state": result["state"], "transition": transition, "working_set_winerror": after["winerror"]}))
