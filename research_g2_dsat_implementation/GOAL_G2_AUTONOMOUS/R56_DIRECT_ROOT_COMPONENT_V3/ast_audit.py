"""Audit the isolated ROOT direct-SDK wiring and declared method surface."""
import ast
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
GOAL = HERE.parent
files = {
    "before": (GOAL / "R56_DIRECT_ROOT_COMPONENT_V2" / "root_provider_direct_candidate.py", "4c7fdc7634ea95c2f9b95f4ab61ab6ce6953ad2237ea0e63748e7eb445662067"),
    "after": (HERE / "root_provider_direct_candidate.py", "70e537c315f2b7acbb97b8399f900530ba9c029ce6e5627dba25b1410ecaae5f"),
    "sdk": (GOAL / "R56_DIRECT_SDK_COMPONENT_V9" / "direct_sdk.py", "89c95210adbf9e613bfd37622f1f9325e17b3e46d2fdc01ba81bec5c4a75f6bb"),
}
trees = {}
for key, (path, digest) in files.items():
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == digest
    trees[key] = ast.parse(raw)


def dump(node):
    return ast.dump(node, include_attributes=False)


def named(tree, kind):
    return {node.name: node for node in tree.body if isinstance(node, kind)}


before, after = trees["before"], trees["after"]
old_functions, new_functions = named(before, ast.FunctionDef), named(after, ast.FunctionDef)
old_classes, new_classes = named(before, ast.ClassDef), named(after, ast.ClassDef)
assert new_functions.keys() == old_functions.keys() | {"validate_direct_final"}
assert new_classes.keys() == old_classes.keys()
changed_functions = {"final_account", "independent_artifacts", "main"}
for name in old_functions.keys() - changed_functions:
    assert dump(old_functions[name]) == dump(new_functions[name]), name
for name in old_classes.keys() - {"Protection"}:
    assert dump(old_classes[name]) == dump(new_classes[name]), name
old_methods = named(old_classes["Protection"], ast.FunctionDef)
new_methods = named(new_classes["Protection"], ast.FunctionDef)
assert old_methods.keys() == new_methods.keys()
changed_methods = {"__init__", "protected", "export_pin", "close"}
for name in old_methods.keys() - changed_methods:
    assert dump(old_methods[name]) == dump(new_methods[name]), name

api_names = set()
for node in ast.walk(after):
    if not isinstance(node, ast.Attribute) or not isinstance(node.value, ast.Attribute):
        continue
    base = node.value
    if isinstance(base.value, ast.Name) and base.attr == "api" and base.value.id in ("self", "protection"):
        api_names.add(node.attr)
sdk_class = named(trees["sdk"], ast.ClassDef)["Win32"]
sdk_methods = set(named(sdk_class, ast.FunctionDef))
assert api_names <= sdk_methods, sorted(api_names - sdk_methods)
assert {"open", "token", "linked_ordinary_token", "pipe"} <= sdk_methods
sdk_top = set(named(trees["sdk"], ast.ClassDef)) | set(named(trees["sdk"], ast.FunctionDef))
sdk_constants = {target.id for node in trees["sdk"].body if isinstance(node, ast.Assign)
                 for target in node.targets if isinstance(target, ast.Name)}
assert {"OwnedHandle", "hash_and_pin"} <= sdk_top
assert {"OWNER_SID", "TRUSTED_INSTALLER_SID"} <= sdk_constants
assert "DIRECT_COMPONENTS_UNQUALIFIED" in dump(new_functions["main"].body[0])
assert "local_resolution" in dump(new_methods["close"])
assert "4096" in dump(new_functions["final_account"])

result = {"schema": "r56-direct-root-sdk-ast-audit/1", "state": "PASS_SCOPED_STATIC_AUDIT",
          "unchanged_top_functions": len(old_functions) - len(changed_functions),
          "unchanged_other_classes": len(old_classes) - 1,
          "unchanged_protection_methods": len(old_methods) - len(changed_methods),
          "changed_functions": sorted(changed_functions), "changed_protection_methods": sorted(changed_methods),
          "added_functions": ["validate_direct_final"], "referenced_api_methods": sorted(api_names),
          "all_named_api_methods_present": True, "entry_unbound_default": True,
          "final_report_cap_remains_4096": True, "formal_native_starts": 0,
          "scope_limit": "AST names and unchanged bodies; semantic equivalence and runtime provenance require separate evidence"}
with (HERE / "ast_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps(result))
