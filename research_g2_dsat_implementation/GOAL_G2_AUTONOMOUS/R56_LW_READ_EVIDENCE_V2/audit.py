"""Test source-derived read snapshots and receipt cross-checks with synthetic inputs."""
import ast
import hashlib
import io
import json
from pathlib import Path
import sys
import types

here = Path(__file__).resolve().parent
prior = here.parent / "R56_DIRECT_LOADER_CANDIDATE_V1"
build = json.loads((here / "build_actual.json").read_text(encoding="utf-8"))
old_build = json.loads((prior / "build_actual.json").read_text(encoding="utf-8"))
modules, trees, rows = {}, {}, {}
for name in ("root_provider.py", "trusted_h.py", "targeted_validator.py", "direct_loader.py"):
    raw = (here / name).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == build["sources"][name]["sha256"]
    assert len(raw) == build["sources"][name]["bytes"]
    tree = ast.parse(raw)
    old = ast.parse((prior / name).read_bytes())
    def funcs(t):
        return {n.name: ast.dump(n, include_attributes=False) for n in t.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    before, after = funcs(old), funcs(tree)
    expected = {"root_provider.py": {"final_account", "independent_artifacts"},
                "trusted_h.py": {"collect_actual"}, "targeted_validator.py": {"run_worker", "run_launcher"},
                "direct_loader.py": set()}[name]
    assert set(before) == set(after) and {key for key in before if before[key] != after[key]} == expected
    rows[name] = {"changed_functions": sorted(expected), "sha256": build["sources"][name]["sha256"]}
    trees[name] = tree
    if name != "direct_loader.py":
        module = types.ModuleType("_r56_read_receipt_" + Path(name).stem)
        module.__file__ = str(here / name)
        sys.modules[module.__name__] = module
        exec(compile(tree, module.__file__, "exec"), module.__dict__)
        module.json = json
        modules[name] = module

root, host, leaf = modules["root_provider.py"], modules["trusted_h.py"], modules["targeted_validator.py"]
assert host.VALIDATOR_SHA == build["sources"]["targeted_validator.py"]["sha256"]
loader_tree = trees["direct_loader.py"]
loader_spec = next(n.value for n in loader_tree.body if isinstance(n, ast.Assign)
                   and any(isinstance(t, ast.Name) and t.id == "_SPECS" for t in n.targets))
specs = ast.literal_eval(loader_spec)
for role, name in (("ROOT", "root_provider.py"), ("H", "trusted_h.py"), ("L", "targeted_validator.py")):
    assert specs[role] == (name, build["sources"][name]["bytes"], build["sources"][name]["sha256"])
gate = next(n.value for n in loader_tree.body if isinstance(n, ast.Assign)
            and any(isinstance(t, ast.Name) and t.id == "_QUALIFIED_LOADER_READY" for t in n.targets))
assert isinstance(gate, ast.Constant) and gate.value is False

class Budget:
    def __init__(self):
        self.used = {"io": 10, "win32": 3, "payload": 0}
    def take(self, name, amount=1):
        self.used[name] += amount

def final(role, value):
    output, budget = io.BytesIO(), Budget()
    root.sys = types.SimpleNamespace(stdout=types.SimpleNamespace(buffer=output))
    protection = types.SimpleNamespace(ledger=types.SimpleNamespace(live_handles=0, retained=[]), exports=[],
                                      direct_local_resolution={"local": "RELEASED", "remote": "NONE", "remote_count": 0})
    calls = []
    def io_call(operation, action, *args):
        calls.append(operation)
        budget.take("io")
        return action(*args)
    try:
        root.final_account(role, budget, protection, io_call, source_read_requests=value)
        return json.loads(output.getvalue()), len(output.getvalue()), calls, None
    except RuntimeError as error:
        assert not output.getvalue() and not calls
        return None, 0, calls, str(error)

final_cases = []
for value in (0, 177793, 177794, 33554432):
    out, size, calls, error = final("L", value)
    assert error is None and out["source_read_requests_before_final_report"] == value and size <= 4096 and len(calls) == 2
    final_cases.append({"value": value, "state": "PASS", "bytes": size})
for value in (None, -1, 33554433, True, "7"):
    out, size, calls, error = final("L", value)
    assert error == "L_SOURCE_READ_RECEIPT_UNCONFIRMED"
    final_cases.append({"value": value, "state": "REFUSED_BEFORE_OUTPUT"})
for role in ("H", "ROOT"):
    out, size, calls, error = final(role, None)
    assert error is None and "source_read_requests_before_final_report" not in out
    final_cases.append({"role": role, "state": "PASS_WITHOUT_NEW_FIELD", "bytes": size})
assert final("H", 3)[3] == "SOURCE_READ_RECEIPT_ROLE"

worker = next(n for n in trees["targeted_validator.py"].body if isinstance(n, ast.FunctionDef) and n.name == "run_worker")
summary_assign = next(n for n in worker.body if isinstance(n, ast.Assign)
                      and any(isinstance(t, ast.Name) and t.id == "summary" for t in n.targets))
summary_code = compile(ast.Expression(summary_assign.value), "<worker-summary>", "eval")
ledger_call = next(n.value for n in worker.body if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call)
                   and len(n.value.args) == 2 and isinstance(n.value.args[0], ast.Constant)
                   and n.value.args[0].value == "LOCAL_RESOURCE_LEDGER.json")
