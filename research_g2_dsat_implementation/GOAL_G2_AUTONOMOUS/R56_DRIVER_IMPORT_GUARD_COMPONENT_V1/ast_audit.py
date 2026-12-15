"""Bound the frozen Driver's ctypes uses and the exact L/W wiring change."""
import ast
import copy
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
GOAL = HERE.parent
DRIVER = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PROJECT_INPUTS_V1\tests\test_dsat_runner_poison_classification.py")
OLD = GOAL / "R56_DIRECT_HL_CANDIDATES_V2" / "l_direct_candidate.py"
NEW = GOAL / "R56_DIRECT_HL_CANDIDATES_V3" / "l_direct_candidate.py"
expected = {DRIVER: "d578403369d3e65e8b0dec0748975f14cac9815cb4a80c856097fba269fbb238",
            OLD: "7bf8c6c5d365dd5d2b5a49a226f806dfdeb4facc3ba2014ee90ee8cd7e32fe1c",
            NEW: "4fbe2a39ddf3a756640bcc67139703e5978b7eb976f584733542d7293416beaf"}
trees = {}
for path, digest in expected.items():
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == digest
    trees[path] = ast.parse(raw)

driver = trees[DRIVER]
parents = {}
for node in ast.walk(driver):
    for child in ast.iter_child_nodes(node):
        parents[child] = node


def enclosing(node):
    names = []
    while node in parents:
        node = parents[node]
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            names.append(node.name)
    return names


refs = [node for node in ast.walk(driver) if isinstance(node, ast.Name) and node.id == "ctypes"]
assert refs and all("measure_rss" in enclosing(node) and "FaultSchedule" in enclosing(node) for node in refs)
imports = [node for node in ast.walk(driver) if isinstance(node, ast.Import) and
           any(alias.name == "ctypes" for alias in node.names)]
assert len(imports) == 1 and "main" in enclosing(imports[0])
assert not [node for node in ast.walk(driver) if isinstance(node, ast.ImportFrom) and
            (node.module == "ctypes" or (node.module or "").startswith("ctypes."))]
assert not [node for node in ast.walk(driver) if isinstance(node, ast.Constant) and
            isinstance(node.value, str) and "ctypes" in node.value]


class RemoveGuardWiring(ast.NodeTransformer):
    def __init__(self):
        self.removed = 0

    def visit_Assign(self, node):
        text = ast.unparse(node)
        if text.startswith("self.driver_import_guard = ") or text.startswith("self.module.__dict__['__builtins__'] = "):
            self.removed += 1
            return None
        return self.generic_visit(node)


transform = RemoveGuardWiring()
normalized = transform.visit(copy.deepcopy(trees[NEW]))
assert transform.removed == 2
assert ast.dump(normalized, include_attributes=False) == ast.dump(trees[OLD], include_attributes=False)
subject = next(node for node in trees[NEW].body if isinstance(node, ast.ClassDef) and node.name == "Subject")
assemble = next(node for node in subject.body if isinstance(node, ast.FunctionDef) and node.name == "assemble")
assignments = [ast.unparse(node) for node in assemble.body if isinstance(node, ast.Assign)]
assert any(value.startswith("self.module.FaultSchedule = lambda") for value in assignments)
assert any(value.startswith("self.module.load_frozen_target = lambda") for value in assignments)
guard_index = next(i for i, node in enumerate(assemble.body) if isinstance(node, ast.Assign) and
                   ast.unparse(node).startswith("self.module.__dict__['__builtins__'] = "))
exec_index = next(i for i, node in enumerate(assemble.body) if isinstance(node, ast.Expr) and
                  isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Name) and node.value.func.id == "exec")
assert guard_index < exec_index
result = {"schema": "r56-driver-import-guard-ast/1", "state": "PASS_SCOPED_STATIC_AUDIT",
          "driver_ctypes_name_references": len(refs), "all_ctypes_names_in_replaced_fault_schedule": True,
          "driver_ctypes_imports_in_main": len(imports), "driver_ctypes_from_imports": 0,
          "driver_ctypes_string_literals": 0, "L_guard_assignments_added": transform.removed,
          "L_other_ast_unchanged": True, "frozen_driver_bytes_unchanged": True,
          "formal_native_starts": 0,
          "scope_limit": "frozen Driver and one R56 synthetic Subject path; no claim for original 28/54 execution"}
with (HERE / "ast_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps(result))
