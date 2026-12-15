"""Exercise direct SDK and candidate ROOT file bridge on a synthetic file."""
import hashlib
import json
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
    "sdk": GOAL / "R56_DIRECT_SDK_COMPONENT_V9" / "direct_sdk.py",
}
expected = {"abi": "d104522ffdd262ef27bbeb5fdf5d2374ae1ebe5e836256c80862cf9c23ec8ef0",
            "parser": "95290cdefe2b8e1c0afb63248829ff27e69fc0767b119f9e7e8d77ce9a375aa9",
            "file": "fcd8dda5b930d0112ccda586e148003020c8e859a11197372d1bd00f91e3c6f1",
            "process": "56a1993721e5798059665d956266b1686e19e6e3572050a13c9728224519a479",
            "root": "70e537c315f2b7acbb97b8399f900530ba9c029ce6e5627dba25b1410ecaae5f",
            "files": "6e84a71c177292e06ed4cbc9a2610158af597ae0cadc930c56396fa64d723454",
            "sdk": "89c95210adbf9e613bfd37622f1f9325e17b3e46d2fdc01ba81bec5c4a75f6bb"}
for key, path in paths.items():
    assert hashlib.sha256(path.read_bytes()).hexdigest() == expected[key]
sys.path[:0] = [str(paths[key].parent) for key in ("abi", "parser", "file", "process", "files", "sdk")]
import g2_platform_abi as abi
import direct_sdk as sdk
import file_bridge_v2 as files

root = types.ModuleType("_direct_root_file_fixture")
root.__file__ = str(paths["root"])
sys.modules[root.__name__] = root
exec(compile(paths["root"].read_bytes(), str(paths["root"]), "exec"), root.__dict__)
root.threading, root.Path = threading, Path


class Budget:
    def __init__(self):
        self.used = {"io": 0, "win32": 0, "read_bytes": 0, "payload": 0, "directories": 0}

    def io_admit(self, _):
        pass

    def take(self, name, amount=1):
        self.used[name] = self.used.get(name, 0) + amount


class Native:
    handles = ()


budget, counter = Budget(), {"calls": 0, "read_bytes": 0}
ledger = root.Bridge(budget, counter, Native(), {"handles": 16})
api = sdk.Win32(ledger, abi)
parent = api.open(HERE, 0x120081, directory=True, share=3)
protection = root.Protection.__new__(root.Protection)
protection.ledger, protection.sdk, protection.api = ledger, sdk, api
protection.pins, protection.pending_creations, protection.pending_files, protection.ordinary = [], [], [], parent
protection.exports = []
protection._direct_backend, protection._direct_files = abi, files
path = HERE / "root_file_fixture.raw"
handle = protection.open_direct_file(path, "D:P(A;;FA;;;OW)")
api.write(handle, b"0123456789abcdef" * 4)
api.flush(handle)
facts = api.identity(handle, path)
assert facts["bytes"] == 64
api.seek_zero(handle)
assert api.read(handle, 64) == b"0123456789abcdef" * 4
assert api.read(handle, 1) == b""
assert protection.pending_files[0]["state"] == "OWNED_CONFIRMED"
protection.close()
resolution = protection.direct_local_resolution
assert resolution == {"local": "RELEASED", "remote": "NONE", "remote_count": 0}
assert ledger.live_handles == 0 and not api.owned and not api.files.pending
assert "ctypes" not in sys.modules
result = {"state": "PASS_SCOPED_COMPONENT", "bytes": facts["bytes"], "identity": facts["identity"],
          "write_flush_seek_read_eof": True, "root_close": "PASS", "local_resolution": resolution,
          "counter": counter, "budget": budget.used, "peak_handles": ledger.peak_handles,
          "handles_after": ledger.live_handles, "ctypes_loaded": False, "formal_native_starts": 0,
          "scope_limit": "candidate ROOT methods with direct SDK, synthetic file and mock budget; constructor and protected ACL gate not exercised"}
print(json.dumps(result), flush=True)
