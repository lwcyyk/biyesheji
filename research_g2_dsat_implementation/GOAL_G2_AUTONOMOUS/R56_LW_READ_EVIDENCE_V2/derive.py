"""Derive a default-closed successor carrying L/W read-request snapshots."""
import ast
import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
goal = here.parent
prior = goal / "R56_DIRECT_LOADER_CANDIDATE_V1"
build = json.loads((prior / "build_actual.json").read_text(encoding="utf-8"))
witness = json.loads((goal / "R56_LW_READ_EVIDENCE_V1" / "counterexample_actual.json").read_text())
assert witness["state"] == "SYNTHETIC_PROJECTION_COLLISION"
old_root = r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V5"
new_root = r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V6"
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
        text = once(text, 'store.emit("LOCAL_RESOURCE_LEDGER.json", {"owner": "worker", "used_before_ledger": dict(budget.used),\n',
                    'store.emit("LOCAL_RESOURCE_LEDGER.json", {"owner": "worker", "used_before_ledger": dict(budget.used),\n        "source_read_requests_before_ledger": PRE_IO["read_bytes"],\n')
        text = once(text, 'summary = canonical({"scope": SELECTOR, "completed": len(witnesses), "passed": passed})',
                    'summary = canonical({"scope": SELECTOR, "completed": len(witnesses), "passed": passed,\n                         "source_read_requests_before_summary": PRE_IO["read_bytes"]})')
        text = once(text, '        require(state["exit_code"] == 0, "WORKER_NATIVE_EXIT_FAILURE")\n',
                    '''        require(state["exit_code"] == 0, "WORKER_NATIVE_EXIT_FAILURE")
        worker_summary = json.loads(bytes(streams["stdout.raw"]))
        worker_reads = worker_summary.get("source_read_requests_before_summary")
        require(worker_summary.get("scope") == SELECTOR and worker_summary.get("completed") == 20
                and worker_summary.get("passed") is True and type(worker_reads) is int
                and 0 <= worker_reads <= 33554432, "WORKER_READ_RECEIPT_UNCONFIRMED")
        state["worker_source_read_requests_before_summary"] = worker_reads
''')
        text = once(text, '        "errors": cleanup_errors, "native_calls": native.calls,\n',
                    '        "errors": cleanup_errors, "native_calls": native.calls,\n        "worker_source_read_requests_before_summary": state.get("worker_source_read_requests_before_summary"),\n')
        text = once(text, 'helper.final_account("L", budget, protection, io_call)',
                    'helper.final_account("L", budget, protection, io_call, source_read_requests=PRE_IO["read_bytes"])')
    elif name == "trusted_h.py":
        text = once(text, build["sources"]["targeted_validator.py"]["sha256"], results["targeted_validator.py"]["sha256"])
        text = once(text, '    cleanup = json.loads(bounded_read(base / "CLEANUP_STATUS.json", 16384, "inner-output"))\n',
                    '''    cleanup = json.loads(bounded_read(base / "CLEANUP_STATUS.json", 16384, "inner-output"))
    launcher_final = json.loads(bytes(streams["H_STDOUT.raw"]))
    launcher_reads = launcher_final.get("source_read_requests_before_final_report")
    worker_reads = cleanup.get("worker_source_read_requests_before_summary")
    require(launcher_final.get("schema") == "r56-successor-final-counters/1" and launcher_final.get("role") == "L"
            and type(launcher_reads) is int and 0 <= launcher_reads <= 33554432
            and type(worker_reads) is int and 0 <= worker_reads <= 33554432, "CHILD_READ_RECEIPT_UNCONFIRMED")
    state["launcher_source_read_requests_before_final_report"] = launcher_reads
    state["worker_source_read_requests_before_summary"] = worker_reads
''')
    else:
        text = once(text, 'def final_account(role, budget, protection, io):',
                    'def final_account(role, budget, protection, io, source_read_requests=None):')
        text = once(text, '''    raw = canonical({"schema": "r56-successor-final-counters/1", "role": role,
        "usage_before_report": dict(budget.used), "report_io_calls": 2,
        "exported_directory_pins": protection.exports,
        "io_after_report": budget.used["io"] + 2, "protection_close_confirmed": True,
        "direct_local_resolution": protection.direct_local_resolution})
''', '''    account = {"schema": "r56-successor-final-counters/1", "role": role,
        "usage_before_report": dict(budget.used), "report_io_calls": 2,
        "exported_directory_pins": protection.exports,
        "io_after_report": budget.used["io"] + 2, "protection_close_confirmed": True,
        "direct_local_resolution": protection.direct_local_resolution}
    if role == "L":
        need(type(source_read_requests) is int and 0 <= source_read_requests <= 33554432,
             "L_SOURCE_READ_RECEIPT_UNCONFIRMED")
        account["source_read_requests_before_final_report"] = source_read_requests
    else:
        need(source_read_requests is None, "SOURCE_READ_RECEIPT_ROLE")
    raw = canonical(account)
''')
        text = once(text, '    validate_direct_final(final)\n    protection.adopt_exports(final["exported_directory_pins"], root_identity,\n',
                    '''    validate_direct_final(final)
    launcher_reads = final.get("source_read_requests_before_final_report")
    worker_reads = child_cleanup.get("worker_source_read_requests_before_summary")
    _, worker_raw = protection.api.file_bytes(base / "stdout.raw", 65536)
    worker_summary = json.loads(worker_raw)
    need(type(launcher_reads) is int and 0 <= launcher_reads <= 33554432
         and type(worker_reads) is int and 0 <= worker_reads <= 33554432
         and worker_summary.get("scope") == "R52-14x20" and worker_summary.get("completed") == 20
         and worker_summary.get("passed") is True
         and worker_summary.get("source_read_requests_before_summary") == worker_reads
         and host_receipt["state"].get("launcher_source_read_requests_before_final_report") == launcher_reads
         and host_receipt["state"].get("worker_source_read_requests_before_summary") == worker_reads,
         "ROOT_CHILD_READ_RECEIPT_MISMATCH")
    protection.adopt_exports(final["exported_directory_pins"], root_identity,
''')
    results[name] = save(name, text)
    results[name]["input_sha256"] = ref["sha256"]

raw = (prior / "direct_loader.py").read_bytes()
assert hashlib.sha256(raw).hexdigest() == build["sources"]["direct_loader.py"]["sha256"]
text = once(raw.decode("utf-8"), old_root, new_root)
for key, name in (("ROOT", "root_provider.py"), ("H", "trusted_h.py"), ("L", "targeted_validator.py")):
    before = (name, build["sources"][name]["bytes"], build["sources"][name]["sha256"])
    after = (name, results[name]["bytes"], results[name]["sha256"])
    text = once(text, repr(before), repr(after))
results["direct_loader.py"] = save("direct_loader.py", text)
source_refs = dict(build["loader_source_refs"])
for name in ("root_provider.py", "trusted_h.py", "targeted_validator.py"):
    source_refs[name] = {"path": str(here / name), "bytes": results[name]["bytes"], "sha256": results[name]["sha256"]}
record = {"schema": "r56-lw-read-evidence-candidate/1", "state": "CANDIDATE_DEFAULT_CLOSED",
          "future_namespace": new_root, "namespace_absent_at_build": True, "sources": results,
          "loader_source_refs": source_refs, "formal_native_starts": 0,
          "scope_limit": "successful explicit-read snapshots and cross-check only; failures and whole aggregate still need independent evidence"}
with (here / "build_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(record, fp, ensure_ascii=False, indent=2)
    fp.write("\n")
print(json.dumps({"state": record["state"], "sources": results}, ensure_ascii=True))
