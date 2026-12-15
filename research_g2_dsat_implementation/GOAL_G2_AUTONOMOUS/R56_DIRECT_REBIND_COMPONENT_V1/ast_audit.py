"""Check that isolated namespace rebinding only changes named constants."""
import ast
import copy
import hashlib
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
GOAL = HERE.parent
manifest = json.loads((HERE / "build_actual.json").read_text(encoding="utf-8"))
target = manifest["target_namespace"]
old_target = r"D:\G2-CC02-FormalHostCode-V1\G2_R56_ROOT_SOURCE_V3"
sources = {"root_provider.py": GOAL / "R56_DIRECT_ROOT_COMPONENT_V5" / "root_provider_direct_candidate.py",
           "trusted_h.py": GOAL / "R56_DIRECT_HL_CANDIDATES_V2" / "h_direct_candidate.py",
           "targeted_validator.py": GOAL / "R56_DIRECT_HL_CANDIDATES_V2" / "l_direct_candidate.py"}
old_leaf = "49362c149d65b9c2179baa585b2af761b9c11e8e1791e99444eefd0acc5e0faf"
new_leaf = manifest["sources"]["targeted_validator.py"]["sha256"]


class Normalize(ast.NodeTransformer):
    def __init__(self):
        self.path_count = self.digest_count = 0

    def visit_Constant(self, node):
        if node.value == target:
            self.path_count += 1
            node.value = old_target
        elif node.value == new_leaf:
            self.digest_count += 1
            node.value = old_leaf
        return node


loaded, rows = {}, {}
for name, old_path in sources.items():
    before, after = old_path.read_bytes(), (HERE / name).read_bytes()
    assert hashlib.sha256(before).hexdigest() == manifest["sources"][name]["source_sha256"]
    assert hashlib.sha256(after).hexdigest() == manifest["sources"][name]["sha256"]
    transform = Normalize()
    normalized = transform.visit(copy.deepcopy(ast.parse(after)))
    assert ast.dump(normalized, include_attributes=False) == ast.dump(ast.parse(before), include_attributes=False)
    assert transform.path_count == 1 and transform.digest_count == (1 if name == "trusted_h.py" else 0)
    module = types.ModuleType("_rebind_" + name.replace(".", "_"))
    module.__file__ = str(HERE / name)
    sys.modules[module.__name__] = module
    exec(compile(after, str(HERE / name), "exec"), module.__dict__)
    assert module._DIRECT_COMPONENTS is None
    try:
        module.main([])
        raise AssertionError("unbound entry ran")
    except RuntimeError as error:
        assert str(error) == "DIRECT_COMPONENTS_UNQUALIFIED"
    loaded[name] = module
    rows[name] = {"path_constants_changed": transform.path_count,
                  "leaf_digests_changed": transform.digest_count, "other_ast_unchanged": True,
                  "entry_unbound_refused": True}
assert loaded["root_provider.py"].SELF == target + r"\root_provider.py"
assert loaded["trusted_h.py"].ROOT_PROVIDER_PATH == loaded["root_provider.py"].SELF
assert loaded["targeted_validator.py"].ROOT_PROVIDER_PATH == loaded["root_provider.py"].SELF
assert loaded["trusted_h.py"].VALIDATOR_SHA == new_leaf
result = {"schema": "r56-direct-rebind-ast-component/1", "state": "PASS_SCOPED_STATIC_AUDIT",
          "rows": rows, "H_leaf_sha_matches": True, "shared_root_path_matches": True,
          "target_absent": not Path(target).exists(), "formal_native_starts": 0,
          "scope_limit": "isolated source constants and default guards; no protected publication or trusted entry"}
with (HERE / "ast_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps(result))
