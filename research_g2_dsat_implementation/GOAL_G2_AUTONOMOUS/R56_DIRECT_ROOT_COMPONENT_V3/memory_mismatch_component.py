"""Record two pre-dispatch incompatibilities in the V3 mixed-memory path."""
import ctypes
import hashlib
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE / "root_provider_direct_candidate.py"
MEMORY = HERE.parent / "R56_HL_DIRECT_NATIVE_COMPONENT_V2" / "r56_direct_memory.py"
ABI = HERE.parent / "R56_ABI_CREATEFILE_SDDL_COMPONENT_V1" / "build" / "g2_platform_abi.cp312-win_amd64.pyd"
assert hashlib.sha256(ROOT.read_bytes()).hexdigest() == "70e537c315f2b7acbb97b8399f900530ba9c029ce6e5627dba25b1410ecaae5f"
assert hashlib.sha256(MEMORY.read_bytes()).hexdigest() == "4a4913f2e1fe735e5c5e901c3cde3943db55300b3648bead7d7c1d317efd4a30"
assert hashlib.sha256(ABI.read_bytes()).hexdigest() == "d104522ffdd262ef27bbeb5fdf5d2374ae1ebe5e836256c80862cf9c23ec8ef0"
sys.path[:0] = [str(MEMORY.parent), str(ABI.parent)]
import g2_platform_abi as abi
from r56_direct_memory import _DirectMemory, _Scalar, _U32, _struct

root = types.ModuleType("_r56_mixed_memory_counterexample")
root.__file__ = str(ROOT)
sys.modules[root.__name__] = root
exec(compile(ROOT.read_bytes(), str(ROOT), "exec"), root.__dict__)
extent = _struct("EXT", 144, {"flags": (16, _U32), "memory": (112, _Scalar)})()
try:
    ctypes.byref(extent)
    raise AssertionError("ctypes accepted the direct buffer structure")
except TypeError as error:
    byref_error = type(error).__name__

root.ctypes = _DirectMemory(abi)


class NoDispatch:
    def good(self, *_args, **_kwargs):
        raise AssertionError("native call unexpectedly reached")


try:
    root.root_job_snapshot(NoDispatch(), 1)
    raise AssertionError("direct memory unexpectedly provided ctypes.Structure")
except AttributeError as error:
    structure_error = type(error).__name__
result = {"schema": "r56-root-mixed-memory-counterexample/1", "state": "CONFIRMED_INCOMPATIBILITY",
          "ctypes_byref_direct_structure": byref_error,
          "direct_memory_ctypes_structure": structure_error,
          "native_dispatches": 0, "formal_native_starts": 0,
          "scope_limit": "pre-dispatch deterministic type checks; full ROOT was not run"}
with (HERE / "memory_mismatch_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps(result))
