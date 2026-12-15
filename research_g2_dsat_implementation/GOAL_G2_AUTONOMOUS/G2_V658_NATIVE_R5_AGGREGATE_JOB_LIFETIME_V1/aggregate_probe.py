"""Measure the same ordinary Job with two live members, then one."""

from contextlib import ExitStack
import ctypes
from ctypes import wintypes as wt
from hashlib import sha256
import json
from pathlib import Path
from types import SimpleNamespace as N


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
V657 = BASE / "G2_V657_NATIVE_R5_LIVE_JOB_CONTROLS_V1"
MIB = 1 << 20
COMMIT_FLAGS = 0x100 | 0x200 | 0x2000


class ProcessList(ctypes.Structure):
    _fields_ = [("assigned", wt.DWORD), ("listed", wt.DWORD),
                ("pids", ctypes.c_size_t * 16)]


class Accounting(ctypes.Structure):
    _fields_ = [("times", ctypes.c_ubyte * 32), ("page_faults", wt.DWORD), ("total", wt.DWORD),
                ("active", wt.DWORD), ("terminated", wt.DWORD)]


def require(value, issue):
    if not value:
        raise ValueError(issue)


def read_ref(reference):
    path = Path(reference["path"])
    raw = path.read_bytes()
    require(len(raw) == reference["bytes"] and sha256(raw).hexdigest() == reference["sha256"], "REFERENCE_CHANGED")
    return raw


def actual_commit(sdk, api, process):
    value = sdk.MemoryCounters()
    value.size = ctypes.sizeof(value)
    api.budget.charge("fixture_live_process_memory", read=value.size)
    api.win(api.K32GetProcessMemoryInfo(process.value, ctypes.byref(value), value.size),
            "fixture original memory")
    return {"private_bytes": int(value.private), "commit_bytes": int(value.commit),
            "working_set_bytes": int(value.working), "peak_commit_bytes": int(value.peak_commit)}


def observe_job(kernel, api, job, workers):
    expected = sorted(worker.birth["pid"] for worker in workers)
    for worker in workers:
        require(not api.wait(worker.process, 0), "FIXTURE_EXPECTED_LIVE_ORIGINAL")
        member = wt.BOOL()
        api.budget.charge("aggregate_fixture_live_membership", read=4)
        api.win(kernel.IsProcessInJob(worker.process.value, job.value, ctypes.byref(member)),
                "aggregate fixture exact live membership")
        require(member.value, "FIXTURE_EXPECTED_ORIGINAL_NOT_IN_JOB")
    account, used = Accounting(), wt.DWORD()
    api.budget.charge("fixture_JobBasicAccounting", read=ctypes.sizeof(account))
    api.win(kernel.QueryInformationJobObject(job.value, 1, ctypes.byref(account), ctypes.sizeof(account),
                                             ctypes.byref(used)), "fixture Job accounting")
    account_bytes = used.value
    value, used = ProcessList(), wt.DWORD()
    api.budget.charge("fixture_JobProcessIdList", read=ctypes.sizeof(value))
    ok = kernel.QueryInformationJobObject(job.value, 3, ctypes.byref(value), ctypes.sizeof(value), ctypes.byref(used))
    error = 0 if ok else ctypes.get_last_error()
    actual = set(value.pids[:min(value.listed, len(value.pids))])
    return {"owned_live_members_confirmed": expected, "account_active": account.active, "account_total": account.total,
            "account_bytes": account_bytes, "account_matches_known_members": account.active == len(expected),
            "pid_list_diagnostic": {"ok": bool(ok), "win32": error, "assigned": value.assigned,
                                    "listed": value.listed, "matches_expected_set": actual == set(expected)}}


