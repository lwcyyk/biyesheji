"""Exercise the actual loader candidate on a separately staged fixture."""
import importlib.util
import json
import os
from pathlib import Path
import sys
import time
import types

here = Path(__file__).resolve().parent
role, fixture = sys.argv[1], Path(sys.argv[2])
assert role in ("ROOT", "H", "L", "W") and fixture == here / "fixture"
spec = importlib.util.spec_from_file_location("_r56_loader_fixture", here / "direct_loader.py")
loader = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = loader
spec.loader.exec_module(loader)
loader._ROOT = str(fixture)

try:
    loader.main(["--r56-role", role])
    raise AssertionError("default gate accepted")
except RuntimeError as error:
    assert str(error) == "QUALIFIED_LOADER_UNAVAILABLE"

guard_path = fixture / "driver_import_guard.py"
probe = os.open(guard_path, os.O_WRONLY | os.O_BINARY)
os.close(probe)
scratch = {"io": 0, "win32": 0, "read_bytes": 0}
fd, raw, path = loader._read_open("driver_guard", scratch)
try:
    try:
        probe = os.open(guard_path, os.O_WRONLY | os.O_BINARY)
        os.close(probe)
        raise AssertionError("write open unexpectedly succeeded while pin held")
    except PermissionError:
        pass
finally:
    os.close(fd)
probe = os.open(guard_path, os.O_WRONLY | os.O_BINARY)
os.close(probe)

original_specs = loader._SPECS
loader._SPECS = dict(original_specs)
leaf, size, digest = original_specs["driver_guard"]
loader._SPECS["driver_guard"] = (leaf, size, "0" * 64)
try:
    loader._read_open("driver_guard", {"io": 0, "win32": 0, "read_bytes": 0})
    raise AssertionError("digest mismatch accepted")
except RuntimeError as error:
    assert str(error) == "LOADER_SOURCE_DIGEST_MISMATCH"
loader._SPECS = original_specs
probe = os.open(guard_path, os.O_WRONLY | os.O_BINARY)
os.close(probe)

target, charge = loader.prepare(role)
assert charge["io"] == charge["win32"] == 65
assert target._DIRECT_COMPONENTS["loader_charge"] == charge
target.runtime()
if role == "H":
    assert target.IO_STATE["calls"] == charge["io"]
    assert target.IO_STATE["read_bytes"] == charge["read_bytes"]
    assert target.IO_STATE["bootstrap_native_calls"] == charge["win32"]
    limits = {name: 100000 for name in ("io", "win32", "clocks", "control", "directories", "pipe_hint")}
    limits.update(read_bytes=33554432, payload=2097152)
    host = target.HostBudget({"host_limits": limits, "_ticket": {"outer_start_monotonic": time.monotonic()}})
    assert host.used["io"] == charge["io"] and host.used["read_bytes"] == charge["read_bytes"]
    assert host.used["win32"] == charge["win32"]
elif role in ("L", "W"):
    assert target.PRE_IO["calls"] == charge["io"]
    assert target.PRE_IO["read_bytes"] == charge["read_bytes"]
    assert target.PRE_IO["loader_native_calls"] == charge["win32"]
    rows = [{"approved_maximum": {"deterministic_fault_raises": 37, "synthetic_callback_invocations": 66,
             "trace_callbacks": 20480, "persisted_milestones": 1280}}, {}, {}, {"approved_maximum": {"new_directories": 22}}]
    policy = {"resources": rows, "_capacity": {"allocations": {"fixture": {"io": 10000, "win32": 4096, "payload": 2097152}}},
              "_host": {"start_monotonic": time.monotonic(), "deadline_monotonic": time.monotonic() + 30}}
    budget = target.Budget(policy, "fixture")
    assert budget.used["io"] == charge["io"] and budget.used["win32"] == charge["win32"]

class StopBeforeAdmission(Exception):
    pass

class ParserStop:
    def __init__(self, *args, **kwargs):
        pass
    def add_argument(self, *args, **kwargs):
        return None
    def add_mutually_exclusive_group(self, **kwargs):
        return self
    def parse_args(self, argv):
        assert argv == forwarded
        raise StopBeforeAdmission("FIXTURE_ONLY_BEFORE_ADMISSION")

forwarded = {"ROOT": ["--manifest", "fixture", "--manifest-sha256", "0" * 64],
             "H": ["--master-policy", "fixture", "--root-ticket", "fixture", "--root-digest-stdin"],
             "L": ["--mode", "launcher", "--policy", "fixture", "--selector", "R52-14x20"],
             "W": ["--mode", "worker", "--policy", "fixture", "--selector", "R52-14x20", "--bootstrap-handle", "42"]}[role]
original_runtime = target.runtime
def runtime_and_stop():
    original_runtime()
    if role == "ROOT":
        target.argparse = types.SimpleNamespace(ArgumentParser=ParserStop)
target.runtime = runtime_and_stop
if role != "ROOT":
    target.parser = ParserStop
try:
    target.main(forwarded)
    raise AssertionError("fixture reached admission")
except StopBeforeAdmission as error:
    assert str(error) == "FIXTURE_ONLY_BEFORE_ADMISSION"
assert "ctypes" not in sys.modules
print(json.dumps({"state": "PASS_SCOPED_COMPONENT", "role": role, "charge": charge,
                  "default_closed": True, "concurrent_write_open_refused": True,
                  "write_open_after_close": True, "digest_mismatch_refused": True,
                  "binding_reached_parser": True, "admission_called": False,
                  "ctypes_loaded": False, "formal_native_starts": 0}, ensure_ascii=True), flush=True)
