"""Exercise file-return custody with real R56 accounting and SDK handles."""
import hashlib
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
R56 = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_ROOT_SOURCE_V3\root_provider.py")
SDK = Path(r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py")
BINARY = HERE.parent / "R56_ABI_CREATEFILE_SDDL_COMPONENT_V1" / "build" / "g2_platform_abi.cp312-win_amd64.pyd"
expected = {R56: "e8de7eb6b18f6123715f3e5a06dd9a04ddbea99794fd79797b9e51f9dc15cff2",
            SDK: "1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d",
            BINARY: "d104522ffdd262ef27bbeb5fdf5d2374ae1ebe5e836256c80862cf9c23ec8ef0"}
for path, digest in expected.items():
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
sys.path[:0] = [str(HERE), str(BINARY.parent)]
import g2_platform_abi as abi
from file_bridge_v2 import open_exclusive_with_recovery, close_files_checked, _recover_unwound_call, FileBridgeError


def load(path, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(path.read_bytes(), str(path), "exec"), module.__dict__)
    return module


root, sdk = load(R56, "_r56_file_recovery_root"), load(SDK, "_r56_file_recovery_sdk")
root.runtime()


class Budget:
    def __init__(self):
        self.used = {"io": 0, "win32": 0, "read_bytes": 0, "payload": 0}

    def io_admit(self, _):
        pass

    def take(self, name, amount=1):
        self.used[name] = self.used.get(name, 0) + amount


class Native:
    handles = ()


class RaiseAfterNative:
    Frame = abi.Frame

    @staticmethod
    def invoke(frame, op, args):
        abi.invoke(frame, op, args)
        raise MemoryError("SYNTHETIC_AFTER_NATIVE_RETURN")


class RefusingSDK:
    @staticmethod
    def OwnedHandle(*_):
        raise MemoryError("SYNTHETIC_ADOPTION_FAILED")


def call(op, *args):
    frame = abi.Frame()
    abi.invoke(frame, op, args)
    result = frame.snapshot()
    frame.ack()
    return result


def context():
    budget, counter = Budget(), {"calls": 0, "read_bytes": 0}
    ledger = root.Bridge(budget, counter, Native(), {"handles": 16})
    api = sdk.Win32(ledger)
    raw = call(24, str(HERE), 0x120081, 3, None, 3, 0x02200000, None)
    assert raw["effect"] == 2
    parent = sdk.OwnedHandle(api, raw["handle0"], "fixture_parent")
    protection = root.Protection.__new__(root.Protection)
    protection.ledger, protection.sdk, protection.api = ledger, sdk, api
    protection.pins, protection.pending_creations, protection.pending_files, protection.ordinary = [], [], [], parent
    return protection, budget, counter


sddl = "D:P(A;;FA;;;OW)"
normal, normal_budget, normal_counter = context()
path = HERE / "normal_文件.raw"
created = open_exclusive_with_recovery(normal, path, sddl, abi)
assert normal.pending_files[0]["state"] == "OWNED_CONFIRMED"
normal.api.write(created, b'{"z":0}')
normal.api.flush(created)
close_files_checked(normal)
assert normal.ledger.live_handles == 0 and path.read_bytes() == b'{"z":0}'

collision, _, _ = context()
try:
    open_exclusive_with_recovery(collision, path, sddl, abi)
    raise AssertionError("duplicate accepted")
except FileBridgeError as error:
    assert error.reason == "FILE_CREATE_FAILED" and error.record["last_error"] == 80
assert collision.pending_files[0]["state"] == "RETURNED"
close_files_checked(collision)
assert path.read_bytes() == b'{"z":0}'

fault, fault_budget, fault_counter = context()
try:
    open_exclusive_with_recovery(fault, HERE / "fault_文件.raw", sddl, RaiseAfterNative)
    raise AssertionError("missing original exception")
except MemoryError as error:
    assert str(error) == "SYNTHETIC_AFTER_NATIVE_RETURN"
pending = fault.pending_files[0]
assert pending["state"] == "OWNED_CONFIRMED" and pending["original_outcome"] == "UNKNOWN"
assert not _recover_unwound_call(fault, pending) and fault.ledger.live_handles == 2
identity = bytearray(24)
assert call(25, pending["owned"].value, 18, identity, 24)["raw_return"] == 1
close_files_checked(fault)
assert fault.ledger.live_handles == 0 and pending["owned"].closed

interrupted, _, _ = context()
interrupted.sdk = RefusingSDK()
try:
    open_exclusive_with_recovery(interrupted, HERE / "adoption_失败.raw", sddl, RaiseAfterNative)
    raise AssertionError("missing original exception")
except MemoryError as error:
    assert str(error) == "SYNTHETIC_AFTER_NATIVE_RETURN"
unknown = interrupted.pending_files[0]
assert unknown["state"] == "RECOVERY_ADOPTING" and not _recover_unwound_call(interrupted, unknown)
saved = unknown["frame"].snapshot()
try:
    close_files_checked(interrupted)
    raise AssertionError("unknown adoption passed cleanup")
except FileBridgeError as error:
    assert error.reason == "FILE_RETURN_SLOT_UNKNOWN"
assert call(19, saved["handle0"])["raw_return"] == 1
unknown["frame"].ack()

ambiguous, _, _ = context()
ambiguous.pending_files.append({"state": "RETURNED", "returned": (1 << 64) - 1,
                                "native_saved": {"last_error": 5}, "owned": None})
try:
    close_files_checked(ambiguous)
    raise AssertionError("unproved failure passed cleanup")
except FileBridgeError as error:
    assert error.reason == "FILE_RETURN_SLOT_UNKNOWN"

result = {
    "schema": "r56-file-synchronous-return-recovery-component/1", "state": "PASS_SCOPED_COMPONENT",
    "bridge_sha256": hashlib.sha256((HERE / "file_bridge_v2.py").read_bytes()).hexdigest(),
    "r56_sha256": expected[R56], "sdk_sha256": expected[SDK], "abi_sha256": expected[BINARY],
    "actual_r56_bridge_and_close": True, "actual_sdk_owned_handle": True,
    "normal_roundtrip_equal": True, "normal_counter": normal_counter, "normal_budget": normal_budget.used,
    "collision_error": 80, "collision_preserved_content": True,
    "fault_original_exception": "MemoryError", "fault_original_outcome": pending["original_outcome"],
    "fault_recovery_state": pending["recovery_outcome"], "repeat_adoption_refused": True,
    "recovered_original_file_id": identity.hex(), "fault_counter": fault_counter, "fault_budget": fault_budget.used,
    "recovered_file_handle_closed": pending["owned"].closed,
    "adoption_failure_state": unknown["state"], "adoption_failure_cleanup": "FILE_RETURN_SLOT_UNKNOWN",
    "fixture_only_manual_disposition_completed": True,
    "unproved_create_failure_cleanup": "FILE_RETURN_SLOT_UNKNOWN", "formal_native_starts": 0,
    "scope_limit": "synchronous same-process synthetic fixture; not wired into formal ROOT or a crash-recovery authority",
}
with (HERE / "actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps(result))