ledger_code = compile(ast.Expression(ledger_call.args[1]), "<worker-ledger>", "eval")
snapshots = []
for value in (177793, 177794, 33554432):
    leaf.PRE_IO, leaf.budget, leaf.native = {"read_bytes": value}, Budget(), types.SimpleNamespace(calls={})
    leaf.witnesses, leaf.passed = [None] * 20, True
    summary_raw = eval(summary_code, leaf.__dict__)
    ledger = eval(ledger_code, leaf.__dict__)
    assert json.loads(summary_raw)["source_read_requests_before_summary"] == value
    assert ledger["source_read_requests_before_ledger"] == value and len(summary_raw) <= 4096
    snapshots.append({"read_requests": value, "summary_bytes": len(summary_raw),
                      "ledger_bytes": len(leaf.canonical(ledger))})
assert snapshots[0]["read_requests"] != snapshots[1]["read_requests"]

def block(fn, start_name, end_name):
    start = next(i for i, node in enumerate(fn.body) if isinstance(node, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id == start_name for t in node.targets))
    end = next(i for i, node in enumerate(fn.body[start:], start) if isinstance(node, ast.Assign)
               and any(isinstance(t, ast.Subscript) and isinstance(t.value, ast.Name) and t.value.id == "state"
                       and isinstance(t.slice, ast.Constant) and t.slice.value == end_name for t in node.targets))
    return compile(ast.fix_missing_locations(ast.Module(body=fn.body[start:end+1], type_ignores=[])), "<actual-receipt-block>", "exec")

launcher_fn = next(n for n in trees["targeted_validator.py"].body if isinstance(n, ast.FunctionDef) and n.name == "run_launcher")
try_node = next(n for n in launcher_fn.body if isinstance(n, ast.Try)
                and any(isinstance(x, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "worker_summary" for t in x.targets) for x in n.body))
launcher_block = block(types.SimpleNamespace(body=try_node.body), "worker_summary", "worker_source_read_requests_before_summary")
host_fn = next(n for n in trees["trusted_h.py"].body if isinstance(n, ast.FunctionDef) and n.name == "collect_actual")
host_block = block(host_fn, "launcher_final", "worker_source_read_requests_before_summary")

def worker_wire(value):
    return json.dumps({"scope": "R52-14x20", "completed": 20, "passed": True,
                       "source_read_requests_before_summary": value}).encode()

