"""Receive one synthetic directory handle and run V9 adoption/close."""
import _sha2
import json
import os
from pathlib import Path
import sys
import threading
import types

here = Path(__file__).resolve().parent
goal = here.parent
refs = {
    "ABI": (goal / "R56_ABI_IMAGE_BACKING_COMPONENT_V1/build/g2_platform_abi.cp312-win_amd64.pyd", "515adde06b61c0d7001c911a96c14f5b736480b4e4ffe9172cc58f56b68909eb"),
    "PARSER": (goal / "R56_DESCRIPTOR_PARSE_COMPONENT_V1/r56_descriptor.py", "95290cdefe2b8e1c0afb63248829ff27e69fc0767b119f9e7e8d77ce9a375aa9"),
    "FILE": (goal / "R56_DIRECT_FILE_FACADE_COMPONENT_V2/file_facade.py", "fcd8dda5b930d0112ccda586e148003020c8e859a11197372d1bd00f91e3c6f1"),
    "PROCESS": (goal / "R56_DIRECT_PROCESS_FACADE_COMPONENT_V2/process_facade.py", "56a1993721e5798059665d956266b1686e19e6e3572050a13c9728224519a479"),
    "SDK": (goal / "R56_DIRECT_SDK_COMPONENT_V9/direct_sdk.py", "89c95210adbf9e613bfd37622f1f9325e17b3e46d2fdc01ba81bec5c4a75f6bb"),
    "ROOT": (goal / "R56_ROOT_ADOPTION_ORDER_V3/root_provider.py", "68d504e6bba8d481e494975527f0a2eba673b6e86178e8300165d8276fc94867"),
}
for path, digest in refs.values():
    assert _sha2.sha256(path.read_bytes()).hexdigest() == digest
sys.path[:0] = [str(refs[k][0].parent) for k in ("ABI", "PARSER", "FILE", "PROCESS", "SDK")]
import g2_platform_abi as abi
import direct_sdk as sdk

root = types.ModuleType("_r56_real_adoption_receiver")
root.__file__ = str(refs["ROOT"][0])
sys.modules[root.__name__] = root
exec(compile(refs["ROOT"][0].read_bytes(), root.__file__, "exec"), root.__dict__)
root.threading = threading

class Budget:
    def __init__(self):
        self.used = {"io": 0, "win32": 0, "read_bytes": 0, "payload": 0}
    def io_admit(self, operation):
        pass
    def take(self, name, amount=1):
        self.used[name] += amount
        assert self.used[name] <= (33554432 if name == "read_bytes" else 10000)

budget, counter = Budget(), {"calls": 0, "read_bytes": 0}
ledger = root.Bridge(budget, counter, types.SimpleNamespace(handles=()), {"handles": 8})
api = sdk.Win32(ledger, abi)
fingerprint = api.fingerprint(types.SimpleNamespace(value=(1 << 64) - 1), expected_pid=os.getpid())
identity = {"pid": fingerprint["pid"], "creation_ticks": fingerprint["created"], "image": fingerprint["image"]}
print(json.dumps({"phase": "READY", "identity": identity}, ensure_ascii=True), flush=True)
wire = sys.stdin.buffer.readline(4097)
assert 0 < len(wire) <= 4096 and wire.endswith(b"\n")
request = json.loads(wire)
assert request["ROOT_identity"] == identity
assert request["path"] == str(here)

p = root.Protection.__new__(root.Protection)
p.ledger, p.api, p.sdk = ledger, api, sdk
p.pins, p.pending_export_adoptions, p.pending_creations, p.exports = [], [], [], []
p.ordinary = types.SimpleNamespace(closed=True)
p._direct_files = types.SimpleNamespace(check_file_states=lambda _: None)
p.protected = lambda handle, path, directory: api.identity(handle, Path(path), directory=directory)
p.ledger.pending_remote = 1
row = {"path": request["path"], "ROOT_identity": identity,
       "handle": request["handle"], "identity": request["identity"]}
p.adopt_exports([row], identity, (request["path"],))
assert len(p.pins) == 1 and p.pending_export_adoptions == [{"state": "ADOPTED", "handle": request["handle"]}]
before_close = {"pending": ledger.pending_remote, "live": ledger.live_handles,
                "states": [x["state"] for x in p.pending_export_adoptions], "identity": request["identity"]}
p.close()
assert p.pins[0].closed and ledger.live_handles == 0 and ledger.pending_remote == 0
assert p.direct_local_resolution == {"local": "RELEASED", "remote": "NONE", "remote_count": 0}
print(json.dumps({"phase": "ADOPTED_IDENTITY_AND_CLOSED", "identity": identity,
                  "handle": request["handle"], "file_identity": request["identity"],
                  "before_close": before_close, "closed": p.pins[0].closed,
                  "after_live": ledger.live_handles, "retained": len(ledger.retained),
                  "calls": counter["calls"], "read_bytes": counter["read_bytes"],
                  "peak_handles": ledger.peak_handles, "ctypes_loaded": "ctypes" in sys.modules,
                  "acl_gate": "SYNTHETIC_IDENTITY_ONLY", "formal_native_starts": 0}, ensure_ascii=True), flush=True)
