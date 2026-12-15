"""Exercise V11 EOF handling on real anonymous pipes and synthetic errors."""
import _sha2
import _winapi
import importlib.util
import json
from pathlib import Path
import sys
import threading
import time
import types

here = Path(__file__).resolve().parent
build = json.loads((here / "build_actual.json").read_text(encoding="utf-8"))
raw = (here / "targeted_validator.py").read_bytes()
assert _sha2.sha256(raw).hexdigest() == build["sources"]["targeted_validator.py"]["sha256"]
loader_path = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V9\direct_loader.py")
assert _sha2.sha256(loader_path.read_bytes()).hexdigest() == "c1d80ecea676a6ab17755a8016e25a9d69660707dc5c9cef0bd746362909f6b2"
spec = importlib.util.spec_from_file_location("_r56_eof_v11_fixture_loader", loader_path)
loader = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = loader
spec.loader.exec_module(loader)
base, _ = loader.prepare("L")
target = types.ModuleType("_r56_v11_eof_pipe_fixture")
target.__file__ = str(here / "targeted_validator.py")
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
cases = []
body = b'{"ok":true}'
for label, trailer, valid in (("complete_then_eof", b"", True), ("trailing_byte", b"!", False)):
    reader, writer = native.pipe(4096)
    wire = len(body).to_bytes(4, "little") + body + trailer
    written = target.ctypes.c_uint32()
    native.good("WriteFile", writer, wire, len(wire), target.ctypes.byref(written), None)
    assert written.value == len(wire)
    native.close(writer)
    before = target.PRE_IO["read_bytes"]
    try:
        prefix = target.bootstrap_read_exact(native, reader, 4)
        frame = target.bootstrap_read_exact(native, reader, int.from_bytes(prefix, "little"))
        assert frame == body
        try:
            target.bootstrap_require_eof(native, reader)
        except target.AdmissionError as error:
            assert not valid and str(error) == "BOOTSTRAP_EOF_UNCONFIRMED"
            state = "REFUSED"
        else:
            assert valid
            state = "EOF_OBSERVED"
    finally:
        native.close(reader)
    charge = target.PRE_IO["read_bytes"] - before
    assert charge == len(body) + 5
    cases.append({"case": label, "state": state, "frame_bytes": len(body) + 4,
                  "extra_bytes": len(trailer), "read_request_charge": charge})

reader, writer = _winapi.CreatePipe(None, 0)
assert _winapi.WriteFile(writer, b"x", False) == (1, 0)
assert target.bootstrap_read_exact(native, reader, 1) == b"x"
started, observed = threading.Event(), {}
def wait_eof():
    started.set()
    try:
        target.bootstrap_require_eof(native, reader)
        observed["state"] = "EOF_OBSERVED"
    except BaseException as error:
        observed["state"] = type(error).__name__ + ":" + str(error)
thread = threading.Thread(target=wait_eof)
thread.start()
assert started.wait(2)
thread.join(timeout=0.15)
blocked_before_close = thread.is_alive()
_winapi.CloseHandle(writer)
thread.join(timeout=5)
_winapi.CloseHandle(reader)
assert blocked_before_close and not thread.is_alive() and observed.get("state") == "EOF_OBSERVED"
cases.append({"case": "writer_held_open", "state": "WAITED_THEN_EOF", "waited_before_writer_close": True})

class FakeNative:
    def __init__(self, ok, error, count=0, raises=False):
        self.ok, self.error, self.count, self.raises, self.calls = ok, error, count, raises, 0
    def call(self, name, handle, buffer, requested, returned, overlap):
        self.calls += 1
        if self.raises:
            raise RuntimeError("SYNTHETIC_NATIVE_UNKNOWN")
        returned[:] = self.count.to_bytes(4, "little")
        return self.ok, self.error

fake_cases = []
for label, ok, error, count, raises, valid in (("broken_pipe", False, 109, 0, False, True),
    ("success_zero", True, 0, 0, False, False), ("unexpected_error", False, 5, 0, False, False),
    ("broken_pipe_nonzero", False, 109, 1, False, False), ("native_unknown", False, 0, 0, True, False)):
    fake = FakeNative(ok, error, count, raises)
    before = target.PRE_IO["read_bytes"]
    try:
        target.bootstrap_require_eof(fake, 123)
    except Exception as exc:
        assert not valid and str(exc) in ("BOOTSTRAP_EOF_UNCONFIRMED", "SYNTHETIC_NATIVE_UNKNOWN")
        state = "REFUSED_OR_UNKNOWN"
    else:
        assert valid
        state = "EOF_OBSERVED"
    assert fake.calls == 1 and target.PRE_IO["read_bytes"] - before == 1
    fake_cases.append({"case": label, "state": state, "native_calls": fake.calls, "read_request_charge": 1})
target.PRE_IO["read_bytes"] = 33554432
fake = FakeNative(False, 109)
try:
    target.bootstrap_require_eof(fake, 123)
    raise AssertionError("budget gate accepted")
except target.AdmissionError as error:
    assert str(error) == "BOOTSTRAP_EOF_READ_GUARD" and fake.calls == 0
assert not native.handles and not native.pending_api and not native.native_return_slots and not native.ownership_unknown
assert "ctypes" not in sys.modules
record = {"schema": "r56-w-bootstrap-eof-real-pipe/1", "state": "PASS_SCOPED_COMPONENT",
          "real_cases": cases, "fake_cases": fake_cases, "budget_refused_before_call": True,
          "fixture_budget": dict(budget.used), "handles_after": len(native.handles),
          "pending_after": len(native.pending_api), "ctypes_loaded": False, "formal_native_starts": 0,
          "failed_w_workload_rerun": False,
          "scope_limit": "ordinary local pipes and fake error returns; no real W Job, external deadline or complete cost proof"}
print(json.dumps(record, ensure_ascii=True), flush=True)
