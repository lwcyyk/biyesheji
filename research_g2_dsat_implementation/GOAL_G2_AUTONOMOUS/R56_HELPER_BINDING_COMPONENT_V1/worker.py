"""Execute corrected H/L helper-load paths against isolated ROOT bytes."""
import ast
import hashlib
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
GOAL = HERE.parent
paths = {
    "H": GOAL / "R56_DIRECT_HL_CANDIDATES_V2" / "h_direct_candidate.py",
    "L": GOAL / "R56_DIRECT_HL_CANDIDATES_V2" / "l_direct_candidate.py",
    "ROOT": GOAL / "R56_DIRECT_ROOT_COMPONENT_V5" / "root_provider_direct_candidate.py",
    "ABI": GOAL / "R56_ABI_CREATEFILE_SDDL_COMPONENT_V1" / "build" / "g2_platform_abi.cp312-win_amd64.pyd",
    "MEMORY": GOAL / "R56_HL_DIRECT_NATIVE_COMPONENT_V3" / "r56_direct_memory.py",
}
expected = {"H": "d26941ac3aeafedd4dab08c3fa73a04dc715dad540a48698bc0f8fed7072dff8",
            "L": "7bf8c6c5d365dd5d2b5a49a226f806dfdeb4facc3ba2014ee90ee8cd7e32fe1c",
            "ROOT": "537e2b7e3ea67e0b91655c34b858df9fda055c5b583eb5a96848f7be2b95502f",
            "ABI": "d104522ffdd262ef27bbeb5fdf5d2374ae1ebe5e836256c80862cf9c23ec8ef0",
            "MEMORY": "4a4913f2e1fe735e5c5e901c3cde3943db55300b3648bead7d7c1d317efd4a30"}
raw = {}
for key, path in paths.items():
    raw[key] = path.read_bytes()
    assert hashlib.sha256(raw[key]).hexdigest() == expected[key]
sys.path[:0] = [str(paths["ABI"].parent), str(paths["MEMORY"].parent)]
import g2_platform_abi as abi
import r56_direct_memory as memory


def load(key):
    module = types.ModuleType("_helper_corrected_" + key)
    module.__file__ = str(paths[key])
    sys.modules[module.__name__] = module
    exec(compile(raw[key], str(paths[key]), "exec"), module.__dict__)
    return module


h, l = load("H"), load("L")
for module in (h, l):
    try:
        module.main([])
        raise AssertionError("unbound candidate entry ran")
    except RuntimeError as error:
        assert str(error) == "DIRECT_COMPONENTS_UNQUALIFIED"
components = {"backend": abi, "memory": memory}
for module in (h, l):
    module._DIRECT_COMPONENTS = components
    module.sys, module.types = sys, types
h.pinned = lambda _reference: raw["ROOT"]
l.read_pin = lambda _reference: raw["ROOT"]
h.master = {"ROOT_provider": {"path": h.ROOT_PROVIDER_PATH}}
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
exec(compile(snippet, "<actual_h_helper_snippet>", "exec"), h.__dict__)
h_helper = h.helper
l_helper = l.successor_provider({"_host": {"ROOT_provider": {"path": l.ROOT_PROVIDER_PATH}}})
assert h_helper is not l_helper
for helper in (h_helper, l_helper):
    assert helper._DIRECT_COMPONENTS is components
    assert isinstance(helper.ctypes, memory._DirectMemory) and helper.ctypes.backend is abi
assert "ctypes" not in sys.modules
result = {"state": "PASS_SCOPED_COMPONENT", "H_helper_runtime": "PASS", "L_helper_runtime": "PASS",
          "same_component_binding": True, "separate_helper_modules": True,
          "unbound_entries_refused": 2, "ctypes_loaded": False, "formal_native_starts": 0,
          "scope_limit": "in-memory reader and unprotected components; source custody and child entry remain separate"}
print(json.dumps(result), flush=True)
