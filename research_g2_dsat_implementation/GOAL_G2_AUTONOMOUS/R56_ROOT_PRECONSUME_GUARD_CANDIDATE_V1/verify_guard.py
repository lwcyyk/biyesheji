"""Check pre-consumption handle admission using the actual Bridge implementation."""
import ast
import copy
import hashlib
import importlib.util
import json
import sys
import types
from pathlib import Path

here = Path(__file__).resolve().parent
old_root = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_ROOT_SOURCE_V2")
allowed = {"root_provider.py": {"ROOT"}, "trusted_h.py": {"R56_ROOT", "VALIDATOR_SHA"},
           "targeted_validator.py": {"R56_ROOT"}}


def normalized(tree, assignments, remove_guard=False):
    tree = copy.deepcopy(tree)
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name) and node.targets[0].id in assignments:
            node.value = ast.Constant(value="__BOUND_VALUE__")
    if remove_guard:
        main = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "main")
        body = next(node.body for node in main.body if isinstance(node, ast.Try))
        candidates = [i for i, node in enumerate(body) if isinstance(node, ast.With) and
                      any(isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute) and
                          call.func.attr == "admit_native" and len(call.args) == 1 and
                          isinstance(call.args[0], ast.Constant) and call.args[0].value == 9
                          for call in ast.walk(node))]
        assert len(candidates) == 1
        index = candidates[0]
        following = body[index + 1]
        assert isinstance(following, ast.Expr) and isinstance(following.value, ast.Call)
        assert isinstance(following.value.func, ast.Attribute) and following.value.func.attr == "publish"
        assert "consumed.json" in ast.unparse(following)
        del body[index]
    return ast.dump(tree, include_attributes=False)


source_info = []
for name, names in allowed.items():
    previous, current = (old_root / name).read_bytes(), (here / name).read_bytes()
    assert normalized(ast.parse(previous), names) == normalized(ast.parse(current), names, name == "root_provider.py")
    source_info.append({"name": name, "bytes": len(current), "sha256": hashlib.sha256(current).hexdigest()})
host = ast.parse((here / "trusted_h.py").read_bytes())
validator_sha = next(node.value.value for node in host.body if isinstance(node, ast.Assign) and
                     any(isinstance(target, ast.Name) and target.id == "VALIDATOR_SHA" for target in node.targets))
assert validator_sha == hashlib.sha256((here / "targeted_validator.py").read_bytes()).hexdigest()

path = here / "root_provider.py"
spec = importlib.util.spec_from_file_location("_r56_preconsume_fixture", path)
module = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = module
spec.loader.exec_module(module)
module.runtime()
tree = ast.parse(path.read_bytes())
main = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "main")
body = next(node.body for node in main.body if isinstance(node, ast.Try))
guard = next(node for node in body if isinstance(node, ast.With) and
             any(isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute) and call.func.attr == "admit_native"
                 and len(call.args) == 1 and isinstance(call.args[0], ast.Constant) and call.args[0].value == 9
                 for call in ast.walk(node)))
test_code = compile(ast.fix_missing_locations(ast.Module(body=[copy.deepcopy(guard)] + ast.parse("mark_consumed()").body,
                                                         type_ignores=[])), "<guard and synthetic consume>", "exec")
rows = []
for count, cap, native_count in ((0, 30, 0), (0, 31, 0), (88, 118, 0), (88, 119, 0), (0, 31, 1)):
    native = types.SimpleNamespace(handles=set(range(native_count)))
    ledger = module.Bridge(None, {}, native, {"handles": cap})
    ledger.live_handles = 18 + count
    ledger.pending_remote = 4
    marker = []
    env = {"protection": types.SimpleNamespace(ledger=ledger), "mark_consumed": lambda: marker.append(True)}
    try:
        exec(test_code, env)
        error = None
    except RuntimeError as failure:
        error = str(failure)
    required = 31 + count + native_count
    assert bool(marker) == (cap >= required)
    if cap < required:
        assert error == "ROOT_JOINT_NATIVE_SLOTS"
    rows.append({"runtime_rows": count, "cap": cap, "native_already_held": native_count,
                 "needed": required, "synthetic_consumed_writes": len(marker), "error": error})
print(json.dumps({"state": "PASS_PRECONSUME_HANDLE_GATE", "sources": source_info, "cases": rows,
                  "publication": "SYNTHETIC_MARKER_ONLY", "formal_native_starts": 0}, separators=(",", ":")))
