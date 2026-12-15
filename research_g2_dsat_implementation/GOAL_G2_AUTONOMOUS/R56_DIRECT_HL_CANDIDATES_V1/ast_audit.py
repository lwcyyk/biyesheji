"""Compare isolated H/L candidates and the direct-ROOT receipt successor."""
import ast
import copy
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_ROOT_SOURCE_V3")
GOAL = HERE.parent
files = {
    "H_before": (BASE / "trusted_h.py", "46c5abc1d87bbeb897619d65077b6f4c421bef187c9c72202c465f172811dece"),
    "L_before": (BASE / "targeted_validator.py", "49362c149d65b9c2179baa585b2af761b9c11e8e1791e99444eefd0acc5e0faf"),
    "H_after": (HERE / "h_direct_candidate.py", "deb384c4a9bb87c8dd275eb334c46074cd014a01d98376a26e599ca9eb32204a"),
    "L_after": (HERE / "l_direct_candidate.py", "4f93f0e999a9eb6137a81a9a38f3f24435a5df4ca51baa0a89f8df78a3c58d5f"),
    "R_before": (GOAL / "R56_DIRECT_ROOT_COMPONENT_V1" / "root_provider_direct_candidate.py", "fee7cfe3ce644b8825d0283fb760159202204d2feaef7c0049148936b4e8fc65"),
    "R_after": (GOAL / "R56_DIRECT_ROOT_COMPONENT_V2" / "root_provider_direct_candidate.py", "4c7fdc7634ea95c2f9b95f4ab61ab6ce6953ad2237ea0e63748e7eb445662067"),
}
trees = {}
for name, (path, digest) in files.items():
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == digest
    trees[name] = ast.parse(raw)


def dump(node):
    return ast.dump(node, include_attributes=False)


def functions(tree):
    return {n.name: n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}


def classes(tree):
    return {n.name: n for n in tree.body if isinstance(n, ast.ClassDef)}


class Normalize(ast.NodeTransformer):
    def visit_BoolOp(self, node):
        self.generic_visit(node)
        node.values = [v for v in node.values if not (isinstance(v, ast.UnaryOp) and isinstance(v.op, ast.Not)
                       and isinstance(v.operand, ast.Attribute) and isinstance(v.operand.value, ast.Name)
                       and v.operand.value.id == "native" and v.operand.attr == "native_return_slots")]
        return node

    def visit_Call(self, node):
        self.generic_visit(node)
        node.keywords = [k for k in node.keywords if k.arg != "direct_components"]
        return node

    def visit_Dict(self, node):
        self.generic_visit(node)
        pairs = [(k, v) for k, v in zip(node.keys, node.values)
                 if not (isinstance(k, ast.Constant) and k.value == "native_return_slots_pending")]
        node.keys, node.values = [p[0] for p in pairs], [p[1] for p in pairs]
        return node


summary = {}
for role, changed, runtime_index in (("H", {"runtime", "read_root_digest", "reap_and_close", "run", "main"}, 3),
                                     ("L", {"runtime", "launcher_cleanup", "run_launcher", "main"}, 2)):
    old, new = trees[role + "_before"], trees[role + "_after"]
    old_f, new_f = functions(old), functions(new)
    old_c, new_c = classes(old), classes(new)
    assert old_f.keys() == new_f.keys() and old_c.keys() == new_c.keys()
    for name in old_c:
        assert dump(old_c[name]) == dump(new_c[name]), (role, name)
    for name in old_f.keys() - changed:
        assert dump(old_f[name]) == dump(new_f[name]), (role, name)
    for name in changed - {"runtime", "read_root_digest", "main"}:
        assert dump(old_f[name]) == dump(Normalize().visit(copy.deepcopy(new_f[name]))), (role, name)
    main = copy.deepcopy(new_f["main"])
    assert isinstance(main.body[0], ast.If) and "DIRECT_COMPONENTS_UNQUALIFIED" in dump(main.body[0])
    del main.body[0]
    assert dump(main) == dump(old_f["main"])
    runtime = copy.deepcopy(new_f["runtime"])
    assert "install" in dump(runtime.body[-1]) and "_DIRECT_COMPONENTS" in dump(runtime.body[-1])
    runtime.body.pop()
    imports = [n for n in runtime.body if isinstance(n, ast.Import)]
    assert imports and "ctypes" not in [a.name for a in imports[0].names]
    imports[0].names.insert(runtime_index, ast.alias(name="ctypes"))
    assert dump(runtime) == dump(old_f["runtime"])
    marker = [n for n in new.body if isinstance(n, ast.Assign) and any(
        isinstance(t, ast.Name) and t.id == "_DIRECT_COMPONENTS" for t in n.targets)]
    assert len(marker) == 1 and isinstance(marker[0].value, ast.Constant) and marker[0].value.value is None
    summary[role] = {"unchanged_functions": len(old_f) - len(changed), "unchanged_classes": len(old_c),
                     "normalized_changed_functions": len(changed) - (2 if role == "H" else 1),
                     "entry_unbound_default": True, "cleanup_checks_return_slots": True}

old_r, new_r = trees["R_before"], trees["R_after"]
old_f, new_f = functions(old_r), functions(new_r)
assert old_f.keys() == new_f.keys() and classes(old_r).keys() == classes(new_r).keys()
for name in old_f.keys() - {"creation_slot_receipt"}:
    assert dump(old_f[name]) == dump(new_f[name]), name
for name in classes(old_r):
    assert dump(classes(old_r)[name]) == dump(classes(new_r)[name]), name

result = {"schema": "r56-direct-hl-candidates-ast-audit/1", "state": "PASS_SCOPED_STATIC_AUDIT",
          "roles": summary, "root_only_receipt_function_changed": True,
          "formal_native_starts": 0,
          "scope_limit": "syntactic comparison; dynamic monkeypatch, trusted loading and formal source rebinding remain separate"}
with (HERE / "ast_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps(result))
