"""Check path gates against the published source directory; never call main."""
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

root = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_ROOT_SOURCE_V3")
python = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V1\python.exe")
sources = [("root", "root_provider.py", "e8de7eb6b18f6123715f3e5a06dd9a04ddbea99794fd79797b9e51f9dc15cff2"),
           ("host", "trusted_h.py", "46c5abc1d87bbeb897619d65077b6f4c421bef187c9c72202c465f172811dece"),
           ("leaf", "targeted_validator.py", "49362c149d65b9c2179baa585b2af761b9c11e8e1791e99444eefd0acc5e0faf")]
assert Path(sys.executable) == python
modules = {}
for label, name, expected in sources:
    path = root / name
    assert hashlib.sha256(path.read_bytes()).hexdigest() == expected
    spec = importlib.util.spec_from_file_location("_r56_published_scope_" + label, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    module.runtime()
    modules[label] = module
assert all(Path(module.PYTHON) == python for module in modules.values())
assert Path(modules["root"].ROOT) == root
assert Path(modules["host"].R56_ROOT) == root == Path(modules["leaf"].R56_ROOT)
assert modules["host"].VALIDATOR_SHA == sources[2][2]
import ast
tree = ast.parse((root / "root_provider.py").read_bytes())
main = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "main")
body = next(node.body for node in main.body if isinstance(node, ast.Try))
index = next(i for i, node in enumerate(body) if isinstance(node, ast.With) and
             any(isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute) and call.func.attr == "admit_native"
                 and len(call.args) == 1 and isinstance(call.args[0], ast.Constant) and call.args[0].value == 9
                 for call in ast.walk(node)))
assert isinstance(body[index + 1], ast.Expr) and "consumed.json" in ast.unparse(body[index + 1])
host, leaf = modules["host"], modules["leaf"]
assert not (root / "root-ticket.json").exists()
cases = [
    ("host_provider", lambda: host.safe_path(root / "root_provider.py", "source"), True),
    ("host_self", lambda: host.safe_path(root / "trusted_h.py", "source"), True),
    ("host_validator", lambda: host.safe_path(root / "targeted_validator.py", "source"), True),
    ("host_future_ticket", lambda: host.safe_path(root / "root-ticket.json", "control", exists=False), True),
    ("host_other_control", lambda: host.safe_path(root / "other.json", "control", exists=False), False),
    ("host_other_source", lambda: host.safe_path(root / "other.py", "source", exists=False), False),
    ("leaf_provider", lambda: leaf.checked_path(root / "root_provider.py", access="input"), True),
    ("leaf_self", lambda: leaf.checked_path(root / "targeted_validator.py", access="input"), True),
    ("leaf_other_source", lambda: leaf.checked_path(root / "other.py", exists=False, access="input"), False),
]
project_inputs = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PROJECT_INPUTS_V1")
for symbol in ("DRIVER", "RUNNER", "SUPERVISOR"):
    path = Path(getattr(host, symbol))
    assert path == Path(getattr(leaf, symbol)) and path.is_relative_to(project_inputs)
    cases.append(("host_" + symbol.lower(), lambda path=path: host.safe_path(path, "source"), True))
    cases.append(("leaf_" + symbol.lower(), lambda path=path: leaf.checked_path(path, access="input"), True))
cases.append(("host_unlisted_project", lambda: host.safe_path(project_inputs / "other.py", "source", exists=False), False))
cases.append(("leaf_unlisted_project", lambda: leaf.checked_path(project_inputs / "other.py", exists=False, access="input"), False))
rows = []
for label, action, expected in cases:
    try:
        actual, error = str(action()), None
    except Exception as exception:
        actual, error = None, type(exception).__name__ + ":" + str(exception)
    assert (error is None) == expected, (label, error)
    rows.append({"case": label, "accepted": error is None, "error": error})
print(json.dumps({"state": "PASS_PUBLISHED_SCOPE", "cases": rows,
    "host_counter": dict(host.IO_STATE), "leaf_counter": dict(leaf.PRE_IO),
    "formal_native_starts": 0, "main_called": False}, separators=(",", ":")))
