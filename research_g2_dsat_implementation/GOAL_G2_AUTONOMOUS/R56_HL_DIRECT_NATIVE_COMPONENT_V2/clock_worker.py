"""Check direct H calls against the actual frozen HostBudget clock tariff."""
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

module = types.ModuleType("_r56_clock_host")
module.__file__ = str(SOURCE)
sys.modules[module.__name__] = module
exec(compile(SOURCE.read_bytes(), str(SOURCE), "exec"), module.__dict__)
module.os, module.time = os, time
module.IO_STATE = {"calls": 0, "read_bytes": 0, "clock_queries": 0, "budget": None}
install(module, abi, "H")
limits = {name: 10000 for name in ("io", "read_bytes", "win32", "clocks", "control", "payload", "directories", "pipe_hint")}
limits["handles"] = 16
master = {"host_limits": limits, "_ticket": {"outer_start_monotonic": time.monotonic()}}
budget = module.HostBudget(master)
module.IO_STATE["budget"] = budget
native = module.Native(budget, {"_capacity": {"successor_native_cleanup_reserve": 128}})
pseudo = native.good("GetCurrentProcess")
after_work = dict(budget.used)
assert after_work["win32"] == 1 and after_work["clocks"] == 2
pid = native.good("GetProcessId", pseudo, cleanup=True)
after_tail = dict(budget.used)
assert pid == os.getpid() and after_tail["win32"] == 2 and after_tail["clocks"] == 3

module.IO_STATE = {"calls": 0, "read_bytes": 0, "clock_queries": 0, "budget": None}
limited = dict(limits)
limited["clocks"] = 0
limited_budget = module.HostBudget({"host_limits": limited, "_ticket": {"outer_start_monotonic": time.monotonic()}})
module.IO_STATE["budget"] = limited_budget
blocked = module.Native(limited_budget, {"_capacity": {"successor_native_cleanup_reserve": 128}})
try:
    blocked.good("GetCurrentProcess")
    raise AssertionError("clock limit accepted")
except module.AdmissionError as error:
    assert str(error) == "RESOURCE_BUDGET_EXCEEDED"
assert limited_budget.used["win32"] == 0 and not blocked.native_return_slots
result = {"state": "PASS_SCOPED_COMPONENT", "after_work": after_work, "after_cleanup": after_tail,
          "work_clock_queries": 2, "cleanup_clock_queries": 1,
          "zero_clock_limit_refused_before_native": True,
          "zero_clock_limit_used": limited_budget.used, "ctypes_loaded": "ctypes" in sys.modules,
          "formal_native_starts": 0}
assert not result["ctypes_loaded"]
print(json.dumps(result), flush=True)
