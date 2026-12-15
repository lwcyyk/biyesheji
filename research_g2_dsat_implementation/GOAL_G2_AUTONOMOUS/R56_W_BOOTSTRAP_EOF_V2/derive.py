"""Derive a default-closed V11 requiring an observed broken-pipe EOF."""
import ast
import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
goal = here.parent
prior = goal / "R56_W_BOOTSTRAP_READ_COUNTER_V2"
build = json.loads((prior / "build_actual.json").read_text(encoding="utf-8"))
counter = json.loads((goal / "R56_W_BOOTSTRAP_EOF_V1" / "counterexample_actual.json").read_text())
assert counter["state"] == "COUNTEREXAMPLE_CONFIRMED"
old_root = r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V10"
new_root = r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V11"
assert not Path(new_root).exists()

def once(text, old, new):
    assert text.count(old) == 1, old[:100]
    return text.replace(old, new, 1)

def save(name, text):
    ast.parse(text)
    raw = text.encode("utf-8")
    with (here / name).open("xb") as fp:
        fp.write(raw)
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

helper = '''def bootstrap_require_eof(native, handle):
    require(PRE_IO["read_bytes"] + 1 <= 33554432, "BOOTSTRAP_EOF_READ_GUARD")
    PRE_IO["read_bytes"] += 1
    buffer, returned = ctypes.create_string_buffer(1), ctypes.c_uint32()
    ok, error = io_call("bootstrap.eof", native.call, "ReadFile", handle, buffer, 1,
                        ctypes.byref(returned), None)
    require(not ok and error == 109 and returned.value == 0, "BOOTSTRAP_EOF_UNCONFIRMED")


'''
results = {}
for name in ("targeted_validator.py", "trusted_h.py", "root_provider.py"):
    raw = (prior / name).read_bytes()
    ref = build["sources"][name]
    assert len(raw) == ref["bytes"] and hashlib.sha256(raw).hexdigest() == ref["sha256"]
    text = once(raw.decode("utf-8"), old_root, new_root)
    if name == "targeted_validator.py":
        text = once(text, 'def read_bootstrap(policy, native, handle):\n', helper + 'def read_bootstrap(policy, native, handle):\n')
        text = once(text, '    require(len(raw) == length, "BOOTSTRAP_BODY_INCOMPLETE")\n    packet = json.loads(raw)\n',
                    '    require(len(raw) == length, "BOOTSTRAP_BODY_INCOMPLETE")\n    bootstrap_require_eof(native, handle)\n    packet = json.loads(raw)\n')
    elif name == "trusted_h.py":
        text = once(text, build["sources"]["targeted_validator.py"]["sha256"], results["targeted_validator.py"]["sha256"])
    results[name] = save(name, text)
    results[name]["input_sha256"] = ref["sha256"]

raw = (prior / "direct_loader.py").read_bytes()
assert hashlib.sha256(raw).hexdigest() == build["sources"]["direct_loader.py"]["sha256"]
text = once(raw.decode("utf-8"), old_root, new_root)
for name in ("root_provider.py", "trusted_h.py", "targeted_validator.py"):
    before = (name, build["sources"][name]["bytes"], build["sources"][name]["sha256"])
    after = (name, results[name]["bytes"], results[name]["sha256"])
    text = once(text, repr(before), repr(after))
results["direct_loader.py"] = save("direct_loader.py", text)
refs = dict(build["loader_source_refs"])
for name in ("root_provider.py", "trusted_h.py", "targeted_validator.py"):
    refs[name] = {"path": str(here / name), "bytes": results[name]["bytes"], "sha256": results[name]["sha256"]}
record = {"schema": "r56-w-bootstrap-eof-candidate/1", "state": "CANDIDATE_DEFAULT_CLOSED",
          "future_namespace": new_root, "namespace_absent_at_build": True, "sources": results,
          "loader_source_refs": refs, "formal_native_starts": 0,
          "scope_limit": "one EOF observation added after W frame; writer exclusivity, external deadline, issuer and full costs remain pending"}
with (here / "build_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(record, fp, ensure_ascii=False, indent=2)
    fp.write("\n")
print(json.dumps({"state": record["state"], "sources": results}, ensure_ascii=True))
