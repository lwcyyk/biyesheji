"""Read one synthetic inherited frame using V11 helpers; no W workload."""
import _sha2
import importlib.util
import json
import msvcrt
import os
from pathlib import Path
import sys
import time
import types

here = Path(__file__).resolve().parent
candidate = here.parent / "R56_W_BOOTSTRAP_EOF_V2" / "targeted_validator.py"
raw = candidate.read_bytes()
assert _sha2.sha256(raw).hexdigest() == "59c02e2871bea6ec806bd30219e2ef772916a8818dc8666e89b606832084f61f"
loader_path = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V9\direct_loader.py")
assert _sha2.sha256(loader_path.read_bytes()).hexdigest() == "c1d80ecea676a6ab17755a8016e25a9d69660707dc5c9cef0bd746362909f6b2"
spec = importlib.util.spec_from_file_location("_r56_cross_process_loader", loader_path)
loader = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = loader
spec.loader.exec_module(loader)
base, _ = loader.prepare("L")
target = types.ModuleType("_r56_v11_cross_process_fixture")
target.__file__ = str(candidate)
sys.modules[target.__name__] = target
exec(compile(raw, str(candidate), "exec"), target.__dict__)
target._DIRECT_COMPONENTS = base._DIRECT_COMPONENTS
target.runtime()

class Budget:
    def __init__(self):
        self.used = {"io": 0, "win32": 0}
        self.limits = {"io": 10000, "win32": 10000, "handles": 16}
        self.read_deadline = self.hard_deadline = time.monotonic() + 30
    def admit(self):
        assert time.monotonic() < self.hard_deadline
    def io_admit(self, operation):
        self.admit()
    def take(self, name, amount=1):
        self.used[name] += amount
        assert self.used[name] <= self.limits[name]

budget = Budget()
target.ACTIVE_BUDGET = budget
native = target.Native(budget, {"_capacity": {"successor_native_cleanup_reserve": 128}})
assert len(sys.argv) == 2
handle = int(sys.argv[1])
assert handle > 0 and msvcrt.get_osfhandle(sys.stdin.fileno()) == handle
assert native.good("GetFileType", handle) == 3
before = target.PRE_IO["read_bytes"]
prefix = target.bootstrap_read_exact(native, handle, 4)
assert len(prefix) == 4
length = int.from_bytes(prefix, "little")
assert 0 < length <= 4092
body = target.bootstrap_read_exact(native, handle, length)
assert len(body) == length
target.bootstrap_require_eof(native, handle)
packet = json.loads(body)
assert packet["child_pid"] == os.getpid() and packet["parent"]["pid"] == os.getppid()
assert packet["policy_sha256"] == "a" * 64 and packet["nonce"] == bytes(range(32)).hex()
identity = native.identity(native.good("GetCurrentProcess"))
assert identity["pid"] == os.getpid()
charge = target.PRE_IO["read_bytes"] - before
assert charge >= len(body) + 5
target.io_call("bootstrap.close", sys.stdin.close)
assert sys.stdin.closed and not native.pending_api and not native.native_return_slots and not native.ownership_unknown
assert "ctypes" not in sys.modules
result = {"schema": "r56-v11-inherited-frame-child/1", "state": "PASS_SCOPED_COMPONENT",
          "identity": identity, "parent": packet["parent"], "inherited_handle": handle,
          "frame_body_bytes": len(body), "frame_sha256": _sha2.sha256(body).hexdigest(),
          "read_request_charge": charge, "native_calls": dict(native.calls), "stdin_closed": True,
          "budget": dict(budget.used), "formal_native_starts": 0, "failed_w_workload_rerun": False,
          "scope_limit": "synthetic inherited pipe and V11 helpers only; no W admission, Job or workload"}
print(json.dumps(result, ensure_ascii=True), flush=True)
