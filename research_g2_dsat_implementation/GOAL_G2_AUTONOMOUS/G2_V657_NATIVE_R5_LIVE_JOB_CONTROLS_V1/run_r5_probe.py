"""Measure the original handles of ordinary workers in self-owned Jobs."""

import ast
from contextlib import ExitStack
import ctypes
from ctypes import wintypes as wt
from hashlib import sha256
import json
from pathlib import Path
import queue
import subprocess
import threading
from types import SimpleNamespace as N


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
MIB = 1 << 20
FLAGS = 0x01 | 0x100 | 0x200 | 0x2000
TARGET = HERE / "memory_worker_commit_caps.exe"
SOURCE = HERE / "memory_worker.c"


class Basic(ctypes.Structure):
    _fields_ = [("pt", ctypes.c_longlong), ("jt", ctypes.c_longlong), ("flags", wt.DWORD),
                ("min_ws", ctypes.c_size_t), ("max_ws", ctypes.c_size_t), ("active", wt.DWORD),
                ("affinity", ctypes.c_size_t), ("priority", wt.DWORD), ("schedule", wt.DWORD)]


class Extended(ctypes.Structure):
    _fields_ = [("basic", Basic), ("io", ctypes.c_ubyte * 48),
                ("process_limit", ctypes.c_size_t), ("job_limit", ctypes.c_size_t),
                ("peak_process", ctypes.c_size_t), ("peak_job", ctypes.c_size_t)]


def require(value, issue):
    if not value:
        raise ValueError(issue)


def ref(path):
    raw = path.read_bytes()
    return {"path": str(path), "bytes": len(raw), "sha256": sha256(raw).hexdigest()}


def frozen(path, expected):
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == expected, "FIXTURE_SOURCE_CHANGED")
    return raw


def save(path, raw):
    with path.open("xb") as output:
        require(output.write(raw) == len(raw), "SHORT_FIXTURE_RECORD_WRITE")
    return ref(path)


def kernel_calls():
    kernel = ctypes.WinDLL(r"C:\Windows\System32\kernel32.dll", use_last_error=True)
    ptr, handle, dword, boolean = ctypes.c_void_p, wt.HANDLE, wt.DWORD, wt.BOOL
    declarations = {
        "CreateJobObjectW": (handle, (ptr, wt.LPCWSTR)),
        "SetInformationJobObject": (boolean, (handle, ctypes.c_int, ptr, dword)),
        "QueryInformationJobObject": (boolean, (handle, ctypes.c_int, ptr, dword, ctypes.POINTER(dword))),
        "AssignProcessToJobObject": (boolean, (handle, handle)),
        "IsProcessInJob": (boolean, (handle, handle, ctypes.POINTER(boolean))),
        "GetProcessWorkingSetSizeEx": (boolean, (handle, ctypes.POINTER(ctypes.c_size_t),
                                               ctypes.POINTER(ctypes.c_size_t), ctypes.POINTER(dword))),
    }
    result = {}
    for name, (restype, args) in declarations.items():
        method = getattr(kernel, name)
        method.argtypes, method.restype = args, restype
        result[name] = method
    return N(**result)


def observed_limits(kernel, api, job):
    value = Extended()
    used = wt.DWORD()
    size = ctypes.sizeof(value)
    api.budget.charge("fixture_QueryInformationJobObject", read=size)
    api.win(kernel.QueryInformationJobObject(job.value, 9, ctypes.byref(value), size, ctypes.byref(used)),
            "fixture Job readback")
    require(used.value == size, "FIXTURE_JOB_ABI_WIDTH")
    return {"flags": value.basic.flags, "minimum_ws": value.basic.min_ws, "maximum_ws": value.basic.max_ws,
            "process_limit": value.process_limit, "job_limit": value.job_limit,
            "peak_process_commit": value.peak_process, "peak_job_commit": value.peak_job}


def working_set(kernel, api, process):
    minimum, maximum, flags = ctypes.c_size_t(), ctypes.c_size_t(), wt.DWORD()
    api.budget.charge("fixture_GetProcessWorkingSetSizeEx", read=20)
    api.win(kernel.GetProcessWorkingSetSizeEx(process.value, ctypes.byref(minimum), ctypes.byref(maximum),
                                            ctypes.byref(flags)), "fixture live working-set settings")
    return {"minimum": minimum.value, "maximum": maximum.value, "flags": flags.value}


