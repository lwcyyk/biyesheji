"""Join existing guarded-creator and pre-resume fixtures in one synthetic attempt."""
import _winapi
import ctypes
from ctypes import wintypes
import hashlib
import importlib.util
import json
import msvcrt
import os
from pathlib import Path
import queue
import subprocess
import sys
import time
import types

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
CREATOR_MODULE = BASE / "G2_V489_NATIVE_GUARDED_CREATOR_RECEIVER_COMPONENT_V1/observe.py"
PRE_MODULE = BASE / "G2_V474_NATIVE_PRE_RESUME_RECEIPT_CONTROL_V1/observe.py"
ROOT_EXE = HERE / "control.exe"
CREATOR_SOURCE = CREATOR_MODULE.parent / "producer.py"
FRAME = BASE / "G2_V463_INTEGRATED_BOUNDED_CUSTODY_CHECK_V1/normal.receipt.raw"
EXPECTED = {
    CREATOR_MODULE: (15219, "431bf924d3a8301e9ec0fbcc59a4b15ca25ccb7aad9c38552656e09bc8ebe6c0"),
    PRE_MODULE: (14160, "ce9e4956f4d1662d55331f30b7fec690c2acff631add8d6660f10f5b234a87ed"),
    ROOT_EXE: (182784, "4e63164914b1aa8f78b57837a027b4f89d0f9d6021b0fc2588d061cbb7a582fe"),
    CREATOR_SOURCE: (2905, "17b7dcc40c38a273cb5611a048f8362d49cd177e0ca67d0490bab433637cba13"),
    FRAME: (738, "ca22ecdbfecf4aa2387cabf75fcf594dd88e2c8337799e9cbb4c5f17c7c9ff22"),
}


def need(value, reason):
    if not value:
        raise ValueError(reason)


