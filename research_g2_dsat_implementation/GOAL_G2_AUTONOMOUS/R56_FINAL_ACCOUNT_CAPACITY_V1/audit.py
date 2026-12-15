"""Audit V12 report shapes and the conditional serialization envelope."""
import ast
import hashlib
import itertools
import json
from pathlib import Path

here = Path(__file__).resolve().parent
goal = here.parent
record_raw = (here / "actual.json").read_bytes()
record = json.loads(record_raw)
assert record["state"] == "CONDITIONAL_ENVELOPES_AND_ALIAS_COUNTEREXAMPLE"
source = goal / "R56_JOINT_READ_ACCOUNT_V2"
build = json.loads((source / "build_actual.json").read_text(encoding="utf-8"))
trees = {}
for name in ("root_provider.py", "trusted_h.py", "targeted_validator.py"):
    raw = (source / name).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == build["sources"][name]["sha256"] == record["source_hashes"][name]
    trees[name] = ast.parse(raw)

def function(tree, name):
    return next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == name)

def class_method(tree, name, method):
    cls = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == name)
    return next(node for node in cls.body if isinstance(node, ast.FunctionDef) and node.name == method)

def used_keys(fn):
    for node in ast.walk(fn):
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Attribute) and t.attr == "used" for t in node.targets):
            assert isinstance(node.value, ast.DictComp) and len(node.value.generators) == 1
            return set(ast.literal_eval(node.value.generators[0].iter))
    raise AssertionError("used keys unavailable")

expected_shared = {"io", "read_bytes", "win32", "clocks", "control", "payload", "directories", "pipe_hint"}
assert used_keys(class_method(trees["root_provider.py"], "RootBudget", "__init__")) == expected_shared
assert used_keys(class_method(trees["trusted_h.py"], "HostBudget", "__init__")) == expected_shared
for role, name, const in (("H", "trusted_h.py", "HOST_OUTPUT"), ("L", "targeted_validator.py", "OUTPUT")):
    fn = function(trees[name], "run" if role == "H" else "run_launcher")
    calls = [node for node in ast.walk(fn) if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
             and isinstance(node.func.value, ast.Name) and node.func.value.id == "protection" and node.func.attr == "mkdir"]
    assert len(calls) == 2
    assert [ast.unparse(node.args[0]) for node in calls] == (["base.parent", "base"] if role == "H" else ["root.parent", "root"])

limits_path = Path(r"D:\毕业设计\research_g2_dsat_implementation\2026-11-17_r52\R52_MINIMAL_RESOURCE_BUDGET.json")
limits_raw = limits_path.read_bytes()
assert hashlib.sha256(limits_raw).hexdigest() == "0ea8abc6e254da206767b78511c0cd008b95cf7569574d27b3407eb21393a897"
limits = json.loads(limits_raw)["resources"]
assert limits[0]["proposed_maximum"]["deterministic_fault_raises"] == 37
assert limits[0]["proposed_maximum"]["synthetic_callback_invocations"] == 66
assert limits[0]["proposed_maximum"]["trace_callbacks"] == 20480
assert limits[0]["proposed_maximum"]["persisted_milestones"] == 1280
assert limits[1]["proposed_maximum"]["explicit_python_io_operations"] == 10000
assert limits[1]["proposed_maximum"]["parent_win32_calls"] == 4096
assert limits[3]["proposed_maximum"]["new_directories"] == 22
assert limits[5]["proposed_maximum"]["joint_payload_bytes"] == 2097152

raw_names = {"H": "H.raw", "L": "L.raw", "ROOT_PARTIAL": "ROOT_PARTIAL.raw", "ROOT_OVER": "ROOT_OVER.raw",
             "H_ALIAS_REJECTED": "H_alias_rejected.raw"}
documents = {}
for name, leaf in raw_names.items():
    raw = (here / leaf).read_bytes()
    assert len(raw) == record["rows"][name]["bytes"] and hashlib.sha256(raw).hexdigest() == record["rows"][name]["sha256"]
    documents[name] = json.loads(raw)
for role in ("H", "L"):
    doc = documents[role]
    assert doc["role"] == role and len(doc["exported_directory_pins"]) == 2
    assert [item["path"] for item in doc["exported_directory_pins"]] == record["conditions"]["export_paths"][role]
    assert all(len(item["identity"]) == 48 and item["ROOT_identity"]["image"] == record["conditions"]["image_exact_spelling"]
               and 0 < item["handle"] < (1 << 64) - 1 for item in doc["exported_directory_pins"])
assert documents["ROOT_PARTIAL"]["joint_named_read_snapshot"]["named_charge_total"] == 33554432
assert documents["ROOT_PARTIAL"]["joint_named_read_snapshot"]["state"] == "PARTIAL_WITH_EXTERNAL_UNKNOWN"
assert documents["ROOT_OVER"]["joint_named_read_snapshot"]["state"] == "KNOWN_CHARGE_EXCEEDS_LIMIT"

cap = 33554432
max_score, winners = -1, []
for widths in itertools.product(range(1, 9), repeat=4):
    lower = [0 if width == 1 else 10 ** (width - 1) for width in widths]
    upper = [min(cap, 10 ** width - 1) for width in widths]
    if sum(lower) > cap or any(lo > hi for lo, hi in zip(lower, upper)):
        continue
    total_width = len(str(min(cap, sum(upper))))
    score = 2 * widths[0] + sum(widths[1:]) + total_width
    if score > max_score:
        max_score, winners = score, [widths]
    elif score == max_score:
        winners.append(widths)
assert max_score == 47 and (8, 8, 8, 7) in winners
partial_state_length = len("PARTIAL_WITH_EXTERNAL_UNKNOWN")
over_state_length = len("KNOWN_CHARGE_EXCEEDS_LIMIT")
assert partial_state_length + 47 >= over_state_length + 49
assert record["rows"]["ROOT_PARTIAL"]["bytes"] >= record["rows"]["ROOT_OVER"]["bytes"]
alias = documents["H_ALIAS_REJECTED"]["exported_directory_pins"][0]["ROOT_identity"]["image"]
assert Path(alias) == Path(record["conditions"]["image_exact_spelling"])
assert len(alias) == record["alias_counterexample"]["alias_characters"] and len(alias) < 32768
assert record["rows"]["H_ALIAS_REJECTED"]["bytes"] == 7111 and not record["alias_counterexample"]["output_written"]
result = {"schema": "r56-v12-final-account-capacity-audit/1", "state": "PASS_CONDITIONAL_ANALYSIS",
          "input_sha256": hashlib.sha256(record_raw).hexdigest(),
          "conditional_max_bytes": {"H": 1111, "L": 1155, "ROOT": 605},
          "headroom_to_4096": {"H": 2985, "L": 2941, "ROOT": 3491},
          "root_partial_numeric_width_score": max_score, "root_partial_width_winner_count": len(winners),
          "path_alias_serialization_bytes": 7111, "path_alias_query_reachability": "UNKNOWN",
          "actual_policy_limits": "UNKNOWN", "failure_paths": "UNKNOWN", "formal_native_starts": 0,
          "scope_limit": "synthetic success-shape envelopes under explicit fixed-image and count assumptions; no formal runtime or 2MiB proof"}
with (here / "audit_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, ensure_ascii=False, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "max": result["conditional_max_bytes"], "alias": 7111}))
