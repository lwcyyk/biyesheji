"""Test V7 receipt checks against bool/int and integral-float aliases."""
import ast
import hashlib
import json
from pathlib import Path
import sys
import types

here = Path(__file__).resolve().parent
build = json.loads((here / "build_actual.json").read_text(encoding="utf-8"))
modules, trees = {}, {}
for name in ("root_provider.py", "targeted_validator.py"):
    raw = (here / name).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == build["sources"][name]["sha256"]
    tree = ast.parse(raw)
    module = types.ModuleType("_r56_strict_" + Path(name).stem)
    module.__file__ = str(here / name)
    sys.modules[module.__name__] = module
    exec(compile(tree, module.__file__, "exec"), module.__dict__)
    modules[name], trees[name] = module, tree

root = modules["root_provider.py"]
fn = next(n for n in trees["root_provider.py"].body if isinstance(n, ast.FunctionDef) and n.name == "independent_artifacts")
start = next(i for i,n in enumerate(fn.body) if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "launcher_reads" for t in n.targets))
end = next(i for i,n in enumerate(fn.body[start:], start) if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call)
           and isinstance(n.value.func, ast.Name) and n.value.func.id == "need")
code = compile(ast.fix_missing_locations(ast.Module(body=fn.body[start:end+1], type_ignores=[])), "<v7-root-check>", "exec")

class API:
    def __init__(self, data):
        self.data = data
    def file_bytes(self, path, maximum):
        return {}, self.data

rows = []
for label, raw_worker, host_worker, host_launcher, completed, valid in (
    ("exact_integers", 1, 1, 1, 20, True),
    ("raw_boolean", True, 1, 1, 20, False),
    ("host_worker_boolean", 1, True, 1, 20, False),
    ("host_launcher_boolean", 1, 1, True, 20, False),
    ("raw_integral_float", 1.0, 1, 1, 20, False),
    ("host_integral_float", 1, 1.0, 1, 20, False),
    ("completed_integral_float", 1, 1, 1, 20.0, False),
):
    wire = json.dumps({"scope": "R52-14x20", "completed": completed, "passed": True,
                       "source_read_requests_before_summary": raw_worker}).encode()
    env = {"json": json, "need": root.need, "protection": types.SimpleNamespace(api=API(wire)),
           "base": Path("fixture"), "final": {"source_read_requests_before_final_report": 1},
           "child_cleanup": {"worker_source_read_requests_before_summary": 1},
           "host_receipt": {"state": {"launcher_source_read_requests_before_final_report": host_launcher,
                                       "worker_source_read_requests_before_summary": host_worker}}}
    try:
        exec(code, env)
    except RuntimeError as error:
        assert not valid and str(error) == "ROOT_CHILD_READ_RECEIPT_MISMATCH"
        outcome = "REFUSED"
    else:
        assert valid
        outcome = "PASS"
    rows.append({"check": "root", "case": label, "state": outcome})

leaf = modules["targeted_validator.py"]
launcher = next(n for n in trees["targeted_validator.py"].body if isinstance(n, ast.FunctionDef) and n.name == "run_launcher")
trial = next(n for n in launcher.body if isinstance(n, ast.Try) and any(isinstance(x, ast.Assign)
             and any(isinstance(t, ast.Name) and t.id == "worker_summary" for t in x.targets) for x in n.body))
start = next(i for i,n in enumerate(trial.body) if isinstance(n, ast.Assign) and
             any(isinstance(t, ast.Name) and t.id == "worker_summary" for t in n.targets))
end = next(i for i,n in enumerate(trial.body[start:], start) if isinstance(n, ast.Assign) and
           any(isinstance(t, ast.Subscript) and isinstance(t.value, ast.Name) and t.value.id == "state"
               and isinstance(t.slice, ast.Constant) and t.slice.value == "worker_source_read_requests_before_summary" for t in n.targets))
code = compile(ast.fix_missing_locations(ast.Module(body=trial.body[start:end+1], type_ignores=[])), "<v7-l-check>", "exec")
for completed, valid in ((20, True), (20.0, False)):
    data = json.dumps({"scope": "R52-14x20", "completed": completed, "passed": True,
                       "source_read_requests_before_summary": 1}).encode()
    env = {"json": json, "require": leaf.require, "SELECTOR": "R52-14x20",
           "streams": {"stdout.raw": bytearray(data)}, "state": {}}
    try:
        exec(code, env)
    except Exception as error:
        assert not valid and str(error) == "WORKER_READ_RECEIPT_UNCONFIRMED"
        outcome = "REFUSED"
    else:
        assert valid
        outcome = "PASS"
    rows.append({"check": "launcher", "completed": completed, "state": outcome})

record = {"schema": "r56-lw-read-strict-types-audit/1", "state": "PASS_SCOPED_CONTROLS",
          "rows": rows, "formal_native_starts": 0,
          "scope_limit": "actual isolated V7 checks on synthetic JSON; no formal role execution or independent custody"}
with (here / "strict_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(record, fp, ensure_ascii=False, indent=2)
    fp.write("\n")
print(json.dumps({"state": record["state"], "cases": len(rows)}))
