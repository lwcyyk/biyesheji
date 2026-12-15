"""Compare V9 fixture process images against inherited read-only sections."""
import _sha2
import ast
import gc
import time
import importlib.util
import json
import os
from pathlib import Path
import sys
import types

assert len(sys.argv) == 2 and sys.argv[1] == "W"
role = sys.argv[1]
root = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V9")
loader_path = root / "direct_loader.py"

def observed_read(path, length, digest):
    with path.open("rb", buffering=0) as stream:
        before = os.fstat(stream.fileno())
        data = stream.read(length + 1)
        after = os.fstat(stream.fileno())
    assert (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) == (
        after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns)
    assert len(data) == length and _sha2.sha256(data).hexdigest() == digest
    return data

loader_raw = observed_read(loader_path, 6340, "c1d80ecea676a6ab17755a8016e25a9d69660707dc5c9cef0bd746362909f6b2")
loader = types.ModuleType("_r56_v9_published_loader")
loader.__file__ = str(loader_path)
sys.modules[loader.__name__] = loader
exec(compile(loader_raw, str(loader_path), "exec", dont_inherit=True), loader.__dict__)
assert loader._QUALIFIED_LOADER_READY is False and Path(loader._ROOT) == root
try:
    loader.main(["--r56-role", role])
    raise AssertionError("default closed loader accepted")
except RuntimeError as error:
    assert str(error) == "QUALIFIED_LOADER_UNAVAILABLE"
target, charge = loader.prepare(role)
target.runtime()
abi = target._DIRECT_COMPONENTS["backend"]
assert Path(abi.__file__).parent == root
driver_hits, driver_requested = 0, 0
if role == "W":
    driver_path = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PROJECT_INPUTS_V1\tests\test_dsat_runner_poison_classification.py")
    driver_raw = observed_read(driver_path, 59734, "d578403369d3e65e8b0dec0748975f14cac9815cb4a80c856097fba269fbb238")
    driver_requested = 59735
    guard = target._DIRECT_COMPONENTS["driver_guard"].DriverImportGuard(driver_raw)
    driver = types.ModuleType("_r56_v9_driver_import_only")
    driver.__file__ = str(driver_path)
    driver.__dict__["__builtins__"] = guard.make_builtins()
    sys.modules[driver.__name__] = driver
    exec(compile(driver_raw, str(driver_path), "exec", dont_inherit=True), driver.__dict__)
    tree = ast.parse(driver_raw)
    main = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "main")
    imports = [node for node in main.body if isinstance(node, (ast.Import, ast.ImportFrom))]
    exec(compile(ast.Module(body=imports, type_ignores=[]), "<driver-main-imports-only>", "exec"),
         {"__builtins__": guard.make_builtins()})
    driver_hits = guard.hits
    assert driver_hits == 1
assert "ctypes" not in sys.modules

def call(op, *args):
    frame = abi.Frame()
    abi.invoke(frame, op, args)
    saved = frame.snapshot()
    frame.ack()
    return saved

current = call(11)["raw_return"]
modules, needed = bytearray(4096), bytearray(4)
enumerated = call(30, current, modules, len(modules), needed, 3)
assert enumerated["raw_return"] == 1
count = int.from_bytes(needed, "little")
assert count % 8 == 0 and count <= len(modules)
images, bases = [], {}
for offset in range(0, count, 8):
    handle = int.from_bytes(modules[offset:offset + 8], "little")
    raw_path = bytearray(2048)
    saved = call(31, current, handle, raw_path, 1024)
    width = saved["raw_return"]
    assert 0 < width < 1024
    path = bytes(raw_path[:width * 2]).decode("utf-16-le")
    assert path.casefold() not in bases
    bases[path.casefold()] = handle
    images.append({"path": path, "bytes": os.stat(path).st_size, "state": "METADATA_ONLY"})
wire = sys.stdin.buffer.readline(32769)
assert 0 < len(wire) <= 32768 and wire.endswith(b"\n")
manifest = json.loads(wire)
sections = manifest["sections"]
source_paths = {str(Path(value)).casefold() for value in manifest["source_paths"]}
assert len(sections) == 17 and len({row["path"].casefold() for row in sections}) == 17
assert {row["path"].casefold() for row in sections} == set(bases)
mapped_rows, negative = [], None
for index, row in enumerate(sections):
    section = row["handle"]
    assert type(section) is int and 0 < section < (1 << 64) - 1
    flags, basic = bytearray(4), bytearray(56)
    assert call(38, section, flags)["raw_return"] == 1 and int.from_bytes(flags, "little") & 1
    query = call(45, section, basic)
    access = int.from_bytes(basic[4:8], "little")
    assert query["raw_return"] == 0 and query["raw_transferred"] == 56 and access == 4
    assert call(4, section, 1, 0)["raw_return"] == 1
    mapped = call(49, section)
    assert mapped["effect"] == 4 and mapped["raw_return"]
    view = mapped["raw_return"]
    try:
        same = call(51, bases[row["path"].casefold()], view)
        if index == 1:
            negative = call(51, bases[sections[0]["path"].casefold()], view)["raw_return"]
        assert same["raw_return"] == 0
    finally:
        assert call(50, view)["raw_return"] == 1
    assert call(19, section)["raw_return"] == 1
    observation = {"path": row["path"], "identity": row["identity"], "same_ntstatus": same["raw_return"],
                   "section_access": access, "inheritance_cleared": True, "view_unmapped": True, "section_closed": True}
    mapped_rows.append(observation)
    print(json.dumps({"phase": "MAPPING_ROW", "row": observation}, ensure_ascii=True), flush=True)
