"""Exercise failure-record AST nodes against one harmless real child."""
import _sha2
import ast
import json
from pathlib import Path
import subprocess
import sys
import threading
import types

here = Path(__file__).resolve().parent
goal = here.parent
source = goal / "R56_DIRECT_V9_WORKLOAD_GAP_V1" / "supervisor_candidate.py.txt"
raw = source.read_bytes()
assert _sha2.sha256(raw).hexdigest() == "ff348117f3d481a52988a05ea1f4ac9e67a567c28ae1f1921232158ea9542707"
tree = ast.parse(raw)

def unique(predicate):
    result = [node for node in ast.walk(tree) if predicate(node)]
    assert len(result) == 1
    return result[0]

init = unique(lambda n: isinstance(n, ast.Assign) and len(n.targets) == 1 and
              ast.unparse(n.targets[0]) == "children[role]" and isinstance(n.value, ast.Dict))
fingerprint_node = unique(lambda n: isinstance(n, ast.Assign) and len(n.targets) == 1 and
                          ast.unparse(n.targets[0]) == "children[role]['original_fingerprint']")
terminal = unique(lambda n: isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and
                  ast.unparse(n.value.func) == "children[role].update" and
                  any(k.arg == "communicate_completed" for k in n.value.keywords))
close_if = unique(lambda n: isinstance(n, ast.If) and n.body and isinstance(n.body[0], ast.Expr)
                  and isinstance(n.body[0].value, ast.Call) and ast.unparse(n.body[0].value.func) == "process._handle.Close")
outer = next(n for n in tree.body if isinstance(n, ast.Try) and n.finalbody and
             any(isinstance(x, ast.Expr) and isinstance(x.value, ast.Call) and
                 ast.unparse(x.value.func) == "result.update" and any(k.arg == "children" for k in x.value.keywords)
                 for x in n.finalbody))
capture = next(x for x in outer.finalbody if isinstance(x, ast.Expr) and isinstance(x.value, ast.Call)
               and ast.unparse(x.value.func) == "result.update" and any(k.arg == "children" for k in x.value.keywords))

def run(nodes, env):
    exec(compile(ast.fix_missing_locations(ast.Module(body=nodes, type_ignores=[])), "<candidate-record-nodes>", "exec"), env)

v9 = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V9")
expected = {"g2_platform_abi.cp312-win_amd64.pyd": "515adde06b61c0d7001c911a96c14f5b736480b4e4ffe9172cc58f56b68909eb",
            "r56_descriptor.py": "95290cdefe2b8e1c0afb63248829ff27e69fc0767b119f9e7e8d77ce9a375aa9",
            "file_facade.py": "fcd8dda5b930d0112ccda586e148003020c8e859a11197372d1bd00f91e3c6f1",
            "process_facade.py": "56a1993721e5798059665d956266b1686e19e6e3572050a13c9728224519a479",
            "direct_sdk.py": "89c95210adbf9e613bfd37622f1f9325e17b3e46d2fdc01ba81bec5c4a75f6bb"}
for name, digest in expected.items():
    assert _sha2.sha256((v9 / name).read_bytes()).hexdigest() == digest
sys.path.insert(0, str(v9))
import g2_platform_abi as abi
import direct_sdk as sdk

class Budget:
    def __init__(self):
        self.calls, self.read_bytes, self.live_handles, self.retained = 0, 0, 0, []
        self._lock = threading.RLock()
    def charge(self, operation, *, calls=1, read=0, **kwargs):
        self.calls += calls
        self.read_bytes += read
    def hold(self):
        self.live_handles += 1
    def released(self):
        self.live_handles -= 1

budget = Budget()
api = sdk.Win32(budget, abi)
script = ('import sys;sys.stdout.buffer.write(b"READY\\n");sys.stdout.buffer.flush();'
          'sys.stdin.buffer.read(1);sys.stdout.buffer.write(b"not-json\\n");sys.stdout.buffer.flush();'
          'sys.stderr.buffer.write(b"synthetic-failure\\n");sys.stderr.buffer.flush();sys.exit(7)')
process = subprocess.Popen([sys.executable, "-I", "-S", "-B", "-X", "utf8", "-c", script],
                           stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
env = {"process": process, "role": "W", "children": {}, "result": {}, "rows": [], "extra_rows": [],
       "original_handle_closed": False, "timed_out": False}
run([init], env)
ready = process.stdout.readline()
assert ready == b"READY\n"
original = types.SimpleNamespace(value=int(process._handle))
facts = api.fingerprint(original, expected_pid=process.pid)
assert facts["pid"] == process.pid and facts["exited"] == 0 and Path(facts["image"]) == Path(sys.executable)
env["original_facts"] = facts
run([fingerprint_node], env)
stdout_tail, stderr = process.communicate(input=b"x", timeout=15)
stdout = ready + stdout_tail
env.update(stdout=stdout, stderr=stderr)
run([terminal], env)
try:
    json.loads(stdout)
    raise AssertionError("fixture unexpectedly parsed")
except json.JSONDecodeError as error:
    parse_error = type(error).__name__
finally:
    run([close_if], env)
    run([capture], env)
child = env["result"]["children"]["W"]
assert child["pid"] == process.pid and child["exit"] == 7 and child["communicate_completed"]
assert child["original_handle_closed"] and child["stdout_bytes"] == len(stdout) and child["stderr_bytes"] == len(stderr)
assert process.stdout.closed and process.stderr.closed and budget.live_handles == 0 and not budget.retained
assert stdout == b"READY\nnot-json\n" and stderr == b"synthetic-failure\n"
for name, data in (("child.stdout.raw", stdout), ("child.stderr.raw", stderr)):
    with (here / name).open("xb") as fp:
        fp.write(data)
result = {"schema": "r56-supervisor-real-failure-capture/1", "state": "PASS_SCOPED_COMPONENT",
          "child": child, "parse_error": parse_error, "stdout_sha256": _sha2.sha256(stdout).hexdigest(),
          "stderr_sha256": _sha2.sha256(stderr).hexdigest(), "both_streams_collected": True,
          "process_fingerprint_calls": budget.calls, "process_fingerprint_read_bytes": budget.read_bytes,
          "formal_native_starts": 0, "failed_w_workload_rerun": False,
          "scope_limit": "actual harmless child and selected candidate AST nodes; full supervisor, external crash durability and real W not executed"}
with (here / "actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, ensure_ascii=True, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "pid": child["pid"], "exit": child["exit"],
                  "handle_closed": child["original_handle_closed"]}, ensure_ascii=True))
