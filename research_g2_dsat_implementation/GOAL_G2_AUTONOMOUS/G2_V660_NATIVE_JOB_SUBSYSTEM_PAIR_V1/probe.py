"""Compare two unsigned fixture images that differ only in PE Subsystem."""

import ast
from collections import Counter
from contextlib import ExitStack
import ctypes
from ctypes import wintypes as wt
from hashlib import sha256
import json
from pathlib import Path
import struct
import subprocess
from types import SimpleNamespace as N


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
V657 = BASE / "G2_V657_NATIVE_R5_LIVE_JOB_CONTROLS_V1"
V659 = BASE / "G2_V659_NATIVE_JOB_ROSTER_LIFETIME_CONTROL_V1"
MIB = 1 << 20


def require(value, issue):
    if not value:
        raise ValueError(issue)


def ref(path):
    raw = path.read_bytes()
    return {"path": str(path), "bytes": len(raw), "sha256": sha256(raw).hexdigest()}


def frozen(path, digest):
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == digest, "FIXTURE_SOURCE_CHANGED")
    return raw


def load(path, digest, name):
    env = {"__file__": str(path), "__name__": name}
    exec(compile(frozen(path, digest), str(path), "exec"), env)
    return env


def save(path, raw):
    with path.open("xb") as stream:
        require(stream.write(raw) == len(raw), "FIXTURE_SHORT_RECORD")
    return ref(path)


def build_pair():
    history = BASE / "G2_V654_NATIVE_POSITIVE_CLOCK_SAME_BUILD_V1" / "build_chain.actual.json"
    args = json.loads(frozen(history, "808e238dd85fafcd729264444e796ca1b51a6e6db41b6db2f1fb7ac15b2ec1fe"))
    original_args = args["builds"]["issuer"]["args"]
    console = HERE / "console_fixture.exe"
    windows = HERE / "windows_fixture.exe"
    source = HERE / "subsystem_worker.c"
    require(not console.exists() and not windows.exists(), "FIXTURE_IMAGE_SLOT_ALREADY_USED")
    cmd = [original_args[0], "/nologo", "/TC", "/std:c11", "/W4", "/WX", "/O1"]
    cmd.extend(value for value in original_args if value.startswith("/IC:"))
    cmd.extend(("/Fo" + str(HERE / "subsystem_worker.obj"), str(source), "/link"))
    cmd.extend(value for value in original_args if value.startswith("/LIBPATH:"))
    cmd.extend(("/NODEFAULTLIB", "/ENTRY:fixture_entry", "/MACHINE:X64", "/SUBSYSTEM:CONSOLE",
                "kernel32.lib", "/OUT:" + str(console)))
    run = subprocess.run(cmd, cwd=HERE, capture_output=True, check=False, timeout=30)
    record = {"exit": run.returncode, "stdout": save(HERE / "compiler.stdout.raw", run.stdout),
              "stderr": save(HERE / "compiler.stderr.raw", run.stderr)}
    if run.returncode:
        print(run.stdout.decode("gb18030", errors="replace"))
        raise ValueError("FIXTURE_BUILD")

    raw = console.read_bytes()
    pe = struct.unpack_from("<I", raw, 0x3c)[0]
    require(raw[pe:pe + 6] == b"PE\0\0\x64\x86" and struct.unpack_from("<H", raw, pe + 24)[0] == 0x20b,
            "FIXTURE_PE_X64")
    offset = pe + 24 + 68
    require(struct.unpack_from("<H", raw, offset)[0] == 3, "FIXTURE_CONSOLE_SUBSYSTEM")
    require(struct.unpack_from("<I", raw, pe + 24 + 64)[0] == 0, "FIXTURE_UNSIGNED_CHECKSUM")
    variant = bytearray(raw)
    struct.pack_into("<H", variant, offset, 2)
    require([i for i, (a, b) in enumerate(zip(raw, variant, strict=True)) if a != b] == [offset],
            "FIXTURE_SUBSYSTEM_FIELD_ONLY")
    written = save(windows, bytes(variant))
    return console, windows, {"compiler": record, "fixture_source": ref(source), "console": ref(console),
                              "windows": written, "changed_byte_offset": offset, "changed_byte_values": [3, 2]}


def roster_functions(previous):
    worker = Path(previous["harness"]["path"])
    code = frozen(worker, previous["harness"]["sha256"])
    functions = [node for node in ast.parse(code).body if isinstance(node, ast.FunctionDef) and node.name == "snapshot"]
    require(len(functions) == 1, "FIXTURE_SNAPSHOT_FUNCTION")
    env = {"ctypes": ctypes, "wt": wt, "Counter": Counter, "require": require}
    exec(compile(ast.Module(body=functions, type_ignores=[]), str(worker), "exec"), env)

    aggregate = Path(previous["V658"]["path"])
    old = json.loads(frozen(aggregate, previous["V658"]["sha256"]))
    abi_path = Path(old["harness"]["path"])
    abi = frozen(abi_path, old["harness"]["sha256"])
    layouts = [node for node in ast.parse(abi).body if isinstance(node, ast.ClassDef)
               and node.name in ("Accounting", "ProcessList")]
    require(len(layouts) == 2, "FIXTURE_JOB_QUERY_LAYOUTS")
    return env["snapshot"], load_layouts(layouts, abi_path)


