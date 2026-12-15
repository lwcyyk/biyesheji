"""One native creator→receiver carrier control; formal issuer remains unqualified."""
import _winapi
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
GUARDED = BASE / "G2_V489_NATIVE_GUARDED_CREATOR_RECEIVER_COMPONENT_V1/observe.py"
GUARDED_SHA = "431bf924d3a8301e9ec0fbcc59a4b15ca25ccb7aad9c38552656e09bc8ebe6c0"
IMAGE = HERE / "control_v2.exe"
IMAGE_SHA = "6f36b6d167e8117c186e6513e29b77e3cda49973c18aaeb3d87b58c5b53da2d9"
SOURCE = HERE / "control.c"
SOURCE_SHA = "5c466c8c9fe9d99f50663edda8e2d6fbb23fb3d452e2750396903e44b9684daf"
HEADER = HERE / "issuer_carrier.h"
HEADER_SHA = "4e433acb3de0302e3019354e40a81429d9f56171cc5c142005b376a492b944cf"


def need(value, reason):
    if not value:
        raise ValueError(reason)


def seal(path, body):
    with path.open("xb", buffering=0) as stream:
        need(stream.write(body) == len(body), "SHORT_SEAL")
        os.fsync(stream.fileno())
    return {"path": str(path), "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()}


def json_seal(path, value):
    return seal(path, (json.dumps(value, ensure_ascii=True, indent=2) + "\n").encode("ascii"))


def locked(path, expected):
    body = path.read_bytes()
    need(hashlib.sha256(body).hexdigest() == expected, "SOURCE_CHANGED")
    return body


def load_guarded():
    body = locked(GUARDED, GUARDED_SHA)
    module = types.ModuleType("_v525_guarded_existing")
    module.__file__ = str(GUARDED)
    sys.modules[module.__name__] = module
    exec(compile(body, str(GUARDED), "exec"), module.__dict__)
    return module


def main():
    guarded = load_guarded()
    sdk = guarded.load_sdk()
    limits = sdk.default_limits()
    limits["R1"]["process_starts"] = 2
    limits["R2"].update(work_calls=2000, tail_calls=1000, work_read_bytes=2097152, tail_read_bytes=524288)
    limits["R3"]["handles"] = 64
    api = sdk.Win32(sdk.new_budget(limits))
    actor = types.SimpleNamespace(value=api.GetCurrentProcess())
    need(api.token(actor) == {"user_sid": sdk.OWNER_SID, "type": 1, "elevated": 0,
                              "appcontainer": False, "package_sid": None, "capability_count": 0}, "ACTOR")
    slot = {"schema": "g2-v525-native-carrier-slot/1", "image_sha256": IMAGE_SHA,
            "max_creator_starts": 1, "max_receiver_starts": 1, "automatic_retries": 0,
            "formal_starts": 0, "protected_writes": 0, "frame": "G2TEST\\n"}
    json_seal(HERE / "fixture.slot.json", slot)
    report = {**slot, "state": "UNKNOWN_NO_RETRY", "creator": None, "receiver": None}
    creator = receiver = reader = sender_query = ordinary = primary = None
    sources = []

    class RetainingOriginal(guarded.Original):
        def __init__(self, role, *args, **kwargs):
            self.role = role
            super().__init__(*args, **kwargs)

        def close(self):
            if self.process is not None and not self.terminal:
                pending = HERE / ("pending_" + self.role + ".json")
                if not pending.exists():
                    json_seal(pending, {"state": "ORIGINAL_RETAINED", "role": self.role,
                                        "pid": self.pid, "observer_pid": os.getpid()})
                print("ORIGINAL_RETAINED_" + self.role.upper(), flush=True)
                _winapi.WaitForSingleObject(self.process.value, _winapi.INFINITE)
                self.terminal = True
            super().close()

    try:
        for path, expected in ((IMAGE, IMAGE_SHA), (HEADER, HEADER_SHA), (SOURCE, SOURCE_SHA)):
            locked(path, expected)
            handle, facts = sdk.hash_and_pin(api, path, expected)
            sources.append((handle, facts))
        p = wintypes.HANDLE()
        api.budget.charge("open_primary_token_duplicate")
        api.win(api.OpenProcessToken(actor.value, 0x0A, ctypes.byref(p)), "primary")
        primary = sdk.OwnedHandle(api, p.value, "primary")
        q = wintypes.HANDLE()
        api.budget.charge("duplicate_identification_token")
        api.win(api.DuplicateTokenEx(primary.value, 8, None, 1, 2, ctypes.byref(q)), "ordinary")
        ordinary = sdk.OwnedHandle(api, q.value, "ordinary")
        creator = RetainingOriginal("creator", sdk, api, IMAGE, ("--creator",))
        descriptor = api.descriptor(creator.process)
        mask = api.allowed_mask(descriptor["raw"], ordinary,
                                mapping=sdk.GenericMapping(0x20000, 0x20000, 0x20000, 0x1fffff))
        need(descriptor["protected"] and descriptor["owner"] == sdk.OWNER_SID and mask == 0x20000,
             "CREATOR_DESCRIPTOR")
        report["creator_descriptor"] = {"owner": descriptor["owner"], "protected": descriptor["protected"],
                                        "sha256": descriptor["sha256"], "ordinary_maximum": mask}
        report["creator_access_before"] = guarded.rejected_opens(api, creator.pid)
        creator.resume()
        ready = creator.lines(1)[0]
        need(ready["stage"] == "READY" and ready["pid"] == creator.pid and ready["writer_private"] and
             not ready["formal_issuer_qualified"], "CREATOR_READY")
        duplicated = wintypes.HANDLE()
        api.budget.charge("duplicate_actual_creator_reader", read=ctypes.sizeof(duplicated))
        api.win(api.DuplicateHandle(creator.process.value, int(ready["reader_handle"]), api.GetCurrentProcess(),
                                    ctypes.byref(duplicated), 0, True, 2), "reader duplicate")
        reader = sdk.OwnedHandle(api, duplicated.value, "actual_creator_reader")
        server = wintypes.ULONG()
        api.budget.charge("GetNamedPipeServerProcessId", read=4)
        api.win(api.GetNamedPipeServerProcessId(reader.value, ctypes.byref(server)), "server pid")
        need(server.value == creator.pid, "CREATOR_SERVER_PID")
        duplicate_process = wintypes.HANDLE()
        api.budget.charge("duplicate_original_creator_query_wait", read=ctypes.sizeof(duplicate_process))
        api.win(api.DuplicateHandle(api.GetCurrentProcess(), creator.process.value, api.GetCurrentProcess(),
                                    ctypes.byref(duplicate_process), 0x101000, True, 0), "sender query")
        sender_query = sdk.OwnedHandle(api, duplicate_process.value, "sender_query")
        receiver = RetainingOriginal("receiver", sdk, api, IMAGE,
            ("--receiver", str(reader.value), str(sender_query.value)), (reader, sender_query))
        reader.close()
        reader = None
        sender_query.close()
        sender_query = None
        receiver.resume()
        recv_ready = receiver.lines(1)[0]
        need(recv_ready["stage"] == "READY" and recv_ready["pid"] == receiver.pid and
             recv_ready["sender_pid"] == creator.pid and
             int(recv_ready["sender_created"]) == creator.birth["created"], "RECEIVER_BIND")
        api.write(creator.in_write, b"C")
        sent = creator.lines(2)[1]
        need(sent == {"stage": "SENT", "bytes": 7, "writer_closed": True, "reader_copy_closed": True},
             "CREATOR_SEND")
        report["creator_sent"] = sent
        report["creator_access_after_writer_close"] = guarded.rejected_opens(api, creator.pid)
        api.write(receiver.in_write, b"R")
        receiver.in_write.close()
        report["receiver"] = receiver.finish()
        recv_lines = [json.loads(line) for line in bytes.fromhex(report["receiver"]["stdout_hex"]).splitlines()]
        need(len(recv_lines) == 2 and recv_lines[1]["sender_bound"] and recv_lines[1]["frame_and_eof"] and
             recv_lines[1]["closed"] and recv_lines[1]["body_hex"] == "4732544553540a" and
             not recv_lines[1]["formal_issuer_qualified"] and report["receiver"]["exit"] == 0,
             "RECEIVER_RESULT")
        report["receiver_decision"] = recv_lines[1]
        api.write(creator.in_write, b"F")
        creator.in_write.close()
        report["creator"] = creator.finish()
        creator_lines = [json.loads(line) for line in bytes.fromhex(report["creator"]["stdout_hex"]).splitlines()]
        need(len(creator_lines) == 3 and creator_lines[-1]["closed"] and report["creator"]["exit"] == 0,
             "CREATOR_TERMINAL")
        report["creator_final"] = creator_lines[-1]
        for handle, facts in sources:
            api.source_end_identity(handle, facts)
        report["state"] = "PASS_NATIVE_CROSS_PROCESS_COMPONENT"
    except Exception as error:
        report["issue"] = {"type": type(error).__name__, "message": str(error)[:512]}
    finally:
        if reader is not None:
            reader.close(tail=True)
        if sender_query is not None:
            sender_query.close(tail=True)
        if receiver is not None:
            receiver.close()
            report["receiver_original_closed"] = receiver.process is None
        if creator is not None:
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
    return 0 if report["state"] == "PASS_NATIVE_CROSS_PROCESS_COMPONENT" else 2


if __name__ == "__main__":
    raise SystemExit(main())
