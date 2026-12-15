"""Compare the candidate H/L structure layouts with independent ctypes types."""
import ctypes
import hashlib
import json
import os
from pathlib import Path
import sys
import time
import types

HERE = Path(__file__).resolve().parent
ROOT = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_ROOT_SOURCE_V3")
ABI = HERE.parent / "R56_ABI_CREATEFILE_SDDL_COMPONENT_V1" / "build" / "g2_platform_abi.cp312-win_amd64.pyd"
expected = {"trusted_h.py": "46c5abc1d87bbeb897619d65077b6f4c421bef187c9c72202c465f172811dece",
            "targeted_validator.py": "49362c149d65b9c2179baa585b2af761b9c11e8e1791e99444eefd0acc5e0faf"}
assert hashlib.sha256(ABI.read_bytes()).hexdigest() == "d104522ffdd262ef27bbeb5fdf5d2374ae1ebe5e836256c80862cf9c23ec8ef0"
sys.path[:0] = [str(HERE), str(ABI.parent)]
import g2_platform_abi as abi
from r56_native_direct import install
from r56_direct_memory import _Struct


def load(filename, alias):
    path = ROOT / filename
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == expected[filename]
    module = types.ModuleType(alias)
    module.__file__ = str(path)
    sys.modules[alias] = module
    exec(compile(raw, str(path), "exec"), module.__dict__)
    module.ctypes, module.os, module.time = ctypes, os, time
    return module


class Budget:
    def __init__(self):
        self.used = {"win32": 0}
        self.limits = {"win32": 1024, "handles": 16}
        self.hard_deadline = time.monotonic() + 30


def check_structure(reference, candidate, prefix, rows):
    assert ctypes.sizeof(reference) == candidate._size
    reference_fields = dict(reference._fields_)
    assert set(reference_fields) == set(candidate._layout)
    for name, (offset, kind) in candidate._layout.items():
        reference_kind = reference_fields[name]
        assert getattr(reference, name).offset == offset
        assert ctypes.sizeof(reference_kind) == kind._size
        rows.append({"field": prefix + "." + name, "offset": offset, "bytes": kind._size})
        if issubclass(reference_kind, ctypes.Structure):
            assert issubclass(kind, _Struct)
            check_structure(reference_kind, kind, prefix + "." + name, rows)


rows = {}
for role, filename in (("H", "trusted_h.py"), ("L", "targeted_validator.py")):
    original = load(filename, "_layout_original_" + role)
    direct = load(filename, "_layout_direct_" + role)
    memory = install(direct, abi, role)
    policy = {"_capacity": {"successor_native_cleanup_reserve": 128}}
    a, b = original.Native(Budget(), policy), direct.Native(Budget(), policy)
    names = ("SA", "FT", "EXT", "SIX", "PI", "ACCOUNT", "PIDS") if role == "H" else ("SA", "FT", "EXT", "SIX", "PI")
    fields = []
    for name in names:
        check_structure(getattr(a, name), getattr(b, name), name, fields)
    assert memory.c_void_p(-1).value == ctypes.c_void_p(-1).value
    rows[role] = {"structures": list(names), "fields": fields, "fields_checked": len(fields)}

result = {"schema": "r56-hl-direct-layout-component/1", "state": "PASS_SCOPED_COMPONENT",
          "roles": rows, "formal_native_starts": 0,
          "scope_limit": "structure sizes and field offsets on this Win64/Python runtime; no process launch or full ABI proof"}
with (HERE / "layout_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "fields": {k: v["fields_checked"] for k, v in rows.items()}}))
