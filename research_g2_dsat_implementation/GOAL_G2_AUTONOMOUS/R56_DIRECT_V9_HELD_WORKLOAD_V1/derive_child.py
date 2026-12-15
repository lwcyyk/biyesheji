"""Derive a W local-surrogate workload from the prior held-source child."""
import ast
import hashlib
from pathlib import Path

here = Path(__file__).resolve().parent
source = here.parent / "R56_DIRECT_V9_PREINIT_CUSTODY_V1" / "child_loader.py"
raw = source.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "e86756396c6891d50611618c6e1897f3cb8e3fe92127065029549189dd9de0ad"
text = raw.decode("utf-8")

def once(old, new):
    global text
    assert text.count(old) == 1, old[:100]
    text = text.replace(old, new, 1)

once('import ast\n', 'import ast\nimport gc\nimport time\n')
once('sys.argv[1] in ("ROOT", "H", "L", "W")', 'sys.argv[1] == "W"')
anchor = 'assert negative == 0xC00000D4\norigins, frozen, relative, missing, existing_caches = [], [], [], [], []\n'
work = '''assert negative == 0xC00000D4
fixture_path = Path(r"D:\\毕业设计\\research_g2_dsat_implementation\\2026-11-17_r52\\R52_LOCAL_FIXTURE_SPEC.json")
manifest_path = Path(r"D:\\毕业设计\\research_g2_dsat_implementation\\2026-11-15_r42\\R42_28_TEST_MANIFEST.json")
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
'''
once(anchor, work)
once('"driver_main_called": False, "formal_admission_called": False',
     '"driver_main_called": True, "formal_admission_called": False')
once('"loader_charge": charge, "explicit_source_calls": charge["io"] + 5 + (5 if driver_requested else 0),',
     '"loader_charge": charge, "workload": workload, "explicit_source_calls": target.PRE_IO["calls"] + 15,')
once('"explicit_source_read_requested": charge["read_bytes"] + 6341 + driver_requested,',
     '"explicit_source_read_requested": target.PRE_IO["read_bytes"] + 6341 + driver_requested + 1517 + 200250,')
once('ordinary child; code initialization occurs before image comparison; full custody and work remain unproved',
     'one W local-surrogate workload; source snapshots occur between variants; formal admission and full closure unproved')
ast.parse(text)
with (here / "child_loader.py").open("x", encoding="utf-8", newline="\n") as fp:
    fp.write(text)
print("WORKLOAD_CHILD_DERIVED_AST_PASS")