def launcher_functions():
    old = BASE / "G2_V639_NATIVE_ACK_EVENT_ORIGINAL_PIPE_V1" / "run_fixture.py"
    previous = json.loads(frozen(old.with_name("original_pipe.actual.json"),
                                 "0cbecac36814e1620c2a5699fa06a608de8f3dc398ea9fc589b6095a7791e55c"))
    require(Path(previous["harness"]["path"]) == old, "FIXTURE_PRIOR_HARNESS_PATH")
    text = frozen(old, previous["harness"]["sha256"]).decode()
    names = ("CaptureReads", "spawn", "finish")
    definitions = {n.name: ast.get_source_segment(text, n) for n in ast.parse(text).body
                   if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name in names}
    marker = "    for copy in (stdin_reader, stdout_writer, stderr_writer):"
    spawn = definitions["spawn"]
    require(spawn.count(marker) == 1, "FIXTURE_ATTACH_SITE")
    definitions["spawn"] = spawn.replace("arguments, observe_events):", "arguments, observe_events, attach):", 1)
    definitions["spawn"] = definitions["spawn"].replace(marker, "    attach(process, birth)\n" + marker, 1)
    env = {"ExitStack": ExitStack, "SimpleNamespace": N, "require": require, "TARGET": TARGET,
           "Path": Path, "save": save, "HERE": HERE}
    exec(compile("\n\n".join(definitions[n] for n in names), "<suspended-fixture-attachment>", "exec"), env)
    observer = BASE / "G2_V633_NATIVE_DOCUMENT_ORDER_BUILD_V1" / "CANDIDATE" / "g2_native_live_observer_v633.py"
    raw = frozen(observer, "cfb07494d27e2ff8d27bc88190bc9252f1ed3b5b4acda1f9c9debbb33dd3bfa3")
    capture = next(n for n in ast.parse(raw).body if isinstance(n, ast.ClassDef) and n.name == "EventCapture")
    reader = {"require": require, "queue": queue, "threading": threading, "json": json}
    exec(compile(ast.Module(body=[capture], type_ignores=[]), str(observer), "exec"), reader)
    return env["spawn"], env["finish"], reader["EventCapture"], ref(old)


def profile(sdk, api, kernel, launcher, label, process_mib, job_mib):
    spawn, finish, capture, _ = launcher
    result = {"case": label}
    with ExitStack() as held:
        api.budget.charge("fixture_CreateJobObjectW")
        job = held.enter_context(sdk.OwnedHandle(api, kernel.CreateJobObjectW(None, None), "ordinary_fixture_job"))
        settings = Extended()
        settings.basic.flags = FLAGS
        settings.basic.min_ws, settings.basic.max_ws = MIB, 32 * MIB
        settings.process_limit, settings.job_limit = process_mib * MIB, job_mib * MIB
        api.budget.charge("fixture_SetInformationJobObject")
        configured_with_working_set = kernel.SetInformationJobObject(
            job.value, 9, ctypes.byref(settings), ctypes.sizeof(settings))
        working_set_error = 0 if configured_with_working_set else ctypes.get_last_error()
        result["workingset_limit_set_return"] = {"ok": bool(configured_with_working_set), "win32": working_set_error}
        if not configured_with_working_set:
            require(working_set_error == 1314, "UNEXPECTED_FIXTURE_WORKING_SET_FAILURE")
            # Separate ordinary commit-only observation after the known
            # working-set refusal. This does not alter the host Job.
            settings.basic.flags &= ~0x01
            settings.basic.min_ws = settings.basic.max_ws = 0
            api.budget.charge("fixture_SetInformationJobObject_commit_only")
            api.win(kernel.SetInformationJobObject(job.value, 9, ctypes.byref(settings), ctypes.sizeof(settings)),
                    "fixture commit-only configure")
        configured = observed_limits(kernel, api, job)
        require(configured["flags"] & FLAGS == settings.basic.flags and configured["process_limit"] == process_mib * MIB
                and configured["job_limit"] == job_mib * MIB and configured["maximum_ws"] == settings.basic.max_ws,
                "FIXTURE_JOB_LIMIT_ROUND_TRIP")
        result["configured"] = configured

        def attach(process, birth):
            api.budget.charge("fixture_AssignProcessToJobObject")
            if not kernel.AssignProcessToJobObject(job.value, process.value):
                error = ctypes.get_last_error()
                api.budget.charge("fixture_stop_owned_unresumed", tail=True)
                api.win(api.TerminateProcess(process.value, 71), "fixture suspended disposition")
                require(api.wait(process, 2000, tail=True), "FIXTURE_SUSPENDED_TERMINAL_UNKNOWN")
                result.update(state="ATTACH_REFUSED", win32=error,
                              terminal=api.terminal_fingerprint(process, birth), exit=api.exit_code(process))
                raise OSError("FIXTURE_ATTACH_REFUSED")
            member = wt.BOOL()
            api.budget.charge("fixture_exact_job_membership", read=4)
            api.win(kernel.IsProcessInJob(process.value, job.value, ctypes.byref(member)), "exact fixture Job")
            require(member.value, "FIXTURE_NOT_IN_EXACT_JOB")
            result["before_resume_member"] = True

        try:
            worker = spawn(held, api, capture, (), True, attach)
        except OSError as error:
            if str(error) != "FIXTURE_ATTACH_REFUSED":
                raise
        else:
            ready = worker.captures[0].event("MEMORY_READY", seconds=3)
            require(ready["committed_and_touched"] == 8 * MIB, "FIXTURE_WARM_ALLOCATION")
            result["live_working_set_settings"] = working_set(kernel, api, worker.process)
            result["live_original_peaks"] = api.peak(worker.process)
            result["live_job_limits_and_peaks"] = observed_limits(kernel, api, job)
            api.write(worker.write, b"T")
            worker.write.close(tail=True)
            answer = worker.captures[0].event("LIMIT_RESULT", seconds=3)
            require(answer["requested"] == 64 * MIB, "FIXTURE_LIMIT_INPUT")
            result["attempt"] = answer
            result["terminal"] = finish(api, worker, label)
            result["terminal_job_limits_and_peaks"] = observed_limits(kernel, api, job)
            peaks = result["live_job_limits_and_peaks"]
            if process_mib < job_mib:
                previous = peaks["peak_job_commit"]
                other_limit = job_mib * MIB
            else:
                previous = result["live_original_peaks"]["private_commit"]
                other_limit = process_mib * MIB
            result["other_limit_headroom_from_observed_prefix"] = 0 < previous and previous + answer["requested"] <= other_limit
            result["state"] = "ALLOCATION_REFUSED" if not answer["accepted"] else "ALLOCATION_UNEXPECTEDLY_ACCEPTED"
    require(api.budget.live_handles == 0 and not api.budget.retained, "FIXTURE_HANDLE_CLOSURE")
    return result


