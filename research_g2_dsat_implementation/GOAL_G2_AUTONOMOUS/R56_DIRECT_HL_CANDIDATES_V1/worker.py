"""Exercise candidate H bootstrap and candidate H/L pipe wiring only."""
import hashlib
import json
import os
from pathlib import Path
import sys
import time
import types

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
paths = {
    "H": HERE / "h_direct_candidate.py",
    "L": HERE / "l_direct_candidate.py",
    "abi": BASE / "R56_ABI_CREATEFILE_SDDL_COMPONENT_V1" / "build" / "g2_platform_abi.cp312-win_amd64.pyd",
    "native": BASE / "R56_HL_DIRECT_NATIVE_COMPONENT_V2" / "r56_native_direct.py",
    "memory": BASE / "R56_HL_DIRECT_NATIVE_COMPONENT_V2" / "r56_direct_memory.py",
    "bootstrap": BASE / "R56_H_DIRECT_BOOTSTRAP_COMPONENT_V1" / "h_bootstrap_direct.py",
    "directory": BASE / "R56_DIRECTORY_RECOVERY_COMPONENT_V1" / "directory_recovery.py",
    "files": BASE / "R56_FILE_RECOVERY_COMPONENT_V2" / "file_bridge_v2.py",
}
expected = {"H": "deb384c4a9bb87c8dd275eb334c46074cd014a01d98376a26e599ca9eb32204a",
            "L": "4f93f0e999a9eb6137a81a9a38f3f24435a5df4ca51baa0a89f8df78a3c58d5f",
            "abi": "d104522ffdd262ef27bbeb5fdf5d2374ae1ebe5e836256c80862cf9c23ec8ef0",
            "native": "9ff20ca2d8fd0937c9e018a802082814fbea25a81a05d6461c1e1fc977970fb7",
            "memory": "4a4913f2e1fe735e5c5e901c3cde3943db55300b3648bead7d7c1d317efd4a30",
            "bootstrap": "5b7a5bbedfabfc2eef58c827566928ba53d73500e1e8c1f291b0948a0b52756c",
            "directory": "64fcae8cd67125187cb21752287ed7274d5167dbd8726e928aae5831eb318d6d",
            "files": "6e84a71c177292e06ed4cbc9a2610158af597ae0cadc930c56396fa64d723454"}
for key, path in paths.items():
    assert hashlib.sha256(path.read_bytes()).hexdigest() == expected[key]
sys.path[:0] = [str(paths[key].parent) for key in ("abi", "native", "bootstrap", "directory", "files")]
import g2_platform_abi as abi
import r56_native_direct as native_bridge
import h_bootstrap_direct as bootstrap
import directory_recovery as directory
import file_bridge_v2 as files


def load(path, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(path.read_bytes(), str(path), "exec"), module.__dict__)
    return module


def bind(module):
    module._DIRECT_COMPONENTS = {"backend": abi, "native": native_bridge, "bootstrap": bootstrap,
                                 "root": (abi, directory, files)}
    module.runtime()


def exercise_pipe(module, native):
    reader, writer = native.pipe(4096)
    count = module.ctypes.c_uint32()
    native.good("WriteFile", writer, b"fixed7!", 7, module.ctypes.byref(count), None)
    assert count.value == 7
    target = bytearray()
    assert native.drain(reader, target) and target == b"fixed7!"
    native.close(writer)
    assert native.drain(reader, target) is False and native.stream_eof[reader]
    native.close(reader)
    assert not native.handles and not native.native_return_slots and not native.ownership_unknown
    return {"roundtrip": "PASS", "eof": True, "handles_remaining": 0,
            "return_slots_remaining": 0, "used": dict(native.budget.used)}


h = load(paths["H"], "_candidate_h")
l = load(paths["L"], "_candidate_l")
for module in (h, l):
    try:
        module.main([])
        raise AssertionError("unbound entry ran")
    except RuntimeError as error:
        assert str(error) == "DIRECT_COMPONENTS_UNQUALIFIED"
bind(h)
digest = h.read_root_digest()
assert digest == "0123456789abcdef" * 4 and h.IO_STATE["bootstrap"]["eof"]
limits = {name: 10000 for name in ("io", "read_bytes", "win32", "clocks", "control", "payload", "directories", "pipe_hint")}
limits.update(handles=16, raw_stream_bytes=65536)
budget = h.HostBudget({"host_limits": limits, "_ticket": {"outer_start_monotonic": time.monotonic()}})
assert budget.used["io"] == 6 and budget.used["read_bytes"] == 121 and budget.used["win32"] == 1
h.IO_STATE["budget"] = budget
h_native = h.Native(budget, {"_capacity": {"successor_native_cleanup_reserve": 128}})
h_result = exercise_pipe(h, h_native)


class LBudget:
    def __init__(self):
        self.used = {"win32": 0}
        self.limits = {"win32": 1024, "handles": 16}
        self.hard_deadline = self.read_deadline = time.monotonic() + 30

    def admit(self):
        assert time.monotonic() < self.hard_deadline

    def take(self, name, amount=1):
        self.used[name] = self.used.get(name, 0) + amount


bind(l)
l_native = l.Native(LBudget(), {"_capacity": {"successor_native_cleanup_reserve": 128}})
l_result = exercise_pipe(l, l_native)
assert "ctypes" not in sys.modules
print(json.dumps({"state": "PASS_SCOPED_COMPONENT", "unbound_entries_refused": 2,
                  "H_bootstrap": h.IO_STATE["bootstrap"], "H": h_result, "L": l_result,
                  "ctypes_loaded": False, "formal_native_starts": 0}, ensure_ascii=True), flush=True)
