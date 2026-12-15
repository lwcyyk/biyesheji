"""Bind published V9 components in one non-formal role process."""
import _sha2
import importlib.util
import json
import os
from pathlib import Path
import sys
import types

root = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V19")
loader_path = root / "direct_loader.py"
raw = loader_path.read_bytes()
assert len(raw) == 6341 and _sha2.sha256(raw).hexdigest() == "f797e895a723d857ee439088b6e1f6ed5297edb022598e3f502425ec26b8d1ce"
assert len(sys.argv) == 2 and sys.argv[1] in ("ROOT", "H", "L", "W")
role = sys.argv[1]
spec = importlib.util.spec_from_file_location("_r56_published_loader_fixture", loader_path)
assert spec is not None and spec.loader is not None
loader = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = loader
spec.loader.exec_module(loader)
assert loader._ROOT == str(root) and loader._QUALIFIED_LOADER_READY is False
try:
    loader.main(["--r56-role", role])
    raise AssertionError("default gate accepted")
except RuntimeError as error:
    assert str(error) == "QUALIFIED_LOADER_UNAVAILABLE"
target, charge = loader.prepare(role)
assert charge["io"] == charge["win32"] == 65
expected_leaf = {"ROOT": "root_provider.py", "H": "trusted_h.py", "L": "targeted_validator.py", "W": "targeted_validator.py"}[role]
assert Path(target.__file__) == root / expected_leaf
target.runtime()
assert target.ctypes.backend is target._DIRECT_COMPONENTS["backend"]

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
        raise StopBeforeAdmission("PROTECTED_FIXTURE_BEFORE_ADMISSION")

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
    assert str(error) == "PROTECTED_FIXTURE_BEFORE_ADMISSION"
assert "ctypes" not in sys.modules
frozen_nominal = None
if role == "W":
    import importlib.machinery, _imp, hashlib
    module = importlib.machinery; spec = module.__spec__; path = Path(module.__file__)
    expected = Path(target.PYTHON).parent / "Lib" / "importlib" / "machinery.py"
    raw = path.read_bytes()
    assert path == expected and len(raw) == 880
    assert hashlib.sha256(raw).hexdigest() == "d045cd7ecf2a12b6ecbfbef79eb114e87ef2ebd756f5b705f73e6f3266e3dede"
    assert spec.origin == "frozen" and spec.loader is sys.modules["_frozen_importlib"].FrozenImporter
    assert _imp.is_frozen(spec.name) and sys.modules.get(spec.name) is module
    catalogue = set()
    for item in tuple(sys.modules.values()):
        origin = getattr(item, "__file__", None)
        if origin and Path(origin).is_absolute(): catalogue.add(str(Path(origin)))
        cached = getattr(item, "__cached__", None)
        if cached and Path(cached).exists(): catalogue.add(str(Path(cached)))
    absent = [value for value in catalogue if not Path(value).is_file()]
    assert not absent
    target.verify_loaded_origins({"files": [{"path": value} for value in sorted(catalogue)]})
    frozen_nominal = {"module": spec.name, "origin": spec.origin, "nominal_path": str(path),
                      "nominal_exists": True, "nominal_bytes": len(raw),
                      "nominal_sha256": hashlib.sha256(raw).hexdigest(),
                      "loader_is_frozen_importer": True, "imp_frozen": True,
                      "module_registry_matches": True, "catalogue_paths": len(catalogue),
                      "missing_paths": [], "origin_membership_check": "PASS"}
components = target._DIRECT_COMPONENTS
paths = {name: str(Path(module.__file__)) for name, module in (
    ("backend", components["backend"]), ("memory", components["memory"]),
    ("native", components["native"]), ("driver_guard", components["driver_guard"]),
    ("target", target))}
assert all(Path(path).parent == root for path in paths.values())
print(json.dumps({"state": "PASS_SCOPED_PROTECTED_BINDING", "role": role, "pid": os.getpid(),
                  "loader_default_closed": True, "source_directory": str(root), "source_paths": paths,
                  "charge": charge, "parser_intercepted": True, "formal_admission_called": False,
                  "ctypes_loaded": False, "frozen_nominal": frozen_nominal, "formal_native_starts": 0}, ensure_ascii=True), flush=True)
