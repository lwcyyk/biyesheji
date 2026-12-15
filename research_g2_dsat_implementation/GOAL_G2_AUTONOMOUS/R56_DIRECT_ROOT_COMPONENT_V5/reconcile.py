"""Append one source-bound event to current ledgers, retaining exact snapshots."""
import datetime
import hashlib
import json
import os
from pathlib import Path

root = Path(r"D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS")
here = root / "R56_DIRECT_ROOT_COMPONENT_V5"
expected = {
    "GOAL_STATE.json": "4d46e60cea9288fad4d4a8767e7d33bd28d256bdb870d3fdd5f663e525d83215",
    "SOURCE_LOCK.json": "5d9dbb5dbd86eb5cbd617520dd35277a8e1f2cb78ca86193bedfb8ab68f3eec6",
    "EXECUTION_LOG.md": "5e302802e91f70c7b505e8d1625dcca1e0132e3c28cc3faa33db9bda652b91e1",
}
key = "r56_direct_root_sdk_bootstrap_component_actual_v1"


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
report = file_ref(root / "R56_DIRECT_ROOT_SDK_BOOTSTRAP_COMPONENT_ACTUAL_V1.md")
items = [file_ref(here / p) for p in ("root_provider_direct_candidate.py", "candidate.diff", "worker.py", "component.py", "actual.json", "ast_audit.py", "ast_audit_v2.py", "ast_actual_v2.json")]
items += [file_ref(root / "R56_DIRECT_ROOT_COMPONENT_V3" / p) for p in ("root_provider_direct_candidate.py", "candidate.diff", "ast_audit.py", "ast_actual.json", "protected_transfer_worker.py", "protected_transfer_component.py", "protected_transfer_actual.json", "ordinary_constructor_worker.py", "ordinary_constructor_actual.json", "root_file_actual.json", "final_report_delta_actual.json", "final_account_actual.json", "memory_mismatch_component.py", "memory_mismatch_actual.json")]
items += [file_ref(root / "R56_ROOT_DIRECT_BOOTSTRAP_COMPONENT_V1" / p) for p in ("root_bootstrap_direct.py", "worker.py", "component.py", "actual.json")]
items += [file_ref(root / "R56_HL_DIRECT_NATIVE_COMPONENT_V3" / p) for p in ("r56_native_direct.py", "r56_direct_memory.py")]
items += [file_ref(root / "R56_DIRECT_SDK_COMPONENT_V9" / p) for p in ("direct_sdk.py", "pipe_actual.json", "transfer_actual.json", "root_file_actual.json")]
event = {
    "schema": "r56-direct-root-sdk-bootstrap-component/1", "event_key": key,
    "at": datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(),
    "scheduler_status_observed": "active", "prior_checkpoint": "V294",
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
    "EXECUTION_LOG.md": old["EXECUTION_LOG.md"] + b"\r\n\r\n## V295 - Direct ROOT SDK and bootstrap seam\r\n\r\nDirect ROOT protected-directory and synthetic transfer tests passed; an ordinary constructor refused cleanly. A mixed-ctypes counterexample and missing bootstrap-native charge were corrected in successors; empty-Job and accounting controls passed. Full qualification and prior 88 UNKNOWN remain open. Integrated R56, remaining ABI gaps, provenance and R1-R8 remain open. Formal Native starts 0, quota 1. See R56_DIRECT_ROOT_SDK_BOOTSTRAP_COMPONENT_ACTUAL_V1.md.\r\n",
}
for name, raw in old.items():
    with (root / (name + ".PRE_V295.snapshot")).open("xb") as fp:
        fp.write(raw)
        fp.flush()
        os.fsync(fp.fileno())
for name, raw in new.items():
    target = root / name
    if hashlib.sha256(target.read_bytes()).hexdigest() != expected[name]:
        raise ValueError("ledger changed during reconciliation: " + name)
    temp = root / (name + ".V295.new")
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