def main():
    output = HERE / "aggregate_job.actual.json"
    require(not output.exists(), "FIXTURE_SLOT_ALREADY_USED")
    prior_path = V657 / "live_r5_job.actual.json"
    raw = prior_path.read_bytes()
    require(sha256(raw).hexdigest() == "91a5142d649c5b356d87fa102e302446cda73b87176a6227c8315eeb33422e2c",
            "V657_RECEIPT_CHANGED")
    prior = json.loads(raw)
    harness = Path(prior["harness"]["path"])
    require(harness == V657 / "run_r5_probe.py", "FIXTURE_HARNESS_PATH")
    env = {"__file__": str(harness), "__name__": "_v658_existing_fixture"}
    exec(compile(read_ref(prior["harness"]), str(harness), "exec"), env)
    read_ref(prior["worker_image"])
    require(Path(prior["worker_image"]["path"]) == env["TARGET"], "WORKER_PATH_CHANGED")
    env["HERE"] = HERE
    helper = BASE / "G2_V637_NATIVE_CONTROL_PIPE_READ_ACCESS_V1" / "probe.py"
    h = {"__file__": str(helper), "__name__": "_v658_existing_sdk"}
    exec(compile(env["frozen"](helper, "3ce1c9dc000a74fb8ea2f5940623e4c13deff6b70eb9ecd91cb71d64269bbf60"),
                 str(helper), "exec"), h)
    sdk, sdk_ref = h["actual_sdk"]()
    limits = sdk.default_limits()
    limits["R1"]["process_starts"] = 2
    api = sdk.Win32(sdk.new_budget(limits))
    token = api.token(N(value=api.GetCurrentProcess()))
    require(token["type"] == 1 and token["elevated"] == 0, "FIXTURE_ORDINARY_PRIMARY")
    spawn, finish, capture, launcher_ref = env["launcher_functions"]()
    kernel = env["kernel_calls"]()
    result = {"state": "PARTIAL", "assigned_before_resume": []}
    with ExitStack() as held:
        api.budget.charge("aggregate_fixture_CreateJobObjectW")
        job = held.enter_context(sdk.OwnedHandle(api, kernel.CreateJobObjectW(None, None), "aggregate_fixture_job"))
        settings = env["Extended"]()
        settings.basic.flags = COMMIT_FLAGS
        settings.process_limit, settings.job_limit = 128 * MIB, 80 * MIB
        api.budget.charge("aggregate_fixture_SetInformationJobObject")
        api.win(kernel.SetInformationJobObject(job.value, 9, ctypes.byref(settings), ctypes.sizeof(settings)),
                "aggregate fixture configure Job")
        result["configured"] = env["observed_limits"](kernel, api, job)
        require(result["configured"]["process_limit"] == 128 * MIB and result["configured"]["job_limit"] == 80 * MIB,
                "FIXTURE_JOB_CONFIG_MISMATCH")

        def attach(process, birth):
            api.budget.charge("aggregate_fixture_AssignProcessToJobObject")
            if not kernel.AssignProcessToJobObject(job.value, process.value):
                error = ctypes.get_last_error()
                api.budget.charge("aggregate_fixture_stop_unresumed", tail=True)
                api.win(api.TerminateProcess(process.value, 71), "aggregate fixture suspended disposition")
                require(api.wait(process, 2000, tail=True), "FIXTURE_UNRESUMED_TERMINAL_UNKNOWN")
                result["attachment_error"] = {"win32": error, "original": api.terminal_fingerprint(process, birth),
                                              "exit": api.exit_code(process)}
                raise OSError("AGGREGATE_FIXTURE_ATTACH_REFUSED")
            member = wt.BOOL()
            api.budget.charge("aggregate_fixture_exact_membership", read=4)
            api.win(kernel.IsProcessInJob(process.value, job.value, ctypes.byref(member)), "aggregate fixture membership")
            require(member.value, "AGGREGATE_FIXTURE_WRONG_JOB")
            result["assigned_before_resume"].append(birth)

        def ready(worker):
            stage = worker.captures[0].event("MEMORY_READY", seconds=3)
            require(stage["committed_and_touched"] == 8 * MIB, "AGGREGATE_FIXTURE_WARMUP")

        def ask(worker, label):
            api.write(worker.write, b"T")
            worker.write.close(tail=True)
            actual = worker.captures[0].event("LIMIT_RESULT", seconds=3)
            require(actual["requested"] == 64 * MIB, "AGGREGATE_FIXTURE_FROZEN_REQUEST")
            return {"attempt": actual, "terminal": finish(api, worker, label)}

        try:
            retained = spawn(held, api, capture, (), True, attach)
            ready(retained)
            first = spawn(held, api, capture, (), True, attach)
            ready(first)
        except OSError as error:
            if str(error) != "AGGREGATE_FIXTURE_ATTACH_REFUSED":
                raise
            result["state"] = "ATTACH_REFUSED"
        else:
            both = observe_job(kernel, api, job, (retained, first))
            result["before_first_request"] = {"membership": both, "retained": actual_commit(sdk, api, retained.process),
                                              "requester": actual_commit(sdk, api, first.process)}
            result["first_request"] = ask(first, "both_live")
            require(not api.wait(retained.process, 0), "FIXTURE_RETAINED_MEMBER_PREMATURE_EXIT")
            remaining = observe_job(kernel, api, job, (retained,))
            result["before_second_request"] = {"membership": remaining,
                                               "retained": actual_commit(sdk, api, retained.process)}
            result["second_request"] = ask(retained, "one_live")
            result["terminal_job"] = env["observed_limits"](kernel, api, job)
            result["job_members_after_exits"] = observe_job(kernel, api, job, ())
            result["state"] = ("AGGREGATE_DENIAL_AND_AFTER_EXIT_ACCEPTANCE" if
                               not result["first_request"]["attempt"]["accepted"] and
                               result["second_request"]["attempt"]["accepted"] else "OBSERVED_OTHER_OUTCOMES")
    require(api.budget.live_handles == 0 and not api.budget.retained, "FIXTURE_OWNED_HANDLES_REMAIN")
    proof = {"schema": "g2-v658-ordinary-same-job-aggregate-commit/1", "state": result["state"],
             "scope": env["ref"](HERE / "SCOPE.md"), "harness": env["ref"](Path(__file__)),
             "V657": env["ref"](prior_path), "worker_image": prior["worker_image"], "SDK": sdk_ref,
             "launcher_method_source": launcher_ref, "actual": result, "meter_before_report": api.budget.snapshot(),
             "preliminary_fixture_issues": ["A 24-byte Job process list buffer returned Win32 234 before the allocation.",
                 "A larger PID-list query returned unequal count fields. A subsequent Job accounting check also disagreed with the original handles. The final control separately reports the original membership and both Job queries."],
             "formal_R5_approved": None, "protected_writes": 0, "formal_native_starts": 0,
             "formal_native_remaining": 1, "qualified_for_dispatch": False}
    print(json.dumps(env["save"](output, (json.dumps(proof, ensure_ascii=False, indent=2) + "\n").encode()),
                     ensure_ascii=False))


if __name__ == "__main__":
    main()
