"""Derive V5 role commands and a default-closed loader from V4."""
import ast
import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
goal = here.parent
prior = goal / "R56_READ_REQUEST_ACCOUNTING_V2"
build = json.loads((prior / "build_actual.json").read_text(encoding="utf-8"))
old_root = r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V4"
new_root = r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V5"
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

results = {}
for name in ("targeted_validator.py", "trusted_h.py", "root_provider.py"):
    raw = (prior / name).read_bytes()
    ref = build["sources"][name]
    assert len(raw) == ref["bytes"] and hashlib.sha256(raw).hexdigest() == ref["sha256"]
    text = once(raw.decode("utf-8"), old_root, new_root)
    if name == "targeted_validator.py":
        text = once(text, 'ROOT_PROVIDER_PATH = R56_ROOT + r"\\root_provider.py"\n',
                    'ROOT_PROVIDER_PATH = R56_ROOT + r"\\root_provider.py"\nDIRECT_LOADER = R56_ROOT + r"\\direct_loader.py"\n')
        text = once(text, 'PRE_IO, ACTIVE_BUDGET = {"calls": 0, "read_bytes": 0}, None',
                    'PRE_IO, ACTIVE_BUDGET = {"calls": _DIRECT_COMPONENTS["loader_charge"]["io"], "read_bytes": _DIRECT_COMPONENTS["loader_charge"]["read_bytes"], "loader_native_calls": _DIRECT_COMPONENTS["loader_charge"]["win32"]}, None')
        text = once(text, '        self.take("io", PRE_IO["calls"])\n',
                    '        self.take("io", PRE_IO["calls"])\n        self.take("win32", PRE_IO["loader_native_calls"])\n')
        text = once(text, '"utf8", SELF, "--mode", "worker"',
                    '"utf8", DIRECT_LOADER, "--r56-role", "W", "--mode", "worker"')
    elif name == "trusted_h.py":
        text = once(text, 'ROOT_PROVIDER_PATH = R56_ROOT + r"\\root_provider.py"\n',
                    'ROOT_PROVIDER_PATH = R56_ROOT + r"\\root_provider.py"\nDIRECT_LOADER = R56_ROOT + r"\\direct_loader.py"\n')
        text = once(text, 'IO_STATE = {"calls": 0, "read_bytes": 0, "budget": None}',
                    'IO_STATE = {"calls": _DIRECT_COMPONENTS["loader_charge"]["io"], "read_bytes": _DIRECT_COMPONENTS["loader_charge"]["read_bytes"], "bootstrap_native_calls": _DIRECT_COMPONENTS["loader_charge"]["win32"], "budget": None}')
        text = once(text, '"utf8", VALIDATOR, "--mode", "launcher"',
                    '"utf8", DIRECT_LOADER, "--r56-role", "L", "--mode", "launcher"')
        text = once(text, build["sources"]["targeted_validator.py"]["sha256"], results["targeted_validator.py"]["sha256"])
    else:
        text = once(text, 'HOST = ROOT + r"\\trusted_h.py"\n',
                    'HOST = ROOT + r"\\trusted_h.py"\nDIRECT_LOADER = ROOT + r"\\direct_loader.py"\n')
        text = once(text, '    start = time.monotonic()\n    counter = {"calls": 0, "read_bytes": 0}\n',
                    '    start = _DIRECT_COMPONENTS["loader_start"]\n    counter = {"calls": _DIRECT_COMPONENTS["loader_charge"]["io"], "read_bytes": _DIRECT_COMPONENTS["loader_charge"]["read_bytes"]}\n')
        text = once(text, '    budget.take("io", counter["calls"])\n    budget.take("read_bytes", counter["read_bytes"])\n',
                    '    budget.take("io", counter["calls"])\n    budget.take("read_bytes", counter["read_bytes"])\n    budget.take("win32", _DIRECT_COMPONENTS["loader_charge"]["win32"])\n')
        text = once(text, '"utf8", HOST,\n', '"utf8", DIRECT_LOADER, "--r56-role", "H",\n')
    results[name] = save(name, text)
    results[name]["input_sha256"] = ref["sha256"]

probe_raw = (goal / "R56_DIRECT_V4_FOUR_ROLE_BINDING_V1" / "worker.py").read_bytes()
probe_tree = ast.parse(probe_raw)
spec_node = next(node.value for node in probe_tree.body if isinstance(node, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id == "specs" for t in node.targets))
probe_specs = ast.literal_eval(spec_node)
specs, source_refs = {}, {}
for key, (relative, size, digest) in probe_specs.items():
    if key in ("ROOT", "H", "L"):
        continue
    path = goal / relative
    raw = path.read_bytes()
    assert len(raw) == size and hashlib.sha256(raw).hexdigest() == digest
    leaf = path.name
    specs[key] = (leaf, size, digest)
    source_refs[leaf] = {"path": str(path), "bytes": size, "sha256": digest}
for key, name in (("ROOT", "root_provider.py"), ("H", "trusted_h.py"), ("L", "targeted_validator.py")):
    specs[key] = (name, results[name]["bytes"], results[name]["sha256"])
    source_refs[name] = {"path": str(here / name), "bytes": results[name]["bytes"], "sha256": results[name]["sha256"]}
assert len(specs) == 15 and len(source_refs) == 15
template = (here / "loader_template.py.txt").read_text(encoding="utf-8")
loader = once(template, "__FROZEN_SPECS__", repr(specs))
results["direct_loader.py"] = save("direct_loader.py", loader)
record = {"schema": "r56-direct-loader-candidate/1", "state": "CANDIDATE_DEFAULT_CLOSED",
          "future_namespace": new_root, "namespace_absent_at_build": True, "sources": results,
          "loader_source_refs": source_refs, "formal_native_starts": 0,
          "scope_limit": "external qualification, complete implicit and joint costs, loader protected publication and formal authority remain unproved"}
with (here / "build_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(record, fp, ensure_ascii=False, indent=2)
    fp.write("\n")
print(json.dumps({"state": record["state"], "sources": results}, ensure_ascii=True))
