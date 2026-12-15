"""Derive exact read-request accounting successors from scope V3."""
import ast
import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
source = here.parent / "R56_DIRECT_COMPONENT_SCOPE_V3"
build = json.loads((source / "build_actual.json").read_text(encoding="utf-8"))
counterexample = json.loads((here.parent / "R56_READ_REQUEST_ACCOUNTING_V1" / "counterexample_actual.json").read_text())
assert counterexample["state"] == "COUNTEREXAMPLE_CONFIRMED"
old_root = build["future_namespace"]
new_root = r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V4"
assert not Path(new_root).exists()

def once(text, before, after):
    assert text.count(before) == 1, before[:80]
    return text.replace(before, after, 1)

old_l = '''    try:
        data = io_call("read", stream.read, min(maximum + 1, remaining))
    finally:
        io_call("read.close", stream.close)
    PRE_IO["read_bytes"] += len(data)
'''
new_l = '''    try:
        requested = min(maximum + 1, remaining)
        PRE_IO["read_bytes"] += requested
        data = io_call("read", stream.read, requested)
    finally:
        io_call("read.close", stream.close)
'''
old_h = '''    try:
        data = io_call("read", stream.read, min(maximum + 1, remaining))
    finally:
        io_call("read.close", stream.close)
    IO_STATE["read_bytes"] += len(data)
    if budget is not None:
        budget.take("read_bytes", len(data))
'''
new_h = '''    try:
        requested = min(maximum + 1, remaining)
        IO_STATE["read_bytes"] += requested
        if budget is not None:
            budget.take("read_bytes", requested)
        data = io_call("read", stream.read, requested)
    finally:
        io_call("read.close", stream.close)
'''
results = {}
for name in ("targeted_validator.py", "trusted_h.py", "root_provider.py"):
    raw = (source / name).read_bytes()
    ref = build["sources"][name]
    assert len(raw) == ref["bytes"] and hashlib.sha256(raw).hexdigest() == ref["sha256"]
    text = once(raw.decode("utf-8"), old_root, new_root)
    if name == "targeted_validator.py":
        text = once(text, old_l, new_l)
    elif name == "trusted_h.py":
        text = once(text, old_h, new_h)
        text = once(text, build["sources"]["targeted_validator.py"]["sha256"], results["targeted_validator.py"]["sha256"])
    ast.parse(text)
    encoded = text.encode("utf-8")
    with (here / name).open("xb") as fp:
        fp.write(encoded)
    results[name] = {"bytes": len(encoded), "sha256": hashlib.sha256(encoded).hexdigest(),
                     "input_sha256": ref["sha256"], "future_path": new_root + "\\" + name}
record = {"schema": "r56-read-request-accounting-candidate/1", "state": "CANDIDATE_ONLY",
          "future_namespace_absent_at_build": True, "sources": results,
          "formal_native_starts": 0,
          "scope_limit": "request accounting for ordinary reads; independent cross-role joint budget and trusted loader remain unresolved"}
with (here / "build_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(record, fp, ensure_ascii=False, indent=2)
    fp.write("\n")
print(json.dumps({"state": record["state"], "sources": results}, ensure_ascii=True))
