"""One synthetic Entry/ROOT/S original-handle chain with actual file identity."""
import _winapi
import ctypes
from ctypes import wintypes
import hashlib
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
BASE = HERE.parent.parent
IMAGE = HERE / "control.exe"
IMAGE_SHA = "2e736444b42328745f57bdd59b4730c23e3e00eed6462a0b26054adbccd89763"
PRE_PATH = BASE / "G2_V474_NATIVE_PRE_RESUME_RECEIPT_CONTROL_V1/observe.py"
PRE_SHA = "ce9e4956f4d1662d55331f30b7fec690c2acff631add8d6660f10f5b234a87ed"
SDK_PATH = Path(r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py")
SDK_SHA = "1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d"
TEMPLATE = BASE / "G2_V463_INTEGRATED_BOUNDED_CUSTODY_CHECK_V1/normal.receipt.raw"
TEMPLATE_SHA = "ca22ecdbfecf4aa2387cabf75fcf594dd88e2c8337799e9cbb4c5f17c7c9ff22"


def need(value, reason):
    if not value:
        raise ValueError(reason)


def read_locked(path, expected, maximum=1048576):
    raw = path.read_bytes()
    need(len(raw) <= maximum and hashlib.sha256(raw).hexdigest() == expected, "SOURCE_CHANGED")
    return raw


def module(path, expected, name):
    raw = read_locked(path, expected)
    result = types.ModuleType(name)
    result.__file__ = str(path)
    sys.modules[name] = result
    exec(compile(raw, str(path), "exec"), result.__dict__)
    return result


def seal(path, data):
    with path.open("xb", buffering=0) as stream:
        need(stream.write(data) == len(data), "SHORT_SEAL")
        os.fsync(stream.fileno())
    return {"path": str(path), "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def json_seal(path, value):
    return seal(path, (json.dumps(value, ensure_ascii=True, indent=2) + "\n").encode("ascii"))


def terminal(pre, handle, birth):
    need(_winapi.WaitForSingleObject(handle, 0) == 0, "ORIGINAL_TERMINAL")
    stamps = [wintypes.FILETIME() for _ in range(4)]
    pre.win(pre.times_of(handle, *(ctypes.byref(x) for x in stamps)))
    pid = pre.pid_of(handle)
    born = str((stamps[0].dwHighDateTime << 32) | stamps[0].dwLowDateTime)
    gone = str((stamps[1].dwHighDateTime << 32) | stamps[1].dwLowDateTime)
    code = wintypes.DWORD()
    pre.win(pre.exit_of(handle, ctypes.byref(code)))
    need(pid == birth["pid"] and born == birth["created"] and int(gone) >= int(born), "TERMINAL_ID")
    return {"pid": pid, "created": born, "exited": gone, "exit": code.value}


def suspended_birth(pre, handle):
    stamps = [wintypes.FILETIME() for _ in range(4)]
    pre.win(pre.times_of(handle, *(ctypes.byref(x) for x in stamps)))
    pid = pre.pid_of(handle)
    born = str((stamps[0].dwHighDateTime << 32) | stamps[0].dwLowDateTime)
    gone = str((stamps[1].dwHighDateTime << 32) | stamps[1].dwLowDateTime)
    need(pid and int(born) > 0 and gone == "0" and _winapi.WaitForSingleObject(handle, 0) == 258,
         "SUSPENDED_ORIGINAL_IDENTITY")
    return {"pid": pid, "created": born, "exited": gone}


def main():
    pre = module(PRE_PATH, PRE_SHA, "_v518_pre_existing")
    sdk = module(SDK_PATH, SDK_SHA, "_v518_sdk_existing")
    pre.HERE, pre.IMAGE = HERE, IMAGE
    limits = sdk.default_limits()
    limits["R2"].update(work_calls=1000, tail_calls=500, work_read_bytes=2097152, tail_read_bytes=524288)
    limits["R3"]["handles"] = 64
    api = sdk.Win32(sdk.new_budget(limits))
    slot = {"schema": "g2-v520-forged-forced-qualification-control/1", "image_sha256": IMAGE_SHA, "formal_starts": 0,
            "max_entry_starts": 1, "max_root_starts": 1, "max_s_starts": 1, "automatic_retries": 0,
            "scope": "synthetic predicate control; test-only qualification forced; no formal authorization"}
    json_seal(HERE / "fixture.slot.json", slot)
    report = {**slot, "state": "UNKNOWN_NO_RETRY", "entry_create_issued": False}
    pin = reader = writer = proc = root = supervisor = root_input_write = None
    launch, captures = [], {}
    root_input_read = observer_query = None
    try:
        read_locked(IMAGE, IMAGE_SHA)
        pin, facts = sdk.hash_and_pin(api, IMAGE, IMAGE_SHA)
        report["image"] = facts
        reader, writer = pre.open_carrier("v518")
        root_notice = queue.Queue(maxsize=1)
        for name in ("S_stdout", "S_stderr", "ROOT_stdout", "ROOT_stderr"):
            rd, wr = _winapi.CreatePipe(None, 4096)
            os.set_handle_inheritable(wr, True)
            launch.append(wr)
            stream = os.fdopen(msvcrt.open_osfhandle(rd, os.O_RDONLY | os.O_BINARY), "rb", buffering=0)
            captures[name] = pre.Capture(stream, root_notice if name == "ROOT_stdout" else None)
        root_input_read, root_input_write = _winapi.CreatePipe(None, 4096)
        os.set_handle_inheritable(root_input_read, True)
        current = _winapi.GetCurrentProcess()
        observer_query = _winapi.DuplicateHandle(current, current, current, 0x101000, True, 0)
        inherited = [reader, launch[0], launch[1], root_input_read, launch[2], launch[3], observer_query]
        startup = subprocess.STARTUPINFO(lpAttributeList={"handle_list": inherited})
        report["entry_create_issued"] = True
        proc = subprocess.Popen([str(IMAGE), "--fixture-entry", *map(str, inherited)], stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, startupinfo=startup,
                                close_fds=True, bufsize=0, cwd=HERE)
        entry_original = int(proc._handle)
        entry_birth = pre.facts(entry_original)
        need(entry_birth["pid"] == proc.pid and entry_birth["exited"] == "0", "ENTRY_BIRTH")
        entry_notice = queue.Queue(maxsize=1)
        captures["ENTRY_stdout"] = pre.Capture(proc.stdout, entry_notice)
        captures["ENTRY_stderr"] = pre.Capture(proc.stderr)
        _winapi.CloseHandle(reader)
        reader = None
        _winapi.CloseHandle(root_input_read)
        root_input_read = None
        _winapi.CloseHandle(observer_query)
        observer_query = None
        for handle in launch:
            _winapi.CloseHandle(handle)
        launch.clear()
        root_record = json.loads(entry_notice.get(timeout=8))
        need(root_record["stage"] == "ROOT_SUSPENDED" and root_record["launch_copies_closed"] and
             root_record["root_file_id"] == facts["identity"] and root_record["root_sha256"] == facts["sha256"],
             "ROOT_NOTICE_OR_FILE_IDENTITY")
        current = _winapi.GetCurrentProcess()
        root = _winapi.DuplicateHandle(entry_original, int(root_record["owner_process_handle"]), current,
                                       0x101040, False, 0)
        root_birth = suspended_birth(pre, root)
        need(root_birth["pid"] == root_record["pid"] and root_birth["created"] == root_record["created"],
             "ROOT_ORIGINAL_BINDING")
        need(proc.stdin.write(b"R") == 1, "ENTRY_RESUME_ACK")
        proc.stdin.close()
        s_record = json.loads(root_notice.get(timeout=8))
        need(s_record["stage"] == "S_SUSPENDED" and s_record["launch_copies_closed"], "S_NOTICE")
        root_live = pre.facts(root)
        need(root_live["pid"] == root_birth["pid"] and root_live["created"] == root_birth["created"] and
             root_live["exited"] == "0", "ROOT_LIVE_IMAGE")
        supervisor = _winapi.DuplicateHandle(root, int(s_record["owner_process_handle"]), current,
                                             0x101000, False, 0)
        s_birth = suspended_birth(pre, supervisor)
        need(s_birth["pid"] == s_record["pid"] and s_birth["created"] == s_record["created"], "S_ORIGINAL_BINDING")
        observer_times = [wintypes.FILETIME() for _ in range(4)]
        pre.win(pre.times_of(current, *(ctypes.byref(x) for x in observer_times)))
        observer_born = str((observer_times[0].dwHighDateTime << 32) | observer_times[0].dwLowDateTime)
        template = json.loads(read_locked(TEMPLATE, TEMPLATE_SHA))
        packet = {**template, "root_pid": root_birth["pid"], "root_created": root_birth["created"],
                  "supervisor_pid": s_birth["pid"], "supervisor_created": s_birth["created"],
                  "observer_pid": os.getpid(), "observer_created": observer_born,
                  "root_file_id": facts["identity"], "root_sha256": facts["sha256"],
                  "manifest_sha256": root_record["manifest"], "joint_proof_sha256": root_record["joint"]}
        packet["root_file_id"] = ("0" if packet["root_file_id"][0] != "0" else "1") + packet["root_file_id"][1:]
        body = json.dumps(packet, ensure_ascii=True, separators=(",", ":")).encode("ascii")
        need(0 < len(body) <= 2048, "RECEIPT_WIDTH")
        report["receipt"] = seal(HERE / "receipt.raw", body)
        written, status = _winapi.WriteFile(writer, body, False)
        need(written == len(body) and status == 0, "RECEIPT_WRITE")
        _winapi.CloseHandle(writer)
        writer = None
        report["writer_closed_before_S_resume"] = True
        written, status = _winapi.WriteFile(root_input_write, b"R", False)
        need(written == 1 and status == 0, "ROOT_RESUME_ACK")
        _winapi.CloseHandle(root_input_write)
        root_input_write = None
        report["entry_exit"] = proc.wait(timeout=15)
        report["ENTRY"] = {"birth": entry_birth, "terminal": terminal(pre, entry_original, entry_birth)}
        report["ROOT"] = {"birth": root_birth, "live_image": root_live,
                          "terminal": terminal(pre, root, root_birth)}
        report["S"] = {"birth": s_birth, "terminal": terminal(pre, supervisor, s_birth)}
        report["streams"] = {name: capture.seal("chain", name) for name, capture in captures.items()}
        need(all(row["EOF"] and row["issue"] is None for row in report["streams"].values()), "STREAM_EOF")
        entry_lines = [json.loads(line) for line in bytes(captures["ENTRY_stdout"].raw).splitlines()]
        root_lines = [json.loads(line) for line in bytes(captures["ROOT_stdout"].raw).splitlines()]
        s_lines = [json.loads(line) for line in bytes(captures["S_stdout"].raw).splitlines()]
        need(len(entry_lines) == len(root_lines) == len(s_lines) == 2 and
             entry_lines[1]["terminal"] and entry_lines[1]["originals_closed"] and
             root_lines[1]["terminal"] and root_lines[1]["originals_closed"] and
             s_lines[0]["pid"] == s_birth["pid"] and s_lines[0]["created"] == s_birth["created"] and
             s_lines[0]["manifest"] == root_record["manifest"] and s_lines[0]["joint"] == root_record["joint"] and
             not s_lines[1]["accepted"] and s_lines[1]["sender_bound"] and s_lines[1]["observer_closed"] and
             s_lines[1]["test_only_qualification_forced"] and s_lines[1]["issue"] == "S_DETACHED_ROOT_CUSTODY_MISMATCH" and
             s_lines[1]["receipt_sha"] == report["receipt"]["sha256"] and
             s_lines[1]["receipt_bytes"] == len(body) and report["entry_exit"] == 0 and
             all(report[key]["terminal"]["exit"] == 0 for key in ("ENTRY", "ROOT", "S")), "CHAIN_RESULT")
        api.source_end_identity(pin, facts)
        report["S_decision"] = s_lines[1]
        report["state"] = "PASS_FORGED_REFUSAL_COMPONENT"
    except Exception as error:
        report["issue"] = {"type": type(error).__name__, "message": str(error)[:512]}
    finally:
        for handle in launch:
            _winapi.CloseHandle(handle)
        if root_input_read is not None:
            _winapi.CloseHandle(root_input_read)
        if observer_query is not None:
            _winapi.CloseHandle(observer_query)
        if root_input_write is not None:
            _winapi.CloseHandle(root_input_write)
        if reader is not None:
            _winapi.CloseHandle(reader)
        if writer is not None:
            _winapi.CloseHandle(writer)
        if supervisor is not None:
            _winapi.CloseHandle(supervisor)
        if root is not None:
            _winapi.CloseHandle(root)
        if proc is not None:
            if proc.stdin and not proc.stdin.closed:
                proc.stdin.close()
            if proc.poll() is None:
                proc.wait()
            if captures and "streams" not in report:
                report["streams"] = {}
                for name, capture in captures.items():
                    try:
                        report["streams"][name] = capture.seal("chain", name)
                    except Exception as error:
                        report["streams"][name] = {"state": "UNKNOWN", "error": type(error).__name__}
            proc._handle.Close()
        if pin is not None:
            pin.close(tail=True)
        report["named_sdk_budget"] = api.budget.snapshot()
        json_seal(HERE / "fixture.actual.json", report)
    print(report["state"])
    return 0 if report["state"] == "PASS_FORGED_REFUSAL_COMPONENT" else 2


if __name__ == "__main__":
    raise SystemExit(main())
