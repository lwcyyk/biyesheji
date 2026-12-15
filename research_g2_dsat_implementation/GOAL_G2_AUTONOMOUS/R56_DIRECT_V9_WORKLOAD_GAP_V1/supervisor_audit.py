"""Check failure-record nodes from the unexecuted supervisor successor."""
import ast
import hashlib
import json
from pathlib import Path
import types

here = Path(__file__).resolve().parent
data = (here / "supervisor_candidate.py.txt").read_bytes()
metadata = json.loads((here / "supervisor_candidate_actual.json").read_text(encoding="utf-8"))
assert hashlib.sha256(data).hexdigest() == metadata["candidate_sha256"]
tree = ast.parse(data)

def nodes(predicate):
    result = [n for n in ast.walk(tree) if predicate(n)]
    assert len(result) == 1, len(result)
    return result[0]

init = nodes(lambda n: isinstance(n, ast.Assign) and len(n.targets) == 1 and
             ast.unparse(n.targets[0]) == "children[role]" and isinstance(n.value, ast.Dict))
fingerprint = nodes(lambda n: isinstance(n, ast.Assign) and len(n.targets) == 1 and
                    ast.unparse(n.targets[0]) == "children[role]['original_fingerprint']")
terminal = nodes(lambda n: isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and
                 ast.unparse(n.value.func) == "children[role].update" and
                 any(k.arg == "communicate_completed" for k in n.value.keywords))
parsed = nodes(lambda n: isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and
               ast.unparse(n.value.func) == "children[role].update" and
               any(k.arg == "mapped_rows" for k in n.value.keywords))
close_if = nodes(lambda n: isinstance(n, ast.If) and n.body and isinstance(n.body[0], ast.Expr)
                 and isinstance(n.body[0].value, ast.Call) and
                 ast.unparse(n.body[0].value.func) == "process._handle.Close")
outer = next(n for n in tree.body if isinstance(n, ast.Try) and n.finalbody and
             any(isinstance(x, ast.Expr) and isinstance(x.value, ast.Call) and
                 ast.unparse(x.value.func) == "result.update" and
                 any(k.arg == "children" for k in x.value.keywords) for x in n.finalbody))
capture = next(x for x in outer.finalbody if isinstance(x, ast.Expr) and isinstance(x.value, ast.Call)
               and ast.unparse(x.value.func) == "result.update" and any(k.arg == "children" for k in x.value.keywords))
assert init.lineno < fingerprint.lineno < terminal.lineno < parsed.lineno < close_if.lineno

def run(nodes_to_run, env):
    block = ast.fix_missing_locations(ast.Module(body=nodes_to_run, type_ignores=[]))
    exec(compile(block, "<supervisor-record-nodes>", "exec"), env)

class Handle:
    def __init__(self, fail=False):
        self.fail, self.closed = fail, False
    def Close(self):
        if self.fail:
            raise OSError("SYNTHETIC_CLOSE_ERROR")
        self.closed = True

cases = []
for name, exit_code, do_terminal, close_error in (("parse_failure_after_exit", 7, True, False),
                                                  ("before_communicate", None, False, False),
                                                  ("original_handle_close_error", 7, True, True)):
    handle = Handle(close_error)
    process = types.SimpleNamespace(pid=12345, returncode=exit_code, _handle=handle)
    env = {"process": process, "role": "W", "children": {}, "original_facts": {"pid": 12345},
           "stdout": b"not-json", "stderr": b"error", "timed_out": False,
           "original_handle_closed": False, "result": {}, "rows": [{"image": 1}], "extra_rows": [{"source": 2}]}
    run([init, fingerprint], env)
    if do_terminal:
        run([terminal], env)
    try:
        run([close_if], env)
    except OSError as error:
        assert close_error and str(error) == "SYNTHETIC_CLOSE_ERROR"
    run([capture], env)
    child = env["result"]["children"]["W"]
    assert child["pid"] == 12345 and child["original_fingerprint"] == {"pid": 12345}
    assert child["exit"] == exit_code and child["communicate_completed"] == do_terminal
    assert child["original_handle_closed"] == (not close_error)
    assert env["result"]["sources"] == [{"image": 1}] and env["result"]["additional_sources"] == [{"source": 2}]
    cases.append({"case": name, "captured_child": child, "fake_handle_closed": handle.closed})

record = {"schema": "r56-supervisor-failure-record-audit/1", "state": "PASS_SCOPED_AST_CONTROLS",
          "candidate_sha256": metadata["candidate_sha256"], "cases": cases, "formal_native_starts": 0,
          "scope_limit": "selected actual AST nodes with synthetic process and handle; source draft has not executed and outer crash durability remains unproved"}
with (here / "supervisor_audit_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(record, fp, indent=2)
    fp.write("\n")
print(json.dumps({"state": record["state"], "cases": len(cases)}))