assert negative == 0xC00000D4
fixture_path = Path(r"D:\毕业设计\research_g2_dsat_implementation\2026-11-17_r52\R52_LOCAL_FIXTURE_SPEC.json")
manifest_path = Path(r"D:\毕业设计\research_g2_dsat_implementation\2026-11-15_r42\R42_28_TEST_MANIFEST.json")
fixture_raw = observed_read(fixture_path, 1516, "5b797999f4bfcc2b18c9dfe10bbb84e2c4bf3a9c4a9aea47f9136ae00c425ef0")
manifest_raw = observed_read(manifest_path, 200249, "aaf20e86f733b2eaa7b09254bfaca86b4d23ca69ef4ebf6fc001e11b9db0219d")
assert str(fixture_path).casefold() in source_paths and str(manifest_path).casefold() in source_paths
base_guard = target._DIRECT_COMPONENTS["driver_guard"].DriverImportGuard
class TrackingGuard(base_guard):
    instances = []
    def __init__(self, data):
        super().__init__(data)
        self.instances.append(self)
target._DIRECT_COMPONENTS["driver_guard"] = types.SimpleNamespace(DriverImportGuard=TrackingGuard)
output = Path(__file__).resolve().parent / "outputs"
output.mkdir(exist_ok=False)
target.OUTPUT = str(output)
policy = {"_inputs": {"R52_LOCAL_FIXTURE_SPEC.json": json.loads(fixture_raw),
                      "original_manifest": json.loads(manifest_raw)},
          "_self_sha": "2a3f3a12642b67a3d635a0a9c86d6be49e41b70f7ab06fa1cac0466711e3079e"}
class FixtureBudget:
    def __init__(self):
        self.used = {name: 0 for name in ("io", "faults", "callbacks", "trace", "milestones", "directories", "payload")}
        self.limits = {"io": 10000, "faults": 64, "callbacks": 128, "trace": 10000000,
                       "milestones": 1000000, "directories": 32, "payload": 2097152}
        self.current_row, self.attempt_witnesses = None, []
        self.deadline = time.monotonic() + 120
    def admit(self):
        if time.monotonic() >= self.deadline:
            raise RuntimeError("FIXTURE_DEADLINE")
    def io_admit(self, operation):
        self.admit()
    def take(self, name, amount=1):
        self.used[name] += amount
        if self.used[name] > self.limits[name]:
            raise RuntimeError("FIXTURE_LIMIT_" + name)

def source_snapshot():
    found, missing_now, cache_now, relative_now = set(), [], [], []
    for name, module in tuple(sys.modules.items()):
        if module is None:
            continue
        origin = getattr(module, "__file__", None)
        kind = getattr(getattr(module, "__spec__", None), "origin", None)
        if not isinstance(origin, str) or not origin or kind in ("built-in", "frozen"):
            continue
        if not Path(origin).is_absolute():
            relative_now.append({"module": name, "path": origin})
            continue
        path = str(Path(origin))
        found.add(path)
        if path.casefold() not in source_paths:
            missing_now.append({"module": name, "path": path})
        cache = getattr(module, "__cached__", None)
        if isinstance(cache, str) and Path(cache).is_absolute() and os.path.exists(cache):
            cache_now.append({"module": name, "path": cache, "held": str(Path(cache)).casefold() in source_paths})
    return found, missing_now, cache_now, relative_now

