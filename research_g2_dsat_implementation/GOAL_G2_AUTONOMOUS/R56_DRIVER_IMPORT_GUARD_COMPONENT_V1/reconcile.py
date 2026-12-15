"""Append one source-bound event to current ledgers, retaining exact snapshots."""
import datetime
import hashlib
import json
import os
from pathlib import Path

root = Path(r"D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS")
here = root / "R56_DRIVER_IMPORT_GUARD_COMPONENT_V1"
expected = {
    "GOAL_STATE.json": "d28cfe6a89c8b0e7a6a475f6095aa9a4587296f79457529316814c543faeebe1",
    "SOURCE_LOCK.json": "181d96aa65390ec90009e5eab4161d9af52a7a177c464646d4fea2de3804b64a",
    "EXECUTION_LOG.md": "6e073ddcc5777355c12b149919f4dcffdf8a0a6e098beb5820366599dede8d46",
}
key = "r56_w_driver_import_guard_component_actual_v1"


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
report = file_ref(root / "R56_W_DRIVER_IMPORT_GUARD_COMPONENT_ACTUAL_V1.md")
items = [file_ref(here / p) for p in ("driver_import_guard.py", "worker.py", "component.py", "actual.json", "ast_audit.py", "ast_actual.json", "contrast_worker.py", "contrast_component.py", "contrast_actual.json", "contrast_audit.py", "contrast_audit_actual.json", "artifact_manifest.py", "artifact_manifest_actual.json", "contrast_baseline.stdout.raw", "contrast_baseline.stderr.raw", "contrast_guarded.stdout.raw", "contrast_guarded.stderr.raw")]
items += [file_ref(root / "R56_DIRECT_W_IMPORT_COMPONENT_V1" / p) for p in ("worker.py", "component.py", "actual.json", "price.py", "price_actual.json", "stdout.raw", "stderr.raw")]
items += [file_ref(root / "R56_DIRECT_W_IMPORT_COMPONENT_V2" / p) for p in ("worker.py", "component.py", "actual.json", "price.py", "price_actual.json", "stdout.raw", "stderr.raw")]
items += [file_ref(root / "R56_DIRECT_HL_CANDIDATES_V3" / p) for p in ("l_direct_candidate.py", "candidate.diff")]
items += [file_ref(root / "R56_DIRECT_REBIND_COMPONENT_V2" / p) for p in ("build.py", "build_actual.json", "ast_audit.py", "ast_actual.json", "root_provider.py", "trusted_h.py", "targeted_validator.py")]
items += [file_ref(root / "R56_DIRECT_DRIVER_COMPONENT_V1" / p) for p in ("direct_driver.py", "candidate.diff")]
event = {
    "schema": "r56-w-driver-import-guard-component/1", "event_key": key,
    "at": datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(),
    "scheduler_status_observed": "active", "prior_checkpoint": "V297",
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
    "EXECUTION_LOG.md": old["EXECUTION_LOG.md"] + b"\r\n\r\n## V298 - W frozen Driver guarded import contrast\r\n\r\nFrozen Driver import loaded ctypes in the W sample. A bounded module-local guard passed two 20-variant local contrasts with matching selected semantics, while 32 of 76 artifact byte pairs differed. Guarded import sample stayed ctypes-free; full qualification and prior 88 UNKNOWN remain open. Integrated R56, remaining ABI gaps, provenance and R1-R8 remain open. Formal Native starts 0, quota 1. See R56_W_DRIVER_IMPORT_GUARD_COMPONENT_ACTUAL_V1.md.\r\n",
}
for name, raw in old.items():
    with (root / (name + ".PRE_V298.snapshot")).open("xb") as fp:
        fp.write(raw)
        fp.flush()
        os.fsync(fp.fileno())
for name, raw in new.items():
    target = root / name
    if hashlib.sha256(target.read_bytes()).hexdigest() != expected[name]:
        raise ValueError("ledger changed during reconciliation: " + name)
    temp = root / (name + ".V298.new")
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
