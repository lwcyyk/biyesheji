"""Observe a split write through one real anonymous pipe and V10 helper."""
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
source = (here / "targeted_validator.py").read_bytes()
assert _sha2.sha256(source).hexdigest() == build["sources"]["targeted_validator.py"]["sha256"]
loader_path = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V9\direct_loader.py")
assert _sha2.sha256(loader_path.read_bytes()).hexdigest() == "c1d80ecea676a6ab17755a8016e25a9d69660707dc5c9cef0bd746362909f6b2"
spec = importlib.util.spec_from_file_location("_r56_split_pipe_loader", loader_path)
loader = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = loader
spec.loader.exec_module(loader)
v9_target, _ = loader.prepare("L")
target = types.ModuleType("_r56_split_pipe_v10")
target.__file__ = str(here / "targeted_validator.py")
sys.modules[target.__name__] = target
exec(compile(source, target.__file__, "exec"), target.__dict__)
target._DIRECT_COMPONENTS = v9_target._DIRECT_COMPONENTS
target.runtime()

class Budget:
    def __init__(self):
        self.used = {"io": 0, "win32": 0}
        self.limits = {"io": 10000, "win32": 10000, "handles": 16}
        self.read_deadline = self.hard_deadline = time.monotonic() + 15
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
reader, writer = _winapi.CreatePipe(None, 0)
event, observed, writer_result = threading.Event(), [], {}
first_write = _winapi.WriteFile(writer, b"ab", False)
assert first_write == (2, 0)
original_call = native.call

def observed_call(name, *args, **kwargs):
    result = original_call(name, *args, **kwargs)
    if name == "ReadFile":
        observed.append({"requested": int(args[2]), "ok": bool(result[0]), "error": int(result[1])})
        event.set()
    return result

native.call = observed_call

def write_tail():
    try:
        writer_result["first_read_returned_before_tail"] = event.wait(0.3)
        writer_result["write"] = list(_winapi.WriteFile(writer, b"cd", False))
    except BaseException as error:
        writer_result["error"] = type(error).__name__ + ":" + str(error)
    finally:
        _winapi.CloseHandle(writer)
        writer_result["closed"] = True

thread = threading.Thread(target=write_tail)
thread.start()
before = target.PRE_IO["read_bytes"]
try:
    data = target.bootstrap_read_exact(native, reader, 4)
finally:
    event.set()
    thread.join(timeout=5)
    _winapi.CloseHandle(reader)
assert not thread.is_alive() and writer_result.get("write") == [2, 0] and writer_result.get("closed")
assert data == b"abcd" and observed and all(row["ok"] for row in observed)
charged = target.PRE_IO["read_bytes"] - before
assert charged == sum(row["requested"] for row in observed) and not native.pending_api and not native.handles
result = {"schema": "r56-w-bootstrap-split-real-pipe/1", "state": "PASS_SCOPED_COMPONENT",
          "data_sha256": _sha2.sha256(data).hexdigest(), "observed_reads": observed,
          "read_request_charge": charged, "writer": writer_result, "reader_close_returned": True,
          "fixture_budget": dict(budget.used), "formal_native_starts": 0, "failed_w_workload_rerun": False,
          "scope_limit": "one split-write anonymous pipe, artificial timing and fake limits; actual W bootstrap fragmentation remains unproved"}
with (here / "fragment_real_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "reads": observed, "charged": charged}))
