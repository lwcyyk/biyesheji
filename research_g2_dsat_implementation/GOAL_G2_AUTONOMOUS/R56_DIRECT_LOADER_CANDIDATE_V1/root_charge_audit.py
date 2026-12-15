"""Exercise the candidate ROOT budget prefix extracted from its real AST."""
import ast
import hashlib
import json
from pathlib import Path
import time

here = Path(__file__).resolve().parent
build = json.loads((here / "build_actual.json").read_text(encoding="utf-8"))
actual = json.loads((here / "actual.json").read_text(encoding="utf-8"))
raw = (here / "root_provider.py").read_bytes()
assert hashlib.sha256(raw).hexdigest() == build["sources"]["root_provider.py"]["sha256"]
tree = ast.parse(raw)
need = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "need")
budget_class = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "RootBudget")
main = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "main")

def assign_to(name):
    nodes = [n for n in main.body if isinstance(n, ast.Assign) and len(n.targets) == 1
             and isinstance(n.targets[0], ast.Name) and n.targets[0].id == name]
    assert len(nodes) == 1
    return nodes[0]

start, counter, budget = (assign_to(name) for name in ("start", "counter", "budget"))
assert ast.unparse(start.value) == "_DIRECT_COMPONENTS['loader_start']"
assert isinstance(budget.value, ast.Call) and ast.unparse(budget.value.func) == "RootBudget"
index = main.body.index(budget)
takes = main.body[index+1:index+4]
assert [ast.unparse(x.value.args[0]) for x in takes] == ["'io'", "'read_bytes'", "'win32'"]
assert all(isinstance(x, ast.Expr) and isinstance(x.value, ast.Call) and
           ast.unparse(x.value.func) == "budget.take" for x in takes)
nodes = [need, budget_class, start, counter, budget, *takes]
code = compile(ast.fix_missing_locations(ast.Module(body=nodes, type_ignores=[])), str(here / "root_provider.py"), "exec")
charge = actual["rows"]["ROOT"]["worker"]["charge"]
assert charge == {"io": 65, "win32": 65, "read_bytes": 152873}
cases = []
for name, low in (("sufficient", None), ("io_one_short", "io"),
                  ("read_one_short", "read_bytes"), ("win32_one_short", "win32")):
    limits = {"io": 10000, "win32": 10000, "read_bytes": 33554432, "clocks": 10000,
              "control": 10000, "payload": 2097152, "directories": 1000, "pipe_hint": 1000}
    if low is not None:
        limits[low] = charge[low] - 1
    env = {"time": time, "manifest": {"root_limits": limits},
           "_DIRECT_COMPONENTS": {"loader_start": time.monotonic(), "loader_charge": dict(charge)}}
    try:
        exec(code, env)
        assert low is None
        assert all(env["budget"].used[k] == charge[k] for k in charge)
        state = "CHARGED"
    except RuntimeError as error:
        assert low is not None and str(error) == "ROOT_BUDGET"
        state = "REFUSED"
    cases.append({"case": name, "state": state, "limit_short_field": low})
result = {"schema": "r56-root-loader-prefix-charge-audit/1", "state": "PASS_SCOPED_AST_CONTROLS",
          "source_sha256": build["sources"]["root_provider.py"]["sha256"], "charge": charge,
          "cases": cases, "formal_native_starts": 0,
          "scope_limit": "extracted actual budget statements; no ROOT main, external entry, native overhead or whole budget"}
with (here / "root_charge_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "cases": len(cases)}))
