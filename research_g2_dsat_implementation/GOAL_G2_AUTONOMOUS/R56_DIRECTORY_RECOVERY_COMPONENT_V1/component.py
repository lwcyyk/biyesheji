"""Exercise same-thread return-slot adoption with real R56 cleanup classes."""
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
from directory_recovery import directory_with_recovery, _recover_unwound_call, DirectoryBridgeError


def load(path, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(path.read_bytes(), str(path), "exec"), module.__dict__)
    return module


root = load(R56, "_r56_recovery_root")
sdk = load(SDK, "_r56_recovery_sdk")
root.runtime()


class Budget:
    def __init__(self):
        self.used = {"io": 0, "win32": 0, "read_bytes": 0, "directories": 0}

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
    snapshot = frame.snapshot()
    frame.ack()
    return snapshot


def context():
    budget, counter = Budget(), {"calls": 0, "read_bytes": 0}
    ledger = root.Bridge(budget, counter, Native(), {"handles": 16})
    api = sdk.Win32(ledger)
    raw = call(24, str(HERE), 0x120081, 3, None, 3, 0x02200000, None)
    assert raw["effect"] == 2
    parent = sdk.OwnedHandle(api, raw["handle0"], "fixture_parent")
    protection = root.Protection.__new__(root.Protection)
    protection.ledger, protection.sdk, protection.api = ledger, sdk, api
    protection.pins, protection.pending_creations, protection.ordinary = [], [], parent
    protection.pin_directory = lambda path: (parent, {}) if path == HERE else (_ for _ in ()).throw(ValueError("parent"))
    return protection, budget, counter


SDDL = "D:P(A;OICI;FA;;;OW)"
success, budget, counter = context()
try:
    directory_with_recovery(success, HERE / "recovered_目录", SDDL, RaiseAfterNative)
    raise AssertionError("original exception missing")
except MemoryError as error:
    assert str(error) == "SYNTHETIC_AFTER_NATIVE_RETURN"
pending = success.pending_creations[0]
assert pending["state"] == "OWNED_CONFIRMED"
assert pending["original_outcome"] == "UNKNOWN" and pending["recovery_outcome"] == "ADOPTED_FOR_CLOSE"
assert len(success.pins) == 1 and success.ledger.live_handles == 2
before = success.ledger.live_handles
assert not _recover_unwound_call(success, pending) and success.ledger.live_handles == before
file_id = bytearray(24)
assert call(25, success.pins[0].value, 18, file_id, 24)["raw_return"] == 1
success.close()
assert success.ledger.live_handles == 0 and all(h.closed for h in success.pins)
assert success.ordinary.closed

invalid, invalid_budget, _ = context()
try:
    directory_with_recovery(invalid, HERE / "invalid-sddl", "THIS_IS_NOT_SDDL", abi)
    raise AssertionError("invalid SDDL accepted")
except DirectoryBridgeError as error:
    assert str(error) == "DIRECTORY_DESCRIPTOR_CONVERSION_FAILED"
assert invalid.pending_creations[0]["state"] == "NOT_ISSUED"
invalid.close()
assert invalid.ledger.live_handles == 0 and invalid_budget.used["directories"] == 1

interrupted, _, _ = context()
interrupted.sdk = RefusingSDK()
try:
    directory_with_recovery(interrupted, HERE / "adoption_失败", SDDL, RaiseAfterNative)
    raise AssertionError("original exception missing")
except MemoryError as error:
    assert str(error) == "SYNTHETIC_AFTER_NATIVE_RETURN"
uncertain = interrupted.pending_creations[0]
assert uncertain["state"] == "RECOVERY_ADOPTING"
assert not _recover_unwound_call(interrupted, uncertain)
saved = uncertain["frame"].snapshot()
assert saved["stage"] == 2 and saved["effect"] == 2 and saved["handle0"]
try:
    interrupted.close()
    raise AssertionError("unknown adoption passed ROOT cleanup")
except RuntimeError as error:
    assert str(error) == "DIRECTORY_RETURN_SLOT_UNKNOWN"
# Explicit fixture-only disposition after proving the original raw handle.
assert call(19, saved["handle0"])["raw_return"] == 1
uncertain["frame"].ack()
assert interrupted.ledger.live_handles == 0

result = {
    "schema": "r56-directory-synchronous-return-recovery-component/1", "state": "PASS_SCOPED_COMPONENT",
    "recovery_source_sha256": hashlib.sha256((HERE / "directory_recovery.py").read_bytes()).hexdigest(),
    "r56_sha256": expected[R56], "sdk_sha256": expected[SDK], "abi_sha256": expected[BINARY],
    "same_thread_synchronous_failure": True, "original_exception_preserved": "MemoryError",
    "original_outcome": pending["original_outcome"], "adoption_state": pending["recovery_outcome"],
    "pending_state_after_adoption": pending["state"], "repeat_adoption_refused": True,
    "original_handle_file_id": file_id.hex(), "actual_root_close_passed": True,
    "normal_context_live_handles": success.ledger.live_handles, "normal_context_counter": counter,
    "normal_context_budget": budget.used, "invalid_sddl_cleanup_passed": True,
    "adoption_failure_state": uncertain["state"], "adoption_failure_root_close": "DIRECTORY_RETURN_SLOT_UNKNOWN",
    "adoption_failure_repeat_refused": True, "fixture_only_manual_disposition_completed": True,
    "formal_native_starts": 0,
    "scope_limit": "same-process synchronous exception and synthetic objects; no crash/restart, independent authority, or formal R1-R8 proof",
}
with (HERE / "actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps(result))
