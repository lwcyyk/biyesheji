"""Run a single V26 synthetic W batch under retained source guards."""
from contextlib import ExitStack
import ctypes
from ctypes import wintypes
import hashlib
import json
import os
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
SDK = Path(r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py")
SCOPE = BASE / "G2_V472_R56_V26_PROTECTED_BOOTSTRAP_OBSERVATION_V1/scope.json"
RUNTIME = BASE / "R56_RUNTIME_FROZEN_ORIGIN_PUBLICATION_V1/publication.actual.json"
V26 = BASE / "G2_V457_REGRESSION_PROTECTED_PREPARATION_V1/r56_publication_candidate/publication.actual.json"
GUARD_SOURCE = BASE / "G2_V494_R56_REUSED_SYSTEM_SOURCE_GUARDS_V1/system_guard.py"
OUTER_SOURCE = BASE / "G2_V494_R56_REUSED_SYSTEM_SOURCE_GUARDS_V1/observe.py"
PROBE = HERE / "w_probe.py"
EXTRAS = [
    {"path": r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PROJECT_INPUTS_V1\tests\test_dsat_runner_poison_classification.py",
     "identity": "ea66413a664109312de81b00000001000000000000000000", "bytes": 59734,
     "sha256": "d578403369d3e65e8b0dec0748975f14cac9815cb4a80c856097fba269fbb238"},
    {"path": r"D:\G2-CC02-FormalHostCode-V1\G2_R56_W_FIXTURE_INPUTS_V1\R52_LOCAL_FIXTURE_SPEC.json",
     "identity": "ea66413a66410931c1f21b00000001000000000000000000", "bytes": 1516,
     "sha256": "5b797999f4bfcc2b18c9dfe10bbb84e2c4bf3a9c4a9aea47f9136ae00c425ef0"},
    {"path": r"D:\G2-CC02-FormalHostCode-V1\G2_R56_W_FIXTURE_INPUTS_V1\R42_28_TEST_MANIFEST.json",
     "identity": "ea66413a66410931c2f21b00000001000000000000000000", "bytes": 200249,
     "sha256": "aaf20e86f733b2eaa7b09254bfaca86b4d23ca69ef4ebf6fc001e11b9db0219d"},
]
LOCKS = {
    SDK: (187148, "1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d"),
    SCOPE: (39527, "0382070dacaec6455a757cd11d7d4fbd64820e0ef97826c8c8c54e0f5e2b7a0a"),
    RUNTIME: (44652, "a1d13f5b260d339383f93c49d6e850770661733f512ff109519b232060dd664e"),
    V26: (10395, "26b8b8dfd0561da6e96f735c65fca9a62a020efd7cf3780619b8c9c4ce5cc05a"),
    GUARD_SOURCE: (7423, "d1cedc88ae316472d9009462c85c5131a62cac1c461bf01fe578ae1d630cc767"),
    OUTER_SOURCE: (19714, "06ceed9395f4f50c12251dc555ab9e2f5dbcbab8c90db5d4744debb485259c7c"),
    PROBE: (11137, "e226f50d8745d44e7d35958977c85af341f269d6c3db8002150530a25bb3ab62"),
}


def need(value, reason):
    if not value:
        raise ValueError(reason)


def locked(path):
    size, digest = LOCKS[path]
    with path.open("rb", buffering=0) as stream:
        raw = stream.read(size + 1)
    need(len(raw) == size and hashlib.sha256(raw).hexdigest() == digest, "LOCKED_INPUT_CHANGED")
    return raw


def module(path, name):
    body = locked(path)
    result = types.ModuleType(name)
    result.__file__ = str(path)
    sys.modules[name] = result
    exec(compile(body, str(path), "exec"), result.__dict__)
    return result


def extra_guards(sdk, api, ordinary, stack, report):
    directories = {
        Path("D:" + os.sep),
        Path(r"D:\G2-CC02-FormalHostCode-V1"),
        Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PROJECT_INPUTS_V1"),
        Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PROJECT_INPUTS_V1\tests"),
        Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_W_FIXTURE_INPUTS_V1"),
    }
    pinned_directories = []
    for path in sorted(directories, key=lambda item: (len(item.parts), str(item).casefold())):
        handle = stack.enter_context(api.open(path, 0x120081, directory=True, share=3))
        facts = api.identity(handle, path, directory=True)
        sd = api.descriptor(handle)
        mask = api.allowed_mask(sd["raw"], ordinary)
        is_volume_root = path == Path("D:" + os.sep) and path == Path(path.anchor)
        forbidden = 0xC0040 if is_volume_root else 0xD0156
        report["extra_directory_observed"] = {"path": str(path), "identity": facts["identity"],
            "ordinary_maximum": mask, "forbidden_bits": mask & forbidden, "descriptor_sha256": sd["sha256"]}
        need(not mask & forbidden and mask & 0x21 == 0x21, "EXTRA_DIRECTORY_RIGHTS")
        if is_volume_root:
            need(facts["identity"] == "ea66413a6641093105000000000005000000000000000000" and
                 sd["owner"] == "S-1-5-18" and
                 sd["sha256"] == "548bcbdd7b0c6b4d4df07b2c0eebbe74414d8826b5dd0d436ffa8a2a3421fb86",
                 "EXTRA_VOLUME_ROOT_IDENTITY")
        else:
            need(sd["owner"] == "S-1-5-32-544" and sd["protected"], "EXTRA_DIRECTORY_AUTHORITY")
        pinned_directories.append((path, handle, facts, sd["sha256"], mask))
    pinned_files = []
    for row in EXTRAS:
        path = Path(row["path"])
        handle, facts = sdk.hash_and_pin(api, path, row["sha256"])
        stack.enter_context(handle)
        need(facts["identity"] == row["identity"] and facts["bytes"] == row["bytes"], "EXTRA_SOURCE_OBJECT")
        sd = api.descriptor(handle)
        mask = api.allowed_mask(sd["raw"], ordinary)
        need(sd["owner"] == "S-1-5-32-544" and sd["protected"] and not mask & 0xD0156 and
             mask == 1179817, "EXTRA_SOURCE_RIGHTS")
        pinned_files.append((handle, facts))
    report["extra_directories"] = [{"path": str(path), **facts, "descriptor_sha256": sd, "ordinary_maximum": mask}
                                   for path, _, facts, sd, mask in pinned_directories]
    report["extra_files"] = [facts for _, facts in pinned_files]
    return pinned_directories, pinned_files


def run_child(sdk, api, scope, report):
    handles, captures = [], []
    process = thread = None
    terminal = False
    birth = None
    try:
        stdin_r, stdin_w = api.pipe(child_reads=True)
        handles.extend((stdin_r, stdin_w))
        stdout_r, stdout_w = api.pipe(child_reads=False)
        handles.extend((stdout_r, stdout_w))
        stderr_r, stderr_w = api.pipe(child_reads=False)
        handles.extend((stderr_r, stderr_w))
        image = Path(scope["interpreter"]["path"])
        report["child_create_issued"] = True
        process, thread, pid = api.create_process(image, ("-I", "-S", "-B", "-u", "-X", "utf8", str(PROBE)),
            [stdin_r, stdout_w, stderr_w], stdin_r, stdout_w, stderr_w, appcontainer=False)
        birth = api.fingerprint(process, expected_pid=pid)
        token = api.token(process)
        need(not birth["exited"] and Path(birth["image"]) == image and
             token == {"user_sid": sdk.OWNER_SID, "type": 1, "elevated": 0,
                       "appcontainer": False, "package_sid": None, "capability_count": 0}, "CHILD_IDENTITY")
        report.update(birth=birth, token=token)
        for handle in (stdin_r, stdin_w, stdout_w, stderr_w):
            handle.close()
        for handle in (stdout_r, stderr_r):
            capture = sdk.PipeCapture(api, handle, 16384)
            capture.start()
            captures.append(capture)
        api.budget.charge("ResumeThread_W_component_once")
        api.win(api.ResumeThread(thread.value) == 1, "resume W component")
        thread.close()
        thread = None
        report["resume_issued"] = True
        if not api.wait(process, 120000, tail=True):
            raise ValueError("W_COMPONENT_TIMEOUT")
        terminal = True
        report["terminal"] = api.terminal_fingerprint(process, birth)
        report["exit"] = api.exit_code(process)
        stdout, stderr = [capture.confirmed(5) for capture in captures]
        report["streams"] = [{"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
                              "EOF": capture.eof, "issue": capture.issue}
                             for raw, capture in zip((stdout, stderr), captures)]
        report["stdout_hex"], report["stderr_hex"] = stdout.hex(), stderr.hex()
        need(report["exit"] == 0 and not stderr and len(stdout.splitlines()) == 1, "W_COMPONENT_EXIT")
        observed = json.loads(stdout)
        need(observed["state"] == "PASS_SYNTHETIC_V26_W_BATCH" and observed["pid"] == pid and
             len(observed["variants"]) == 20 and observed["budget"]["faults"] == 37 and
             observed["budget"]["callbacks"] == 66 and not observed["formal_loader_ready"] and
             not observed["formal_main_called"] and observed["original28_and54"] == "NOT_RUN", "W_BATCH_RESULT")
        maps = observed["post_T01_mappings"]["rows"]
        need(len(maps) == 19 and all(row["status"] == 0 for row in maps), "W_POST_T01_MAPPINGS")
        names = {Path(row["path"]).name.casefold() for row in maps}
        need({"_bz2.pyd", "_lzma.pyd"} <= names, "W_T01_EXTENSION_SET")
        journal = Path(observed["journal"]["path"])
        need(journal == HERE / "outputs/LOCAL_CONTROL_FLOW_WITNESS.jsonl" and
             0 < observed["journal"]["bytes"] <= 524288, "W_JOURNAL_SCOPE")
        with api.open(journal, 0x80020080, share=1) as handle:
            facts = api.identity(handle, journal)
            need(facts["bytes"] == observed["journal"]["bytes"], "W_JOURNAL_SIZE")
            body = bytearray()
            while len(body) < facts["bytes"]:
                part = api.read(handle, min(65536, facts["bytes"] - len(body)))
                need(part, "W_JOURNAL_SHORT")
                body.extend(part)
            need(not api.read(handle, 1) and hashlib.sha256(body).hexdigest() == observed["journal"]["sha256"],
                 "W_JOURNAL_DIGEST")
            api.source_end_identity(handle, facts)
        lines = [json.loads(line) for line in body.splitlines()]
        need(len(lines) == 20 and [row["variant_id"] for row in lines] == observed["variants"] and
             all(row["result"]["status"] == "PASS" and row["witness"]["observation_complete"] for row in lines),
             "W_JOURNAL_CONTENT")
        report["observed"] = observed
        report["journal_identity"] = facts["identity"]
        report["journal_readback"] = {"bytes": len(body), "sha256": hashlib.sha256(body).hexdigest(), "entries": len(lines)}
    finally:
        if process is not None and not terminal:
            if not api.wait(process, 0, tail=True):
                api.budget.charge("terminate_owned_W_component_once", tail=True)
                api.win(api.TerminateProcess(process.value, 92), "stop owned W component")
                while not api.wait(process, 1000, tail=True):
                    pass
            terminal = True
            if birth is not None and "terminal" not in report:
                report["terminal"] = api.terminal_fingerprint(process, birth)
                report["exit"] = api.exit_code(process)
        for capture in captures:
            capture.done.wait(5)
        if captures and "streams" not in report:
            report["partial_streams"] = [{"hex": bytes(capture.raw).hex(), "EOF": capture.eof, "issue": capture.issue}
                                         for capture in captures]
        for handle in reversed(handles):
            handle.close(tail=True)
        if thread is not None:
            thread.close(tail=True)
        if process is not None:
            process.close(tail=True)
            report["original_process_closed"] = process.closed


def main():
    sdk = module(SDK, "_v499_sdk")
    scope = json.loads(locked(SCOPE))
    runtime, v26 = json.loads(locked(RUNTIME)), json.loads(locked(V26))
    published = {row["path"]: row for row in runtime["files"] + v26["files"]}
    need(len(published) == 105 and len(scope["sources"]) == 127, "SOURCE_CATALOGUE")
    for row in scope["sources"]:
        if row["kind"] != "system":
            need(row["path"] in published, "PUBLISHED_SOURCE_MISSING")
            row["_published"] = published[row["path"]]
    directories = runtime["directories"] + v26["directories"]
    limits = sdk.default_limits()
    limits["R1"]["process_starts"] = 1
    limits["R2"].update(work_calls=9000, tail_calls=2000, work_read_bytes=67108864, tail_read_bytes=1048576)
    limits["R3"]["handles"] = 256
    api = sdk.Win32(sdk.new_budget(limits))
    actor = types.SimpleNamespace(value=api.GetCurrentProcess())
    token = api.token(actor)
    need(token == {"user_sid": sdk.OWNER_SID, "type": 1, "elevated": 0, "appcontainer": False,
                   "package_sid": None, "capability_count": 0}, "ORDINARY_ACTOR")
    result = {"schema": "r56-v26-guarded-single-w-observer/1", "state": "UNKNOWN", "issue": None,
              "directories": [], "images": [], "terminal_recheck": False, "W": {},
              "formal_starts": 0, "protected_writes": 0, "automatic_retries": 0}
    try:
        with ExitStack() as stack:
            p = wintypes.HANDLE()
            api.budget.charge("open_primary_duplicate")
            api.win(api.OpenProcessToken(actor.value, 0x0A, ctypes.byref(p)), "primary token")
            primary = stack.enter_context(sdk.OwnedHandle(api, p.value, "primary"))
            o = wintypes.HANDLE()
            api.budget.charge("duplicate_identification")
            api.win(api.DuplicateTokenEx(primary.value, 8, None, 1, 2, ctypes.byref(o)), "ordinary token")
            ordinary = stack.enter_context(sdk.OwnedHandle(api, o.value, "ordinary"))
            for path in (GUARD_SOURCE, OUTER_SOURCE, PROBE):
                handle, facts = sdk.hash_and_pin(api, path, LOCKS[path][1])
                stack.enter_context(handle)
                need(facts["bytes"] == LOCKS[path][0], "COMPONENT_SOURCE_LENGTH")
            outer = module(OUTER_SOURCE, "_v499_existing_outer")
            system_guard = module(GUARD_SOURCE, "_v499_existing_system_guard")
            system_meter = {"calls": 0, "read_requests": 0}
            system_exact = system_guard.catalogue(
                json.loads(system_guard.read_locked(system_guard.SNAPSHOT, system_meter)),
                json.loads(system_guard.read_locked(system_guard.OBSERVATION / "scope.json", system_meter)),
                json.loads(system_guard.read_locked(system_guard.OBSERVATION / "observation.actual.json", system_meter)))
            result["system_input_meter"] = system_meter

            def guarded(system_pins):
                guards = outer.source_guards(sdk, api, ordinary, stack, scope, directories, system_pins)
                extra_dirs, extra_files = extra_guards(sdk, api, ordinary, stack, result)
                result["reused_system_originals"] = len(system_pins)
                result["runtime_source_guards"] = len(guards)
                run_child(sdk, api, scope, result["W"])
                for handle, facts, row, sd, directory in guards:
                    if directory:
                        after, actual_sd = outer.access(api, handle, ordinary, row, True)
                        need(after["identity"] == facts["identity"] and actual_sd == sd, "RUNTIME_DIRECTORY_END")
                    else:
                        api.source_end_identity(handle, facts)
                for path, handle, facts, sd, mask in extra_dirs:
                    after = api.identity(handle, path, directory=True)
                    current = api.descriptor(handle)
                    current_mask = api.allowed_mask(current["raw"], ordinary)
                    need(after["identity"] == facts["identity"] and current["sha256"] == sd and current_mask == mask,
                         "EXTRA_DIRECTORY_END")
                for handle, facts in extra_files:
                    api.source_end_identity(handle, facts)
                result["all_protected_source_rechecks"] = len(guards) + len(system_pins) + len(extra_files)

            system_guard.inspect(sdk, api, system_exact, ordinary, result, guarded)
        result["state"] = "PASS_PROTECTED_V26_SINGLE_W_COMPONENT"
    except Exception as error:
        result["issue"] = {"type": type(error).__name__, "text": str(error)[:512]}
    finally:
        result["named_budget"] = api.budget.snapshot()
        if api.budget.live_handles or api.budget.retained:
            result["state"] = "UNKNOWN_CLEANUP"
    print(json.dumps(result, ensure_ascii=True, separators=(",", ":")))
    return 0 if result["state"].startswith("PASS_") else 2


if __name__ == "__main__":
    raise SystemExit(main())
