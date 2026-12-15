"""Derive V7 strict-integer receipt validation from the V6 counterexample."""
import ast
import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
prior = here.parent / "R56_LW_READ_EVIDENCE_V2"
build = json.loads((prior / "build_actual.json").read_text(encoding="utf-8"))
witness = json.loads((prior / "root_bool_counterexample_actual.json").read_text(encoding="utf-8"))
assert witness["state"] == "COUNTEREXAMPLE_CONFIRMED"
old_root = r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V6"
new_root = r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V7"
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
        text = once(text, 'worker_summary.get("scope") == SELECTOR and worker_summary.get("completed") == 20',
                    'worker_summary.get("scope") == SELECTOR and type(worker_summary.get("completed")) is int\n                and worker_summary.get("completed") == 20')
    elif name == "trusted_h.py":
        text = once(text, build["sources"]["targeted_validator.py"]["sha256"], results["targeted_validator.py"]["sha256"])
    else:
        text = once(text, 'and worker_summary.get("scope") == "R52-14x20" and worker_summary.get("completed") == 20',
                    'and worker_summary.get("scope") == "R52-14x20" and type(worker_summary.get("completed")) is int\n         and worker_summary.get("completed") == 20')
        text = once(text, '         and worker_summary.get("source_read_requests_before_summary") == worker_reads\n',
                    '         and type(worker_summary.get("source_read_requests_before_summary")) is int\n         and worker_summary.get("source_read_requests_before_summary") == worker_reads\n')
        text = once(text, '         and host_receipt["state"].get("launcher_source_read_requests_before_final_report") == launcher_reads\n',
                    '         and type(host_receipt["state"].get("launcher_source_read_requests_before_final_report")) is int\n         and host_receipt["state"].get("launcher_source_read_requests_before_final_report") == launcher_reads\n')
        text = once(text, '         and host_receipt["state"].get("worker_source_read_requests_before_summary") == worker_reads,\n',
                    '         and type(host_receipt["state"].get("worker_source_read_requests_before_summary")) is int\n         and host_receipt["state"].get("worker_source_read_requests_before_summary") == worker_reads,\n')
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
source_refs = dict(build["loader_source_refs"])
for name in ("root_provider.py", "trusted_h.py", "targeted_validator.py"):
    source_refs[name] = {"path": str(here / name), "bytes": results[name]["bytes"], "sha256": results[name]["sha256"]}
record = {"schema": "r56-lw-read-evidence-strict-types-candidate/1", "state": "CANDIDATE_DEFAULT_CLOSED",
          "future_namespace": new_root, "namespace_absent_at_build": True, "sources": results,
          "loader_source_refs": source_refs, "formal_native_starts": 0,
          "scope_limit": "strict receipt integer checks; formal authority, complete costs and failure closure remain unresolved"}
with (here / "build_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(record, fp, ensure_ascii=False, indent=2)
    fp.write("\n")
print(json.dumps({"state": record["state"], "sources": results}, ensure_ascii=True))
