"""Test process-object access against a single owned ordinary child."""
import ctypes
from ctypes import wintypes
import hashlib
import json
import os
from pathlib import Path
import sys
import time
import types

HERE = Path(__file__).resolve().parent
CHILD = HERE / "held_child.py"
SDK = Path(r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py")
SDK_SHA = "1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d"
CHILD_SHA = "689049c09d6c147d1cd06debf72af549c726d41bf0f1a27ef0a7060bf059baf9"
DANGEROUS = {
    "PROCESS_DUP_HANDLE": 0x0040,
    "PROCESS_VM_WRITE": 0x0020,
    "PROCESS_VM_OPERATION": 0x0008,
    "PROCESS_CREATE_THREAD": 0x0002,
    "PROCESS_TERMINATE": 0x0001,
    "WRITE_DAC": 0x40000,
    "WRITE_OWNER": 0x80000,
}


def require(value, reason):
    if not value:
        raise ValueError(reason)


def load_sdk():
    with SDK.open("rb", buffering=0) as stream:
        raw = stream.read(187149)
    require(len(raw) == 187148 and hashlib.sha256(raw).hexdigest() == SDK_SHA, "SDK_CHANGED")
    module = types.ModuleType("_v487_existing_sdk")
    module.__file__ = str(SDK)
    sys.modules[module.__name__] = module
    exec(compile(raw, str(SDK), "exec"), module.__dict__)
    return module


def access_attempts(api, pid):
    rows = []
    for name, access in DANGEROUS.items():
        ctypes.set_last_error(0)
        api.budget.charge("OpenProcess_independent_" + name, read=4)
        handle = api.OpenProcess(access, False, pid)
        error = ctypes.get_last_error()
        if handle:
            api.budget.hold()
            api.budget.charge("CloseHandle_unexpected_access")
            if not api.CloseHandle(handle):
                api.budget.retained.append(handle)
                raise ctypes.WinError(ctypes.get_last_error(), "close unexpectedly granted handle")
            api.budget.released()
        rows.append({"access": name, "mask": access, "granted": bool(handle), "winerror": 0 if handle else error})
    return rows


def main():
    sdk = load_sdk()
    limits = sdk.default_limits()
    limits["R2"].update(work_calls=512, tail_calls=512, work_read_bytes=524288, tail_read_bytes=131072)
    limits["R3"]["handles"] = 32
    api = sdk.Win32(sdk.new_budget(limits))
    actor = types.SimpleNamespace(value=api.GetCurrentProcess())
    token = api.token(actor)
    require(token == {"user_sid": sdk.OWNER_SID, "type": 1, "elevated": 0, "appcontainer": False,
                      "package_sid": None, "capability_count": 0}, "ORDINARY_ACTOR_REQUIRED")
    report = {"schema": "g2-process-object-handle-access/1", "state": "UNKNOWN", "actor": token,
              "issue": None, "formal_starts": 0, "protected_writes": 0, "create_issued": False}
    source = process = thread = None
    handles, captures = [], []
    terminal = False
    original = None
    try:
        source, source_fact = sdk.hash_and_pin(api, CHILD, CHILD_SHA)
        require(source_fact["bytes"] == 239, "CHILD_SOURCE_LENGTH")
        token_handle = wintypes.HANDLE()
        api.budget.charge("open_actual_primary_query_duplicate")
        api.win(api.OpenProcessToken(actor.value, 0x0A, ctypes.byref(token_handle)), "own primary")
        with sdk.OwnedHandle(api, token_handle.value, "primary") as primary:
            duplicated = wintypes.HANDLE()
            api.budget.charge("duplicate_actual_identification")
            api.win(api.DuplicateTokenEx(primary.value, 8, None, 1, 2, ctypes.byref(duplicated)),
                    "actual identification token")
            with sdk.OwnedHandle(api, duplicated.value, "identification") as ordinary:
                stdin_read, stdin_write = api.pipe(child_reads=True)
                stdout_read, stdout_write = api.pipe(child_reads=False)
                stderr_read, stderr_write = api.pipe(child_reads=False)
                handles.extend((stdin_read, stdin_write, stdout_read, stdout_write, stderr_read, stderr_write))
                report["create_issued"] = True
                process, thread, pid = api.create_process(Path(sys.executable),
                    ("-I", "-S", "-B", "-u", "-X", "utf8", str(CHILD)),
                    [stdin_read, stdout_write, stderr_write], stdin_read, stdout_write, stderr_write,
                    appcontainer=False)
                original = api.fingerprint(process, expected_pid=pid)
                actual = api.token(process)
                require(actual == token and not original["exited"] and
                        Path(original["image"]) == Path(sys.executable), "CHILD_PRIMARY_OR_IMAGE")
                report.update(child_birth=original, child_token=actual)
                descriptor = api.descriptor(process)
                mapping = sdk.GenericMapping(0x20000, 0x20000, 0x20000, 0x1fffff)
                mask = api.allowed_mask(descriptor["raw"], ordinary, mapping=mapping)
                report["child_process_descriptor"] = {"owner": descriptor["owner"],
                    "protected": descriptor["protected"], "sha256": descriptor["sha256"],
                    "ordinary_maximum": mask}
                report["before_resume_access"] = access_attempts(api, pid)
                for handle in (stdin_read, stdout_write, stderr_write):
                    handle.close()
                for handle in (stdout_read, stderr_read):
                    capture = sdk.PipeCapture(api, handle, 1024)
                    capture.start()
                    captures.append(capture)
                api.budget.charge("ResumeThread_once")
                api.win(api.ResumeThread(thread.value) == 1, "child resume")
                thread.close()
                thread = None
                until = time.monotonic() + 5
                while b"\n" not in captures[0].raw and not captures[0].done.is_set() and time.monotonic() < until:
                    time.sleep(0.01)
                ready = bytes(captures[0].raw).splitlines()
                require(len(ready) == 1 and json.loads(ready[0]) == {"state": "READY", "pid": pid},
                        "CHILD_READY")
                require(not api.wait(process, 0, tail=True), "CHILD_ALREADY_TERMINATED")
                report["after_resume_access"] = access_attempts(api, pid)
                require(descriptor["protected"] and descriptor["owner"] == sdk.OWNER_SID and
                        all(not row["granted"] and row["winerror"] == 5
                            for group in ("before_resume_access", "after_resume_access") for row in report[group]),
                        "ORDINARY_ACCESS_NOT_EXCLUDED")
                api.write(stdin_write, b"Q")
                stdin_write.close()
                if not api.wait(process, 8000, tail=True):
                    raise ValueError("CHILD_TIMEOUT")
                terminal = True
                report["child_terminal"] = api.terminal_fingerprint(process, original)
                report["exit"] = api.exit_code(process)
                stdout, stderr = [capture.confirmed(5) for capture in captures]
                report["streams"] = [{"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
                                      "EOF": capture.eof, "issue": capture.issue}
                                     for raw, capture in zip((stdout, stderr), captures)]
                report["stdout_hex"], report["stderr_hex"] = stdout.hex(), stderr.hex()
                require(report["exit"] == 0 and not stderr, "CHILD_EXIT_OR_STDERR")
                api.source_end_identity(source, source_fact)
                report["state"] = "PASS_SAME_USER_PROCESS_ACCESS_DENIED"
    except Exception as error:
        report["issue"] = {"type": type(error).__name__, "text": str(error)[:512]}
    finally:
        if process is not None and not terminal:
            if not api.wait(process, 0, tail=True):
                api.budget.charge("terminate_owned_fixture_once", tail=True)
                api.win(api.TerminateProcess(process.value, 89), "terminate owned fixture")
                while not api.wait(process, 1000, tail=True):
                    pass
            terminal = True
            if original is not None and "child_terminal" not in report:
                report["child_terminal"] = api.terminal_fingerprint(process, original)
                report["exit"] = api.exit_code(process)
        for capture in captures:
            capture.done.wait(5)
        for handle in reversed(handles):
            handle.close(tail=True)
        if thread is not None:
            thread.close(tail=True)
        if process is not None:
            process.close(tail=True)
            report["original_process_closed"] = process.closed
        if source is not None:
            source.close(tail=True)
        report["named_budget"] = api.budget.snapshot()
        if api.budget.live_handles or api.budget.retained:
            report["state"] = "UNKNOWN_CLEANUP"
    print(json.dumps(report, separators=(",", ":"), ensure_ascii=True))
    return 0 if report["state"].startswith("PASS_") else 2


if __name__ == "__main__":
    raise SystemExit(main())
