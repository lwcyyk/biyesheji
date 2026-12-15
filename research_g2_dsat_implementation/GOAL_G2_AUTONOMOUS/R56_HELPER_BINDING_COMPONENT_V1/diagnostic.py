"""Demonstrate missing helper component propagation without formal execution."""
import ast
import hashlib
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
GOAL = HERE.parent
paths = {
    "H": GOAL / "R56_DIRECT_HL_CANDIDATES_V1" / "h_direct_candidate.py",
    "L": GOAL / "R56_DIRECT_HL_CANDIDATES_V1" / "l_direct_candidate.py",
    "ROOT": GOAL / "R56_DIRECT_ROOT_COMPONENT_V5" / "root_provider_direct_candidate.py",
}
expected = {"H": "deb384c4a9bb87c8dd275eb334c46074cd014a01d98376a26e599ca9eb32204a",
            "L": "4f93f0e999a9eb6137a81a9a38f3f24435a5df4ca51baa0a89f8df78a3c58d5f",
            "ROOT": "537e2b7e3ea67e0b91655c34b858df9fda055c5b583eb5a96848f7be2b95502f"}
raw = {}
for key, path in paths.items():
    raw[key] = path.read_bytes()
    assert hashlib.sha256(raw[key]).hexdigest() == expected[key]


def load(key):
    module = types.ModuleType("_helper_diagnostic_" + key)
    module.__file__ = str(paths[key])
    sys.modules[module.__name__] = module
    exec(compile(raw[key], str(paths[key]), "exec"), module.__dict__)
    return module


h, l = load("H"), load("L")
for module in (h, l):
    module._DIRECT_COMPONENTS = {"sentinel": True}
    module.sys, module.types = sys, types
h.pinned = lambda _reference: raw["ROOT"]
l.read_pin = lambda _reference: raw["ROOT"]
reference = {"path": h.ROOT_PROVIDER_PATH}
tree = ast.parse(raw["H"])
run = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "run")
start = next(index for index, node in enumerate(run.body) if isinstance(node, ast.Import) and
             any(alias.name == "types" for alias in node.names))
end = next(index for index, node in enumerate(run.body[start:], start) if isinstance(node, ast.Expr) and
           isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Attribute) and
           isinstance(node.value.func.value, ast.Name) and node.value.func.value.id == "helper" and
           node.value.func.attr == "runtime")
snippet = ast.Module(body=run.body[start:end + 1], type_ignores=[])
ast.fix_missing_locations(snippet)
h.master = {"ROOT_provider": reference}
rows = {}
try:
    exec(compile(snippet, "<actual_h_helper_snippet>", "exec"), h.__dict__)
    raise AssertionError("H helper unexpectedly initialized")
except TypeError as error:
    rows["H"] = {"state": "FAIL_UNBOUND_HELPER", "error_type": type(error).__name__, "message": str(error)}
try:
    l.successor_provider({"_host": {"ROOT_provider": {"path": l.ROOT_PROVIDER_PATH}}})
    raise AssertionError("L helper unexpectedly initialized")
except TypeError as error:
    rows["L"] = {"state": "FAIL_UNBOUND_HELPER", "error_type": type(error).__name__, "message": str(error)}
result = {"schema": "r56-helper-binding-counterexample/1", "state": "CONFIRMED_INCOMPATIBILITY",
          "roles": rows, "formal_native_starts": 0,
          "scope_limit": "actual helper-load statements with in-memory reader; no formal entry or protected objects"}
with (HERE / "diagnostic_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps(result))
