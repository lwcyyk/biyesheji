"""Measure the V638 event over the V633 collector on ordinary fixture processes."""

import ast
from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
import queue
import subprocess
import threading
from types import SimpleNamespace


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
V633 = BASE / "G2_V633_NATIVE_DOCUMENT_ORDER_BUILD_V1" / "CANDIDATE"
V637 = BASE / "G2_V637_NATIVE_CONTROL_PIPE_READ_ACCESS_V1"
V638 = BASE / "G2_V638_NATIVE_ORIGINAL_ACK_EVENT_COMPONENT_V1"
SOURCE = HERE / "ack_pipe_fixture.c"
TARGET = HERE / "ack_pipe_fixture.exe"
EXPECTED_STDERR = b"ordinary ACK fixture stderr\n"


def require(value, issue):
    if not value:
        raise ValueError(issue)


def ref(path):
    body = path.read_bytes()
    return {"path": str(path), "bytes": len(body), "sha256": sha256(body).hexdigest()}


def save(path, body):
    with path.open("xb") as stream:
        require(stream.write(body) == len(body), "FIXTURE_SHORT_RECORD_WRITE")
    return ref(path)


def extracted(path, expected_digest, name, globals_):
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == expected_digest, "FIXTURE_DEFINITION_SOURCE_CHANGED")
    node = next(node for node in ast.parse(raw).body if getattr(node, "name", "") == name)
    exec(compile(ast.Module(body=[node], type_ignores=[]), str(path), "exec"), globals_)
    return globals_[name]


def compiler():
    previous = json.loads((V633 / "issuer" / "build.actual.json").read_bytes())["args"]
    args = [previous[0], "/nologo", "/TC", "/std:c11", "/W4", "/WX", "/MT", "/utf-8",
            "/I" + str(V638 / "issuer")]
    args.extend(arg for arg in previous if arg.startswith("/IC:"))
    args.extend(("/Fo" + str(HERE / "ack_pipe_fixture.obj"), str(SOURCE), "/link"))
    args.extend(arg for arg in previous if arg.startswith("/LIBPATH:"))
    args.extend(("kernel32.lib", "/OUT:" + str(TARGET)))
    result = subprocess.run(args, cwd=HERE, capture_output=True, check=False, timeout=30)
    logs = {"exit": result.returncode, "stdout": save(HERE / "compiler.stdout.raw", result.stdout),
            "stderr": save(HERE / "compiler.stderr.raw", result.stderr)}
    if result.returncode:
        print(result.stdout.decode("gb18030", errors="replace"))
        raise ValueError("ORDINARY_ACK_FIXTURE_COMPILATION")
    return logs


class CaptureReads:
    def __init__(self, api):
        self.api = api
        self.requests = []

    def read(self, handle, width, *, tail=False):
        body = self.api.read(handle, width, tail=tail)
        self.requests.append({"requested": width, "returned": len(body), "eof": not body})
        return body


def spawn(held, api, capture_type, arguments, observe_events):
    stdin_reader, stdin_writer = api.pipe(child_reads=True)
    stdout_reader, stdout_writer = api.pipe(child_reads=False)
    stderr_reader, stderr_writer = api.pipe(child_reads=False)
    for handle in (stdin_reader, stdin_writer, stdout_reader, stdout_writer, stderr_reader, stderr_writer):
        held.enter_context(handle)
    process, thread, pid = api.create_process(TARGET, arguments, [stdin_reader, stdout_writer, stderr_writer],
                                              stdin_reader, stdout_writer, stderr_writer, appcontainer=False)
    held.enter_context(process)
    held.enter_context(thread)

    def stop_owned_fixture_on_failure():
        if not api.wait(process, 0, tail=True):
            stdin_writer.close(tail=True)
            if not api.wait(process, 1000, tail=True):
                api.budget.charge("owned ordinary fixture termination", tail=True)
                api.win(api.TerminateProcess(process.value, 28), "stop owned fixture")
                require(api.wait(process, 1000, tail=True), "OWNED_FIXTURE_STOP_UNKNOWN")

    held.callback(stop_owned_fixture_on_failure)
    birth = api.fingerprint(process, expected_pid=pid)
    require(not birth["exited"] and Path(birth["image"]) == TARGET, "FIXTURE_ORIGINAL_IMAGE")
    for copy in (stdin_reader, stdout_writer, stderr_writer):
        copy.close()
    reads = [CaptureReads(api), CaptureReads(api)]
    captures = [capture_type(reads[0], stdout_reader, 16384, events=observe_events),
                capture_type(reads[1], stderr_reader, 8192)]
    for capture in captures:
        capture.start()
    api.budget.charge("resume owned ordinary fixture")
    require(api.ResumeThread(thread.value) == 1, "FIXTURE_RESUME")
    thread.close()
    return SimpleNamespace(process=process, birth=birth, write=stdin_writer, reads=reads, captures=captures)


def finish(api, fixture, label):
    require(api.wait(fixture.process, 2000, tail=True), "FIXTURE_EXIT_UNCONFIRMED")
    terminal = api.terminal_fingerprint(fixture.process, fixture.birth)
    terminal["exit_code"] = api.exit_code(fixture.process)
    require(terminal["exit_code"] == 0, "FIXTURE_UNEXPECTED_EXIT")
    for lane, capture, reads in zip(("stdout", "stderr"), fixture.captures, fixture.reads, strict=True):
        require(capture.done.wait(2) and capture.eof and not capture.issue, "FIXTURE_DUAL_EOF")
        capture.thread.join()
        terminal[lane] = {"raw": save(HERE / (label + "." + lane + ".raw"), bytes(capture.raw)),
                          "reads": reads.requests, "eof": True}
    return terminal


