"""Non-formal H/L direct-native pipe and retained-return controls."""
import hashlib
import json
import os
from pathlib import Path
import sys
import time
import types

HERE = Path(__file__).resolve().parent
BASE = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_ROOT_SOURCE_V3")
ABI = HERE.parent / "R56_ABI_CREATEFILE_SDDL_COMPONENT_V1" / "build" / "g2_platform_abi.cp312-win_amd64.pyd"
expected = {"trusted_h.py": "46c5abc1d87bbeb897619d65077b6f4c421bef187c9c72202c465f172811dece",
            "targeted_validator.py": "49362c149d65b9c2179baa585b2af761b9c11e8e1791e99444eefd0acc5e0faf"}
assert hashlib.sha256(ABI.read_bytes()).hexdigest() == "d104522ffdd262ef27bbeb5fdf5d2374ae1ebe5e836256c80862cf9c23ec8ef0"
sys.path[:0] = [str(HERE), str(ABI.parent)]
import g2_platform_abi as abi
from r56_native_direct import install


def load(name, alias):
    path = BASE / name
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == expected[name]
    module = types.ModuleType(alias)
    module.__file__ = str(path)
    sys.modules[alias] = module
    exec(compile(raw, str(path), "exec"), module.__dict__)
    module.os, module.time, module.Path = os, time, Path
    module.IO_STATE = {"read_bytes": 0, "budget": None}
    module.PRE_IO = {"read_bytes": 0}
    return module


class Budget:
    def __init__(self):
        self.used = {"win32": 0, "read_bytes": 0, "pipe_hint": 0}
        self.limits = {"win32": 1024, "handles": 16, "raw_stream_bytes": 65536}
        self.hard_deadline = self.read_deadline = time.monotonic() + 30

    def admit(self):
        assert time.monotonic() < self.hard_deadline

    def take(self, name, amount=1):
        self.used[name] = self.used.get(name, 0) + amount


class FailAfterPipe:
    API_NAMES, Frame, address = abi.API_NAMES, abi.Frame, staticmethod(abi.address)

    @staticmethod
    def invoke(frame, opcode, args):
        abi.invoke(frame, opcode, args)
        if opcode == 3:
            raise MemoryError("SYNTHETIC_PIPE_RETURN_LOST")


rows = []
for role, filename in (("H", "trusted_h.py"), ("L", "targeted_validator.py")):
    module = load(filename, "_r56_native_" + role)
    memory = install(module, abi, role)
    budget = Budget()
    native = module.Native(budget, {"_capacity": {"successor_native_cleanup_reserve": 128}})
    if role == "H":
        module.IO_STATE["budget"] = budget
    current = native.good("GetCurrentProcess")
    assert native.good("GetProcessId", current) == os.getpid()
    reader, writer = native.pipe(4096)
    written = memory.c_uint32()
    native.good("WriteFile", writer, b"fixed7!", 7, memory.byref(written), None)
    assert written.value == 7
    target = bytearray()
    assert native.drain(reader, target) and target == b"fixed7!"
    native.close(writer)
    assert native.drain(reader, target) is False and native.stream_eof[reader]
    native.close(reader)
    assert not native.handles and not native.native_return_slots and not native.pending_api
    assert not native.ownership_unknown
    if role == "H":
        assert budget.used["clocks"] == budget.used["win32"]

    fault_module = load(filename, "_r56_native_fault_" + role)
    install(fault_module, FailAfterPipe, role)
    faulty = fault_module.Native(Budget(), {"_capacity": {"successor_native_cleanup_reserve": 128}})
    if role == "H":
        fault_module.IO_STATE["budget"] = faulty.budget
    try:
        faulty.pipe(4096)
        raise AssertionError("missing injected exception")
    except MemoryError as error:
        assert str(error) == "SYNTHETIC_PIPE_RETURN_LOST"
    assert faulty.ownership_unknown and len(faulty.native_return_slots) == 1
    recovered = faulty.recover_returned_slots()
    assert len(recovered) == 1 and recovered[0]["state"] == "ADOPTED"
    assert len(faulty.handles) == 2 and faulty.ownership_unknown
    assert faulty.recover_returned_slots() == []
    for handle in tuple(faulty.handles):
        faulty.close(handle)
    assert not faulty.handles and not faulty.native_return_slots and faulty.ownership_unknown
    rows.append({"role": role, "pid_query": "PASS", "roundtrip": "PASS", "eof": True,
                 "normal_used": budget.used, "normal_handles_remaining": len(native.handles),
                 "normal_return_slots_remaining": len(native.native_return_slots),
                 "injected_original": "UNKNOWN", "recovered_handles": len(recovered[0]["handles"]),
                 "fault_handles_remaining": len(faulty.handles),
                 "fault_pending_api": len(faulty.pending_api), "automatic_retry": False})

result = {"state": "PASS_SCOPED_COMPONENT", "rows": rows, "ctypes_loaded": "ctypes" in sys.modules,
          "formal_native_starts": 0,
          "scope_limit": "one synthetic process, pipe operations and mock budgets; no Jobs, children or formal qualification"}
assert not result["ctypes_loaded"]
print(json.dumps(result), flush=True)
