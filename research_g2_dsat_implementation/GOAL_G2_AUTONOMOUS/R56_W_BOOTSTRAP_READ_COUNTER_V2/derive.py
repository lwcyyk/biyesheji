"""Derive V10 with request-charged native pipe reads from protected V9."""
import ast
import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
goal = here.parent
source = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V9")
build = json.loads((goal / "R56_ROOT_ADOPTION_ORDER_V3" / "build_actual.json").read_text(encoding="utf-8"))
counter = json.loads((goal / "R56_W_BOOTSTRAP_READ_COUNTER_V1" / "counterexample_actual.json").read_text())
assert counter["state"] == "SYNTHETIC_COUNTEREXAMPLE_CONFIRMED"
old_root = r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V9"
new_root = r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V10"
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

helper = '''def bootstrap_read_exact(native, handle, length):
    require(type(length) is int and 0 <= length <= 4092, "BOOTSTRAP_READ_SIZE")
    data = bytearray()
    while len(data) < length:
        remaining = length - len(data)
        require(PRE_IO["read_bytes"] + remaining <= 33554432, "BOOTSTRAP_READ_GUARD")
        PRE_IO["read_bytes"] += remaining
        buffer, returned = ctypes.create_string_buffer(remaining), ctypes.c_uint32()
        ok, error = io_call("bootstrap.read", native.call, "ReadFile", handle, buffer, remaining,
                            ctypes.byref(returned), None)
        if not ok:
            if error == 109:
                break
            raise OSError(error, "R53_WIN32_ReadFile")
        require(returned.value <= remaining, "BOOTSTRAP_READ_COUNT")
        if returned.value == 0:
            break
        data.extend(buffer.raw[:returned.value])
    return bytes(data)


'''
results = {}
for name in ("targeted_validator.py", "trusted_h.py", "root_provider.py"):
    raw = (source / name).read_bytes()
    ref = build["sources"][name]
    assert len(raw) == ref["bytes"] and hashlib.sha256(raw).hexdigest() == ref["sha256"]
    text = once(raw.decode("utf-8"), old_root, new_root)
    if name == "targeted_validator.py":
        text = once(text, 'def read_bootstrap(policy, native, handle):\n', helper + 'def read_bootstrap(policy, native, handle):\n')
        text = once(text, 'prefix = io_call("bootstrap.read_prefix", sys.stdin.buffer.read, 4)',
                    'prefix = bootstrap_read_exact(native, handle, 4)')
        text = once(text, 'raw = io_call("bootstrap.read_body", sys.stdin.buffer.read, length)',
                    'raw = bootstrap_read_exact(native, handle, length)')
    elif name == "trusted_h.py":
        text = once(text, build["sources"]["targeted_validator.py"]["sha256"], results["targeted_validator.py"]["sha256"])
    results[name] = save(name, text)
    results[name]["input_sha256"] = ref["sha256"]

raw = (source / "direct_loader.py").read_bytes()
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
record = {"schema": "r56-w-bootstrap-native-read-candidate/1", "state": "CANDIDATE_DEFAULT_CLOSED",
          "future_namespace": new_root, "namespace_absent_at_build": True, "sources": results,
          "loader_source_refs": refs, "formal_native_starts": 0,
          "scope_limit": "request-accounted W bootstrap pipe; full joint IO, implicit native behavior and formal issuer unproved"}
with (here / "build_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(record, fp, ensure_ascii=False, indent=2)
    fp.write("\n")
print(json.dumps({"state": record["state"], "sources": results}, ensure_ascii=True))
