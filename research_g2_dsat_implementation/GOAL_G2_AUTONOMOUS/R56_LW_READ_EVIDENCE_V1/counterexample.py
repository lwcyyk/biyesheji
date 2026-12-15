"""Compare V5 evidence projections for two synthetic read counters."""
import ast
import hashlib
import io
import json
from pathlib import Path
import sys
import types

here = Path(__file__).resolve().parent
source = here.parent / "R56_DIRECT_LOADER_CANDIDATE_V1"
build = json.loads((source / "build_actual.json").read_text(encoding="utf-8"))
modules, trees = {}, {}
for name in ("root_provider.py", "targeted_validator.py"):
    raw = (source / name).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == build["sources"][name]["sha256"]
    tree = ast.parse(raw)
    module = types.ModuleType("_read_evidence_" + Path(name).stem)
    module.__file__ = str(source / name)
    sys.modules[module.__name__] = module
    exec(compile(raw, module.__file__, "exec"), module.__dict__)
    module.json = json
    modules[name], trees[name] = module, tree

root, leaf = modules["root_provider.py"], modules["targeted_validator.py"]
worker = next(n for n in trees["targeted_validator.py"].body if isinstance(n, ast.FunctionDef) and n.name == "run_worker")
summary_assign = next(n for n in worker.body if isinstance(n, ast.Assign) and
                      any(isinstance(t, ast.Name) and t.id == "summary" for t in n.targets))
summary_code = compile(ast.Expression(summary_assign.value), "<worker-summary-expression>", "eval")
ledger_call = next(n.value for n in worker.body if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call)
                   and len(n.value.args) == 2 and isinstance(n.value.args[0], ast.Constant)
                   and n.value.args[0].value == "LOCAL_RESOURCE_LEDGER.json")
ledger_code = compile(ast.Expression(ledger_call.args[1]), "<worker-ledger-expression>", "eval")

class Budget:
    def __init__(self):
        self.used = {"io": 10, "win32": 3, "payload": 0}
    def take(self, name, amount=1):
        self.used[name] += amount

def projection(read_requests):
    leaf.PRE_IO = {"calls": 10, "read_bytes": read_requests}
    budget = Budget()
    leaf.budget = budget
    leaf.native = types.SimpleNamespace(calls={})
    leaf.witnesses, leaf.passed = [None] * 20, True
    summary = eval(summary_code, leaf.__dict__)
    ledger = leaf.canonical(eval(ledger_code, leaf.__dict__))
    output = io.BytesIO()
    root.sys = types.SimpleNamespace(stdout=types.SimpleNamespace(buffer=output))
    root.PRE_IO = dict(leaf.PRE_IO)
    protection = types.SimpleNamespace(ledger=types.SimpleNamespace(live_handles=0, retained=[]), exports=[],
                                      direct_local_resolution={"local": "RELEASED", "remote": "NONE", "remote_count": 0})
    def io_call(operation, action, *args):
        budget.take("io")
        return action(*args)
    root.final_account("L", budget, protection, io_call)
    return {"summary": summary, "worker_ledger": ledger, "launcher_final": output.getvalue()}

a, b = projection(177793), projection(177794)
assert all(a[key] == b[key] for key in a)
result = {"schema": "r56-lw-read-evidence-counterexample/1", "state": "SYNTHETIC_PROJECTION_COLLISION",
          "read_request_states": [177793, 177794],
          "artifacts": {key: {"bytes": len(value), "sha256": hashlib.sha256(value).hexdigest(), "equal": value == b[key]}
                        for key, value in a.items()}, "formal_native_starts": 0,
          "scope_limit": "actual report expressions and final_account with synthetic states; real trajectory reachability not asserted"}
with (here / "counterexample_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "artifacts": list(result["artifacts"])}))
