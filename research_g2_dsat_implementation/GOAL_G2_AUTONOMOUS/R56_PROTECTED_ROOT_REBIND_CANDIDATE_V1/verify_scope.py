"""Check the rebinding and path allowlists with a synthetic filesystem view."""
import ast
import hashlib
import importlib.util
import json
import stat
import sys
import types
from pathlib import Path

here = Path(__file__).resolve().parent
old = here.parent / "R56_PROTECTED_RUNTIME_REBIND_CANDIDATE_V1"
allowed = {"root_provider.py": ({"ROOT"}, set()),
           "trusted_h.py": ({"R56_ROOT", "VALIDATOR_SHA"}, {"safe_path"}),
           "targeted_validator.py": ({"R56_ROOT"}, {"checked_path"})}


def mask(tree, assignments, functions):
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name) and node.targets[0].id in assignments:
            node.value = ast.Constant(value="__BOUND_VALUE__")
        if isinstance(node, ast.FunctionDef) and node.name in functions:
            node.body = [ast.Pass()]
    return ast.dump(tree, include_attributes=False)


sources = []
for name, (assignments, functions) in allowed.items():
    previous, current = (old / name).read_bytes(), (here / name).read_bytes()
    assert mask(ast.parse(previous), assignments, functions) == mask(ast.parse(current), assignments, functions)
    sources.append({"name": name, "bytes": len(current), "sha256": hashlib.sha256(current).hexdigest(),
                    "changed_assignments": sorted(assignments), "changed_functions": sorted(functions)})


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    module.runtime()
    return module


host = load("_r56_root_scope_host", here / "trusted_h.py")
leaf = load("_r56_root_scope_leaf", here / "targeted_validator.py")
assert host.VALIDATOR_SHA == hashlib.sha256((here / "targeted_validator.py").read_bytes()).hexdigest()
new_root = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_ROOT_SOURCE_V1")
assert host.R56_ROOT == leaf.R56_ROOT == str(new_root)

calls = []
def fake_io(operation, action, *args, **kwargs):
    calls.append(operation)
    if operation == "exists":
        return True
    if operation == "lstat":
        return types.SimpleNamespace(st_mode=stat.S_IFDIR, st_file_attributes=0, st_ino=1, st_dev=1)
    raise AssertionError("UNEXPECTED_IO:" + operation)

host.io_call = leaf.io_call = fake_io
tests = [
    ("host_exact_ticket", lambda: host.safe_path(new_root / "root-ticket.json", "control"), True),
    ("host_other_control_outside_research", lambda: host.safe_path(new_root / "other.json", "control"), False),
    ("host_research_control", lambda: host.safe_path(Path(host.BASE) / "existing.json", "control"), True),
    ("host_exact_provider", lambda: host.safe_path(new_root / "root_provider.py", "source"), True),
    ("host_other_source", lambda: host.safe_path(new_root / "other.py", "source"), False),
    ("host_provider_suffix", lambda: host.safe_path(new_root / "root_provider.py.extra", "source"), False),
    ("leaf_exact_provider", lambda: leaf.checked_path(new_root / "root_provider.py", access="input"), True),
    ("leaf_exact_self", lambda: leaf.checked_path(new_root / "targeted_validator.py", access="input"), True),
    ("leaf_other_source", lambda: leaf.checked_path(new_root / "other.py", access="input"), False),
    ("leaf_provider_suffix", lambda: leaf.checked_path(new_root / "root_provider.py.extra", access="input"), False),
    ("host_ticket_ads", lambda: host.safe_path(str(new_root / "root-ticket.json") + ":alternate", "control"), False),
    ("leaf_parent_traversal", lambda: leaf.checked_path(str(new_root) + r"\..\other.py", access="input"), False),
]
rows = []
for label, action, wanted in tests:
    calls.clear()
    try:
        value, error = str(action()), None
    except Exception as failure:
        value, error = None, type(failure).__name__ + ":" + str(failure)
    accepted = error is None
    assert accepted == wanted, (label, error)
    if not wanted:
        assert not calls, (label, calls)
    rows.append({"case": label, "accepted": accepted, "error": error, "synthetic_metadata_calls": len(calls)})
print(json.dumps({"state": "PASS_ROOT_REBIND_SCOPE_FIXTURE", "sources": sources, "cases": rows,
                  "filesystem_model": "SYNTHETIC_METADATA", "formal_native_starts": 0}, separators=(",", ":")))