budget = FixtureBudget()
target.ACTIVE_BUDGET = budget
rows, snapshots, seen_paths = [], [], set()
for test_id, suffixes in target.CASE_VARIANTS:
    for suffix in suffixes:
        budget.current_row = {"variant_id": test_id + "/" + suffix, "status": "NOT_RUN", "executed": False}
        item, witness, references = target.exercise(policy, budget, test_id, suffix)
        assert item["status"] == "PASS" and witness["observation_complete"]
        assert len(TrackingGuard.instances) == len(rows) + 1 and TrackingGuard.instances[-1].hits == 1
        gc.collect()
        assert all(reference() is None for reference in references)
        found, missing_now, cache_now, relative_now = source_snapshot()
        delta = sorted(found - seen_paths)
        seen_paths.update(found)
        snapshot = {"variant_id": item["variant_id"], "origin_count": len(found), "new_origins": delta,
                    "unheld": missing_now, "existing_caches": cache_now, "relative": relative_now}
        snapshots.append(snapshot)
        print(json.dumps({"phase": "VARIANT", "snapshot": snapshot}, ensure_ascii=True), flush=True)
        assert not missing_now and not relative_now and all(row["held"] for row in cache_now)
        rows.append({"variant_id": item["variant_id"], "status": item["status"],
                     "ERROR_KNOWN": item["ERROR_KNOWN"], "ERROR_RECORDED": item["ERROR_RECORDED"],
                     "ERROR_COMMITTED": item["ERROR_COMMITTED"],
                     "ERROR_PERSISTENCE_UNKNOWN": item["ERROR_PERSISTENCE_UNKNOWN"],
                     "status_store_returned": item["status_store_returned"],
                     "diagnostic_store_returned": item["diagnostic_store_returned"],
                     "subject_return": item["subject_return"], "subject_exception": item["subject_exception"],
                     "protocols": item["protocols"], "events": len(witness["events"]),
                     "output_charges": witness["output_charges"], "result_statuses": witness["result_statuses"]})
assert len(rows) == 20 and budget.used["faults"] == 37 and budget.used["callbacks"] == 66
assert len(TrackingGuard.instances) == 20 and sum(x.hits for x in TrackingGuard.instances) == 20
assert "ctypes" not in sys.modules
workload = {"state": "PASS_LOCAL_ORACLE", "variant_count": len(rows), "rows": rows,
            "budget": dict(budget.used), "pre_io": dict(target.PRE_IO), "snapshots": snapshots,
            "guard_instances": len(TrackingGuard.instances), "guard_hits": sum(x.hits for x in TrackingGuard.instances),
            "original28_and54": "NOT_RUN", "output_root": str(output)}
origins, frozen, relative, missing, existing_caches = [], [], [], [], []
for name, module in tuple(sys.modules.items()):
    if module is None:
        continue
    origin = getattr(module, "__file__", None)
    spec = getattr(module, "__spec__", None)
    kind = getattr(spec, "origin", None)
    if not isinstance(origin, str) or not origin:
        continue
    if kind in ("built-in", "frozen"):
        frozen.append({"module": name, "declared_file": origin, "origin_kind": kind})
        continue
    if not Path(origin).is_absolute():
        relative.append({"module": name, "path": origin})
        continue
    path = str(Path(origin))
    origins.append({"module": name, "path": path})
    if path.casefold() not in source_paths:
        missing.append({"module": name, "path": path})
    cache = getattr(module, "__cached__", None)
    if isinstance(cache, str) and Path(cache).is_absolute() and os.path.exists(cache):
        existing_caches.append({"module": name, "path": cache, "held": str(Path(cache)).casefold() in source_paths})
coverage = {"origins": origins, "frozen_or_builtin": frozen, "relative_origins": relative,
            "unheld_origins": missing, "existing_caches": existing_caches,
            "source_path_count": len(source_paths)}
print(json.dumps({"phase": "ORIGIN_COVERAGE", "coverage": coverage}, ensure_ascii=True), flush=True)
assert not missing and not relative and all(row["held"] for row in existing_caches)
result = {"schema": "r56-v9-four-role-mapping-child/1", "state": "PASS_SCOPED_COMPONENT",
          "probe": {"role": role, "loader_default_closed": True, "driver_guard_hits": driver_hits,
                    "driver_main_called": True, "formal_admission_called": False},
          "loader_charge": charge, "workload": workload, "explicit_source_calls": target.PRE_IO["calls"] + 15,
          "explicit_source_read_requested": target.PRE_IO["read_bytes"] + 6341 + driver_requested + 1517 + 200250,
          "image_observation": {"count": len(images), "native_calls": 2 + len(images),
                                "explicit_buffer_requests": 4100 + len(images) * 2048, "images": images},
          "mapping": {"rows": mapped_rows, "negative_ntstatus": negative, "stdin_bytes": len(wire),
                      "explicit_native_calls": len(mapped_rows) * 7 + 1},
          "module_source_coverage": coverage, "ctypes_loaded": False, "formal_native_starts": 0,
          "scope_limit": "one W local-surrogate workload; source snapshots occur between variants; formal admission and full closure unproved"}
print(json.dumps({"phase": "FINAL", "result": result}, ensure_ascii=True), flush=True)
