"""Observe V10 framed reads leaving a trailing byte in a real anonymous pipe."""
import _sha2
import ast
import importlib.util
import json
from pathlib import Path
import sys
import time
import types

here = Path(__file__).resolve().parent
prior = here.parent / "R56_W_BOOTSTRAP_READ_COUNTER_V2"
build = json.loads((prior / "build_actual.json").read_text(encoding="utf-8"))
raw = (prior / "targeted_validator.py").read_bytes()
assert _sha2.sha256(raw).hexdigest() == build["sources"]["targeted_validator.py"]["sha256"]
tree = ast.parse(raw)
fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "read_bootstrap")
body_read = next(i for i, n in enumerate(fn.body) if isinstance(n, ast.Assign) and
                 any(isinstance(t, ast.Name) and t.id == "raw" for t in n.targets))
packet = next(i for i, n in enumerate(fn.body) if isinstance(n, ast.Assign) and
              any(isinstance(t, ast.Name) and t.id == "packet" for t in n.targets))
assert packet == body_read + 2 and "BOOTSTRAP_BODY_INCOMPLETE" in ast.unparse(fn.body[body_read + 1])
loader_path = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V9\direct_loader.py")
assert _sha2.sha256(loader_path.read_bytes()).hexdigest() == "c1d80ecea676a6ab17755a8016e25a9d69660707dc5c9cef0bd746362909f6b2"
spec = importlib.util.spec_from_file_location("_r56_eof_counterexample_loader", loader_path)
loader = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = loader
spec.loader.exec_module(loader)
base, _ = loader.prepare("L")
target = types.ModuleType("_r56_v10_eof_counterexample")
target.__file__ = str(prior / "targeted_validator.py")
sys.modules[target.__name__] = target
exec(compile(raw, target.__file__, "exec"), target.__dict__)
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
reader, writer = native.pipe(4096)
body = b'{"ok":true}'
wire = len(body).to_bytes(4, "little") + body + b"!"
written = target.ctypes.c_uint32()
native.good("WriteFile", writer, wire, len(wire), target.ctypes.byref(written), None)
assert written.value == len(wire)
native.close(writer)
before = target.PRE_IO["read_bytes"]
prefix = target.bootstrap_read_exact(native, reader, 4)
received = target.bootstrap_read_exact(native, reader, int.from_bytes(prefix, "little"))
assert received == body and json.loads(received) == {"ok": True}
framed_charge = target.PRE_IO["read_bytes"] - before
extra, count = target.ctypes.create_string_buffer(1), target.ctypes.c_uint32()
ok, error = native.call("ReadFile", reader, extra, 1, target.ctypes.byref(count), None)
assert ok and count.value == 1 and extra.raw[:1] == b"!"
native.close(reader)
assert not native.handles and not native.pending_api and not native.native_return_slots
result = {"schema": "r56-v10-bootstrap-trailing-byte-counterexample/1", "state": "COUNTEREXAMPLE_CONFIRMED",
          "body_bytes": len(body), "wire_bytes": len(wire), "framed_read_charge": framed_charge,
          "body_parsed": True, "diagnostic_trailing_byte_hex": extra.raw[:1].hex(),
          "diagnostic_read_return": bool(ok), "diagnostic_read_error": error,
          "source_parses_immediately_after_body": True, "handles_after": len(native.handles),
          "formal_native_starts": 0, "failed_w_workload_rerun": False,
          "scope_limit": "actual V10 framed helper and real ordinary pipe; diagnostic read is outside V10 workflow and full W admission was not executed"}
with (here / "counterexample_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "body_bytes": len(body), "extra": "21"}))
