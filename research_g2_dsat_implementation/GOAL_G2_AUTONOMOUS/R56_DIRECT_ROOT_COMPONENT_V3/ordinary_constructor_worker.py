"""Check direct Protection constructor refusal under the ordinary token."""
import _sha2
import hashlib
import json
import os
from pathlib import Path
import sys
import threading
import types

HERE = Path(__file__).resolve().parent
GOAL = HERE.parent
paths = {
    "abi": GOAL / "R56_ABI_CREATEFILE_SDDL_COMPONENT_V1" / "build" / "g2_platform_abi.cp312-win_amd64.pyd",
    "parser": GOAL / "R56_DESCRIPTOR_PARSE_COMPONENT_V1" / "r56_descriptor.py",
    "file": GOAL / "R56_DIRECT_FILE_FACADE_COMPONENT_V2" / "file_facade.py",
    "process": GOAL / "R56_DIRECT_PROCESS_FACADE_COMPONENT_V2" / "process_facade.py",
    "root": HERE / "root_provider_direct_candidate.py",
    "files": GOAL / "R56_FILE_RECOVERY_COMPONENT_V2" / "file_bridge_v2.py",
    "directory": GOAL / "R56_DIRECTORY_RECOVERY_COMPONENT_V1" / "directory_recovery.py",
    "sdk": GOAL / "R56_DIRECT_SDK_COMPONENT_V9" / "direct_sdk.py",
}
expected = {"abi": "d104522ffdd262ef27bbeb5fdf5d2374ae1ebe5e836256c80862cf9c23ec8ef0",
            "parser": "95290cdefe2b8e1c0afb63248829ff27e69fc0767b119f9e7e8d77ce9a375aa9",
            "file": "fcd8dda5b930d0112ccda586e148003020c8e859a11197372d1bd00f91e3c6f1",
            "process": "56a1993721e5798059665d956266b1686e19e6e3572050a13c9728224519a479",
            "root": "70e537c315f2b7acbb97b8399f900530ba9c029ce6e5627dba25b1410ecaae5f",
            "files": "6e84a71c177292e06ed4cbc9a2610158af597ae0cadc930c56396fa64d723454",
            "directory": "64fcae8cd67125187cb21752287ed7274d5167dbd8726e928aae5831eb318d6d",
            "sdk": "89c95210adbf9e613bfd37622f1f9325e17b3e46d2fdc01ba81bec5c4a75f6bb"}
for key, path in paths.items():
    assert hashlib.sha256(path.read_bytes()).hexdigest() == expected[key]
sys.path[:0] = [str(paths[key].parent) for key in ("abi", "parser", "file", "process", "files", "directory", "sdk")]
import g2_platform_abi as abi
import direct_sdk as sdk
import directory_recovery as directory
import file_bridge_v2 as files

root = types.ModuleType("_direct_root_constructor_fixture")
root.__file__ = str(paths["root"])
sys.modules[root.__name__] = root
exec(compile(paths["root"].read_bytes(), str(paths["root"]), "exec"), root.__dict__)
root.threading, root.Path, root.os, root.sys = threading, Path, os, sys
root.hashlib = types.SimpleNamespace(sha256=_sha2.sha256)


class Budget:
    def __init__(self):
        self.limits = {"handles": 16}
        self.used = {"io": 0, "win32": 0, "read_bytes": 0, "payload": 0}

    def io_admit(self, _):
        pass

    def take(self, name, amount=1):
        self.used[name] = self.used.get(name, 0) + amount


class Native:
    handles = ()
    calls = {}


reads = []


def reader(path, maximum):
    raw = Path(path).read_bytes()
    assert len(raw) <= maximum
    reads.append({"path": str(path), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()})
    return raw


budget, counter = Budget(), {"calls": 0, "read_bytes": 0}
admission = {"authority_mode": "ELEVATED_ADMIN_TCB",
             "trusted_principals": ["S-1-5-18", "S-1-5-32-544"], "parent_objects": {}}
protection = root.Protection.__new__(root.Protection)
try:
    protection.__init__(reader, budget, counter, Native(), admission,
                        direct_components=(abi, directory, files, sdk))
    raise AssertionError("ordinary constructor admitted")
except RuntimeError as error:
    assert str(error) == "R56_ACTUAL_ADMIN_HOST_REQUIRED"
assert protection.ledger.live_handles == 0 and not protection.ledger.retained
assert not protection.api.owned
resolution = protection.api.local_resolution([])
assert resolution == {"local": "RELEASED", "remote": "NONE", "remote_count": 0}
assert "ctypes" not in sys.modules
result = {"state": "PASS_SCOPED_COMPONENT", "ordinary_actor_refused": True,
          "reason": "R56_ACTUAL_ADMIN_HOST_REQUIRED", "direct_local_resolution": resolution,
          "source_reads": reads, "counter": counter, "budget": budget.used,
          "peak_handles": protection.ledger.peak_handles, "handles_after": protection.ledger.live_handles,
          "ctypes_loaded": False, "formal_native_starts": 0,
          "scope_limit": "ordinary constructor refusal and local cleanup; elevated success and trusted loader remain unproved"}
print(json.dumps(result, ensure_ascii=True), flush=True)
