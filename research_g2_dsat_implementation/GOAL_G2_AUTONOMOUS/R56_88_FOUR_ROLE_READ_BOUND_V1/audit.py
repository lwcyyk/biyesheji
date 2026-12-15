"""Check the named four-role full-catalogue lower bound without launching it."""
import ast
import hashlib
import json
import os
from pathlib import Path

here = Path(__file__).resolve().parent
base = here.parent
output = here / "actual.json"
assert not output.exists()
plan_path = base / "R56_RUNTIME_PUBLICATION_V1" / "plan.json"
plan_raw = plan_path.read_bytes()
assert hashlib.sha256(plan_raw).hexdigest() == "1ae081f0af13dcfc8dded99302aefb8e1cb3e55ec9bcf1f9e2b08a43dcc4c00f"
plan = json.loads(plan_raw)
assert len(plan["source_files"]) == 88 and len({r["target"].casefold() for r in plan["source_files"]}) == 88
assert sum(row["bytes"] for row in plan["source_files"]) == 9799773
root = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_ROOT_SOURCE_V3")
paths = {"ROOT": (root / "root_provider.py", "e8de7eb6b18f6123715f3e5a06dd9a04ddbea99794fd79797b9e51f9dc15cff2"),
         "H": (root / "trusted_h.py", "46c5abc1d87bbeb897619d65077b6f4c421bef187c9c72202c465f172811dece"),
         "L_W": (root / "targeted_validator.py", "49362c149d65b9c2179baa585b2af761b9c11e8e1791e99444eefd0acc5e0faf")}
trees = {}
for role, (path, expected) in paths.items():
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == expected
    trees[role] = ast.parse(raw)


def function(tree, name):
    return next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name)


def loop_matching(fn, collection, method):
    matches = []
    for node in ast.walk(fn):
        if isinstance(node, ast.For) and collection in ast.unparse(node.iter):
            if any(isinstance(call, ast.Call) and
                   ((isinstance(call.func, ast.Attribute) and call.func.attr == method) or
                    (isinstance(call.func, ast.Name) and call.func.id == method))
                   for call in ast.walk(node)):
                matches.append(node.lineno)
    assert len(matches) == 1, (collection, method, matches)
    return matches[0]


root_line = loop_matching(function(trees["ROOT"], "main"), "proof['runtime_files']", "pin_source")
host_line = loop_matching(function(trees["H"], "admit"), "runtime_certificate['files']", "pinned")
leaf_line = loop_matching(function(trees["L_W"], "validate_policy"), "catalogue.values()", "read_pin")
leaf_main = function(trees["L_W"], "main")
assert any(isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "validate_policy" and
           len(n.args) == 2 and ast.unparse(n.args[1]) == "args.mode" for n in ast.walk(leaf_main))
assert "run_launcher(policy) if args.mode == 'launcher' else run_worker(policy, args.bootstrap_handle)" in ast.unparse(leaf_main)
per_role = sum(row["bytes"] for row in plan["source_files"])
total = 4 * per_role
cap = 33554432
assert total == 39199092 and total - cap == 5644660
result = {"schema": "r56-four-role-full-runtime-lower-bound/1", "state": "CONDITIONAL_EXCLUSION",
          "assumptions": ["ROOT proof.runtime_files lists the same 88 published files",
                          "H runtime_certificate.files lists those 88 files",
                          "L and W runtime_lock.files each list those 88 files",
                          "the source-read contract charges each actual role read once"],
          "files": 88, "bytes_per_role": per_role,
          "role_body_lower_bounds": {role: per_role for role in ("ROOT", "H", "L", "W")},
          "body_total": total, "global_cap": cap, "conditional_gap": total - cap,
          "excluded_from_lower_bound": ["EOF requests", "other fixed sources", "metadata", "loader IO", "failure and cleanup"],
          "code_lines": {"ROOT_runtime_pin_loop": root_line, "H_runtime_pin_loop": host_line,
                         "L_and_W_runtime_read_loop": leaf_line},
          "actual_formal_excess": "UNKNOWN", "formal_native_starts": 0}
with output.open("x", encoding="utf-8", newline="\n") as stream:
    json.dump(result, stream, indent=2)
    stream.flush()
    os.fsync(stream.fileno())
print(json.dumps(result, separators=(",", ":")))