def case(api, capture_type, observe_ack, name, wrong):
    with ExitStack() as held:
        entry = spawn(held, api, capture_type, ("entry-fixture",), False)
        issuer = spawn(held, api, capture_type, (
            "emit-wrong-birth" if wrong else "emit-exact", str(entry.birth["pid"]), str(entry.birth["created"]),
        ), True)
        session = SimpleNamespace(issuer_birth=issuer.birth, entry_birth=entry.birth, process=issuer.process,
                                  entry=entry.process, captures=issuer.captures)
        api.write(issuer.write, b"A")
        try:
            ack = observe_ack(session)
        except ValueError as error:
            require(wrong and str(error) == "CPP_ORIGINAL_ACK_EVENT_IDENTITY", "UNEXPECTED_LIVE_ACK_REFUSAL")
            state = "REFUSED_WRONG_ENTRY_BIRTH"
            ack = {"issue": str(error)}
        else:
            require(not wrong, "ACCEPTED_WRONG_ENTRY_BIRTH")
            state = "ACCEPTED_EXACT_LIVE_FRAME"
        for fixture in (issuer, entry):
            api.write(fixture.write, b"Q")
            fixture.write.close(tail=True)
        issuer_terminal = finish(api, issuer, name + ".issuer")
        entry_terminal = finish(api, entry, name + ".entry")
        require(bytes(issuer.captures[1].raw) == EXPECTED_STDERR and all(not c.raw for c in entry.captures),
                "FIXTURE_RAW_STDERR_OR_ENTRY_STREAM")
        frame = json.loads(issuer.captures[0].raw)
        require(frame["issuer_pid"] == issuer_terminal["pid"]
                and int(frame["issuer_created"]) == issuer_terminal["created"]
                and int(frame["entry_created"]) == entry_terminal["created"] + int(wrong),
                "FIXTURE_FRAME_BIRTH_JOIN")
    require(not api.budget.retained and api.budget.live_handles == 0, "FIXTURE_RELEASES_UNCONFIRMED")
    return {"state": state, "receiver": ack, "issuer": issuer_terminal, "entry": entry_terminal,
            "next_control_frames_sent": 0, "owned_handles_after": api.budget.live_handles}


def main():
    output = HERE / "original_pipe.actual.json"
    require(not output.exists() and not TARGET.exists(), "FIXTURE_SLOT_ALREADY_USED")
    compilation = compiler()
    helper = V637 / "probe.py"
    helper_raw = helper.read_bytes()
    require(sha256(helper_raw).hexdigest() == "3ce1c9dc000a74fb8ea2f5940623e4c13deff6b70eb9ecd91cb71d64269bbf60",
            "FIXTURE_SDK_HELPER_CHANGED")
    environment = {"__file__": str(helper), "__name__": "_v639_sdk_reuse"}
    exec(compile(helper_raw, str(helper), "exec"), environment)
    sdk, sdk_ref = environment["actual_sdk"]()
    limits = sdk.default_limits()
    limits["R1"]["process_starts"] = 4
    api = sdk.Win32(sdk.new_budget(limits))
    ordinary = api.token(SimpleNamespace(value=api.GetCurrentProcess()))
    require(ordinary["elevated"] == 0 and ordinary["type"] == 1, "FIXTURE_REQUIRES_ORDINARY_PRIMARY")
    capture = extracted(V633 / "g2_native_live_observer_v633.py",
                        "cfb07494d27e2ff8d27bc88190bc9252f1ed3b5b4acda1f9c9debbb33dd3bfa3", "EventCapture",
                        {"require": require, "threading": threading, "queue": queue, "json": json})
    observe_ack = extracted(V638 / "observer_driver.ack_event_v638.py",
                            "f07a16025824371fe2b0fc9b50dace2bbe3a47b484ef4f51f786ab7b90c4bf60",
                            "observe_ack_consumed", {"require": require, "api": api, "sdk": sdk})
    results = [case(api, capture, observe_ack, "exact", False), case(api, capture, observe_ack, "wrong_birth", True)]
    receipt = {
        "schema": "g2-v639-ordinary-live-ack-dual-stream/1",
        "state": "REAL_ORIGINAL_STREAM_ACK_ACCEPTS_AND_WRONG_BIRTH_REFUSED",
        "scope": ref(HERE / "SCOPE.md"), "fixture": ref(SOURCE), "fixture_executable": ref(TARGET),
        "harness": ref(Path(__file__)), "SDK": sdk_ref, "compiler": compilation,
        "V638_component": ref(V638 / "ack_component.actual.json"), "results": results,
        "meter_before_report": api.budget.snapshot(), "actual_ordinary_process_starts": 4,
        "protected_writes": 0, "formal_role_starts": 0, "formal_native_starts": 0, "formal_native_remaining": 1,
    }
    print(json.dumps(save(output, (json.dumps(receipt, indent=2, ensure_ascii=False)+"\n").encode("utf-8")),
                     ensure_ascii=False))


if __name__ == "__main__":
    main()
