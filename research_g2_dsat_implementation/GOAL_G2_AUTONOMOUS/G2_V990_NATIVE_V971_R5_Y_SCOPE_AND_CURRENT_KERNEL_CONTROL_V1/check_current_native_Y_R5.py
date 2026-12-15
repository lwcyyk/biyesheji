"""Check current Y Job source coverage and two live empty-job settings."""

import ctypes
from hashlib import sha256
import json
import os
from pathlib import Path
import re


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
V971 = ROOT / "G2_V971_NATIVE_ISSUER_TRACE_AUTHORIZATION_SAME_BUILD_V1"


def pinned(path, digest):
    raw = path.read_bytes()
    measured = sha256(raw).hexdigest()
    assert measured == digest, path
    return raw, {"path": str(path), "bytes": len(raw), "sha256": measured}


def staged_source(manifest, leaf):
    expected, = (item["candidate"] for item in manifest["staged_sources"]
                 if Path(item["candidate"]["path"]).relative_to(V971 / "CANDIDATE").as_posix() == leaf)
    raw, info = pinned(Path(expected["path"]), expected["sha256"])
    assert info == expected
    return raw


raw_build, build_ref = pinned(V971 / "native_same_build.actual.json",
                              "7ca25514671386036260b0488ce88621524c01ed90e050c42502efd979bfde14")
build = json.loads(raw_build)
assert build["state"] == "PASS_FOUR_BOUND_NATIVE_BUILDS" and build["native_role_starts"] == 0
entry = staged_source(build, "Entry/entry_candidate.c")
dispatch = staged_source(build, "Entry/g2_native_entry_dispatch_v3.h")
birth = staged_source(build, "Entry/g2_native_root_birth_v3.h")
root = staged_source(build, "ROOT/root_candidate.c")
supervisor = staged_source(build, "S/supervisor_candidate.c")
issuer = staged_source(build, "issuer/live_issuer.c")

limits = {}
for name in ("ACTIVE_LIMIT", "WS_MIN", "WS_MAX", "PROCESS_COMMIT", "TREE_COMMIT"):
    pattern = rb"(?m)^#define G2_ENTRY_Y_" + name.encode() + rb" (\d+)U\s*$"
    value, = re.findall(pattern, dispatch)
    limits[name] = int(value)
assert limits == {"ACTIVE_LIMIT": 6, "WS_MIN": 204800, "WS_MAX": 67108864,
                  "PROCESS_COMMIT": 134217728, "TREE_COMMIT": 805306368}
assert b"PROC_THREAD_ATTRIBUTE_JOB_LIST, &birth->job" in birth
assert b"!set_and_verify_ws(birth->process, ws_min, ws_max" in birth
assert b"g2_verify_suspended_root(&dispatch->birth" in dispatch and b"g2_resume_verified_root(&dispatch->birth" in dispatch
assert dispatch.index(b"g2_verify_suspended_root(&dispatch->birth") < dispatch.index(b"g2_resume_verified_root(&dispatch->birth")
assert b"ENTRY_JOB_MEMBERSHIP" in root and b"ENTRY_ROOT_HARD_WS" in root
assert b"ROOT_Y_S_BIRTH_MEMBERSHIP" in root and b"!set_and_verify_ws(C.process,204800,67108864" in root
assert b"QUOTA_LIMITS_HARDWS_MAX_ENABLE" in supervisor and b"GUARDIAN_EXACT_LIMITS_OR_RESTORE" in supervisor
assert b"ActiveProcessLimit=4;info.BasicLimitInformation.MinimumWorkingSetSize=C.ws_min" in supervisor
assert b"IsProcessInJob((HANDLE)(LONG_PTR)-1,NULL,&member)" in entry
assert b"IsProcessInJob((HANDLE)(LONG_PTR)-1,NULL,&in_job)" in issuer
assert b"IsProcessInJob(observer_original,NULL,&member)" in issuer

prior_single_path = ROOT / "G2_V657_NATIVE_R5_LIVE_JOB_CONTROLS_V1" / "live_r5_job.actual.json"
prior_aggregate_path = ROOT / "G2_V658_NATIVE_R5_AGGREGATE_JOB_LIFETIME_V1" / "aggregate_job.actual.json"
single, single_ref = pinned(prior_single_path, "91a5142d649c5b356d87fa102e302446cda73b87176a6227c8315eeb33422e2c")
aggregate, aggregate_ref = pinned(prior_aggregate_path, "76d4cb463ada3b8b84e129de5213aaa25a29ddd00f73371bb3d9b656a154f0c4")
assert json.loads(single)["state"] == "SCOPED_LIVE_JOB_CONTROL_RESULTS"
assert json.loads(aggregate)["state"] == "AGGREGATE_DENIAL_AND_AFTER_EXIT_ACCEPTANCE"
win_path = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R47_PY312_SOURCE_ONLY_V1\r47_code\run_dsat_poison28_supervisor_r957.py")
raw, win_ref = pinned(win_path, "58c270928f05632c1ec98010de4ed0d2dd994f7c8394162fc6507a25f30bc16d")
api_source = {"__name__": "_v990_pinned_win32_helpers", "__file__": str(win_path)}
exec(compile(raw, str(win_path), "exec"), api_source)
win = api_source["WindowsApi"](192)
allowed = {"GetCurrentProcess", "IsProcessInJob", "CreateJobObjectW", "SetInformationJobObject",
           "QueryInformationJobObject", "CloseHandle"}