def seal(path, data):
    with path.open("xb", buffering=0) as stream:
        need(stream.write(data) == len(data), "SEAL_SHORT")
        os.fsync(stream.fileno())
    return {"path": str(path), "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def json_seal(path, data):
    return seal(path, (json.dumps(data, ensure_ascii=True, indent=2) + "\n").encode("ascii"))


def locked(path):
    size, digest = EXPECTED[path]
    raw = path.read_bytes()
    need(len(raw) == size and hashlib.sha256(raw).hexdigest() == digest, "SOURCE_CHANGED")
    return raw


def module(path, name):
    source = locked(path)
    result = types.ModuleType(name)
    result.__file__ = str(path)
    sys.modules[name] = result
    exec(compile(source, str(path), "exec"), result.__dict__)
    return result


def terminal(pre, handle, before):
    need(_winapi.WaitForSingleObject(handle, 0) == 0, "ORIGINAL_TERMINAL")
    values = [wintypes.FILETIME() for _ in range(4)]
    pre.win(pre.times_of(handle, *(ctypes.byref(x) for x in values)))
    pid = pre.pid_of(handle)
    born = str((values[0].dwHighDateTime << 32) | values[0].dwLowDateTime)
    gone = str((values[1].dwHighDateTime << 32) | values[1].dwLowDateTime)
    code = wintypes.DWORD()
    pre.win(pre.exit_of(handle, ctypes.byref(code)))
    need(pid == before["pid"] and born == before["created"] and int(gone) >= int(born), "TERMINAL_ID")
    return {"pid": pid, "created": born, "exited": gone, "exit": code.value}


def main():
    guarded = module(CREATOR_MODULE, "_v515_guarded_existing")
    pre = module(PRE_MODULE, "_v515_pre_existing")
    pre.HERE = HERE
    pre.IMAGE = ROOT_EXE
    sdk = guarded.load_sdk()
    limits = sdk.default_limits()
    limits["R1"]["process_starts"] = 1
    limits["R2"].update(work_calls=2000, tail_calls=1000, work_read_bytes=2097152, tail_read_bytes=524288)
    limits["R3"]["handles"] = 64
    api = sdk.Win32(sdk.new_budget(limits))
    actor = types.SimpleNamespace(value=api.GetCurrentProcess())
    need(api.token(actor) == {"user_sid": sdk.OWNER_SID, "type": 1, "elevated": 0,
                              "appcontainer": False, "package_sid": None, "capability_count": 0},
         "ORDINARY_ACTOR_REQUIRED")
    slot = {"schema": "g2-v516-bound-s-refusal-slot/1", "formal_starts": 0, "protected_writes": 0,
            "max_creator_starts": 1, "max_root_starts": 1, "max_s_starts": 1, "automatic_retries": 0,
            "scope": "ordinary synthetic creator-bound S with exclusive-writer refusal"}
    json_seal(HERE / "fixture.slot.json", slot)
    report = {**slot, "state": "UNKNOWN_NO_RETRY", "creator": None, "ROOT": None, "S": None}
    primary = ordinary = reader = creator = proc = supervisor = creator_observer = None
    sources, raw_writers, captures = [], [], {}
    try:
        for path in (CREATOR_MODULE, PRE_MODULE, ROOT_EXE, CREATOR_SOURCE, FRAME):
            locked(path)
            handle, facts = sdk.hash_and_pin(api, path, EXPECTED[path][1])
            sources.append((handle, facts))
            need(facts["bytes"] == EXPECTED[path][0], "SOURCE_SIZE")
        primary_value = wintypes.HANDLE()
        api.budget.charge("open_primary_token_duplicate")
        api.win(api.OpenProcessToken(actor.value, 0x0A, ctypes.byref(primary_value)), "primary token")
        primary = sdk.OwnedHandle(api, primary_value.value, "primary")
        ordinary_value = wintypes.HANDLE()
        api.budget.charge("duplicate_identification_token")
        api.win(api.DuplicateTokenEx(primary.value, 8, None, 1, 2, ctypes.byref(ordinary_value)), "ordinary token")
        ordinary = sdk.OwnedHandle(api, ordinary_value.value, "ordinary")
        pipe_name = r"\\.\pipe\g2-v489-" + str(os.getpid()) + "-" + str(time.monotonic_ns())
        creator = guarded.Original(sdk, api, Path(sys.executable),
            ("-I", "-S", "-B", "-u", "-X", "utf8", str(CREATOR_SOURCE), pipe_name, str(os.getpid())))
        descriptor = api.descriptor(creator.process)
        mask = api.allowed_mask(descriptor["raw"], ordinary,
                                mapping=sdk.GenericMapping(0x20000, 0x20000, 0x20000, 0x1fffff))
        need(descriptor["protected"] and descriptor["owner"] == sdk.OWNER_SID and mask == 0x20000,
             "CREATOR_DESCRIPTOR")
        report["creator_descriptor"] = {"owner": descriptor["owner"], "protected": descriptor["protected"],
                                        "sha256": descriptor["sha256"], "ordinary_maximum": mask}
        report["creator_access_before"] = guarded.rejected_opens(api, creator.pid)
        creator.resume()
        need(creator.lines(1)[0] == {"stage": "READY", "pid": creator.pid, "handle_inheritable": False},
             "CREATOR_READY")
        api.budget.charge("open_component_pipe_reader")
        value = api.CreateFileW(pipe_name, 0x80000100, 0, None, 3, 0, None)
        need(value not in (None, sdk.INVALID_HANDLE), "PIPE_OPEN")
        reader = sdk.OwnedHandle(api, value, "receipt_reader")
        mode = wintypes.DWORD(3)
        api.budget.charge("SetNamedPipeHandleState_message_nowait")
        api.win(api.SetNamedPipeHandleState(reader.value, ctypes.byref(mode), None, None), "pipe mode")
        creator_pid = wintypes.ULONG()
        api.budget.charge("GetNamedPipeServerProcessId_component", read=4)
        api.win(api.GetNamedPipeServerProcessId(reader.value, ctypes.byref(creator_pid)), "pipe creator")
        need(creator_pid.value == creator.pid, "PIPE_CREATOR_ID")
        api.inherited(reader)
        duplicate = wintypes.HANDLE()
        api.budget.charge("duplicate_original_creator_query_wait", read=ctypes.sizeof(duplicate))
        api.win(api.DuplicateHandle(api.GetCurrentProcess(), creator.process.value, api.GetCurrentProcess(),
                                   ctypes.byref(duplicate), 0x101000, True, 0), "creator query duplicate")
        creator_observer = sdk.OwnedHandle(api, duplicate.value, "creator_query_wait")
        for name in ("S_stdout", "S_stderr"):
            rd, wr = _winapi.CreatePipe(None, 4096)
            raw_writers.append(wr)
            os.set_handle_inheritable(wr, True)
            stream = os.fdopen(msvcrt.open_osfhandle(rd, os.O_RDONLY | os.O_BINARY), "rb", buffering=0)
            captures[name] = pre.Capture(stream)
        startup = subprocess.STARTUPINFO(lpAttributeList={"handle_list": [reader.value, *raw_writers, creator_observer.value]})
        report["root_create_issued"] = True
        proc = subprocess.Popen([str(ROOT_EXE), "--fixture-root", str(reader.value), *map(str, raw_writers), str(creator_observer.value)],
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                startupinfo=startup, close_fds=True, bufsize=0, cwd=HERE)
        original_root = int(proc._handle)
        root_birth = pre.facts(original_root)
        need(root_birth["pid"] == proc.pid and root_birth["exited"] == "0", "ROOT_BIRTH")
        first = queue.Queue(maxsize=1)
        captures["ROOT_stdout"] = pre.Capture(proc.stdout, first)
        captures["ROOT_stderr"] = pre.Capture(proc.stderr)
        reader.close()
        reader = None
        creator_observer.close()
        creator_observer = None
        for handle in raw_writers:
            _winapi.CloseHandle(handle)
        raw_writers.clear()
        notice = json.loads(first.get(timeout=4))
        need(notice["stage"] == "S_SUSPENDED" and notice["launch_copies_closed"], "S_NOTICE")
        supervisor = _winapi.DuplicateHandle(original_root, int(notice["owner_process_handle"]),
                                             _winapi.GetCurrentProcess(), 0x101000, False, 0)
        s_birth = pre.facts(supervisor)
        need(s_birth["pid"] == notice["pid"] and s_birth["created"] == notice["created"] and
             s_birth["exited"] == "0" and _winapi.WaitForSingleObject(supervisor, 0) == 258, "S_ORIGINAL_BIRTH")
        template = json.loads(locked(FRAME))
        packet = {**template, "root_pid": root_birth["pid"], "root_created": root_birth["created"],
                  "supervisor_pid": s_birth["pid"], "supervisor_created": s_birth["created"],
                  "observer_pid": creator.pid, "observer_created": str(creator.birth["created"])}
        body = json.dumps(packet, ensure_ascii=True, separators=(",", ":")).encode("ascii")
        need(0 < len(body) <= 2048, "FRAME_WIDTH")
        report["receipt"] = seal(HERE / "receipt.raw", body)
        api.write(creator.in_write, b"C" + len(body).to_bytes(4, "little") + body)
        sent = creator.lines(2)[1]
        need(sent == {"stage": "SENT", "pid": creator.pid, "client_pid": os.getpid(),
                      "bytes": len(body), "writer_closed": True}, "WRITER_CLOSE")
        report["creator_sent"] = sent
        report["creator_access_after_writer_close"] = guarded.rejected_opens(api, creator.pid)
        need(proc.stdin.write(b"R") == 1, "RESUME_ACK")
        proc.stdin.close()
        report["root_exit"] = proc.wait(timeout=12)
        report["ROOT"] = {"birth": root_birth, "terminal": terminal(pre, original_root, root_birth)}
        report["S"] = {"birth": s_birth, "terminal": terminal(pre, supervisor, s_birth)}
        api.write(creator.in_write, b"F")
        creator.in_write.close()
        report["creator"] = creator.finish()
        need(report["root_exit"] == 0 and report["ROOT"]["terminal"]["exit"] == 0 and
             report["S"]["terminal"]["exit"] == 0 and report["creator"]["exit"] == 0, "TERMINAL_EXIT")
        report["streams"] = {name: capture.seal("joined", name) for name, capture in captures.items()}
        need(all(row["EOF"] and row["issue"] is None for row in report["streams"].values()), "STREAM_EOF")
        lines = [json.loads(line) for line in bytes(captures["S_stdout"].raw).splitlines()]
        need(len(lines) == 2 and not lines[1]["accepted"] and
             lines[1]["issue"] == "S_EXCLUSIVE_WRITER_CUSTODY_PENDING" and
             lines[1]["sender_bound"] and lines[1]["observer_closed"] and lines[1]["same_live_root_handle"] and
             lines[1]["receipt_sha"] == report["receipt"]["sha256"] and
             lines[1]["receipt_bytes"] == report["receipt"]["bytes"], "S_EXPECTED_REFUSAL")
        report["S_decision"] = lines[1]
        for handle, facts in sources:
            api.source_end_identity(handle, facts)
        report["state"] = "PASS_BOUND_S_REFUSAL_COMPONENT"
    except Exception as error:
        report["issue"] = {"type": type(error).__name__, "message": str(error)[:512]}
    finally:
        if proc is not None:
            if proc.stdin and not proc.stdin.closed:
                proc.stdin.close()
            if proc.poll() is None:
                proc.wait()
            if captures and "streams" not in report:
                report["streams"] = {}
                for name, capture in captures.items():
                    try:
                        report["streams"][name] = capture.seal("joined", name)
                    except Exception as error:
                        report["streams"][name] = {"state": "UNKNOWN", "error": type(error).__name__}
            proc._handle.Close()
            report["ROOT_original_closed"] = True
        if supervisor is not None:
            _winapi.CloseHandle(supervisor)
            report["S_query_closed"] = True
        for handle in raw_writers:
            _winapi.CloseHandle(handle)
        if reader is not None:
            reader.close(tail=True)
        if creator_observer is not None:
            creator_observer.close(tail=True)
        if creator is not None:
            if creator.in_write is not None:
                creator.in_write.close(tail=True)
            if creator.process is not None and not creator.terminal:
                while not api.wait(creator.process, 1000, tail=True):
                    pass
                creator.terminal = True
            creator.close()
            report["creator_original_closed"] = creator.process is None
        if ordinary is not None:
            ordinary.close(tail=True)
        if primary is not None:
            primary.close(tail=True)
        for handle, _ in reversed(sources):
            handle.close(tail=True)
        report["named_sdk_budget"] = api.budget.snapshot()
        if api.budget.live_handles or api.budget.retained:
            report["state"] = "UNKNOWN_CLEANUP"
        json_seal(HERE / "fixture.actual.json", report)
    print(report["state"])
    return 0 if report["state"] == "PASS_BOUND_S_REFUSAL_COMPONENT" else 2


if __name__ == "__main__":
    raise SystemExit(main())
