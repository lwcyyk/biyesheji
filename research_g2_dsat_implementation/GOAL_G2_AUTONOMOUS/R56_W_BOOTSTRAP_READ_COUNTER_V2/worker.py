"""Exercise V10's helper on real anonymous Windows pipes, without a Job."""
import _sha2
import importlib.util
import json
from pathlib import Path
import sys
import time
import types

here = Path(__file__).resolve().parent
candidate = here / "targeted_validator.py"
build = json.loads((here / "build_actual.json").read_text(encoding="utf-8"))
raw = candidate.read_bytes()
assert _sha2.sha256(raw).hexdigest() == build["sources"]["targeted_validator.py"]["sha256"]
loader_path = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V9\direct_loader.py")
loader_raw = loader_path.read_bytes()
assert _sha2.sha256(loader_raw).hexdigest() == "c1d80ecea676a6ab17755a8016e25a9d69660707dc5c9cef0bd746362909f6b2"
spec = importlib.util.spec_from_file_location("_r56_v9_for_bootstrap_fixture", loader_path)
loader = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = loader
spec.loader.exec_module(loader)
_, components_charge = loader.prepare("L")
v9_target = sys.modules["_r56_target_L"]
target = types.ModuleType("_r56_v10_bootstrap_pipe_fixture")
target.__file__ = str(candidate)
sys.modules[target.__name__] = target
exec(compile(raw, str(candidate), "exec"), target.__dict__)
target._DIRECT_COMPONENTS = v9_target._DIRECT_COMPONENTS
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
cases = []

def pipe_case(label, data, requests, expected_parts, expected_read_charge):
    reader, writer = native.pipe(4096)
    count = target.ctypes.c_uint32()
    if data:
        native.good("WriteFile", writer, data, len(data), target.ctypes.byref(count), None)
        assert count.value == len(data)
    native.close(writer)
    before = target.PRE_IO["read_bytes"]
    calls_before, io_before = budget.used["win32"], budget.used["io"]
    try:
        parts = [target.bootstrap_read_exact(native, reader, size) for size in requests]
        assert parts == expected_parts
    finally:
        native.close(reader)
    charged = target.PRE_IO["read_bytes"] - before
    assert charged == expected_read_charge
    cases.append({"case": label, "input_bytes": len(data), "request_sizes": requests,
                  "returned_lengths": [len(x) for x in parts], "read_request_charge": charged,
                  "native_calls_including_reader_close": budget.used["win32"] - calls_before,
                  "explicit_io_calls": budget.used["io"] - io_before})

body = b"abcdefghij"
pipe_case("complete_prefix_and_body", len(body).to_bytes(4, "little") + body, [4, len(body)],
          [len(body).to_bytes(4, "little"), body], 14)
pipe_case("short_prefix_then_broken_pipe", b"ab", [4], [b"ab"], 6)
pipe_case("empty_broken_pipe", b"", [4], [b""], 4)

before = target.PRE_IO["read_bytes"]
try:
    target.bootstrap_read_exact(native, 0, 4093)
    raise AssertionError("oversize accepted")
except target.AdmissionError as error:
    assert str(error) == "BOOTSTRAP_READ_SIZE"
assert target.PRE_IO["read_bytes"] == before
target.PRE_IO["read_bytes"] = 33554431
calls_before = budget.used["win32"]
try:
    target.bootstrap_read_exact(native, 0, 2)
    raise AssertionError("over-budget accepted")
except target.AdmissionError as error:
    assert str(error) == "BOOTSTRAP_READ_GUARD"
assert target.PRE_IO["read_bytes"] == 33554431 and budget.used["win32"] == calls_before
target.PRE_IO["read_bytes"] = before
assert not native.handles and not native.pending_api and not native.pending_args
assert not native.native_return_slots and not native.ownership_unknown
assert "ctypes" not in sys.modules
record = {"schema": "r56-w-bootstrap-real-pipe-component/1", "state": "PASS_SCOPED_COMPONENT",
          "cases": cases, "oversize_refused_before_call": True, "budget_exhaustion_refused_before_call": True,
          "native_calls": dict(native.calls), "fixture_budget": dict(budget.used),
          "loader_charge_from_v9_fixture": components_charge, "handles_after": len(native.handles),
          "pending_after": len(native.pending_api), "ctypes_loaded": False, "formal_native_starts": 0,
          "failed_w_workload_rerun": False,
          "scope_limit": "ordinary real anonymous pipes with V10 helper and fake limits; no W job, real bootstrap authority, formal execution or full failure accounting"}
print(json.dumps(record, ensure_ascii=True), flush=True)
