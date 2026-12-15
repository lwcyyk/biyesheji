"""Validate source-only rebinding against the published copies and path gates."""
import ast
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
old = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_ROOT_SOURCE_V1")
source_root = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PROJECT_INPUTS_V1")
old_root = Path(r"D:\毕业设计\auth-lifecycle")
allow = {"root_provider.py": {"ROOT"},
         "trusted_h.py": {"R56_ROOT", "VALIDATOR_SHA", "DRIVER", "RUNNER", "SUPERVISOR"},
         "targeted_validator.py": {"R56_ROOT", "DRIVER", "RUNNER", "SUPERVISOR"}}


def masked(tree, names):
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name) and node.targets[0].id in names:
            node.value = ast.Constant(value="__BOUND_VALUE__")
    return ast.dump(tree, include_attributes=False)


source_info = []
for name, names in allow.items():
    before, after = (old / name).read_bytes(), (here / name).read_bytes()
    assert masked(ast.parse(before), names) == masked(ast.parse(after), names)
    source_info.append({"name": name, "bytes": len(after), "sha256": hashlib.sha256(after).hexdigest(),
                        "changed_constants": sorted(names)})


def load(label, path):
    spec = importlib.util.spec_from_file_location(label, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[label] = module
    spec.loader.exec_module(module)
    module.runtime()
    return module


host = load("_r56_project_bind_host", here / "trusted_h.py")
leaf = load("_r56_project_bind_leaf", here / "targeted_validator.py")
assert host.VALIDATOR_SHA == hashlib.sha256((here / "targeted_validator.py").read_bytes()).hexdigest()
expected_root = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_ROOT_SOURCE_V2")
assert Path(host.R56_ROOT) == Path(leaf.R56_ROOT) == expected_root
inputs = (("DRIVER", Path("tests/test_dsat_runner_poison_classification.py"), "d578403369d3e65e8b0dec0748975f14cac9815cb4a80c856097fba269fbb238"),
          ("RUNNER", Path("scripts/run_dsat_current_build_regressions.py"), "245a35d4786fdf4e43b532d11a70a9db1b9be1d5d81d1f6a3f78e1ecfd96646f"),
          ("SUPERVISOR", Path("scripts/run_dsat_poison28_supervisor.py"), "2bb2c5daeca2b668f756978aa93f1d1cccad909a40c79e3836677a266bbc2777"))
rows = []
for symbol, relative, expected_sha in inputs:
    path, original = source_root / relative, old_root / relative
    assert Path(getattr(host, symbol)) == Path(getattr(leaf, symbol)) == path
    assert hashlib.sha256(path.read_bytes()).hexdigest() == expected_sha
    assert hashlib.sha256(original.read_bytes()).hexdigest() == expected_sha
    assert host.safe_path(path, "source") == path
    assert leaf.checked_path(path, access="input") == path
    rows.append({"symbol": symbol, "copy": str(path), "original": str(original), "sha256": expected_sha,
                 "host_allowed": True, "leaf_allowed": True})

for module, action in ((host, lambda: host.safe_path(source_root / "other.py", "source", exists=False)),
                       (leaf, lambda: leaf.checked_path(source_root / "other.py", exists=False, access="input"))):
    try:
        action()
    except module.AdmissionError:
        pass
    else:
        raise AssertionError("UNLISTED_PROJECT_SOURCE_ACCEPTED")

print(json.dumps({"state": "PASS_PROJECT_REBIND", "candidate_sources": source_info, "inputs": rows,
                  "unlisted_sources_rejected": True, "formal_native_starts": 0,
                  "main_called": False}, separators=(",", ":")))
