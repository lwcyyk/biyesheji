"""Compare direct and ctypes PROCESS_INFORMATION receipt projections."""
import ctypes
import hashlib
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "root_provider_direct_candidate.py"
MEMORY = HERE.parent / "R56_HL_DIRECT_NATIVE_COMPONENT_V2" / "r56_direct_memory.py"
assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == "4c7fdc7634ea95c2f9b95f4ab61ab6ce6953ad2237ea0e63748e7eb445662067"
assert hashlib.sha256(MEMORY.read_bytes()).hexdigest() == "4a4913f2e1fe735e5c5e901c3cde3943db55300b3648bead7d7c1d317efd4a30"
sys.path.insert(0, str(MEMORY.parent))
from r56_direct_memory import _Scalar, _U32, _struct

root = types.ModuleType("_r56_receipt_candidate")
root.__file__ = str(SOURCE)
sys.modules[root.__name__] = root
exec(compile(SOURCE.read_bytes(), str(SOURCE), "exec"), root.__dict__)
root.runtime()


class Native:
    pass


class CProcess(ctypes.Structure):
    _fields_ = [("process", ctypes.c_void_p), ("thread", ctypes.c_void_p),
                ("pid", ctypes.c_uint32), ("tid", ctypes.c_uint32)]


DirectProcess = _struct("PI", 24, {"process": (0, _Scalar), "thread": (8, _Scalar),
                                    "pid": (16, _U32), "tid": (20, _U32)})
direct = DirectProcess(0x1122, 0x3344, 55, 66)
original = CProcess(0x1122, 0x3344, 55, 66)
slot = {"role": "L", "phase": "OWNED", "returned": True, "winerror": 0,
        "process_registered": True, "thread_registered": True}
native = Native()
native.creation_slot = dict(slot, process=direct)
direct_receipt = root.creation_slot_receipt(native)
native.creation_slot = dict(slot, process=original)
ctypes_receipt = root.creation_slot_receipt(native)
assert direct_receipt == ctypes_receipt
assert direct_receipt["raw_slot_snapshot_status"] == "PROCESS_LOCAL_UNTRUSTED_BYTES"
assert direct_receipt["raw_success_slots"]["independent_identity_bound"] is False
native.creation_slot = dict(slot, process=direct, phase="RETURNED_FALSE", returned=False)
failed = root.creation_slot_receipt(native)
assert failed["raw_success_slots"] == "UNTRUSTED_NOT_INTERPRETED"
result = {"schema": "r56-direct-pi-receipt-component/1", "state": "PASS_SCOPED_COMPONENT",
          "direct_and_ctypes_projection_equal": True, "success": direct_receipt,
          "failed_raw_slots": failed["raw_success_slots"], "formal_native_starts": 0,
          "scope_limit": "in-memory structures; no actual process identity or formal execution"}
with (HERE / "receipt_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps(result))
