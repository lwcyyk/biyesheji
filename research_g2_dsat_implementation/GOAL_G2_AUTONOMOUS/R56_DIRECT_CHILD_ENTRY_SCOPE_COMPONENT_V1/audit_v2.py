"""Read-only audit of V2 child entry and exact component-path admission."""
import ast
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import types

here = Path(__file__).resolve().parent
goal = here.parent
source_dir = goal / "R56_DIRECT_REBIND_COMPONENT_V2"
expected = {
    "root_provider.py": "82c9d064306f85fcf6af8761ca764e54b154f4cb607e06e51192a275c4f6cdd8",
    "trusted_h.py": "a0dc2ea1324026b1a2c8358cc411ce00b4282cc1866777aa11ffad896c82c17e",
    "targeted_validator.py": "249deed5d325acf40d5ea464001c1fdb11e5af03afb88bf7ae910bd864fca64e",
}
modules, trees, refs = {}, {}, {}
for name, digest in expected.items():
    path = source_dir / name
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == digest
    tree = ast.parse(raw)
    module = types.ModuleType("_r56_scope_audit_" + path.stem)
    module.__file__ = str(path)
    sys.modules[module.__name__] = module
    exec(compile(tree, str(path), "exec"), module.__dict__)
    modules[name], trees[name] = module, tree
    refs[name] = {"path": str(path), "bytes": len(raw), "sha256": digest}

entries = {}
for name, tree in trees.items():
    main = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "main")
    guard = main.body[0]
    assert isinstance(guard, ast.If) and ast.unparse(guard.test) == "_DIRECT_COMPONENTS is None"
    assert len(guard.body) == 1 and isinstance(guard.body[0], ast.Raise)
    try:
        modules[name].main([])
        raise AssertionError("entry unexpectedly accepted")
    except RuntimeError as error:
        assert str(error) == "DIRECT_COMPONENTS_UNQUALIFIED"
    entries[name] = {"unbound_actual": "DIRECT_COMPONENTS_UNQUALIFIED", "guard_line": guard.lineno}

launches = {}
for name, expected_symbol, expected_mode in (("root_provider.py", "HOST", None),
                                              ("trusted_h.py", "VALIDATOR", "launcher"),
                                              ("targeted_validator.py", "SELF", "worker")):
    assignments = [n for n in ast.walk(trees[name]) if isinstance(n, ast.Assign)
                   and any(isinstance(t, ast.Name) and t.id == "argv" for t in n.targets)
                   and isinstance(n.value, ast.List)]
    matches = []
    for node in assignments:
        values = [ast.unparse(x) for x in node.value.elts]
        if expected_symbol in values and (expected_mode is None or repr(expected_mode) in values):
            matches.append({"line": node.lineno, "elements": values})
    assert len(matches) == 1
    launches[name] = matches[0]

future_root = modules["trusted_h.py"].R56_ROOT
candidate_paths = [future_root + r"\direct_loader.py", future_root + r"\driver_import_guard.py",
                   future_root + r"\g2_platform_abi.cp312-win_amd64.pyd"]
scope_rows = []
for name, function, access, expected_error in (("trusted_h.py", "safe_path", "source", "SOURCE_SCOPE"),
                                               ("targeted_validator.py", "checked_path", "input", "PUBLIC_INPUT_PATH_SCOPE")):
    module = modules[name]
    module.os, module.Path, module.stat = os, Path, stat
    def no_fs(*args, **kwargs):
        raise RuntimeError("SCOPE_PASSED_BEFORE_FILESYSTEM")
    module.io_call = no_fs
    for candidate in candidate_paths:
        try:
            getattr(module, function)(candidate, access=access)
            raise AssertionError("path unexpectedly returned")
        except Exception as error:
            assert str(error) == expected_error, (candidate, repr(error))
            scope_rows.append({"role": name, "path": candidate, "result": str(error), "filesystem_calls": 0})
    try:
        getattr(module, function)(module.ROOT_PROVIDER_PATH, access=access)
        raise AssertionError("control unexpectedly returned")
    except RuntimeError as error:
        assert str(error) == "SCOPE_PASSED_BEFORE_FILESYSTEM"
    scope_rows.append({"role": name, "path": module.ROOT_PROVIDER_PATH,
                       "result": "SCOPE_PASSED_CONTROL", "filesystem_calls": 0})

result = {"schema": "r56-direct-child-entry-scope-audit/1", "state": "PASS_SCOPED_AUDIT",
          "sources": refs, "entry_guard": entries, "argv": launches, "path_cases": scope_rows,
          "formal_native_starts": 0, "formal_quota_remaining_recorded": 1,
          "scope_limit": "local Python control-flow audit; no formal role launched; hypothetical component paths have no publication qualification"}
with (here / "actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, ensure_ascii=False, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "unbound_entries": len(entries),
                  "launch_shapes": len(launches), "scope_cases": len(scope_rows)}))
