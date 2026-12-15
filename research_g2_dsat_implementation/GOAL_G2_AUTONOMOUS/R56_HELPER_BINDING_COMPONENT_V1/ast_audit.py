"""Verify each H/L successor adds only the helper binding statement."""
import ast
import copy
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
GOAL = HERE.parent
expected = {
    ("V1", "H"): ("R56_DIRECT_HL_CANDIDATES_V1/h_direct_candidate.py", "deb384c4a9bb87c8dd275eb334c46074cd014a01d98376a26e599ca9eb32204a"),
    ("V2", "H"): ("R56_DIRECT_HL_CANDIDATES_V2/h_direct_candidate.py", "d26941ac3aeafedd4dab08c3fa73a04dc715dad540a48698bc0f8fed7072dff8"),
    ("V1", "L"): ("R56_DIRECT_HL_CANDIDATES_V1/l_direct_candidate.py", "4f93f0e999a9eb6137a81a9a38f3f24435a5df4ca51baa0a89f8df78a3c58d5f"),
    ("V2", "L"): ("R56_DIRECT_HL_CANDIDATES_V2/l_direct_candidate.py", "7bf8c6c5d365dd5d2b5a49a226f806dfdeb4facc3ba2014ee90ee8cd7e32fe1c"),
}
trees = {}
for key, (name, digest) in expected.items():
    raw = (GOAL / name).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == digest
    trees[key] = ast.parse(raw)


def dump(node):
    return ast.dump(node, include_attributes=False)


class RemoveBinding(ast.NodeTransformer):
    def __init__(self, target):
        self.target, self.removed = target, 0

    def visit_Assign(self, node):
        if (len(node.targets) == 1 and isinstance(node.targets[0], ast.Attribute) and
                isinstance(node.targets[0].value, ast.Name) and node.targets[0].value.id == self.target and
                node.targets[0].attr == "_DIRECT_COMPONENTS" and isinstance(node.value, ast.Name) and
                node.value.id == "_DIRECT_COMPONENTS"):
            self.removed += 1
            return None
        return self.generic_visit(node)


rows = {}
for role, target in (("H", "helper"), ("L", "module")):
    transform = RemoveBinding(target)
    normalized = transform.visit(copy.deepcopy(trees[("V2", role)]))
    assert transform.removed == 1 and dump(normalized) == dump(trees[("V1", role)])
    rows[role] = {"binding_statements_added": transform.removed, "all_other_ast_unchanged": True}
result = {"schema": "r56-helper-binding-ast-audit/1", "state": "PASS_SCOPED_STATIC_AUDIT",
          "roles": rows, "formal_native_starts": 0,
          "scope_limit": "AST equivalence only; trusted component source and process entry remain unproved"}
with (HERE / "ast_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps(result))
