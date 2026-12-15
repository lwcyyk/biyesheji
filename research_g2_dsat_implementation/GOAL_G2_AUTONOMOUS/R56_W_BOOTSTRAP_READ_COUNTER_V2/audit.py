"""Audit V10 source changes and a conditional fragmentation cost envelope."""
import ast
import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
old_root = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V9")
build = json.loads((here / "build_actual.json").read_text(encoding="utf-8"))
real = json.loads((here / "actual.json").read_text(encoding="utf-8"))
fragment = json.loads((here / "fragment_actual.json").read_text(encoding="utf-8"))
assert real["state"] == "PASS_SCOPED_COMPONENT" and fragment["state"] == "PASS_SCOPED_CONTROLS"
rows = {}
for name in ("root_provider.py", "trusted_h.py", "targeted_validator.py", "direct_loader.py"):
    raw, old = (here / name).read_bytes(), (old_root / name).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == build["sources"][name]["sha256"]
    if name != "direct_loader.py":
        assert hashlib.sha256(old).hexdigest() == build["sources"][name]["input_sha256"]
    before, after = ast.parse(old), ast.parse(raw)
    def funcs(tree):
        return {n.name: ast.dump(n, include_attributes=False) for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    a, b = funcs(before), funcs(after)
    if name == "targeted_validator.py":
        assert set(b) == set(a) | {"bootstrap_read_exact"}
        assert {k for k in a if a[k] != b[k]} == {"read_bootstrap"}
    else:
        assert a == b
    rows[name] = {"sha256": build["sources"][name]["sha256"], "bytes": len(raw)}
target_tree = ast.parse((here / "targeted_validator.py").read_bytes())
helper = next(n for n in target_tree.body if isinstance(n, ast.FunctionDef) and n.name == "bootstrap_read_exact")
loop = next(n for n in helper.body if isinstance(n, ast.While))
statements = [ast.unparse(n) for n in loop.body]
charge = next(i for i, text in enumerate(statements) if 'PRE_IO[\'read_bytes\'] += remaining' in text)
dispatch = next(i for i, text in enumerate(statements) if 'io_call(\'bootstrap.read\'' in text)
assert charge < dispatch
assert not any(isinstance(n, ast.Try) for n in ast.walk(loop))
read_bootstrap = next(n for n in target_tree.body if isinstance(n, ast.FunctionDef) and n.name == "read_bootstrap")
calls = [n for n in ast.walk(read_bootstrap) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "bootstrap_read_exact"]
assert len(calls) == 2 and [ast.unparse(n.args[2]) for n in calls] == ["4", "length"]
assert "sys.stdin.buffer.read" not in ast.unparse(read_bootstrap)
loader_tree = ast.parse((here / "direct_loader.py").read_bytes())
gate = next(n.value for n in loader_tree.body if isinstance(n, ast.Assign)
            and any(isinstance(t, ast.Name) and t.id == "_QUALIFIED_LOADER_READY" for t in n.targets))
assert isinstance(gate, ast.Constant) and gate.value is False

prefix, body = 4, 4092
calls_max = prefix + body
request_max = prefix * (prefix + 1) // 2 + body * (body + 1) // 2
assert calls_max == 4096 and request_max == 8374288
best_worker_allocation, loader_native_charge, cleanup_min = 4095, 65, 88
conditional_slots = best_worker_allocation - loader_native_charge - cleanup_min
assert conditional_slots == 3942 and calls_max - conditional_slots == 154
record = {"schema": "r56-w-bootstrap-native-read-audit/1", "state": "PASS_SCOPED_STATIC_AND_COMPONENTS",
          "source_rows": rows, "real_pipe_cases": len(real["worker"]["cases"]), "synthetic_fragment_cases": len(fragment["cases"]),
          "precharge_precedes_native_call": True, "native_exception_auto_retry": False,
          "conditional_one_byte_fragmentation": {"prefix_bytes": prefix, "body_bytes": body,
              "logical_read_calls": calls_max, "requested_bytes": request_max,
              "best_worker_allocation_under_positive_split": best_worker_allocation,
              "loader_named_win32_charge": loader_native_charge, "minimum_cleanup_reserve": cleanup_min,
              "remaining_slots_before_other_calls": conditional_slots,
              "difference_to_fragmentation_calls": calls_max - conditional_slots},
          "conditional_scope": "algorithmic input-domain bound; reachability of a 4092-byte body and one-byte reads after the actual single completed pipe write is unproved",
          "loader_default_closed": True, "formal_native_starts": 0, "failed_w_workload_rerun": False,
          "scope_limit": "explicit ReadFile requests only; real W bootstrap, underlying native costs, wall time and joint budget remain unproved"}
with (here / "audit_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(record, fp, ensure_ascii=False, indent=2)
    fp.write("\n")
print(json.dumps({"state": record["state"], "conditional_calls": calls_max, "conditional_requests": request_max,
                  "conditional_call_gap": 154}))
