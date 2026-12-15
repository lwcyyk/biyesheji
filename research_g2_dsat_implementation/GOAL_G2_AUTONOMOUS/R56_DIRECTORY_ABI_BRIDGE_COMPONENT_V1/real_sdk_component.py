"""Exercise the candidate with real R56 Bridge and SDK OwnedHandle classes."""
import hashlib
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
R56 = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_ROOT_SOURCE_V3\root_provider.py")
SDK = Path(r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py")
BINARY = HERE.parent / "R56_ABI_CREATEFILE_SDDL_COMPONENT_V1" / "build" / "g2_platform_abi.cp312-win_amd64.pyd"
EXPECTED = {
    R56: "e8de7eb6b18f6123715f3e5a06dd9a04ddbea99794fd79797b9e51f9dc15cff2",
    SDK: "1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d",
    BINARY: "d104522ffdd262ef27bbeb5fdf5d2374ae1ebe5e836256c80862cf9c23ec8ef0",
}
for path, digest in EXPECTED.items():
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
sys.path[:0] = [str(HERE), str(BINARY.parent)]
import g2_platform_abi as abi
from directory_bridge import atomic_directory


def load(path, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(path.read_bytes(), str(path), "exec"), module.__dict__)
    return module


root = load(R56, "_r56_bridge_component_root")
sdk = load(SDK, "_r56_bridge_component_sdk")
root.runtime()


class FixtureBudget:
    def __init__(self):
        self.used = {"io": 0, "win32": 0, "read_bytes": 0, "directories": 0}
        self.admissions = []

    def io_admit(self, site):
        self.admissions.append(site)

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


def call(op, *args):
    frame = abi.Frame()
    abi.invoke(frame, op, args)
    snapshot = frame.snapshot()
    frame.ack()
    return snapshot


budget, counter = FixtureBudget(), {"calls": 0, "read_bytes": 0}
bridge = root.Bridge(budget, counter, Native(), {"handles": 16})
api = sdk.Win32(bridge)
parent_raw = call(24, str(HERE), 0x120081, 3, None, 3, 0x02200000, None)
assert parent_raw["effect"] == 2
parent = sdk.OwnedHandle(api, parent_raw["handle0"], "synthetic_parent")
protection = root.Protection.__new__(root.Protection)
protection.ledger, protection.sdk, protection.api = bridge, sdk, api
protection.pins, protection.pending_creations = [], []
protection.pin_directory = lambda path: (parent, {"fixture": str(path)}) if path == HERE else (_ for _ in ()).throw(ValueError("parent"))
sddl = "D:P(A;OICI;FA;;;OW)"
recovery = None
try:
    created = atomic_directory(protection, HERE / "real_sdk_normal", sddl, abi)
    assert type(created) is sdk.OwnedHandle and bridge.live_handles == 2
    assert protection.pending_creations[0]["state"] == "OWNED_CONFIRMED"
    created.close()
    assert bridge.live_handles == 1
    try:
        atomic_directory(protection, HERE / "real_sdk_fault", sddl, RaiseAfterNative)
        raise AssertionError("missing exception")
    except MemoryError as error:
        assert str(error) == "SYNTHETIC_AFTER_NATIVE_RETURN"
    pending = protection.pending_creations[-1]
    assert pending["state"] == "CALL_DISPATCHING"
    saved = pending["frame"].snapshot()
    assert saved["stage"] == 2 and saved["effect"] == 2 and saved["create_information"] == 2
    recovery = sdk.OwnedHandle(api, saved["handle0"], "synthetic_recovered_directory")
    protection.pins.append(recovery)
    assert bridge.live_handles == 2
    identity = bytearray(24)
    assert call(25, recovery.value, 18, identity, 24)["raw_return"] == 1
    recovery.close()
    pending["frame"].ack()
    assert bridge.live_handles == 1
finally:
    if recovery is not None and not recovery.closed:
        recovery.close()
    for item in protection.pins:
        if not item.closed:
            item.close()
    parent.close()
assert bridge.live_handles == 0 and not bridge.retained
assert budget.used["directories"] == 2 and counter["read_bytes"] == 48

result = {
    "schema": "r56-directory-real-bridge-sdk-component/1", "state": "PASS_SCOPED_COMPONENT",
    "r56_source_sha256": EXPECTED[R56], "sdk_source_sha256": EXPECTED[SDK],
    "abi_sha256": EXPECTED[BINARY], "actual_r56_bridge": True, "actual_sdk_owned_handle": True,
    "protection_constructor_invoked": False, "actual_parent_qualification": False,
    "normal_state": protection.pending_creations[0]["state"],
    "fault_original_state": pending["state"], "fault_original_result": "UNKNOWN_TO_CALLER",
    "fault_saved_stage": saved["stage"], "fault_saved_effect": saved["effect"],
    "recovered_original_file_id": identity.hex(), "recovery_closed": recovery.closed,
    "live_handles_after_close": bridge.live_handles, "retained_after_close": len(bridge.retained),
    "counter": counter, "fixture_budget": budget.used, "bridge_events": bridge.events,
    "formal_native_starts": 0,
    "scope_limit": "actual accounting and handle classes with mock quota and synthetic parent; imports use ctypes and formal provenance is unproved",
}
with (HERE / "real_sdk_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, ensure_ascii=True, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "counter": counter, "budget": budget.used,
                  "live_handles_after_close": bridge.live_handles}))