checks = []
for value, valid in ((0, True), (33554432, True), (None, False), (-1, False), (33554433, False), (True, False)):
    state = {}
    env = {"json": json, "streams": {"stdout.raw": bytearray(worker_wire(value))}, "state": state,
           "SELECTOR": "R52-14x20", "require": leaf.require, "AdmissionError": leaf.AdmissionError}
    try:
        exec(launcher_block, env)
    except Exception:
        if valid:
            raise
        outcome = "REFUSED"
    else:
        assert valid and state["worker_source_read_requests_before_summary"] == value
        outcome = "PASS"
    checks.append({"where": "launcher", "value": value, "state": outcome})
for launcher_value, worker_value, valid in ((1, 2, True), (None, 2, False), (True, 2, False),
                                             (1, -1, False), (1, 33554433, False)):
    state = {}
    final_raw = json.dumps({"schema": "r56-successor-final-counters/1", "role": "L",
                            "source_read_requests_before_final_report": launcher_value}).encode()
    env = {"json": json, "streams": {"H_STDOUT.raw": bytearray(final_raw)},
           "cleanup": {"worker_source_read_requests_before_summary": worker_value}, "state": state,
           "require": host.require, "AdmissionError": host.AdmissionError}
    try:
        exec(host_block, env)
    except Exception:
        if valid:
            raise
        outcome = "REFUSED"
    else:
        assert valid and state["launcher_source_read_requests_before_final_report"] == launcher_value
        outcome = "PASS"
    checks.append({"where": "host", "launcher_value": launcher_value, "worker_value": worker_value, "state": outcome})

root_fn = next(n for n in trees["root_provider.py"].body if isinstance(n, ast.FunctionDef) and n.name == "independent_artifacts")
start = next(i for i,n in enumerate(root_fn.body) if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "launcher_reads" for t in n.targets))
end = next(i for i,n in enumerate(root_fn.body[start:], start) if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call)
           and isinstance(n.value.func, ast.Name) and n.value.func.id == "need")
root_block = compile(ast.fix_missing_locations(ast.Module(body=root_fn.body[start:end+1], type_ignores=[])), "<root-receipt-block>", "exec")
class API:
    def __init__(self, raw):
        self.raw, self.calls = raw, []
    def file_bytes(self, path, maximum):
        self.calls.append((str(path), maximum))
        return {}, self.raw
for l_value, w_value, raw_value, host_l, host_w, valid in ((10, 20, 20, 10, 20, True),
    (10, 20, 21, 10, 20, False), (10, 20, 20, 11, 20, False),
    (10, 20, 20, 10, 21, False), (True, 20, 20, True, 20, False)):
    api = API(worker_wire(raw_value))
    env = {"json": json, "need": root.need, "protection": types.SimpleNamespace(api=api), "base": Path("fixture"),
           "final": {"source_read_requests_before_final_report": l_value},
           "child_cleanup": {"worker_source_read_requests_before_summary": w_value},
           "host_receipt": {"state": {"launcher_source_read_requests_before_final_report": host_l,
                                       "worker_source_read_requests_before_summary": host_w}}}
    try:
        exec(root_block, env)
    except Exception:
        if valid:
            raise
        outcome = "REFUSED"
    else:
        assert valid and api.calls == [(str(Path("fixture") / "stdout.raw"), 65536)]
        outcome = "PASS"
    checks.append({"where": "root", "launcher_value": l_value, "worker_value": w_value,
                   "raw_value": raw_value, "host_l": host_l, "host_w": host_w, "state": outcome})

record = {"schema": "r56-lw-read-evidence-audit/1", "state": "PASS_SCOPED_CONTROLS",
          "source_rows": rows, "final_account_cases": final_cases, "worker_snapshots": snapshots,
          "cross_checks": checks, "loader_default_closed": True, "formal_native_starts": 0,
          "scope_limit": "synthetic report expressions and AST-extracted receipt checks; no formal processes, custody, failure completion or joint budget"}
with (here / "audit_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(record, fp, ensure_ascii=False, indent=2)
    fp.write("\n")
print(json.dumps({"state": record["state"], "final_cases": len(final_cases), "cross_checks": len(checks)}))