def load_layouts(nodes, path):
    env = {"ctypes": ctypes, "wt": wt}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), "exec"), env)
    return env


def profile(sdk, api, former, kernel, query, layouts, target, label):
    former["TARGET"], former["HERE"] = target, HERE
    spawn, finish, capture, _ = former["launcher_functions"]()
    snapshots = []
    with ExitStack() as held:
        api.budget.charge("fixture_CreateJobObjectW")
        raw = kernel.CreateJobObjectW(None, None)
        require(raw, "FIXTURE_OWNED_JOB_CREATE")
        job = held.enter_context(sdk.OwnedHandle(api, raw, "subsystem_fixture_job"))
        info = former["Extended"]()
        info.basic.flags = 0x100 | 0x200 | 0x2000
        info.process_limit, info.job_limit = 128 * MIB, 80 * MIB
        api.budget.charge("fixture_SetInformationJobObject")
        api.win(kernel.SetInformationJobObject(job.value, 9, ctypes.byref(info), ctypes.sizeof(info)),
                "fixture commit-only Job")
        snapshots.append(query(api, sdk, kernel, job, layouts, "empty"))

        def attach(process, birth):
            api.budget.charge("fixture_AssignProcessToJobObject")
            api.win(kernel.AssignProcessToJobObject(job.value, process.value), "fixture original assignment")
            enrolled = wt.BOOL()
            api.budget.charge("fixture_IsProcessInJob", read=4)
            api.win(kernel.IsProcessInJob(process.value, job.value, ctypes.byref(enrolled)), "fixture membership")
            require(enrolled.value and not api.wait(process, 0), "FIXTURE_ORIGINAL_BEFORE_RESUME")
            snapshots.append(query(api, sdk, kernel, job, layouts, "before_resume", birth["pid"]))

        worker = spawn(held, api, capture, (), True, attach)
        require(worker.captures[0].event("SUBSYSTEM_READY", seconds=3)["event"] == "SUBSYSTEM_READY",
                "FIXTURE_ORIGINAL_READY")
        snapshots.append(query(api, sdk, kernel, job, layouts, "after_resume", worker.birth["pid"]))
        worker.write.close(tail=True)
        original = finish(api, worker, label)
        snapshots.append(query(api, sdk, kernel, job, layouts, "terminal", worker.birth["pid"]))
    require(api.budget.live_handles == 0 and not api.budget.retained, "FIXTURE_HANDLE_CLOSURE")
    return {"label": label, "snapshots": snapshots, "original_terminal": original}


def main():
    output = HERE / "subsystem_pair.actual.json"
    require(not output.exists(), "FIXTURE_RECEIPT_ALREADY_PRESENT")
    r657 = V657 / "live_r5_job.actual.json"
    old = json.loads(frozen(r657, "91a5142d649c5b356d87fa102e302446cda73b87176a6227c8315eeb33422e2c"))
    harness = Path(old["harness"]["path"])
    require(harness == V657 / "run_r5_probe.py", "V657_HARNESS_PATH_CHANGED")
    former = load(harness, old["harness"]["sha256"], "_v660_ordinary_suspended_fixture")
    r659 = V659 / "job_roster.actual.json"
    roster = json.loads(frozen(r659, "60fd7f67deb9c022a20753669899633dc1655ac16fdc63459c3f22e08a6b6b71"))
    query, layouts = roster_functions(roster)
    h = load(BASE / "G2_V637_NATIVE_CONTROL_PIPE_READ_ACCESS_V1" / "probe.py",
             "3ce1c9dc000a74fb8ea2f5940623e4c13deff6b70eb9ecd91cb71d64269bbf60", "_v660_sdk")
    sdk, sdk_ref = h["actual_sdk"]()
    limits = sdk.default_limits()
    limits["R1"]["process_starts"] = 2
    api = sdk.Win32(sdk.new_budget(limits))
    token = api.token(N(value=api.GetCurrentProcess()))
    require(token["type"] == 1 and token["elevated"] == 0, "FIXTURE_ORDINARY_PRIMARY")
    console, windows, build = build_pair()
    kernel = former["kernel_calls"]()
    normal = profile(sdk, api, former, kernel, query, layouts, console, "console_subsystem")
    altered = profile(sdk, api, former, kernel, query, layouts, windows, "windows_subsystem")
    proof = {
        "schema": "g2-v660-ordinary-job-subsystem-single-byte-control/1", "state": "SUBSYSTEM_PAIR_MEASURED",
        "scope": ref(HERE / "SCOPE.md"), "harness": ref(Path(__file__)), "V657": ref(r657), "V659": ref(r659),
        "build": build, "SDK": sdk_ref, "console": normal, "windows": altered,
        "meter_before_report": api.budget.snapshot(), "foreign_process_queries": 0,
        "formal_R5_approved": None, "protected_writes": 0, "formal_native_starts": 0, "formal_native_remaining": 1,
        "qualified_for_dispatch": False,
    }
    report = (json.dumps(proof, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    print(json.dumps(save(output, report), ensure_ascii=False))


if __name__ == "__main__":
    main()
