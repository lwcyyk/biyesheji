"""Check partial joint-read reporting and fail-closed boundaries."""
import ast
import hashlib
import io
import json
from pathlib import Path
import sys
import time
import types

here = Path(__file__).resolve().parent
prior = here.parent / "R56_W_BOOTSTRAP_EOF_V2"
build = json.loads((here / "build_actual.json").read_text(encoding="utf-8"))
prior_build = json.loads((prior / "build_actual.json").read_text(encoding="utf-8"))
trees, modules = {}, {}
for name in ("root_provider.py", "trusted_h.py", "targeted_validator.py", "direct_loader.py"):
    raw, old = (here / name).read_bytes(), (prior / name).read_bytes()
    assert len(raw) == build["sources"][name]["bytes"] and hashlib.sha256(raw).hexdigest() == build["sources"][name]["sha256"]
    assert hashlib.sha256(old).hexdigest() == prior_build["sources"][name]["sha256"]
    before, after = ast.parse(old), ast.parse(raw)
    def funcs(tree):
        return {n.name: ast.dump(n, include_attributes=False) for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    a, b = funcs(before), funcs(after)
    if name == "root_provider.py":
        assert set(b) == set(a) | {"joint_named_read_snapshot"}
        assert {k for k in a if a[k] != b[k]} == {"final_account", "independent_artifacts", "main"}
    else:
        assert a == b
    trees[name] = after
    if name == "root_provider.py":
        target = types.ModuleType("_r56_v12_joint_read_audit")
        target.__file__ = str(here / name)
        sys.modules[target.__name__] = target
        exec(compile(after, target.__file__, "exec"), target.__dict__)
        target.json, target.time = json, time
        modules["new"] = target
        previous = types.ModuleType("_r56_v11_joint_read_audit")
        previous.__file__ = str(prior / name)
        sys.modules[previous.__name__] = previous
        exec(compile(before, previous.__file__, "exec"), previous.__dict__)
        previous.json, previous.time = json, time
        modules["old"] = previous
root = modules["new"]
loader_tree = trees["direct_loader.py"]
gate = next(n.value for n in loader_tree.body if isinstance(n, ast.Assign)
            and any(isinstance(t, ast.Name) and t.id == "_QUALIFIED_LOADER_READY" for t in n.targets))
assert isinstance(gate, ast.Constant) and gate.value is False
spec_node = next(n.value for n in loader_tree.body if isinstance(n, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id == "_SPECS" for t in n.targets))
specs = ast.literal_eval(spec_node)
for role, name in (("ROOT", "root_provider.py"), ("H", "trusted_h.py"), ("L", "targeted_validator.py")):
    assert specs[role] == (name, build["sources"][name]["bytes"], build["sources"][name]["sha256"])

cases = []
for label, root_read, children, expected_state in (
    ("zero", 0, {"H": 0, "L": 0, "W": 0}, "PARTIAL_WITH_EXTERNAL_UNKNOWN"),
    ("exact_limit", 33554429, {"H": 1, "L": 1, "W": 1}, "PARTIAL_WITH_EXTERNAL_UNKNOWN"),
    ("one_over", 33554430, {"H": 1, "L": 1, "W": 1}, "KNOWN_CHARGE_EXCEEDS_LIMIT"),
    ("four_times_10mib", 10485760, {"H": 10485760, "L": 10485760, "W": 10485760}, "KNOWN_CHARGE_EXCEEDS_LIMIT"),
    ("missing", 1, {"H": 1, "L": 1}, "UNKNOWN"),
    ("extra", 1, {"H": 1, "L": 1, "W": 1, "X": 1}, "UNKNOWN"),
    ("bool_child", 1, {"H": True, "L": 1, "W": 1}, "UNKNOWN"),
    ("bool_root", True, {"H": 1, "L": 1, "W": 1}, "UNKNOWN"),
    ("negative", 1, {"H": -1, "L": 1, "W": 1}, "UNKNOWN"),
    ("float", 1, {"H": 1.0, "L": 1, "W": 1}, "UNKNOWN"),
    ("child_over", 1, {"H": 33554433, "L": 1, "W": 1}, "UNKNOWN"),
    ("root_over", 33554433, {"H": 1, "L": 1, "W": 1}, "UNKNOWN"),
    ("missing_dict", 1, None, "UNKNOWN"),
):
    snapshot = root.joint_named_read_snapshot(root_read, children)
    assert snapshot["state"] == expected_state and snapshot["external_and_implicit"] == "UNKNOWN"
    if expected_state != "UNKNOWN":
        assert snapshot["named_charge_total"] == root_read + sum(children.values())
    cases.append({"case": label, "snapshot": snapshot})

class Budget:
    def __init__(self, read=100):
        self.used = {"io": 10, "win32": 3, "payload": 0, "read_bytes": read}
    def take(self, name, amount=1):
        self.used[name] += amount

def account(module, role, source_read=None, children=None):
    output, budget = io.BytesIO(), Budget()
    module.sys = types.SimpleNamespace(stdout=types.SimpleNamespace(buffer=output))
    protection = types.SimpleNamespace(ledger=types.SimpleNamespace(live_handles=0, retained=[]), exports=[],
                                      direct_local_resolution={"local": "RELEASED", "remote": "NONE", "remote_count": 0})
    calls = []
    def io_call(operation, action, *args):
        calls.append(operation)
        budget.take("io")
        return action(*args)
    kwargs = {"source_read_requests": source_read}
    if module is root:
        kwargs["child_read_snapshots"] = children
    returned = module.final_account(role, budget, protection, io_call, **kwargs)
    return output.getvalue(), returned, calls

for role, source_read in (("H", None), ("L", 177793)):
    a, _, _ = account(modules["old"], role, source_read)
    b, result, calls = account(root, role, source_read)
    assert a == b and result is None and len(calls) == 2
root_raw, joint, calls = account(root, "ROOT", children={"H": 1, "L": 2, "W": 3})
decoded = json.loads(root_raw)
assert decoded["joint_named_read_snapshot"] == joint and joint["named_charge_total"] == 106
assert joint["state"] == "PARTIAL_WITH_EXTERNAL_UNKNOWN" and len(calls) == 2 and len(root_raw) <= 4096

independent = next(n for n in trees["root_provider.py"].body if isinstance(n, ast.FunctionDef) and n.name == "independent_artifacts")
tail = independent.body[-4:]
assert "ROOT_76_ORIGINALS" in ast.unparse(tail[0]) and "ROOT_37_INJECTIONS" in ast.unparse(tail[1])
tail_code = compile(ast.fix_missing_locations(ast.Module(body=tail[:-1], type_ignores=[])), "<v12-independent-tail>", "exec")
for valid in (True, False):
    snapshots = {"H": 3}
    env = {"need": root.need, "files": [None] * (76 if valid else 75),
           "witness": {"variants": [{"events": [{"event": "INJECTED_FAILURE"}] * 37}]},
           "read_snapshots": snapshots, "launcher_reads": 4, "worker_reads": 5}
    try:
        exec(tail_code, env)
    except RuntimeError as error:
        assert not valid and str(error) == "ROOT_76_ORIGINALS" and snapshots == {"H": 3}
    else:
        assert valid and snapshots == {"H": 3, "L": 4, "W": 5}

main = next(n for n in trees["root_provider.py"].body if isinstance(n, ast.FunctionDef) and n.name == "main")
ret = next(n for n in reversed(main.body) if isinstance(n, ast.Return))
return_code = compile(ast.Expression(ret.value), "<v12-root-return>", "eval")
return_cases = []
for status, issues, expected_exit in (("PARTIAL_WITH_EXTERNAL_UNKNOWN", [], 0),
                                     ("KNOWN_CHARGE_EXCEEDS_LIMIT", [], 1),
                                     ("UNKNOWN", [], 1), ("PARTIAL_WITH_EXTERNAL_UNKNOWN", ["failure"], 1)):
    value = eval(return_code, {"joint": {"state": status}, "issues": issues,
                               "native": types.SimpleNamespace(handles=set()), "state": {"streams_complete": True}})
    assert value == expected_exit
    return_cases.append({"status": status, "issues": bool(issues), "exit": value})

snapshots = [root.joint_named_read_snapshot(0, None),
             {"state": "PARTIAL_WITH_EXTERNAL_UNKNOWN", "ROOT": 33554432, "H": 33554432,
              "L": 33554432, "W": 33554432, "named_charge_total": 134217728,
              "external_and_implicit": "UNKNOWN"}]
def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False).encode()
added = max(len(encoded({"a": 1, "joint_named_read_snapshot": x})) - len(encoded({"a": 1})) for x in snapshots)
state_added = len(encoded({"a": 1, "named_child_reads": {"H": 33554432, "L": 33554432, "W": 33554432}})) - len(encoded({"a": 1}))
result = {"schema": "r56-joint-named-read-audit/1", "state": "PASS_SCOPED_CONTROLS",
          "cases": cases, "root_sample_final_bytes": len(root_raw), "root_sample_snapshot": joint,
          "host_and_launcher_sample_bytes_unchanged": True, "independent_tail_controls": 2,
          "root_return_cases": return_cases, "conditional_final_field_max_bytes": added,
          "conditional_root_receipt_field_max_bytes": state_added,
          "formal_native_starts": 0, "failed_w_workload_rerun": False,
          "scope_limit": "synthetic counters and actual source AST blocks; external and implicit charges remain UNKNOWN; full 4096-byte report fit unproved"}
with (here / "audit_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, ensure_ascii=False, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "cases": len(cases), "return_cases": len(return_cases),
                  "final_field_max": added, "receipt_field_max": state_added}))
