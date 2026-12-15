"""Check candidate scope semantics without filesystem access or role dispatch."""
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
old = goal / "R56_DIRECT_REBIND_COMPONENT_V2"
build = json.loads((here / "build_actual.json").read_text(encoding="utf-8"))
old_root = r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V2"
new_root = build["future_namespace"]
assert not Path(new_root).exists()
leaves = build["component_leaves"]
expected_l_sha = "249deed5d325acf40d5ea464001c1fdb11e5af03afb88bf7ae910bd864fca64e"
rows, modules = {}, {}
for name, ref in build["sources"].items():
    raw = (here / name).read_bytes()
    assert len(raw) == ref["bytes"] and hashlib.sha256(raw).hexdigest() == ref["sha256"]
    before = (old / name).read_bytes()
    assert hashlib.sha256(before).hexdigest() == ref["input_sha256"]
    text = raw.decode("utf-8")
    candidate_tree = ast.parse(text)
    reverse = text.replace(new_root, old_root)
    if name in ("trusted_h.py", "targeted_validator.py"):
        lines = reverse.splitlines(keepends=True)
        matches = [line for line in lines if line.startswith("DIRECT_COMPONENT_PATHS = ")]
        assert len(matches) == 1
        reverse = reverse.replace(matches[0], "", 1)
        assert reverse.count(" or str(path) in DIRECT_COMPONENT_PATHS") == 1
        reverse = reverse.replace(" or str(path) in DIRECT_COMPONENT_PATHS", "", 1)
    if name == "trusted_h.py":
        assert reverse.count(build["sources"]["targeted_validator.py"]["sha256"]) == 1
        reverse = reverse.replace(build["sources"]["targeted_validator.py"]["sha256"], expected_l_sha, 1)
    assert ast.dump(ast.parse(reverse), include_attributes=False) == ast.dump(ast.parse(before), include_attributes=False)
    module = types.ModuleType("_r56_scope_successor_" + Path(name).stem)
    module.__file__ = str(here / name)
    sys.modules[module.__name__] = module
    exec(compile(candidate_tree, module.__file__, "exec"), module.__dict__)
    try:
        module.main([])
        raise AssertionError("unbound entry accepted")
    except RuntimeError as error:
        assert str(error) == "DIRECT_COMPONENTS_UNQUALIFIED"
    modules[name] = module
    rows[name] = {"ast_reverse_matches_v2": True, "unbound_entry": "REFUSED", "sha256": ref["sha256"]}

assert modules["trusted_h.py"].VALIDATOR_SHA == build["sources"]["targeted_validator.py"]["sha256"]
scope = []
for name, function, access, scope_error in (("trusted_h.py", "safe_path", "source", "SOURCE_SCOPE"),
                                             ("targeted_validator.py", "checked_path", "input", "PUBLIC_INPUT_PATH_SCOPE")):
    module = modules[name]
    module.os, module.Path, module.stat = os, Path, stat
    def no_fs(*args, **kwargs):
        raise RuntimeError("SCOPE_PASSED_BEFORE_FILESYSTEM")
    module.io_call = no_fs
    assert module.DIRECT_COMPONENT_PATHS == {new_root + "\\" + leaf for leaf in leaves}
    for leaf in leaves:
        candidate = new_root + "\\" + leaf
        try:
            getattr(module, function)(candidate, access=access)
            raise AssertionError("filesystem sentinel not reached")
        except RuntimeError as error:
            assert str(error) == "SCOPE_PASSED_BEFORE_FILESYSTEM"
        scope.append({"role": name, "leaf": leaf, "result": "EXACT_SCOPE_PASSED", "filesystem_calls": 0})
    for candidate in (new_root + r"\unlisted.py", new_root + r"\nested\direct_loader.py"):
        try:
            getattr(module, function)(candidate, access=access)
            raise AssertionError("unexpected path accepted")
        except Exception as error:
            assert str(error) == scope_error
        scope.append({"role": name, "path": candidate, "result": scope_error, "filesystem_calls": 0})
    candidate = new_root + r"\..\direct_loader.py"
    try:
        getattr(module, function)(candidate, access=access)
        raise AssertionError("traversal accepted")
    except Exception as error:
        assert str(error) == "PATH_TRAVERSAL_REJECTED"
    scope.append({"role": name, "path": candidate, "result": "PATH_TRAVERSAL_REJECTED", "filesystem_calls": 0})

result = {"schema": "r56-direct-component-scope-audit/1", "state": "PASS_SCOPED_STATIC_AND_CONTROL_FLOW",
          "source_rows": rows, "scope_cases": scope, "h_leaf_digest_matches": True,
          "namespace_absent": True, "formal_native_starts": 0, "formal_quota_remaining_recorded": 1,
          "scope_limit": "exact path admission before IO only; real paths, source hashes, held objects, certificates and cross-process loader remain unqualified"}
with (here / "audit_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, ensure_ascii=False, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "scope_cases": len(scope), "source_rows": len(rows)}))
