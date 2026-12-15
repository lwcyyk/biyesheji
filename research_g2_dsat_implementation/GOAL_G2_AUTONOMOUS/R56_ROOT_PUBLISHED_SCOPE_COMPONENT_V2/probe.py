"""Check path gates against the published source directory; never call main."""
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

root = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_ROOT_SOURCE_V2")
python = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V1\python.exe")
sources = [("root", "root_provider.py", "281a3753d7f99f49c87f5d035dc0b9d9976e3fb14ae84d8c3b8a612cf4dec735"),
           ("host", "trusted_h.py", "e5f4f11b36e6ff3a5980f85018d11ab8c7dc3535857627a5960033e8a70fd9af"),
           ("leaf", "targeted_validator.py", "323592757dc9318fcde8d26249a09fe5c0a54a454d24c8e8a4b38b26aa3c4769")]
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
