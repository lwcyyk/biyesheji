"""Verify unchanged R56 functions and normalize the deliberate wiring edits."""
import ast
import copy
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_ROOT_SOURCE_V3\root_provider.py")
CANDIDATE = HERE / "root_provider_direct_candidate.py"
assert hashlib.sha256(BASE.read_bytes()).hexdigest() == "e8de7eb6b18f6123715f3e5a06dd9a04ddbea99794fd79797b9e51f9dc15cff2"
assert hashlib.sha256(CANDIDATE.read_bytes()).hexdigest() == "fee7cfe3ce644b8825d0283fb760159202204d2feaef7c0049148936b4e8fc65"
before, after = ast.parse(BASE.read_bytes()), ast.parse(CANDIDATE.read_bytes())


def dump(node):
    return ast.dump(node, include_attributes=False)


def functions(tree):
    return {node.name: node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}


def classes(tree):
    return {node.name: node for node in tree.body if isinstance(node, ast.ClassDef)}


def methods(cls):
    return {node.name: node for node in cls.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}


old_funcs, new_funcs = functions(before), functions(after)
assert old_funcs.keys() == new_funcs.keys()
for name in old_funcs.keys() - {"main"}:
    assert dump(old_funcs[name]) == dump(new_funcs[name]), name
old_classes, new_classes = classes(before), classes(after)
assert old_classes.keys() == new_classes.keys()
for name in old_classes.keys() - {"Protection"}:
    assert dump(old_classes[name]) == dump(new_classes[name]), name
old_methods, new_methods = methods(old_classes["Protection"]), methods(new_classes["Protection"])
assert new_methods.keys() == old_methods.keys() | {"open_direct_file"}
modified = {"__init__", "atomic_directory", "publish", "close"}
for name in old_methods.keys() - modified:
    assert dump(old_methods[name]) == dump(new_methods[name]), name

old_publish = old_methods["publish"].body
new_publish = new_methods["publish"].body
assert [dump(x) for x in old_publish[:1] + old_publish[3:]] == [dump(x) for x in new_publish[:1] + new_publish[2:]]
assert [dump(x) for x in old_methods["close"].body] == [dump(x) for x in new_methods["close"].body[:-1]]
assert "check_file_states" in dump(new_methods["close"].body[-1])

old_init = old_methods["__init__"]
new_init = copy.deepcopy(new_methods["__init__"])
assert new_init.args.args[-1].arg == "direct_components"
new_init.args.args.pop()
new_init.args.defaults.pop()
assert "DIRECT_COMPONENTS_UNBOUND" in dump(new_init.body[0])
del new_init.body[:2]
new_init.body = [node for node in new_init.body if not (
    isinstance(node, ast.Assign) and len(node.targets) == 1 and
    isinstance(node.targets[0], ast.Attribute) and node.targets[0].attr == "pending_files")]
assert dump(old_init) == dump(new_init)

main = copy.deepcopy(new_funcs["main"])
assert isinstance(main.body[0], ast.If) and "DIRECT_COMPONENTS_UNQUALIFIED" in dump(main.body[0])
del main.body[0]


class NormalizeMain(ast.NodeTransformer):
    def visit_Call(self, node):
        self.generic_visit(node)
        if isinstance(node.func, ast.Name) and node.func.id == "Protection":
            found = [item for item in node.keywords if item.arg == "direct_components"]
            assert len(found) == 1 and isinstance(found[0].value, ast.Name) and found[0].value.id == "_DIRECT_COMPONENTS"
            node.keywords = [item for item in node.keywords if item.arg != "direct_components"]
        return node

    def visit_Assign(self, node):
        self.generic_visit(node)
        if (len(node.targets) == 1 and isinstance(node.targets[0], ast.Name) and node.targets[0].id == "digest_writer"
                and isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Attribute)
                and node.value.func.attr == "open_direct_file"):
            return ast.parse("digest_writer = protection.api.open(digest_path, 0xc0020080, create=True, sddl=PROTECTED_SD)\nprotection.pins.append(digest_writer)").body
        return node


main = NormalizeMain().visit(main)
assert dump(main) == dump(old_funcs["main"])
candidate_marker = [node for node in after.body if isinstance(node, ast.Assign) and
                    any(isinstance(target, ast.Name) and target.id == "_DIRECT_COMPONENTS" for target in node.targets)]
assert len(candidate_marker) == 1 and isinstance(candidate_marker[0].value, ast.Constant) and candidate_marker[0].value.value is None

result = {"schema": "r56-direct-root-ast-audit/1", "state": "PASS_SCOPED_STATIC_AUDIT",
          "unchanged_top_level_functions": len(old_funcs) - 1,
          "unchanged_other_classes": len(old_classes) - 1,
          "unchanged_protection_methods": len(old_methods) - len(modified),
          "normalized_init_publish_close_main_match": True,
          "replaced_atomic_directory": True, "added_direct_file_method": True,
          "entry_unbound_default": True, "formal_native_starts": 0,
          "scope_limit": "AST comparison; source provenance, runtime integration and full budget remain separate"}
with (HERE / "ast_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps(result))
