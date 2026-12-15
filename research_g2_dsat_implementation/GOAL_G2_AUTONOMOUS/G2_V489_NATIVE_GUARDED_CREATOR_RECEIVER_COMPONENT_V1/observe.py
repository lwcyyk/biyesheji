"""Observe protected-process pipe creation joined to the V482 receiver."""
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
BASE = HERE.parent
PRODUCER = HERE / "producer.py"
RECEIVER = BASE / "G2_V482_NATIVE_RECEIPT_SENDER_BINDING_CANDIDATE_V1/sender_binding_control.exe"
TEMPLATE = BASE / "G2_V463_INTEGRATED_BOUNDED_CUSTODY_CHECK_V1/normal.receipt.raw"
SDK = Path(r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py")
EXPECTED = {
    PRODUCER: (2905, "17b7dcc40c38a273cb5611a048f8362d49cd177e0ca67d0490bab433637cba13"),
    RECEIVER: (172032, "7bf1b9db666b7c4ee3a4a07989f3918c508935213e96ccb0d575620096c06ce2"),
    TEMPLATE: (738, "ca22ecdbfecf4aa2387cabf75fcf594dd88e2c8337799e9cbb4c5f17c7c9ff22"),
    SDK: (187148, "1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d"),
}
DANGEROUS = {
    "PROCESS_DUP_HANDLE": 0x40, "PROCESS_VM_WRITE": 0x20, "PROCESS_VM_OPERATION": 0x08,
    "PROCESS_CREATE_THREAD": 0x02, "PROCESS_TERMINATE": 0x01, "WRITE_DAC": 0x40000, "WRITE_OWNER": 0x80000,
}


def need(value, reason):
    if not value:
        raise ValueError(reason)


def load(path):
    size, digest = EXPECTED[path]
    with path.open("rb", buffering=0) as stream:
        raw = stream.read(size + 1)
    need(len(raw) == size and hashlib.sha256(raw).hexdigest() == digest, "LOCKED_SOURCE_CHANGED")
    return raw


def load_sdk():
    module = types.ModuleType("_v489_existing_sdk")
    module.__file__ = str(SDK)
    sys.modules[module.__name__] = module
    exec(compile(load(SDK), str(SDK), "exec"), module.__dict__)
    return module


def rejected_opens(api, pid):
    rows = []
    for name, access in DANGEROUS.items():
        ctypes.set_last_error(0)
        api.budget.charge("OpenProcess_creator_" + name, read=4)
        handle = api.OpenProcess(access, False, pid)
        error = ctypes.get_last_error()
        if handle:
            api.budget.hold()
            api.budget.charge("CloseHandle_unexpected_access")
            if not api.CloseHandle(handle):
                api.budget.retained.append(handle)
                raise ctypes.WinError(ctypes.get_last_error(), "unexpected process handle close")
            api.budget.released()
        rows.append({"right": name, "granted": bool(handle), "error": 0 if handle else error})
    need(all(not row["granted"] and row["error"] == 5 for row in rows), "CREATOR_PROCESS_ACCESS")
    return rows


class Original:
    def __init__(self, sdk, api, image, args, extra=()):
        self.sdk, self.api, self.handles, self.captures = sdk, api, [], []
        self.process = self.thread = None
        self.terminal = False
        self.birth = None
        self.started = False
        try:
            self.in_read, self.in_write = api.pipe(child_reads=True)
            self.handles.extend((self.in_read, self.in_write))
            self.out_read, self.out_write = api.pipe(child_reads=False)
            self.handles.extend((self.out_read, self.out_write))
            self.err_read, self.err_write = api.pipe(child_reads=False)
            self.handles.extend((self.err_read, self.err_write))
            self.started = True
            self.process, self.thread, self.pid = api.create_process(
                image, args, [self.in_read, self.out_write, self.err_write, *extra],
                self.in_read, self.out_write, self.err_write, appcontainer=False)
            self.birth = api.fingerprint(self.process, expected_pid=self.pid)
            self.token = api.token(self.process)
            need(not self.birth["exited"] and Path(self.birth["image"]) == image and
                 self.token == {"user_sid": sdk.OWNER_SID, "type": 1, "elevated": 0,
                                "appcontainer": False, "package_sid": None, "capability_count": 0},
                 "COMPONENT_CHILD_IDENTITY")
            for handle in (self.in_read, self.out_write, self.err_write):
                handle.close()
            for handle in (self.out_read, self.err_read):
                capture = sdk.PipeCapture(api, handle, 2048)
                capture.start()
                self.captures.append(capture)
        except BaseException:
            self.close()
            raise

    def resume(self):
        self.api.budget.charge("ResumeThread_component_once")
        self.api.win(self.api.ResumeThread(self.thread.value) == 1, "resume original thread")
        self.thread.close()
        self.thread = None

    def lines(self, count):
        deadline = time.monotonic() + 6
        while time.monotonic() < deadline:
            raw = bytes(self.captures[0].raw)
            if raw.count(b"\n") >= count:
                return [json.loads(row) for row in raw.splitlines()[:count]]
            if self.captures[0].done.is_set():
                break
            time.sleep(0.01)
        raise ValueError("COMPONENT_OUTPUT_TIMEOUT")

    def finish(self):
        if not self.api.wait(self.process, 8000, tail=True):
            raise ValueError("COMPONENT_PROCESS_TIMEOUT")
        self.terminal = True
        terminal = self.api.terminal_fingerprint(self.process, self.birth)
        code = self.api.exit_code(self.process)
        streams = [capture.confirmed(5) for capture in self.captures]
        return {"birth": self.birth, "terminal": terminal, "exit": code, "token": self.token,
                "stdout_hex": streams[0].hex(), "stderr_hex": streams[1].hex(),
                "streams": [{"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
                             "EOF": capture.eof, "issue": capture.issue}
                            for raw, capture in zip(streams, self.captures)]}

    def close(self):
        if self.process is not None and not self.terminal:
            if not self.api.wait(self.process, 0, tail=True):
                self.api.budget.charge("terminate_owned_component_once", tail=True)
                self.api.win(self.api.TerminateProcess(self.process.value, 90), "stop owned component")
                while not self.api.wait(self.process, 1000, tail=True):
                    pass
            self.terminal = True
        for capture in self.captures:
            capture.done.wait(5)
        for handle in reversed(self.handles):
            handle.close(tail=True)
        if self.thread is not None:
            self.thread.close(tail=True)
            self.thread = None
        if self.process is not None:
            self.process.close(tail=True)
            self.process = None


def exercise(sdk, api, ordinary, template, case):
    report = {"state": "UNKNOWN", "case": case}
    creator = receiver = reader = observer = None
    try:
        pipe_name = r"\\.\pipe\g2-v489-" + str(os.getpid()) + "-" + str(time.monotonic_ns())
        creator = Original(sdk, api, Path(sys.executable),
            ("-I", "-S", "-B", "-u", "-X", "utf8", str(PRODUCER), pipe_name, str(os.getpid())))
        descriptor = api.descriptor(creator.process)
        mask = api.allowed_mask(descriptor["raw"], ordinary,
                                mapping=sdk.GenericMapping(0x20000, 0x20000, 0x20000, 0x1fffff))
        need(descriptor["protected"] and descriptor["owner"] == sdk.OWNER_SID and mask == 0x20000,
             "CREATOR_PROCESS_DESCRIPTOR")
        report["creator_descriptor"] = {"owner": descriptor["owner"], "protected": descriptor["protected"],
                                         "sha256": descriptor["sha256"], "ordinary_maximum": mask}
        report["access_before"] = rejected_opens(api, creator.pid)
        creator.resume()
        ready = creator.lines(1)[0]
        need(ready == {"stage": "READY", "pid": creator.pid, "handle_inheritable": False},
             "CREATOR_PIPE_READY")
        report["access_live"] = rejected_opens(api, creator.pid)
        api.budget.charge("open_component_pipe_reader")
        value = api.CreateFileW(pipe_name, 0x80000100, 0, None, 3, 0, None)
        need(value not in (None, sdk.INVALID_HANDLE), "COMPONENT_PIPE_OPEN")
        reader = sdk.OwnedHandle(api, value, "receipt_reader")
        mode = wintypes.DWORD(3)
        api.budget.charge("SetNamedPipeHandleState_message_nowait")
        api.win(api.SetNamedPipeHandleState(reader.value, ctypes.byref(mode), None, None), "pipe mode")
        peer = wintypes.ULONG()
        api.budget.charge("GetNamedPipeServerProcessId_component", read=4)
        api.win(api.GetNamedPipeServerProcessId(reader.value, ctypes.byref(peer)), "pipe creator")
        need(peer.value == creator.pid, "PIPE_CREATOR_ORIGINAL")
        api.inherited(reader)
        duplicate = wintypes.HANDLE()
        api.budget.charge("duplicate_original_creator_query_wait", read=ctypes.sizeof(duplicate))
        api.win(api.DuplicateHandle(api.GetCurrentProcess(), creator.process.value, api.GetCurrentProcess(),
                                    ctypes.byref(duplicate), 0x101000, True, 0), "creator query duplicate")
        observer = sdk.OwnedHandle(api, duplicate.value, "creator_query_wait")
        receiver = Original(sdk, api, RECEIVER, ("--bound", str(reader.value), str(observer.value)), (reader, observer))
        reader.close()
        reader = None
        observer.close()
        observer = None
        receiver.resume()
        recv_ready = receiver.lines(1)[0]
        need(recv_ready["stage"] == "READY" and recv_ready["pid"] == receiver.pid and
             int(recv_ready["created"]) == receiver.birth["created"] and
             recv_ready["observer_pid"] == creator.pid and
             int(recv_ready["observer_created"]) == creator.birth["created"], "RECEIVER_READY_ORIGINALS")
        packet = {**template, "root_pid": recv_ready["root_pid"], "root_created": recv_ready["root_created"],
                  "supervisor_pid": receiver.pid, "supervisor_created": recv_ready["created"],
                  "observer_pid": 4294967294 if case == "forged" else creator.pid,
                  "observer_created": recv_ready["observer_created"], "manifest_sha256": recv_ready["manifest"],
                  "joint_proof_sha256": recv_ready["joint"]}
        body = json.dumps(packet, ensure_ascii=True, separators=(",", ":")).encode()
        need(0 < len(body) <= 2048, "COMPONENT_RECEIPT_WIDTH")
        report["receipt_hex"] = body.hex()
        report["receipt_sha256"] = hashlib.sha256(body).hexdigest()
        api.write(creator.in_write, b"C" + len(body).to_bytes(4, "little") + body)
        sent = creator.lines(2)[1]
        need(sent == {"stage": "SENT", "pid": creator.pid, "client_pid": os.getpid(),
                      "bytes": len(body), "writer_closed": True}, "CREATOR_SENDER_NOT_CLOSED")
        report["creator_sent"] = sent
        report["access_after_writer_close"] = rejected_opens(api, creator.pid)
        api.write(receiver.in_write, b"R")
        receiver.in_write.close()
        receiver_result = receiver.finish()
        need(receiver_result["exit"] == 0 and not bytes.fromhex(receiver_result["stderr_hex"]),
             "RECEIVER_TERMINAL")
        final = [json.loads(line) for line in bytes.fromhex(receiver_result["stdout_hex"]).splitlines()][1]
        if case == "good":
            need(final["bound"] and final["accepted"] and not final["issue"] and
                 final["receipt_bytes"] == len(body), "VALID_RECEIPT_REJECTED")
        else:
            need(final["bound"] and not final["accepted"] and
                 final["issue"] == "S_DETACHED_ROOT_CUSTODY_MISMATCH", "FORGED_RECEIPT_ACCEPTED")
        need(final["pipe_closed"] and final["observer_closed"], "RECEIVER_HANDLE_CLOSE")
        report["receiver"] = receiver_result
        report["receiver_decision"] = final
        api.write(creator.in_write, b"F")
        creator.in_write.close()
        creator_result = creator.finish()
        need(creator_result["exit"] == 0 and not bytes.fromhex(creator_result["stderr_hex"]), "CREATOR_TERMINAL")
        report["creator"] = creator_result
        report["state"] = "PASS_COMPONENT"
    finally:
        if reader is not None:
            reader.close(tail=True)
        if observer is not None:
            observer.close(tail=True)
        if receiver is not None:
            receiver.close()
            report["receiver_original_closed"] = receiver.process is None
        if creator is not None:
            creator.close()
            report["creator_original_closed"] = creator.process is None
    return report


def main():
    sdk = load_sdk()
    limits = sdk.default_limits()
    limits["R1"]["process_starts"] = 4
    limits["R2"].update(work_calls=2000, tail_calls=1000, work_read_bytes=2097152, tail_read_bytes=524288)
    limits["R3"]["handles"] = 64
    api = sdk.Win32(sdk.new_budget(limits))
    actual = types.SimpleNamespace(value=api.GetCurrentProcess())
    token = api.token(actual)
    need(token == {"user_sid": sdk.OWNER_SID, "type": 1, "elevated": 0, "appcontainer": False,
                   "package_sid": None, "capability_count": 0}, "ORDINARY_ACTOR_REQUIRED")
    report = {"schema": "g2-guarded-creator-receiver/1", "state": "UNKNOWN", "actor": token, "cases": {},
              "formal_starts": 0, "protected_writes": 0, "issue": None}
    primary = ordinary = None
    sources = []
    try:
        for path in (PRODUCER, RECEIVER, TEMPLATE):
            handle, facts = sdk.hash_and_pin(api, path, EXPECTED[path][1])
            sources.append((handle, facts))
            need(facts["bytes"] == EXPECTED[path][0], "SOURCE_LENGTH")
        primary_value = wintypes.HANDLE()
        api.budget.charge("open_primary_token_duplicate")
        api.win(api.OpenProcessToken(actual.value, 0x0A, ctypes.byref(primary_value)), "primary token")
        primary = sdk.OwnedHandle(api, primary_value.value, "actor_primary")
        ordinary_value = wintypes.HANDLE()
        api.budget.charge("duplicate_identification_token")
        api.win(api.DuplicateTokenEx(primary.value, 8, None, 1, 2, ctypes.byref(ordinary_value)), "actor identification")
        ordinary = sdk.OwnedHandle(api, ordinary_value.value, "actor_identification")
        template = json.loads(load(TEMPLATE))
        for case in ("good", "forged"):
            report["cases"][case] = exercise(sdk, api, ordinary, template, case)
        for handle, facts in sources:
            api.source_end_identity(handle, facts)
        report["source_identities"] = [facts for _, facts in sources]
        report["state"] = "PASS_GUARDED_CREATOR_RECEIVER_COMPONENT"
    except Exception as error:
        report["issue"] = {"type": type(error).__name__, "text": str(error)[:512]}
    finally:
        if ordinary is not None:
            ordinary.close(tail=True)
        if primary is not None:
            primary.close(tail=True)
        for handle, _ in reversed(sources):
            handle.close(tail=True)
        report["named_budget"] = api.budget.snapshot()
        if api.budget.live_handles or api.budget.retained:
            report["state"] = "UNKNOWN_CLEANUP"
    print(json.dumps(report, ensure_ascii=True, separators=(",", ":")))
    return 0 if report["state"].startswith("PASS_") else 2


if __name__ == "__main__":
    raise SystemExit(main())
