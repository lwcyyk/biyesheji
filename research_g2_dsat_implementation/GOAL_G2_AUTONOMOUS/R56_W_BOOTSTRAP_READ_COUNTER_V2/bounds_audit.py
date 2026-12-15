"""Bind the fragmentation arithmetic to the actual V10 allocation guards."""
import ast
import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
build = json.loads((here / "build_actual.json").read_text(encoding="utf-8"))
target_raw = (here / "targeted_validator.py").read_bytes()
loader_raw = (here / "direct_loader.py").read_bytes()
assert hashlib.sha256(target_raw).hexdigest() == build["sources"]["targeted_validator.py"]["sha256"]
assert hashlib.sha256(loader_raw).hexdigest() == build["sources"]["direct_loader.py"]["sha256"]
limits_path = Path(r"D:\毕业设计\research_g2_dsat_implementation\2026-11-17_r52\R52_MINIMAL_RESOURCE_BUDGET.json")
limits_raw = limits_path.read_bytes()
assert hashlib.sha256(limits_raw).hexdigest() == "0ea8abc6e254da206767b78511c0cd008b95cf7569574d27b3407eb21393a897"
limits = json.loads(limits_raw)
win32_ceiling = limits["resources"][1]["proposed_maximum"]["parent_win32_calls"]
assert win32_ceiling == 4096
tree, loader_tree = ast.parse(target_raw), ast.parse(loader_raw)
validate = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "validate_policy")
v = ast.unparse(validate)
assert 'value <= original[\'proposed_maximum\'][key]' in v
assert "sum((allocations[o][key] for o in ('launcher', 'worker'))) <= ceiling" in v
assert "allocations[owner][key] > 0" in v
native = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "Native")
initializer = next(n for n in native.body if isinstance(n, ast.FunctionDef) and n.name == "__init__")
call = next(n for n in native.body if isinstance(n, ast.FunctionDef) and n.name == "call")
assert "self.cleanup_reserve >= 88" in ast.unparse(initializer)
assert "self.budget.used['win32'] + self.cleanup_reserve < self.budget.limits['win32']" in ast.unparse(call)
budget = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "Budget")
budget_init = next(n for n in budget.body if isinstance(n, ast.FunctionDef) and n.name == "__init__")
assert "self.take('win32', PRE_IO['loader_native_calls'])" in ast.unparse(budget_init)
prepare = next(n for n in loader_tree.body if isinstance(n, ast.FunctionDef) and n.name == "prepare")
loads = [n for n in ast.walk(prepare) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
         and n.func.id in ("_load_abi", "_load_code")]
assert len(loads) == 13
source_read = next(n for n in loader_tree.body if isinstance(n, ast.FunctionDef) and n.name == "_read_open")
assert "charge['win32'] += 5" in ast.unparse(source_read)
best_worker_allocation = win32_ceiling - 1
loader_charge, minimum_tail = len(loads) * 5, 88
available = best_worker_allocation - loader_charge - minimum_tail
assert (best_worker_allocation, loader_charge, available) == (4095, 65, 3942)
record = {"schema": "r56-w-bootstrap-fragmentation-bounds/1", "state": "CONDITIONAL_BOUND_ONLY",
          "target_sha256": build["sources"]["targeted_validator.py"]["sha256"],
          "r52_source_sha256": hashlib.sha256(limits_raw).hexdigest(), "r52_proposed_native_call_ceiling": win32_ceiling,
          "positive_launcher_and_worker_split": True, "worker_best_possible_allocation": best_worker_allocation,
          "loader_named_native_charge": loader_charge, "minimum_native_cleanup_reserve": minimum_tail,
          "read_slots_before_other_calls": available, "single_byte_fragmentation_calls_at_4092": 4096,
          "conditional_difference": 154, "actual_packet_length": "UNKNOWN", "actual_fragmentation": "UNKNOWN",
          "scope_limit": "conditional algorithmic bound; excludes required other native calls and does not claim this fragmentation can occur after the actual completed single write",
          "formal_native_starts": 0, "failed_w_workload_rerun": False}
with (here / "bounds_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(record, fp, indent=2)
    fp.write("\n")
print(json.dumps({"state": record["state"], "conditional_difference": record["conditional_difference"]}))
