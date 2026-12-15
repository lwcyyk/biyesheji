"""Read the roster of a fixture-owned Job before and after one original resume."""

import ast
from collections import Counter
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
V658 = BASE / "G2_V658_NATIVE_R5_AGGREGATE_JOB_LIFETIME_V1"
MIB = 1 << 20


def require(value, issue):
    if not value:
        raise ValueError(issue)


def ref(path):
    raw = path.read_bytes()
    return {"path": str(path), "bytes": len(raw), "sha256": sha256(raw).hexdigest()}


def load(path, expected):
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == expected, "FIXTURE_SOURCE_CHANGED")
    env = {"__file__": str(path), "__name__": "_v659_owned_job"}
    exec(compile(raw, str(path), "exec"), env)
    return env


def snapshot(api, sdk, kernel, job, layouts, name, original_pid=None):
    account, values = layouts["Accounting"](), layouts["ProcessList"]()
    a_used, p_used = wt.DWORD(), wt.DWORD()
    sampled_before = sdk.moment_ns()
    api.budget.charge("fixture_roster_accounting", read=ctypes.sizeof(account))
    api.win(kernel.QueryInformationJobObject(job.value, 1, ctypes.byref(account), ctypes.sizeof(account),
                                             ctypes.byref(a_used)), "owned Job accounting")
    api.budget.charge("fixture_roster_process_ids", read=ctypes.sizeof(values))
    api.win(kernel.QueryInformationJobObject(job.value, 3, ctypes.byref(values), ctypes.sizeof(values),
                                             ctypes.byref(p_used)), "owned Job roster")
    require(a_used.value == ctypes.sizeof(account) and values.listed <= len(values.pids)
            and 8 + values.listed * ctypes.sizeof(ctypes.c_size_t) <= p_used.value <= ctypes.sizeof(values),
            "OWNED_JOB_ROSTER_BUFFER_SHAPE")
    items = [int(pid) for pid in values.pids[:values.listed]]
    counters = Counter(items)
    return {"stage": name, "original_worker_pid": original_pid, "account_active": account.active,
            "account_total": account.total, "account_terminated": account.terminated,
            "assigned": values.assigned, "listed": values.listed, "returned_pid_bytes": p_used.value,
            "returned_job_pids": items, "duplicate_rows": len(items) - len(counters),
            "original_pid_occurrences": counters.get(original_pid, 0),
            "other_pid_rows": [pid for pid in items if pid != original_pid],
            "sampled_before_ns": sampled_before, "sampled_after_ns": sdk.moment_ns()}


