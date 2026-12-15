"""Exercise direct ROOT bootstrap, direct structures and one empty Job."""
import hashlib
import json
from pathlib import Path
import sys
import time
import types

HERE = Path(__file__).resolve().parent
GOAL = HERE.parent
paths = {
    "root": HERE / "root_provider_direct_candidate.py",
    "host": GOAL / "R56_DIRECT_HL_CANDIDATES_V1" / "h_direct_candidate.py",
    "abi": GOAL / "R56_ABI_CREATEFILE_SDDL_COMPONENT_V1" / "build" / "g2_platform_abi.cp312-win_amd64.pyd",
    "memory": GOAL / "R56_HL_DIRECT_NATIVE_COMPONENT_V3" / "r56_direct_memory.py",
    "native": GOAL / "R56_HL_DIRECT_NATIVE_COMPONENT_V3" / "r56_native_direct.py",
    "bootstrap": GOAL / "R56_ROOT_DIRECT_BOOTSTRAP_COMPONENT_V1" / "root_bootstrap_direct.py",
}
expected = {"root": "537e2b7e3ea67e0b91655c34b858df9fda055c5b583eb5a96848f7be2b95502f",
            "host": "deb384c4a9bb87c8dd275eb334c46074cd014a01d98376a26e599ca9eb32204a",
            "abi": "d104522ffdd262ef27bbeb5fdf5d2374ae1ebe5e836256c80862cf9c23ec8ef0",
            "memory": "4a4913f2e1fe735e5c5e901c3cde3943db55300b3648bead7d7c1d317efd4a30",
            "native": "3c87bbf0840f622ec179426eb212760d5dd243ef037701a469fe488eacd75ea9",
            "bootstrap": "8a1143e8607ba2eb025f23a35808b0a87cae3f672e5cad7b080cf40d6f729cd3"}
for key, path in paths.items():
    assert hashlib.sha256(path.read_bytes()).hexdigest() == expected[key]
sys.path[:0] = [str(paths[key].parent) for key in ("abi", "memory", "bootstrap")]
import g2_platform_abi as abi
import r56_direct_memory as memory
import r56_native_direct as native_bridge
import root_bootstrap_direct as bootstrap


def load(path, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(path.read_bytes(), str(path), "exec"), module.__dict__)
    return module


root = load(paths["root"], "_r56_direct_root_job_fixture")
host = load(paths["host"], "_r56_direct_host_job_fixture")
try:
    root.main([])
    raise AssertionError("unbound entry ran")
except RuntimeError as error:
    assert str(error) == "DIRECT_COMPONENTS_UNQUALIFIED"
components = {"backend": abi, "memory": memory, "native": native_bridge, "root_bootstrap": bootstrap}
root._DIRECT_COMPONENTS = host._DIRECT_COMPONENTS = components
root.runtime()
host.runtime()
counter, events = {"calls": 0, "read_bytes": 0}, []
digest, proof = root.read_manifest_bootstrap(counter, events)
assert digest == "0123456789abcdef" * 4 and proof["eof"]
assert counter == {"calls": 7, "read_bytes": 121}
limits = {name: 10000 for name in ("io", "win32", "clocks", "control", "directories", "pipe_hint")}
limits.update(read_bytes=33554432, payload=2097152, handles=16)
budget = root.RootBudget(limits, time.monotonic())
budget.take("io", counter["calls"])
budget.take("read_bytes", counter["read_bytes"])
assert root._DIRECT_BOOTSTRAP_PENDING["state"] == "ACKNOWLEDGED"
budget.take("win32", 1)
assert budget.used["win32"] == 1
host.IO_STATE.update(calls=0, read_bytes=0, budget=budget)
native = host.Native(budget, {"_capacity": {"successor_native_cleanup_reserve": 128}})
job = None
try:
    job = native.own(native.good("CreateJobObjectW", None, None))
    limits_struct = native.EXT()
    limits_struct.basic.flags, limits_struct.basic.active = 0x2000 | 0x8, 2
    native.good("SetInformationJobObject", job, 9, root.ctypes.byref(limits_struct), root.ctypes.sizeof(limits_struct))
    census = root.root_job_snapshot(native, job)
    assert census == {"total": 0, "active": 0, "pids": []}
finally:
    if job is not None and job in native.handles:
        native.close(job)
assert not native.handles and not native.native_return_slots and not native.ownership_unknown
assert budget.used["win32"] == 6
assert "ctypes" not in sys.modules
result = {"state": "PASS_SCOPED_COMPONENT", "unbound_entry_refused": True,
          "bootstrap": proof, "bootstrap_counter": counter, "bootstrap_events": events,
          "job_census": census, "direct_ext_byref_accepted": True, "bootstrap_native_charged": 1,
          "handles_after": len(native.handles), "pending_slots": len(native.native_return_slots),
          "budget": budget.used, "ctypes_loaded": False, "synthetic_jobs": 1,
          "formal_native_starts": 0,
          "scope_limit": "unprotected injected modules, no child, mock limits; full ROOT source provenance and run remain open"}
print(json.dumps(result, ensure_ascii=True), flush=True)
