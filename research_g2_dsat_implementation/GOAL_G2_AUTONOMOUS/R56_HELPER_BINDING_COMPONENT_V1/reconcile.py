"""Append one source-bound event to current ledgers, retaining exact snapshots."""
import datetime
import hashlib
import json
import os
from pathlib import Path

root = Path(r"D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS")
here = root / "R56_HELPER_BINDING_COMPONENT_V1"
expected = {
    "GOAL_STATE.json": "dc91d3a79062509e72ad6c7148839c541a1d6646772aa27ed24b1c9deb3834d2",
    "SOURCE_LOCK.json": "4f45a5044b6bb1b01b0e5c0c41189855e8e94ed4c71089963121b75383d85189",
    "EXECUTION_LOG.md": "bc69474f5d3db64f913fb71c430066778e46ec5439ef39bb796aeb722e3c0237",
}
key = "r56_helper_rebind_loader_component_actual_v1"


def file_ref(path):
    raw = path.read_bytes()
    return {"path": str(path), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def insert_property(raw, key, value):
    document = json.loads(raw.decode("utf-8-sig"))
    if key in document:
        raise ValueError("event exists")
    end = raw.rfind(b"}")
    if end < 0 or raw[end + 1:].strip():
        raise ValueError("unexpected JSON boundary")
    fragment = json.dumps(key, ensure_ascii=False).encode("utf-8") + b": " + json.dumps(value, ensure_ascii=False, indent=2).encode("utf-8")
    result = raw[:end].rstrip() + b",\n  " + fragment + b"\n" + raw[end:]
    json.loads(result.decode("utf-8-sig"))
    return result


old = {name: (root / name).read_bytes() for name in expected}
for name, raw in old.items():
    if hashlib.sha256(raw).hexdigest() != expected[name]:
        raise ValueError("ledger changed: " + name)
report = file_ref(root / "R56_HELPER_REBIND_LOADER_COMPONENT_ACTUAL_V1.md")
items = [file_ref(here / p) for p in ("diagnostic.py", "diagnostic_actual.json", "worker.py", "component.py", "actual.json", "ast_audit.py", "ast_actual.json", "worker.stdout.raw", "worker.stderr.raw")]
items += [file_ref(root / "R56_DIRECT_HL_CANDIDATES_V2" / p) for p in ("h_direct_candidate.py", "l_direct_candidate.py", "h_direct_candidate.diff", "l_direct_candidate.diff")]
items += [file_ref(root / "R56_DIRECT_REBIND_COMPONENT_V1" / p) for p in ("build.py", "build_actual.json", "ast_audit.py", "ast_actual.json", "root_provider.py", "trusted_h.py", "targeted_validator.py", "unbound_entry_component.py", "unbound_actual.json")]
items += [file_ref(root / "R56_DIRECT_LOADER_PROBE_V1" / p) for p in ("loader_probe.py", "component.py", "actual.json")]
items += [file_ref(root / "R56_DIRECT_LOADER_PROBE_V2" / p) for p in ("loader_probe.py", "component.py", "actual.json", "price.py", "price_actual.json", "ROOT.stdout.raw", "ROOT.stderr.raw", "H.stdout.raw", "H.stderr.raw", "L.stdout.raw", "L.stderr.raw")]
event = {
    "schema": "r56-helper-rebind-loader-component/1", "event_key": key,
    "at": datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(),
    "scheduler_status_observed": "active", "prior_checkpoint": "V295",
    "state": "PARTIAL_WITH_UNKNOWN_88", "attempt88": "UNKNOWN_NO_RETRY", "linked_token_used": False,
    "elevated_path_qualified": False, "formal_R56_abi_equivalence_proved": False,
    "actual_formal_savings": "UNKNOWN", "formal_issuer_qualified": False,
    "full_formal_R1_R8_proved": False, "formal_Native_starts": 0,
    "formal_Native_quota_remaining": 1, "whole_goal_completed": False,
    "report": report, "source_refs": items,
}
new = {
    "GOAL_STATE.json": insert_property(old["GOAL_STATE.json"], key, event),
    "SOURCE_LOCK.json": insert_property(old["SOURCE_LOCK.json"], key, {"event": event, "report": report, "items": items}),
    "EXECUTION_LOG.md": old["EXECUTION_LOG.md"] + b"\r\n\r\n## V296 - Helper binding, source rebind and loader probes\r\n\r\nH/L helper binding counterexamples were corrected; isolated sources were rebound and three protected-Python loader probes ran without ctypes. Image paths yield a conditional subtotal only; trusted loading, full runs and prior 88 UNKNOWN remain open. Integrated R56, remaining ABI gaps, provenance and R1-R8 remain open. Formal Native starts 0, quota 1. See R56_HELPER_REBIND_LOADER_COMPONENT_ACTUAL_V1.md.\r\n",
}
for name, raw in old.items():
    with (root / (name + ".PRE_V296.snapshot")).open("xb") as fp:
        fp.write(raw)
        fp.flush()
        os.fsync(fp.fileno())
for name, raw in new.items():
    target = root / name
    if hashlib.sha256(target.read_bytes()).hexdigest() != expected[name]:
        raise ValueError("ledger changed during reconciliation: " + name)
    temp = root / (name + ".V296.new")
    with temp.open("xb") as fp:
        fp.write(raw)
        fp.flush()
        os.fsync(fp.fileno())
    os.replace(temp, target)
receipt = {"state": "COMPLETE", "event": key, "old_sha256": expected,
           "new_sha256": {n: hashlib.sha256(b).hexdigest() for n, b in new.items()},
           "formal_Native_starts": 0, "quota_remaining": 1, "report": report}
with (here / "ledger_receipt.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(receipt, fp, ensure_ascii=False, indent=2)
    fp.write("\n")
    fp.flush()
    os.fsync(fp.fileno())
print(json.dumps(receipt, ensure_ascii=True))
