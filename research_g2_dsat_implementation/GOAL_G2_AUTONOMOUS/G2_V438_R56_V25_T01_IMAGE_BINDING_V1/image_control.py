"""One physical T01 ABI image-verification component; no worker or suite launch."""
import _sha2
import ast
import importlib.util
import json
import os
from pathlib import Path
import sys
import time
import traceback
import types

HOME = Path(__file__).resolve().parent
UNIT = HOME / "fixture"
STAGE = json.loads((HOME / "stage.json").read_bytes())
ABI = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V20\g2_platform_abi.cp312-win_amd64.pyd")
PYTHON = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V2\python.exe")
SLOT = HOME / "image_control.slot.json"
ACTUAL = HOME / "image_control.actual.json"
SHA = lambda raw: _sha2.sha256(raw).hexdigest()

def write(path, value):
    raw = (json.dumps(value, ensure_ascii=True, indent=2) + "\n").encode()
    with path.open("xb", buffering=0) as out:
        assert out.write(raw) == len(raw)
        os.fsync(out.fileno())

def require(test, code):
    if not test:
        raise RuntimeError(code)

def read(leaf):
    pin, = [item for item in STAGE["files"] if item["name"] == leaf]
    raw = (UNIT / leaf).read_bytes()
    assert SHA(raw) == pin["sha256"] and len(raw) == pin["bytes"]
    return raw

def module(name, leaf):
    target = types.ModuleType(name)
    target.__file__ = str(UNIT / leaf)
    sys.modules[name] = target
    exec(compile(read(leaf), target.__file__, "exec"), target.__dict__)
    return target

class ControlBudget:
    def __init__(self):
        self.used, self.limits = {"win32": 0}, {"win32": 256, "handles": 16}
        self.hard_deadline = time.monotonic() + 10
    def admit(self):
        require(time.monotonic() < self.hard_deadline, "CONTROL_TIMEOUT")
    def take(self, key, amount):
        self.used[key] += amount
        require(self.used[key] <= self.limits[key], "CONTROL_NATIVE_CALL_BUDGET")

def run():
    assert Path(sys.executable) == PYTHON and sys.flags.isolated == 1
    assert sys.dont_write_bytecode and sys.flags.no_site == 1
    assert SHA(ABI.read_bytes()) == "b8c121c53019212a930ab6cd27a16ebc50e51b8223bf296613f7025b54ce348f"
    module("r56_direct_memory", "r56_direct_memory.py")
    bridge = module("_r56_image_control_binding", "r56_native_direct.py")
    spec = importlib.util.spec_from_file_location("g2_platform_abi", ABI)
    backend = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(backend)
    import _bz2, _lzma
    tree = ast.parse(read("targeted_validator.py"))
    body = [n for n in tree.body if getattr(n, "name", None) in ("Native", "verify_t01_extension_images")
            or isinstance(n, ast.Assign) and any(getattr(t, "id", None) == "T01_FIXED_SOURCES" for t in n.targets)]
    assert len(body) == 3
    scope = types.ModuleType("_r56_t01_image_control")
    scope.__dict__.update(os=os, Path=Path, sys=sys, require=require)
    exec(compile(ast.Module(body=body, type_ignores=[]), "<candidate-image-method>", "exec"), scope.__dict__)
    bridge.install(scope, backend, "L")
    budget = ControlBudget()
    policy = {"_capacity": {"successor_native_cleanup_reserve": 88}}
    native = scope.Native(budget, policy)
    result = scope.verify_t01_extension_images(native)
    assert not native.handles and not native.direct_views and not native.native_return_slots
    assert not native.ownership_unknown
    assert len(result["rows"]) == 2
    count = budget.used["win32"]
    assert count == 2 + result["enumerated_modules"] + 22
    # One false File ID enters the real early-rejection and close path.
    first = scope.T01_FIXED_SOURCES["_bz2"]
    scope.T01_FIXED_SOURCES["_bz2"] = dict(first, identity="0"*48)
    try:
        scope.verify_t01_extension_images(native)
    except RuntimeError as error:
        assert str(error) == "T01_EXTENSION_FILE_IDENTITY"
    else:
        raise AssertionError("wrong object was accepted")
    assert not native.handles and not native.direct_views and not native.native_return_slots
    assert not native.ownership_unknown
    return {"state": "PASS_SCOPED_ACTUAL_TWO_EXTENSION_IMG_COMPARISONS_AND_FILEID_REFUSAL",
            "actual": result, "successful_calls": count, "actual_negative_fileid_calls":budget.used["win32"]-count,
            "api_counts": native.calls, "pid": os.getpid(), "closed_at_result": True,
            "formal_R56_starts":0,"formal_native_starts":0,
            "image_runtime":"protected V2 interpreter; V20 ABI bytes identical to V25 candidate",
            "scope":"two explicitly imported fixed modules only; production ROOT/H/L/W not started"}

if __name__ == "__main__":
    write(SLOT, {"attempts_max":1,"native_calls_max":256,"whole_worker_starts_max":0,"new_jobs_max":0})
    try:
        result = run()
    except BaseException as error:
        result = {"state":"UNKNOWN_NO_RETRY","type":type(error).__name__,"issue":str(error),
                  "trace":traceback.format_exc(),"formal_R56_starts":0,"formal_native_starts":0}
    write(ACTUAL, result)
    print(json.dumps(result, ensure_ascii=True))

