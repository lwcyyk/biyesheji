"""Check Python bool/int equality in the V6 ROOT independent receipt check."""
import ast
import hashlib
import json
from pathlib import Path
import sys
import types

here = Path(__file__).resolve().parent
raw = (here / "root_provider.py").read_bytes()
build = json.loads((here / "build_actual.json").read_text(encoding="utf-8"))
assert hashlib.sha256(raw).hexdigest() == build["sources"]["root_provider.py"]["sha256"]
tree = ast.parse(raw)
module = types.ModuleType("_r56_root_bool_counterexample")
module.__file__ = str(here / "root_provider.py")
sys.modules[module.__name__] = module
exec(compile(tree, module.__file__, "exec"), module.__dict__)
fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "independent_artifacts")
start = next(i for i,n in enumerate(fn.body) if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "launcher_reads" for t in n.targets))
end = next(i for i,n in enumerate(fn.body[start:], start) if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call)
           and isinstance(n.value.func, ast.Name) and n.value.func.id == "need")
code = compile(ast.fix_missing_locations(ast.Module(body=fn.body[start:end+1], type_ignores=[])), "<v6-root-check>", "exec")

class API:
    def __init__(self, raw):
        self.raw = raw
    def file_bytes(self, path, maximum):
        return {}, self.raw

rows = []
for raw_worker, host_worker in ((True, 1), (1, True)):
    wire = json.dumps({"scope": "R52-14x20", "completed": 20, "passed": True,
                       "source_read_requests_before_summary": raw_worker}).encode()
    env = {"json": json, "need": module.need, "protection": types.SimpleNamespace(api=API(wire)),
           "base": Path("fixture"), "final": {"source_read_requests_before_final_report": 10},
           "child_cleanup": {"worker_source_read_requests_before_summary": 1},
           "host_receipt": {"state": {"launcher_source_read_requests_before_final_report": 10,
                                       "worker_source_read_requests_before_summary": host_worker}}}
    exec(code, env)
    rows.append({"raw_worker": raw_worker, "host_worker": host_worker, "worker_count": 1,
                 "actual_result": "ACCEPTED_BY_V6_SYNTHETIC_BLOCK"})
record = {"schema": "r56-root-read-bool-counterexample/1", "state": "COUNTEREXAMPLE_CONFIRMED",
          "rows": rows, "formal_native_starts": 0,
          "scope_limit": "synthetic isolated ROOT verification block; no claim that an actual protected receipt had these values"}
with (here / "root_bool_counterexample_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(record, fp, indent=2)
    fp.write("\n")
print(json.dumps({"state": record["state"], "rows": len(rows)}))