win.functions = {key: operation for key, operation in win.functions.items() if key in allowed}
proc, _ = win.call("GetCurrentProcess")
in_job = api_source["BOOL"]()
win.check("IsProcessInJob", proc, None, ctypes.byref(in_job))
is_admin = ctypes.windll.shell32.IsUserAnAdmin()
assert is_admin == 0, "V990_ORDINARY_HOST_CONTROL"


def probe(working_set):
    abi = api_source["JOBOBJECT_EXTENDED_LIMIT_INFORMATION"]
    before = win.counts.copy()
    h = win.handle("CreateJobObjectW", None, None)
    requested = abi()
    requested.BasicLimitInformation.LimitFlags = 0x308 | int(working_set)
    requested.BasicLimitInformation.ActiveProcessLimit = limits["ACTIVE_LIMIT"]
    requested.BasicLimitInformation.MinimumWorkingSetSize = limits["WS_MIN"] if working_set else 0
    requested.BasicLimitInformation.MaximumWorkingSetSize = limits["WS_MAX"] if working_set else 0
    requested.ProcessMemoryLimit = limits["PROCESS_COMMIT"]
    requested.JobMemoryLimit = limits["TREE_COMMIT"]
    try:
        ok, error = win.call("SetInformationJobObject", h, 9, ctypes.byref(requested), ctypes.sizeof(requested))
        observed = abi()
        win.check("QueryInformationJobObject", h, 9, ctypes.byref(observed), ctypes.sizeof(observed), None)
        accounting = api_source["JOBOBJECT_BASIC_ACCOUNTING_INFORMATION"]()
        win.check("QueryInformationJobObject", h, 1, ctypes.byref(accounting), ctypes.sizeof(accounting), None)
        assert accounting.ActiveProcesses == accounting.TotalProcesses == 0
        fields = ("LimitFlags", "ActiveProcessLimit", "MinimumWorkingSetSize", "MaximumWorkingSetSize")
        shape = {key: getattr(observed.BasicLimitInformation, key) for key in fields}
        if ok:
            assert shape == {key: getattr(requested.BasicLimitInformation, key) for key in fields}
            assert observed.ProcessMemoryLimit == requested.ProcessMemoryLimit and observed.JobMemoryLimit == requested.JobMemoryLimit
        result = {"set_returned": bool(ok), "set_winerror": int(error), "requested_flags": requested.BasicLimitInformation.LimitFlags,
                  "readback": shape, "ProcessMemoryLimit": observed.ProcessMemoryLimit, "JobMemoryLimit": observed.JobMemoryLimit,
                  "active_and_total_processes": 0}
    finally:
        win.close(h)
    return {**result, "original_job_closed": True,
            "selected_calls": {key: used - before.get(key, 0) for key, used in win.counts.items() if used != before.get(key, 0)}}


profiles = {"commit_only_control": probe(False), "native_Y_shape_with_working_set": probe(True)}
assert profiles["commit_only_control"]["set_returned"]
assert profiles["commit_only_control"]["readback"]["LimitFlags"] == 0x308

result = {
    "schema": "g2-v990-native-v971-Y-R5-scope/1",
    "state": "CURRENT_ORDINARY_Y_JOB_LIMITS_AND_V971_COVERAGE_RECONCILED",
    "sources": [build_ref, win_ref, single_ref, aggregate_ref],
    "actor": {"pid": os.getpid(), "windows_build": os.getwindowsversion().build, "ordinary": True, "in_job": bool(in_job.value)},
    "source_native_Y_limits": limits, "current_empty_job_controls": profiles,
    "current_source_coverage": {
        "ROOT": {"Y_membership": "creation-time job list", "hard_working_set": "checked on suspended original before resume"},
        "S": {"Y_membership": "checked on suspended original", "hard_working_set": "set and independently read before resume"},
        "P_guardian": {"limit_source": "approved native plan vector", "owner_active_limit": 4, "live_formal_readback": None},
        "outside_Y": ["Entry", "issuer", "Observer"],
        "other_external_process_scope": "Manager and independent authority need their own bound lifetime/resource evidence.",
    },
    "scope": "The Job profiles are empty and use the ordinary tool token. Entry's protected route separately verifies scoped privilege and restores it; this control neither performs that operation nor infers its result.",
    "formal_R5_approved": None, "actual_formal_overrun": "UNKNOWN", "formal_native_starts": 0, "formal_native_remaining": 1,
    "new_child_starts": 0, "protected_writes": 0, "automatic_retries": 0,
}
with (HERE / "native_Y_R5_scope.actual.json").open("xb") as file:
    file.write((json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    file.flush()
    os.fsync(file.fileno())
print(json.dumps({"state": result["state"], "commit_only": profiles["commit_only_control"]["set_returned"],
                  "full_Y": profiles["native_Y_shape_with_working_set"]["set_returned"],
                  "full_Y_winerror": profiles["native_Y_shape_with_working_set"]["set_winerror"]}))
