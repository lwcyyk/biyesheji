"""Check integrated pending-state gates using synthetic same-thread faults."""
import hashlib
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE / "root_provider_direct_candidate.py"
SDK = Path(r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py")
ABI = HERE.parent / "R56_ABI_CREATEFILE_SDDL_COMPONENT_V1" / "build" / "g2_platform_abi.cp312-win_amd64.pyd"
DIR = HERE.parent / "R56_DIRECTORY_RECOVERY_COMPONENT_V1" / "directory_recovery.py"
FILES = HERE.parent / "R56_FILE_RECOVERY_COMPONENT_V2" / "file_bridge_v2.py"
expected = {ROOT: "fee7cfe3ce644b8825d0283fb760159202204d2feaef7c0049148936b4e8fc65",
            SDK: "1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d",
            ABI: "d104522ffdd262ef27bbeb5fdf5d2374ae1ebe5e836256c80862cf9c23ec8ef0",
            DIR: "64fcae8cd67125187cb21752287ed7274d5167dbd8726e928aae5831eb318d6d",
            FILES: "6e84a71c177292e06ed4cbc9a2610158af597ae0cadc930c56396fa64d723454"}
for path, digest in expected.items():
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
sys.path.insert(0, str(ABI.parent))
import g2_platform_abi as abi


def load(path, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(path.read_bytes(), str(path), "exec"), module.__dict__)
    return module


root, sdk = load(ROOT, "_direct_fault_root"), load(SDK, "_direct_fault_sdk")
directory, files = load(DIR, "_direct_fault_directory"), load(FILES, "_direct_fault_files")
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
    def invoke(frame, opcode, args):
        abi.invoke(frame, opcode, args)
        raise MemoryError("SYNTHETIC_AFTER_NATIVE_RETURN")


def call(op, *args):
    frame = abi.Frame()
    abi.invoke(frame, op, args)
    result = frame.snapshot()
    frame.ack()
    return result


def context():
    counter = {"calls": 0, "read_bytes": 0}
    ledger = root.Bridge(Budget(), counter, Native(), {"handles": 16})
    api = sdk.Win32(ledger)
    raw = call(24, str(HERE), 0x120081, 3, None, 3, 0x02200000, None)
    assert raw["effect"] == 2
    parent = sdk.OwnedHandle(api, raw["handle0"], "fixture_parent")
    protection = root.Protection.__new__(root.Protection)
    protection.ledger, protection.sdk, protection.api = ledger, sdk, api
    protection.pins, protection.pending_creations, protection.pending_files, protection.ordinary = [], [], [], parent
    protection._direct_backend, protection._direct_directory, protection._direct_files = RaiseAfterNative, directory, files
    protection.pin_directory = lambda path: (parent, {}) if path == HERE else (_ for _ in ()).throw(ValueError("parent"))
    return protection, counter


observed = {}
for kind in ("directory", "file"):
    protection, counter = context()
    try:
        if kind == "directory":
            protection.atomic_directory(HERE / "fault_目录", "D:P(A;OICI;FA;;;OW)")
        else:
            protection.open_direct_file(HERE / "fault_文件.raw", "D:P(A;;FA;;;OW)")
        raise AssertionError("missing original exception")
    except MemoryError as error:
        assert str(error) == "SYNTHETIC_AFTER_NATIVE_RETURN"
    row = (protection.pending_creations if kind == "directory" else protection.pending_files)[0]
    assert row["original_outcome"] == "UNKNOWN" and row["state"] == "OWNED_CONFIRMED"
    assert len(protection.pins) == 1 and protection.ledger.live_handles == 2
    file_id = bytearray(24)
    assert call(25, protection.pins[0].value, 18, file_id, 24)["raw_return"] == 1
    protection.close()
    assert protection.ledger.live_handles == 0 and protection.pins[0].closed
    observed[kind] = {"original_outcome": row["original_outcome"], "state": row["state"],
                      "original_file_id": file_id.hex(), "cleanup": "PASS", "counter": counter}

unresolved, _ = context()
unresolved.pending_files.append({"state": "RETURNED", "returned": (1 << 64) - 1,
                                 "native_saved": {"last_error": 5}, "owned": None})
try:
    unresolved.close()
    raise AssertionError("unproved file outcome accepted")
except files.FileBridgeError as error:
    assert error.reason == "FILE_RETURN_SLOT_UNKNOWN"
assert unresolved.ledger.live_handles == 0

result = {"schema": "r56-direct-root-fault-component/1", "state": "PASS_SCOPED_COMPONENT",
          "observed": observed, "unproved_file_cleanup": "FILE_RETURN_SLOT_UNKNOWN",
          "source_hashes": {str(path): digest for path, digest in expected.items()},
          "formal_native_starts": 0,
          "scope_limit": "same-process synchronous fault, synthetic objects and mock budgets; no elevated ROOT constructor or crash recovery"}
with (HERE / "fault_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, ensure_ascii=True, indent=2)
    fp.write("\n")
print(json.dumps(result, ensure_ascii=True))