def main():
    output = HERE / "job_roster.actual.json"
    require(not output.exists(), "FIXTURE_RECEIPT_ALREADY_PRESENT")
    prior_result = V657 / "live_r5_job.actual.json"
    require(ref(prior_result)["sha256"] == "91a5142d649c5b356d87fa102e302446cda73b87176a6227c8315eeb33422e2c",
            "V657_FIXTURE_RECEIPT_CHANGED")
    prior = json.loads(prior_result.read_bytes())
    harness = Path(prior["harness"]["path"])
    require(harness == V657 / "run_r5_probe.py", "V657_FIXTURE_PATH")
    former = load(harness, prior["harness"]["sha256"])
    require(ref(former["TARGET"]) == prior["worker_image"], "V657_WORKER_CHANGED")
    former["HERE"] = HERE
    previous_result = V658 / "aggregate_job.actual.json"
    require(ref(previous_result)["sha256"] == "76d4cb463ada3b8b84e129de5213aaa25a29ddd00f73371bb3d9b656a154f0c4",
            "V658_FIXTURE_RECEIPT_CHANGED")
    prior_aggregate = json.loads(previous_result.read_bytes())
    old_probe = V658 / "aggregate_probe.py"
    require(ref(old_probe) == prior_aggregate["harness"], "V658_FIXTURE_LAYOUT_SOURCE_CHANGED")
    layout_nodes = [n for n in ast.parse(old_probe.read_bytes()).body
                    if isinstance(n, ast.ClassDef) and n.name in ("Accounting", "ProcessList")]
    require(len(layout_nodes) == 2, "V658_ABI_DECLARATIONS")
    layouts = {"ctypes": ctypes, "wt": wt}
    exec(compile(ast.Module(body=layout_nodes, type_ignores=[]), str(old_probe), "exec"), layouts)
    h = load(BASE / "G2_V637_NATIVE_CONTROL_PIPE_READ_ACCESS_V1" / "probe.py",
             "3ce1c9dc000a74fb8ea2f5940623e4c13deff6b70eb9ecd91cb71d64269bbf60")
    sdk, sdk_ref = h["actual_sdk"]()
    limits = sdk.default_limits()
    limits["R1"]["process_starts"] = 1
    api = sdk.Win32(sdk.new_budget(limits))
    token = api.token(N(value=api.GetCurrentProcess()))
    require(token["type"] == 1 and token["elevated"] == 0, "FIXTURE_ORDINARY_PRIMARY")
    kernel = former["kernel_calls"]()
    spawn, _, capture, method = former["launcher_functions"]()
    snapshots = []
    with ExitStack() as held:
        api.budget.charge("fixture_roster_CreateJobObjectW")
        value = kernel.CreateJobObjectW(None, None)
        require(value, "FIXTURE_JOB_CREATE")
        job = held.enter_context(sdk.OwnedHandle(api, value, "fixture_owned_roster_job"))
        configuration = former["Extended"]()
        configuration.basic.flags = 0x100 | 0x200 | 0x2000
        configuration.process_limit, configuration.job_limit = 128 * MIB, 80 * MIB
        api.budget.charge("fixture_roster_SetInformationJobObject")
        api.win(kernel.SetInformationJobObject(job.value, 9, ctypes.byref(configuration),
                                              ctypes.sizeof(configuration)), "fixture commit-only Job")
        snapshots.append(snapshot(api, sdk, kernel, job, layouts, "empty"))

        def attach(process, birth):
            pid = birth["pid"]
            snapshots.append(snapshot(api, sdk, kernel, job, layouts, "suspended_before_assignment", pid))
            api.budget.charge("fixture_roster_AssignProcessToJobObject")
            api.win(kernel.AssignProcessToJobObject(job.value, process.value), "fixture original assignment")
            member = wt.BOOL()
            api.budget.charge("fixture_roster_original_membership", read=4)
            api.win(kernel.IsProcessInJob(process.value, job.value, ctypes.byref(member)), "fixture Job membership")
            require(member.value and not api.wait(process, 0), "FIXTURE_ORIGINAL_PRE_RESUME")
            snapshots.append(snapshot(api, sdk, kernel, job, layouts, "assigned_before_resume", pid))

        worker = spawn(held, api, capture, (), True, attach)
        ready = worker.captures[0].event("MEMORY_READY", seconds=3)
        require(ready["committed_and_touched"] == 8 * MIB, "FIXTURE_WARMUP")
        snapshots.append(snapshot(api, sdk, kernel, job, layouts, "resumed_before_any_large_request", worker.birth["pid"]))
        worker.write.close(tail=True)
        require(api.wait(worker.process, 2000, tail=True), "FIXTURE_TERMINAL")
        terminal = api.terminal_fingerprint(worker.process, worker.birth)
        terminal["exit_code"] = api.exit_code(worker.process)
        require(terminal["exit_code"] == 13, "FIXTURE_EOF_EXIT_CODE")
        for lane, reader, measured in zip(("stdout", "stderr"), worker.captures, worker.reads, strict=True):
            require(reader.done.wait(2) and reader.eof and not reader.issue, "FIXTURE_DUAL_EOF")
            reader.thread.join()
            terminal[lane] = {"eof": True, "reads": measured.requests,
                              "raw": former["save"](HERE / f"original.{lane}.raw", bytes(reader.raw))}
        snapshots.append(snapshot(api, sdk, kernel, job, layouts, "original_terminal_and_dual_eof", worker.birth["pid"]))
    require(api.budget.live_handles == 0 and not api.budget.retained, "FIXTURE_OWNED_HANDLES_REMAIN")
    early = snapshots[2]
    proof = {
        "schema": "g2-v659-owned-job-roster-lifetime/1", "state": "OWNED_ROSTER_LIFETIME_MEASURED",
        "scope": ref(HERE / "SCOPE.md"), "V657": ref(prior_result), "V658": ref(previous_result),
        "harness": ref(Path(__file__)), "worker_image": prior["worker_image"], "launcher_source": method, "SDK": sdk_ref,
        "snapshots": snapshots, "other_pid_rows_before_original_resume": early["other_pid_rows"],
        "original_terminal": terminal, "meter_before_report": api.budget.snapshot(),
        "large_requests_sent": 0, "foreign_process_queries": 0, "formal_R5_approved": None,
        "protected_writes": 0, "formal_native_starts": 0, "formal_native_remaining": 1, "qualified_for_dispatch": False,
    }
    print(json.dumps(former["save"](output, (json.dumps(proof, ensure_ascii=False, indent=2) + "\n").encode("utf-8")),
                     ensure_ascii=False))


if __name__ == "__main__":
    main()
