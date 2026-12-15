"""Check the V10 sender's write, close and resume order statically."""
import ast
import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
build = json.loads((here / "build_actual.json").read_text(encoding="utf-8"))
raw = (here / "targeted_validator.py").read_bytes()
assert hashlib.sha256(raw).hexdigest() == build["sources"]["targeted_validator.py"]["sha256"]
tree = ast.parse(raw)
run = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "run_launcher")
create = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "create_suspended_worker")
native = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "Native")
pipe = next(n for n in native.body if isinstance(n, ast.FunctionDef) and n.name == "pipe")

def calls(fn, owner, method, first=None):
    found = []
    for node in ast.walk(fn):
        if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
            continue
        if ast.unparse(node.func.value) != owner or node.func.attr != method:
            continue
        if first is None or (node.args and isinstance(node.args[0], ast.Constant) and node.args[0].value == first):
            found.append(node)
    return found

writes = calls(run, "native", "good", "WriteFile")
resumes = calls(run, "native", "call", "ResumeThread")
closes = [node for node in calls(run, "native", "close") if node.args and ast.unparse(node.args[0]) == "state['stdin_w']"]
assert len(writes) == len(resumes) == len(closes) == 1
checks = [node for node in ast.walk(run) if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
          and node.func.id == "require" and len(node.args) >= 2 and isinstance(node.args[1], ast.Constant)
          and node.args[1].value == "BOOTSTRAP_SHORT_WRITE"]
assert len(checks) == 1 and "count.value == len(wire)" in ast.unparse(checks[0].args[0])
assert writes[0].lineno < checks[0].lineno < closes[0].lineno < resumes[0].lineno
inherit = next(n for n in ast.walk(create) if isinstance(n, ast.Assign) and
               any(isinstance(t, ast.Name) and t.id == "inherited" for t in n.targets))
assert ast.unparse(inherit.value) == "(ctypes.c_void_p * 3)(stdin_r, stdout_w, stderr_w)"
source = ast.unparse(pipe)
assert "w if child_read else r" in source and "'SetHandleInformation'" in source
record = {"schema": "r56-w-bootstrap-sender-order-audit/1", "state": "PASS_SCOPED_STATIC_AUDIT",
          "source_sha256": hashlib.sha256(raw).hexdigest(),
          "lines": {"single_write": writes[0].lineno, "complete_count_check": checks[0].lineno,
                    "writer_close": closes[0].lineno, "resume": resumes[0].lineno},
          "child_inherited_handles": ["stdin_r", "stdout_w", "stderr_w"],
          "parent_write_end_inheritance_cleared": True, "formal_native_starts": 0,
          "scope_limit": "source ordering only; actual handle uniqueness, write completion, resume and read fragmentation remain separate runtime obligations"}
with (here / "sender_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(record, fp, indent=2)
    fp.write("\n")
print(json.dumps({"state": record["state"], "lines": record["lines"]}))
