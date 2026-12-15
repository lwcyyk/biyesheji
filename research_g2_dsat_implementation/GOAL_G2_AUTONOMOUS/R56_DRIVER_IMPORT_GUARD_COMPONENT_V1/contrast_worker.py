"""Run the frozen R56 local oracle in an isolated baseline or guarded sandbox."""
import _sha2
import gc
import json
from pathlib import Path
import sys
import time
import types

HERE = Path(__file__).resolve().parent
GOAL = HERE.parent
MODE = sys.argv[1]
assert MODE in ("baseline", "guarded")
paths = {
    "L": GOAL / ("R56_DIRECT_HL_CANDIDATES_V2" if MODE == "baseline" else "R56_DIRECT_HL_CANDIDATES_V3") / "l_direct_candidate.py",
    "ABI": GOAL / "R56_ABI_CREATEFILE_SDDL_COMPONENT_V1" / "build" / "g2_platform_abi.cp312-win_amd64.pyd",
    "MEMORY": GOAL / "R56_HL_DIRECT_NATIVE_COMPONENT_V3" / "r56_direct_memory.py",
    "NATIVE": GOAL / "R56_HL_DIRECT_NATIVE_COMPONENT_V3" / "r56_native_direct.py",
    "GUARD": HERE / "driver_import_guard.py",
    "FIXTURE": Path(r"D:\毕业设计\research_g2_dsat_implementation\2026-11-17_r52\R52_LOCAL_FIXTURE_SPEC.json"),
    "MANIFEST": Path(r"D:\毕业设计\research_g2_dsat_implementation\2026-11-15_r42\R42_28_TEST_MANIFEST.json"),
}
expected = {"L": "7bf8c6c5d365dd5d2b5a49a226f806dfdeb4facc3ba2014ee90ee8cd7e32fe1c" if MODE == "baseline" else "4fbe2a39ddf3a756640bcc67139703e5978b7eb976f584733542d7293416beaf",
            "ABI": "d104522ffdd262ef27bbeb5fdf5d2374ae1ebe5e836256c80862cf9c23ec8ef0",
            "MEMORY": "4a4913f2e1fe735e5c5e901c3cde3943db55300b3648bead7d7c1d317efd4a30",
            "NATIVE": "3c87bbf0840f622ec179426eb212760d5dd243ef037701a469fe488eacd75ea9",
            "GUARD": "7d97248e161ecb7eb7f3085571553855fee6d02961b33a44b3c1501fce1461bb",
            "FIXTURE": "5b797999f4bfcc2b18c9dfe10bbb84e2c4bf3a9c4a9aea47f9136ae00c425ef0",
            "MANIFEST": "aaf20e86f733b2eaa7b09254bfaca86b4d23ca69ef4ebf6fc001e11b9db0219d"}
raw = {}
for key, path in paths.items():
    raw[key] = path.read_bytes()
    assert _sha2.sha256(raw[key]).hexdigest() == expected[key]
sys.path[:0] = [str(HERE), str(paths["ABI"].parent), str(paths["MEMORY"].parent)]
import g2_platform_abi as abi
import r56_native_direct as native
import driver_import_guard as guard_module


class TrackingGuard(guard_module.DriverImportGuard):
    instances = []

    def __init__(self, data):
        super().__init__(data)
        self.instances.append(self)


module = types.ModuleType("_driver_contrast_" + MODE)
module.__file__ = str(paths["L"])
sys.modules[module.__name__] = module
exec(compile(raw["L"], module.__file__, "exec"), module.__dict__)
module._DIRECT_COMPONENTS = {"backend": abi, "native": native,
                             "driver_guard": types.SimpleNamespace(DriverImportGuard=TrackingGuard)}
module.runtime()
output = HERE / (MODE + "_output")
output.mkdir(exist_ok=False)
module.OUTPUT = str(output)
policy = {"_inputs": {"R52_LOCAL_FIXTURE_SPEC.json": json.loads(raw["FIXTURE"]),
                      "original_manifest": json.loads(raw["MANIFEST"])},
          "_self_sha": expected["L"]}


class Budget:
    def __init__(self):
        self.used = {name: 0 for name in ("io", "faults", "callbacks", "trace", "milestones", "directories", "payload")}
        self.limits = {"io": 10000, "faults": 64, "callbacks": 128, "trace": 10000000,
                       "milestones": 1000000, "directories": 32, "payload": 2097152}
        self.current_row, self.attempt_witnesses = None, []
        self.deadline = time.monotonic() + 120

    def admit(self):
        if time.monotonic() >= self.deadline:
            raise RuntimeError("FIXTURE_DEADLINE")

    def io_admit(self, _):
        self.admit()

    def take(self, name, amount=1):
        self.used[name] += amount
        if self.used[name] > self.limits[name]:
            raise RuntimeError("FIXTURE_LIMIT_" + name)


budget = Budget()
module.ACTIVE_BUDGET = budget
rows = []
for test_id, suffixes in module.CASE_VARIANTS:
    for suffix in suffixes:
        budget.current_row = {"variant_id": test_id + "/" + suffix, "status": "NOT_RUN", "executed": False}
        result, witness, references = module.exercise(policy, budget, test_id, suffix)
        assert result["status"] == "PASS" and witness["observation_complete"]
        if MODE == "guarded":
            assert len(TrackingGuard.instances) == len(rows) + 1 and TrackingGuard.instances[-1].hits == 1
        gc.collect()
        assert all(reference() is None for reference in references)
        rows.append({"variant_id": result["variant_id"], "status": result["status"],
                     "ERROR_KNOWN": result["ERROR_KNOWN"], "ERROR_RECORDED": result["ERROR_RECORDED"],
                     "ERROR_COMMITTED": result["ERROR_COMMITTED"],
                     "ERROR_PERSISTENCE_UNKNOWN": result["ERROR_PERSISTENCE_UNKNOWN"],
                     "status_store_returned": result["status_store_returned"],
                     "diagnostic_store_returned": result["diagnostic_store_returned"],
                     "subject_return": result["subject_return"], "subject_exception": result["subject_exception"],
                     "protocols": result["protocols"], "events": len(witness["events"]),
                     "output_charges": witness["output_charges"], "result_statuses": witness["result_statuses"]})
assert len(rows) == 20 and budget.used["faults"] == 37 and budget.used["callbacks"] == 66
assert ("ctypes" in sys.modules) == (MODE == "baseline")
result = {"state": "PASS_LOCAL_ORACLE", "mode": MODE, "rows": rows,
          "variant_count": len(rows), "budget": budget.used, "pre_io": module.PRE_IO,
          "guard_instances": len(TrackingGuard.instances),
          "guard_hits": sum(item.hits for item in TrackingGuard.instances),
          "ctypes_loaded": "ctypes" in sys.modules, "original_driver_sha256": module.DRIVER_SHA,
          "formal_native_starts": 0, "original28_and54": "NOT_RUN",
          "scope_limit": "local surrogate boundaries and fake resource budget; no ROOT/H/Job or formal acceptance"}
print(json.dumps(result, ensure_ascii=True), flush=True)
