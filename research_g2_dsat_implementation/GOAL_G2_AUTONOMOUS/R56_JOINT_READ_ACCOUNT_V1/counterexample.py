"""Compare V11 ROOT's output for two synthetic child-read projections."""
import ast
import hashlib
import io
import json
from pathlib import Path
import sys
import time
import types

here = Path(__file__).resolve().parent
source = here.parent / "R56_W_BOOTSTRAP_EOF_V2" / "root_provider.py"
raw = source.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "d9feb750b0aaf923b1229ada010a0898ab1cbbd828c0a5c11beed186db11bbc4"
tree = ast.parse(raw)
root = types.ModuleType("_r56_joint_read_counterexample")
root.__file__ = str(source)
sys.modules[root.__name__] = root
exec(compile(tree, str(source), "exec"), root.__dict__)
root.json, root.time = json, time
fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "independent_artifacts")
start = next(i for i,n in enumerate(fn.body) if isinstance(n, ast.Assign)
             and any(isinstance(t, ast.Name) and t.id == "launcher_reads" for t in n.targets))
end = next(i for i,n in enumerate(fn.body[start:], start) if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call)
           and isinstance(n.value.func, ast.Name) and n.value.func.id == "need")
check_code = compile(ast.fix_missing_locations(ast.Module(body=fn.body[start:end+1], type_ignores=[])), "<v11-child-read-check>", "exec")

class API:
    def __init__(self, body):
        self.body = body
    def file_bytes(self, path, maximum):
        return {}, self.body

def projection(h_read, l_read, w_read):
    raw_worker = json.dumps({"scope": "R52-14x20", "completed": 20, "passed": True,
                             "source_read_requests_before_summary": w_read}).encode()
    env = {"json": json, "need": root.need, "protection": types.SimpleNamespace(api=API(raw_worker)),
           "base": Path("fixture"), "final": {"source_read_requests_before_final_report": l_read},
           "child_cleanup": {"worker_source_read_requests_before_summary": w_read},
           "host_receipt": {"state": {"launcher_source_read_requests_before_final_report": l_read,
                                       "worker_source_read_requests_before_summary": w_read}}}
    exec(check_code, env)
    host = {"schema": "r56-successor-final-counters/1", "role": "H", "protection_close_confirmed": True,
            "usage_before_report": {"read_bytes": h_read}, "exported_directory_pins": [],
            "direct_local_resolution": {"local": "RELEASED", "remote": "NONE", "remote_count": 0}}
    root.validate_direct_final(host)
    limits = {"io": 10000, "read_bytes": 33554432, "win32": 10000, "clocks": 10000,
              "control": 10000, "payload": 2097152, "directories": 1000, "pipe_hint": 1000}
    budget = root.RootBudget(limits, time.monotonic())
    budget.take("read_bytes", 10485760)
    output = io.BytesIO()
    root.sys = types.SimpleNamespace(stdout=types.SimpleNamespace(buffer=output))
    protection = types.SimpleNamespace(ledger=types.SimpleNamespace(live_handles=0, retained=[]), exports=[],
                                      direct_local_resolution={"local": "RELEASED", "remote": "NONE", "remote_count": 0})
    def io_call(operation, action, *args):
        budget.take("io")
        return action(*args)
    root.final_account("ROOT", budget, protection, io_call)
    return output.getvalue()

small = projection(1, 1, 1)
large = projection(10485760, 10485760, 10485760)
assert small == large
assert 4 * 10485760 == 41943040 > 33554432
record = {"schema": "r56-v11-joint-read-counterexample/1", "state": "SYNTHETIC_PROJECTION_COLLISION",
          "source_sha256": hashlib.sha256(raw).hexdigest(),
          "root_charge": 10485760, "small_child_charges": [1, 1, 1],
          "large_child_charges": [10485760, 10485760, 10485760], "large_joint_charge": 41943040,
          "contract_ceiling": 33554432, "difference": 8388608,
          "same_root_final_bytes": len(small), "same_root_final_sha256": hashlib.sha256(small).hexdigest(),
          "formal_native_starts": 0, "scope_limit": "actual V11 local validation blocks and final_account with synthetic counters; real reachability and actual formal usage unproved"}
with (here / "counterexample_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(record, fp, indent=2)
    fp.write("\n")
print(json.dumps({"state": record["state"], "joint_charge": record["large_joint_charge"], "difference": record["difference"]}))
