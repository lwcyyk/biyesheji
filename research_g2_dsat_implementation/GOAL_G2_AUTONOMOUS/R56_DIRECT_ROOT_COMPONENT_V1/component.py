"""Non-formal wiring check of the unpublished R56 direct-ROOT candidate."""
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


root, sdk = load(ROOT, "_r56_direct_candidate"), load(SDK, "_r56_direct_candidate_sdk")
directory, files = load(DIR, "_r56_direct_candidate_directory"), load(FILES, "_r56_direct_candidate_files")
try:
    root.main([])
    raise AssertionError("unqualified candidate entry ran")
except RuntimeError as error:
    assert str(error) == "DIRECT_COMPONENTS_UNQUALIFIED"
root.runtime()
# Ordinary synthetic fixture only; the frozen BA-owned SDDL remains unchanged.
root.PROTECTED_SD = "D:P(A;;FA;;;OW)"


class Budget:
    def __init__(self):
        self.used = {"io": 0, "win32": 0, "read_bytes": 0, "payload": 0, "directories": 0}

    def io_admit(self, _):
        pass

    def take(self, name, amount=1):
        self.used[name] = self.used.get(name, 0) + amount


class Native:
    handles = ()


def call(op, *args):
    frame = abi.Frame()
    abi.invoke(frame, op, args)
    result = frame.snapshot()
    frame.ack()
    return result


budget, counter = Budget(), {"calls": 0, "read_bytes": 0}
ledger = root.Bridge(budget, counter, Native(), {"handles": 24})
api = sdk.Win32(ledger)
parent_raw = call(24, str(HERE), 0x120081, 3, None, 3, 0x02200000, None)
assert parent_raw["effect"] == 2
parent = sdk.OwnedHandle(api, parent_raw["handle0"], "fixture_parent")
protection = root.Protection.__new__(root.Protection)
protection.ledger, protection.sdk, protection.api = ledger, sdk, api
protection.pins, protection.pending_creations, protection.pending_files, protection.ordinary = [], [], [], parent
protection._direct_backend, protection._direct_directory, protection._direct_files = abi, directory, files
protection.pin_directory = lambda path: (parent, {}) if path == HERE else (_ for _ in ()).throw(ValueError("parent"))
# This fixture exercises identity/readback only; elevated ACL qualification is external.
protection.protected = lambda handle, path: api.identity(handle, Path(path))
protection._guard_sdk_creation_methods()

observed = {"entry_unbound_rejected": True, "directory": "NOT_RUN", "publish": "NOT_RUN",
            "cleanup": "NOT_RUN", "issues": []}
try:
    child = protection.atomic_directory(HERE / "direct_目录", "D:P(A;OICI;FA;;;OW)")
    identity = bytearray(24)
    assert call(25, child.value, 18, identity, 24)["raw_return"] == 1
    observed["directory"] = "PASS"
    observed["directory_file_id"] = identity.hex()
    publication = protection.publish(HERE / "direct_record.raw", b'{"z":0}')
    assert publication["bytes"] == 7 and publication["sha256"] == hashlib.sha256(b'{"z":0}').hexdigest()
    observed["publish"] = "PASS"
    observed["publication"] = publication
except BaseException as error:
    observed["issues"].append({"type": type(error).__name__, "message": str(error),
                               "winerror": getattr(error, "winerror", None)})
finally:
    try:
        protection.close()
        observed["cleanup"] = "PASS"
    except BaseException as error:
        observed["cleanup"] = "UNKNOWN"
        observed["issues"].append({"type": type(error).__name__, "message": str(error),
                                   "winerror": getattr(error, "winerror", None), "stage": "cleanup"})

result = {"schema": "r56-direct-root-integration-component/1",
          "state": "PASS_SCOPED_COMPONENT" if (observed["directory"], observed["publish"], observed["cleanup"]) == ("PASS", "PASS", "PASS") else "FAIL_OR_UNKNOWN",
          "source_hashes": {str(path): digest for path, digest in expected.items()},
          "observed": observed, "counter": counter, "budget": budget.used, "ledger_events": ledger.events,
          "live_handles_after": ledger.live_handles, "retained_after": len(ledger.retained),
          "formal_native_starts": 0,
          "scope_limit": "ordinary synthetic fixture; Protection constructor and protected-ACL gate bypassed for this component; ctypes SDK and mock budget remain"}
with (HERE / "actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, ensure_ascii=True, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "observed": observed, "counter": counter, "budget": budget.used}, ensure_ascii=True))