def main():
    output = HERE / "live_r5_job.actual.json"
    require(not output.exists() and not TARGET.exists(), "FIXTURE_SLOT_ALREADY_USED")
    require(ctypes.sizeof(Basic) == 64 and ctypes.sizeof(Extended) == 144, "X64_JOB_ABI_REQUIRED")
    build = BASE / "G2_V654_NATIVE_POSITIVE_CLOCK_SAME_BUILD_V1" / "build_chain.actual.json"
    args = json.loads(frozen(build, "808e238dd85fafcd729264444e796ca1b51a6e6db41b6db2f1fb7ac15b2ec1fe"))["builds"]["issuer"]["args"]
    cmd = [args[0], "/nologo", "/TC", "/std:c11", "/W4", "/WX", "/MT"]
    cmd.extend(s for s in args if s.startswith("/IC:"))
    cmd.extend(("/Fo" + str(HERE / "memory_worker_commit_caps.obj"), str(SOURCE), "/link"))
    cmd.extend(s for s in args if s.startswith("/LIBPATH:"))
    cmd.extend(("kernel32.lib", "/OUT:" + str(TARGET)))
    compiled = subprocess.run(cmd, cwd=HERE, capture_output=True, check=False, timeout=30)
    compiler = {"exit": compiled.returncode, "stdout": save(HERE / "compiler_commit_caps.stdout.raw", compiled.stdout),
                "stderr": save(HERE / "compiler_commit_caps.stderr.raw", compiled.stderr)}
    if compiled.returncode:
        print(compiled.stdout.decode("gb18030", errors="replace"))
        raise ValueError("FIXTURE_BUILD")
    helper = BASE / "G2_V637_NATIVE_CONTROL_PIPE_READ_ACCESS_V1" / "probe.py"
    env = {"__file__": str(helper), "__name__": "_v657_existing_sdk"}
    exec(compile(frozen(helper, "3ce1c9dc000a74fb8ea2f5940623e4c13deff6b70eb9ecd91cb71d64269bbf60"),
                 str(helper), "exec"), env)
    sdk, sdk_ref = env["actual_sdk"]()
    limits = sdk.default_limits()
    limits["R1"]["process_starts"] = 2
    api = sdk.Win32(sdk.new_budget(limits))
    token = api.token(N(value=api.GetCurrentProcess()))
    require(token["type"] == 1 and token["elevated"] == 0, "FIXTURE_ORDINARY_PRIMARY")
    launcher, kernel = launcher_functions(), kernel_calls()
    profiles = [profile(sdk, api, kernel, launcher, "process_cap", 48, 128),
                profile(sdk, api, kernel, launcher, "job_cap", 128, 48)]
    proof = {"schema": "g2-v657-live-ordinary-job-R5-control/1", "state": "SCOPED_LIVE_JOB_CONTROL_RESULTS",
             "scope": ref(HERE / "SCOPE.md"), "worker_source": ref(SOURCE), "worker_image": ref(TARGET),
             "harness": ref(Path(__file__)), "SDK": sdk_ref, "V639_fixture_method": launcher[3], "compiler": compiler,
             "profiles": profiles, "meter_before_report": api.budget.snapshot(),
             "actual_formal_R5_approved": None, "formal_native_starts": 0, "formal_native_remaining": 1,
             "precreate_diagnostics": ["The transcribed fixture digest failed before any worker creation. The rerun reads its reference from the frozen V639 receipt.",
                 "The first full Job configuration stopped with Win32 1314 before creation. The final fixture preserves this condition and separately measures the commit-only limits."],
             "protected_writes": 0, "qualified_for_dispatch": False}
    print(json.dumps(save(output, (json.dumps(proof, ensure_ascii=False, indent=2) + "\n").encode("utf-8")),
                     ensure_ascii=False))


if __name__ == "__main__":
    main()
