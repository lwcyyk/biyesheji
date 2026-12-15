"""Exercise V9 bootstrap read statements against a recording buffered stream."""
import _sha2
import ast
import io
import json
from pathlib import Path
import sys
import types

here = Path(__file__).resolve().parent
source = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V9\targeted_validator.py")
raw = source.read_bytes()
assert _sha2.sha256(raw).hexdigest() == "2a3f3a12642b67a3d635a0a9c86d6be49e41b70f7ab06fa1cac0466711e3079e"
tree = ast.parse(raw)
module = types.ModuleType("_r56_bootstrap_counterexample")
module.__file__ = str(source)
sys.modules[module.__name__] = module
exec(compile(tree, str(source), "exec"), module.__dict__)
fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "read_bootstrap")
selected = fn.body[3:9]
assert isinstance(selected[0], ast.Assign) and ast.unparse(selected[0].targets[0]) == "prefix"
assert isinstance(selected[-1], ast.Expr) and "BOOTSTRAP_BODY_INCOMPLETE" in ast.unparse(selected[-1])
code = compile(ast.fix_missing_locations(ast.Module(body=selected, type_ignores=[])), "<v9-bootstrap-read-statements>", "exec")

class Raw(io.RawIOBase):
    def __init__(self, data):
        self.data, self.requests = bytearray(data), []
    def readable(self):
        return True
    def readinto(self, buffer):
        self.requests.append(len(buffer))
        count = min(len(buffer), len(self.data))
        buffer[:count] = self.data[:count]
        del self.data[:count]
        return count

body = b"abcdefghij"
raw_source = Raw(len(body).to_bytes(4, "little") + body)
stream = io.BufferedReader(raw_source, buffer_size=8192)
module.sys = types.SimpleNamespace(stdin=types.SimpleNamespace(buffer=stream))
module.PRE_IO, module.ACTIVE_BUDGET = {"calls": 0, "read_bytes": 100}, None
exec(code, module.__dict__)
assert module.prefix == len(body).to_bytes(4, "little") and module.raw == body
assert module.PRE_IO == {"calls": 2, "read_bytes": 100} and raw_source.requests == [8192]
record = {"schema": "r56-w-bootstrap-read-counterexample/1", "state": "SYNTHETIC_COUNTEREXAMPLE_CONFIRMED",
          "source_sha256": _sha2.sha256(raw).hexdigest(), "logical_requests": [4, len(body)],
          "buffered_raw_requests": raw_source.requests, "returned_bytes": len(body) + 4,
          "read_counter_before": 100, "read_counter_after": module.PRE_IO["read_bytes"],
          "io_calls_recorded": module.PRE_IO["calls"], "formal_native_starts": 0,
          "scope_limit": "actual V9 Python read statements on a synthetic 8192-byte BufferedReader; real OS prefetch size remains unmeasured"}
stream.close()
with (here / "counterexample_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(record, fp, indent=2)
    fp.write("\n")
print(json.dumps({"state": record["state"], "logical_bytes": 14, "buffer_request": 8192, "read_charge": 0}))
