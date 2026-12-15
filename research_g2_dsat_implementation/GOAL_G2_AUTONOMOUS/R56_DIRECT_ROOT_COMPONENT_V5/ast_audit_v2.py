"""Audit direct ROOT memory seams and execute its bootstrap-accounting branch."""
import ast
import copy
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
GOAL = HERE.parent
paths = {
    "old_root": (GOAL / "R56_DIRECT_ROOT_COMPONENT_V3" / "root_provider_direct_candidate.py", "70e537c315f2b7acbb97b8399f900530ba9c029ce6e5627dba25b1410ecaae5f"),
    "root": (HERE / "root_provider_direct_candidate.py", "537e2b7e3ea67e0b91655c34b858df9fda055c5b583eb5a96848f7be2b95502f"),
    "old_native": (GOAL / "R56_HL_DIRECT_NATIVE_COMPONENT_V2" / "r56_native_direct.py", "9ff20ca2d8fd0937c9e018a802082814fbea25a81a05d6461c1e1fc977970fb7"),
    "native": (GOAL / "R56_HL_DIRECT_NATIVE_COMPONENT_V3" / "r56_native_direct.py", "3c87bbf0840f622ec179426eb212760d5dd243ef037701a469fe488eacd75ea9"),
}
trees = {}
for key, (path, digest) in paths.items():
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == digest
    trees[key] = ast.parse(raw)


def dump(node):
    return ast.dump(node, include_attributes=False)


def named(tree, kind):
    return {node.name: node for node in tree.body if isinstance(node, kind)}


old, new = trees["old_root"], trees["root"]
old_f, new_f = named(old, ast.FunctionDef), named(new, ast.FunctionDef)
old_c, new_c = named(old, ast.ClassDef), named(new, ast.ClassDef)
assert old_f.keys() == new_f.keys() and old_c.keys() == new_c.keys()
changed = {"runtime", "read_manifest_bootstrap", "root_job_snapshot", "main"}
for name in old_f.keys() - changed:
    assert dump(old_f[name]) == dump(new_f[name]), name
for name in old_c:
    assert dump(old_c[name]) == dump(new_c[name]), name
assert "ctypes" not in [alias.name for node in new_f["runtime"].body if isinstance(node, ast.Import) for alias in node.names]
assert "ROOT_PIDS" in dump(new_f["root_job_snapshot"])
assert "ctypes.Structure" not in ast.unparse(new_f["root_job_snapshot"])
assert "DIRECT_COMPONENTS_UNQUALIFIED" in dump(new_f["main"].body[0])


class RemoveRootPids(ast.NodeTransformer):
    def visit_Assign(self, node):
        if any(isinstance(t, ast.Attribute) and t.attr == "ROOT_PIDS" for t in node.targets):
            return None
        return self.generic_visit(node)


normalized = RemoveRootPids().visit(copy.deepcopy(trees["native"]))
assert dump(normalized) == dump(trees["old_native"])

main = new_f["main"]
branches = [node for node in main.body if isinstance(node, ast.If) and
            isinstance(node.test, ast.Compare) and isinstance(node.test.left, ast.Name) and
            node.test.left.id == "manifest_bootstrap" and "ROOT_BOOTSTRAP_SLOT_UNKNOWN" in dump(node)]
assert len(branches) == 1
branch = ast.Module(body=[copy.deepcopy(branches[0])], type_ignores=[])
ast.fix_missing_locations(branch)
code = compile(branch, "<bootstrap-accounting-branch>", "exec")


class Budget:
    def __init__(self):
        self.win32 = 0

    def take(self, name, amount):
        assert name == "win32"
        self.win32 += amount


def need(value, message):
    if not value:
        raise RuntimeError(message)


def check(manifest, state):
    budget = Budget()
    context = {"manifest_bootstrap": manifest, "_DIRECT_BOOTSTRAP_PENDING": {"state": state},
               "budget": budget, "need": need}
    try:
        exec(code, context)
        return {"state": "RETURNED", "win32": budget.win32}
    except RuntimeError as error:
        return {"state": str(error), "win32": budget.win32}


cases = {"acknowledged": check({}, "ACKNOWLEDGED"), "unknown": check({}, "CALL_DISPATCHING"),
         "no_bootstrap": check(None, "CALL_DISPATCHING")}
assert cases == {"acknowledged": {"state": "RETURNED", "win32": 1},
                 "unknown": {"state": "ROOT_BOOTSTRAP_SLOT_UNKNOWN", "win32": 0},
                 "no_bootstrap": {"state": "RETURNED", "win32": 0}}
result = {"schema": "r56-direct-root-memory-accounting-ast/1", "state": "PASS_SCOPED_STATIC_AUDIT",
          "unchanged_root_functions": len(old_f) - len(changed), "unchanged_root_classes": len(old_c),
          "native_only_root_pids_added": True, "default_entry_unbound": True,
          "bootstrap_accounting_cases": cases, "formal_native_starts": 0,
          "scope_limit": "static comparison and isolated accounting branch; full runtime/resource proof remains open"}
with (HERE / "ast_actual_v2.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps(result))
