"""Test ROOT-shaped directory bridge and retained return-slot recovery."""
import hashlib
import json
from pathlib import Path
import sys
import threading

HERE = Path(__file__).resolve().parent
BINARY = HERE.parent / "R56_ABI_CREATEFILE_SDDL_COMPONENT_V1" / "build" / "g2_platform_abi.cp312-win_amd64.pyd"
SHA = "d104522ffdd262ef27bbeb5fdf5d2374ae1ebe5e836256c80862cf9c23ec8ef0"
assert hashlib.sha256(BINARY.read_bytes()).hexdigest() == SHA
sys.path[:0] = [str(HERE), str(BINARY.parent)]
import g2_platform_abi as abi
from directory_bridge import atomic_directory, DirectoryBridgeError


def call(op, *args):
    frame = abi.Frame()
    abi.invoke(frame, op, args)
    snap = frame.snapshot()
    frame.ack()
    return snap


class Ledger:
    def __init__(self):
        self._lock = threading.RLock()
        self.events, self.directories, self.live = [], 0, 0

    def charge(self, name, **kwargs):
        self.events.append((name, kwargs))

    def admit_native(self, count):
        assert count == 1

    def creation(self, kind):
        assert kind == "directories"
        self.directories += 1


class OwnedHandle:
    def __init__(self, api, value, name):
        self.api, self.value, self.name, self.closed = api, value, name, False
        api.live += 1

    def close(self):
        assert not self.closed and call(19, self.value)["raw_return"] == 1
        self.closed = True
        self.api.live -= 1


class SDK:
    OwnedHandle = OwnedHandle


class Parent:
    def __init__(self, value):
        self.value = value


class Protection:
    def __init__(self, parent):
        self.ledger = Ledger()
        self.api = self.ledger
        self.sdk = SDK()
        self.pins, self.pending_creations = [], []
        self.parent = parent

    def pin_directory(self, path):
        assert path == HERE
        return self.parent, {"fixture": True}


class RaiseAfterNative:
    Frame = abi.Frame

    @staticmethod
    def invoke(frame, op, args):
        abi.invoke(frame, op, args)
        raise MemoryError("SYNTHETIC_AFTER_NATIVE_RETURN")


opened = call(24, str(HERE), 0x120081, 3, None, 3, 0x02200000, None)
assert opened["effect"] == 2
parent = Parent(opened["handle0"])
SDDL = "D:P(A;OICI;FA;;;OW)"
normal = Protection(parent)
failed = Protection(parent)
collision = Protection(parent)
invalid = Protection(parent)
recovered_handle = None
try:
    handle = atomic_directory(normal, HERE / "normal_目录", SDDL, abi)
    assert normal.pending_creations[0]["state"] == "OWNED_CONFIRMED"
    assert normal.ledger.directories == 1 and normal.ledger.live == 1
    assert normal.ledger.events == [
        ("decode_directory_descriptor_and_release", {"calls": 2}),
        ("NtCreateFile_exclusive_directory_original", {"read": 24})]
    handle.close()
    assert normal.ledger.live == 0

    try:
        atomic_directory(collision, HERE / "normal_目录", SDDL, abi)
        raise AssertionError("duplicate accepted")
    except DirectoryBridgeError as error:
        assert str(error) == "NT_DIRECTORY_CREATE_c0000035"
    assert collision.pending_creations[0]["state"] == "RETURNED"
    assert collision.pending_creations[0]["returned"].value == 0

    try:
        atomic_directory(invalid, HERE / "invalid-sddl", "THIS_IS_NOT_SDDL", abi)
        raise AssertionError("invalid SDDL accepted")
    except DirectoryBridgeError as error:
        assert str(error) == "DIRECTORY_DESCRIPTOR_CONVERSION_FAILED"
    assert invalid.pending_creations[0]["state"] == "NOT_ISSUED"
    assert invalid.ledger.directories == 1  # reserved before the combined native call

    try:
        atomic_directory(failed, HERE / "fault_目录", SDDL, RaiseAfterNative)
        raise AssertionError("injection did not fire")
    except MemoryError as error:
        assert str(error) == "SYNTHETIC_AFTER_NATIVE_RETURN"
    pending = failed.pending_creations[0]
    assert pending["state"] == "CALL_DISPATCHING" and pending["returned"].value == 0
    saved = pending["frame"].snapshot()
    assert saved["stage"] == 2 and saved["effect"] == 2 and saved["create_information"] == 2
    assert saved["local_memory"] == 0 and saved["local_free_result"] == 0
    recovered_handle = saved["handle0"]
    identity = bytearray(24)
    assert call(25, recovered_handle, 18, identity, 24)["raw_return"] == 1
    assert call(19, recovered_handle)["raw_return"] == 1
    recovered_handle = None
    pending["frame"].ack()
finally:
    if recovered_handle:
        assert call(19, recovered_handle)["raw_return"] == 1
    for protection in (normal, collision, invalid, failed):
        for handle in protection.pins:
            if not handle.closed:
                handle.close()
    assert call(19, parent.value)["raw_return"] == 1

result = {
    "schema": "r56-directory-return-slot-bridge-component/1", "state": "PASS_SCOPED_COMPONENT",
    "binary_sha256": SHA, "bridge_sha256": hashlib.sha256((HERE / "directory_bridge.py").read_bytes()).hexdigest(),
    "normal_state": normal.pending_creations[0]["state"], "collision_state": collision.pending_creations[0]["state"],
    "collision_status": collision.pending_creations[0]["status"],
    "invalid_conversion_state": invalid.pending_creations[0]["state"],
    "invalid_conversion_conservatively_charged_directories": invalid.ledger.directories,
    "injected_exception": "MemoryError", "original_outcome": "UNKNOWN_TO_CALLER",
    "pending_state_preserved": pending["state"], "saved_native_stage": saved["stage"],
    "saved_native_effect": saved["effect"], "saved_create_information": saved["create_information"],
    "recovered_same_original_handle_file_id": identity.hex(), "recovered_handle_closed": True,
    "no_retry_or_duplicate_creation": True, "formal_native_starts": 0,
    "scope_limit": "local mock Protection ledger; real SDK integration and independent recovery authority remain open",
}
with (HERE / "actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps(result))
