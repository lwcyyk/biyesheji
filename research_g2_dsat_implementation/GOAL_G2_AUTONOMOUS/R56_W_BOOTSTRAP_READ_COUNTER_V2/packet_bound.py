"""Bound the V10 bootstrap packet under the exact protected image spelling."""
import ast
import hashlib
import json
from pathlib import Path
import sys
import types

here = Path(__file__).resolve().parent
build = json.loads((here / "build_actual.json").read_text(encoding="utf-8"))
source = (here / "targeted_validator.py").read_bytes()
assert hashlib.sha256(source).hexdigest() == build["sources"]["targeted_validator.py"]["sha256"]
tree = ast.parse(source)
target = types.ModuleType("_r56_v10_packet_bound")
target.__file__ = str(here / "targeted_validator.py")
sys.modules[target.__name__] = target
exec(compile(tree, target.__file__, "exec"), target.__dict__)
target.json = json
run = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "run_launcher")
packet_node = next(n for n in ast.walk(run) if isinstance(n, ast.Assign) and len(n.targets) == 1
                   and isinstance(n.targets[0], ast.Name) and n.targets[0].id == "packet")
assert isinstance(packet_node.value, ast.Call) and isinstance(packet_node.value.func, ast.Name) and packet_node.value.func.id == "canonical"
keys = packet_node.value.args[0].keys
assert {n.value for n in keys if isinstance(n, ast.Constant)} == {"nonce", "policy_sha256", "parent", "child_pid"}
native = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "Native")
identity = next(n for n in native.body if isinstance(n, ast.FunctionDef) and n.name == "identity")
assert "Path(image.value) == Path(PYTHON)" in ast.unparse(identity)
identity_return = next(n for n in ast.walk(identity) if isinstance(n, ast.Return))
assert {n.value for n in identity_return.value.keys if isinstance(n, ast.Constant)} == {"pid", "creation_ticks", "image"}
assert "ctypes.create_unicode_buffer(32768)" in ast.unparse(identity)
init = next(n for n in native.body if isinstance(n, ast.FunctionDef) and n.name == "__init__")
assert "('pid', D)" in ast.unparse(init) and "('low', D)" in ast.unparse(init) and "('high', D)" in ast.unparse(init)
assert "H, D, Q = (ctypes.c_void_p, ctypes.c_uint32, ctypes.c_uint64)" in ast.unparse(init)
assert "'GetProcessId': ([H], D)" in ast.unparse(init)
assert "nonce = os.urandom(32)" in ast.unparse(run)
validate = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "validate_policy")
assert "_hash=hashlib.sha256(raw).hexdigest()" in ast.unparse(validate)
packet_code = compile(ast.Expression(packet_node.value), "<v10-packet-expression>", "eval")
target.nonce = bytes([255]) * 32
target.policy = {"_hash": "f" * 64}
target.parent = {"pid": (1 << 32) - 1, "creation_ticks": (1 << 64) - 1, "image": target.PYTHON}
target.state = {"pid": (1 << 32) - 1}
packet = eval(packet_code, target.__dict__)
assert len(packet) == 318 and packet.endswith(b"\n")
body = len(packet)
calls = body + 4
requested = body * (body + 1) // 2 + 10
assert calls == 322 and requested == 50731
bounds = json.loads((here / "bounds_actual.json").read_text(encoding="utf-8"))
assert bounds["state"] == "CONDITIONAL_BOUND_ONLY" and bounds["read_slots_before_other_calls"] == 3942
result = {"schema": "r56-w-bootstrap-exact-image-packet-bound/1", "state": "CONDITIONAL_BOUND_ONLY",
          "source_sha256": build["sources"]["targeted_validator.py"]["sha256"],
          "image_exact_spelling": target.PYTHON, "packet_max_bytes_under_conditions": body,
          "wire_max_bytes_under_conditions": body + 4, "sample_sha256": hashlib.sha256(packet).hexdigest(),
          "conditional_one_byte_fragment_calls": calls, "conditional_one_byte_fragment_requested_bytes": requested,
          "conditional_slots_before_other_calls": bounds["read_slots_before_other_calls"],
          "conditional_slots_after_fragment_calls": bounds["read_slots_before_other_calls"] - calls,
          "conditions": "image string exactly matches the shown spelling; nonce and SHA are fixed 64 ASCII hex; PID is unsigned 32-bit and FILETIME unsigned 64-bit; actual packet and all other budget costs remain unproved",
          "not_proved": "V10 checks Path equality, which alone does not establish exact image string spelling; one-byte fragmentation reachability and overall allocation remain unknown",
          "formal_native_starts": 0, "failed_w_workload_rerun": False}
with (here / "packet_bound_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, ensure_ascii=False, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "body": body, "fragment_calls": calls,
                  "requests": requested, "conditional_slots_left": result["conditional_slots_after_fragment_calls"]}))
