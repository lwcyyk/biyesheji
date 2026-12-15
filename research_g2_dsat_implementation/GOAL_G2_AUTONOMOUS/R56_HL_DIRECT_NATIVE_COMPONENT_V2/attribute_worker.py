"""Exercise H's fixed handle-list attributes without creating a process."""
import hashlib
import json
import os
from pathlib import Path
import sys
import time
import types

HERE = Path(__file__).resolve().parent
SOURCE = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_ROOT_SOURCE_V3\trusted_h.py")
ABI = HERE.parent / "R56_ABI_CREATEFILE_SDDL_COMPONENT_V1" / "build" / "g2_platform_abi.cp312-win_amd64.pyd"
assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == "46c5abc1d87bbeb897619d65077b6f4c421bef187c9c72202c465f172811dece"
assert hashlib.sha256(ABI.read_bytes()).hexdigest() == "d104522ffdd262ef27bbeb5fdf5d2374ae1ebe5e836256c80862cf9c23ec8ef0"
sys.path[:0] = [str(HERE), str(ABI.parent)]
import g2_platform_abi as abi
from r56_native_direct import install

module = types.ModuleType("_r56_attribute_host")
module.__file__ = str(SOURCE)
sys.modules[module.__name__] = module
exec(compile(SOURCE.read_bytes(), str(SOURCE), "exec"), module.__dict__)
module.os, module.time = os, time
module.IO_STATE = {"read_bytes": 0, "budget": None}


class Budget:
    def __init__(self):
        self.used = {"win32": 0, "read_bytes": 0, "pipe_hint": 0}
        self.limits = {"win32": 1024, "handles": 16, "raw_stream_bytes": 65536}
        self.hard_deadline = self.read_deadline = time.monotonic() + 30

    def admit(self):
        assert time.monotonic() < self.hard_deadline

    def take(self, name, amount=1):
        self.used[name] = self.used.get(name, 0) + amount


memory = install(module, abi, "H")
budget = Budget()
native = module.Native(budget, {"_capacity": {"successor_native_cleanup_reserve": 128}})
module.IO_STATE["budget"] = budget
reader = writer = None
initialized = False
try:
    reader, writer = native.pipe(4096, child_read=True)
    size = memory.c_size_t()
    ok, error = native.call("InitializeProcThreadAttributeList", None, 1, 0, memory.byref(size))
    assert not ok and error == 122 and 0 < size.value <= 65536
    storage = memory.create_string_buffer(size.value)
    native.good("InitializeProcThreadAttributeList", storage, 1, 0, memory.byref(size))
    initialized = True
    inherited = (memory.c_void_p * 1)(reader)
    native.good("UpdateProcThreadAttribute", storage, 0, 0x20002, inherited,
                memory.sizeof(inherited), None, None)
    startup = native.SIX()
    startup.base.cb, startup.base.flags = memory.sizeof(startup), 0x100
    startup.base.stdin, startup.base.stdout, startup.base.stderr = reader, writer, writer
    startup.attributes = memory.cast(storage, memory.c_void_p)
    raw = startup.raw
    assert int.from_bytes(raw[:4], "little") == 112 and int.from_bytes(raw[60:64], "little") == 0x100
    assert int.from_bytes(raw[104:112], "little") == abi.address(storage.view())
    assert int.from_bytes(raw[80:88], "little") == reader
finally:
    if initialized:
        native.call("DeleteProcThreadAttributeList", storage, cleanup=True)
    for value in (reader, writer):
        if value in native.handles:
            native.close(value)
assert not native.handles and not native.native_return_slots and not native.ownership_unknown
assert budget.used["clocks"] == budget.used["win32"]
result = {"state": "PASS_SCOPED_COMPONENT", "probe_required_bytes": size.value,
          "startup_bytes": len(raw), "attribute_pointer_matches": True,
          "attribute_list_deleted": True, "handles_remaining": len(native.handles),
          "pending_slots": len(native.native_return_slots), "budget": budget.used,
          "ctypes_loaded": "ctypes" in sys.modules, "processes_created": 0,
          "formal_native_starts": 0}
assert not result["ctypes_loaded"]
print(json.dumps(result), flush=True)
