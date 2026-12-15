"""Append one source-bound event to current ledgers, retaining exact snapshots."""
import datetime
import hashlib
import json
import os
from pathlib import Path

root = Path(r"D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS")
here = root / "R56_DIRECT_HL_CANDIDATES_V1"
expected = {
    "GOAL_STATE.json": "00f94af370b044fa2773b3d9dcedd3b0a815a0c74954e73252b9acce751ccfc0",
    "SOURCE_LOCK.json": "03fdc129b8cabdb1368e242c50a5760a48564f1506d2e7857084f445e136a9f8",
    "EXECUTION_LOG.md": "dc0b63597d97abadeb29f56c4eb19b6c38c76018ca0f222c09b513ccf1dd9bc8",
}
key = "r56_direct_hl_candidates_component_actual_v1"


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
report = file_ref(root / "R56_DIRECT_HL_CANDIDATES_COMPONENT_ACTUAL_V1.md")
items = [file_ref(here / p) for p in ("h_direct_candidate.py", "l_direct_candidate.py", "h_direct_candidate.diff", "l_direct_candidate.diff", "worker.py", "component.py", "actual.json", "ast_audit.py", "ast_actual.json", "cleanup_gate_component.py", "cleanup_gate_actual.json")]
items += [file_ref(root / "R56_DIRECT_ROOT_COMPONENT_V2" / p) for p in ("root_provider_direct_candidate.py", "candidate.diff", "receipt_component.py", "receipt_actual.json")]
event = {
    "schema": "r56-direct-hl-candidate-component/1", "event_key": key,
    "at": datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(),
    "scheduler_status_observed": "active", "prior_checkpoint": "V288",
    "state": "PASS_SCOPED_COMPONENT", "linked_token_used": False,
    "elevated_path_qualified": False, "formal_R56_abi_equivalence_proved": False,
    "actual_formal_savings": "UNKNOWN", "formal_issuer_qualified": False,
    "full_formal_R1_R8_proved": False, "formal_Native_starts": 0,
    "formal_Native_quota_remaining": 1, "whole_goal_completed": False,
    "report": report, "source_refs": items,
}
new = {
    "GOAL_STATE.json": insert_property(old["GOAL_STATE.json"], key, event),
    "SOURCE_LOCK.json": insert_property(old["SOURCE_LOCK.json"], key, {"event": event, "report": report, "items": items}),
    "EXECUTION_LOG.md": old["EXECUTION_LOG.md"] + b"\r\n\r\n## V289 - Direct H/L source candidates and ROOT receipt compatibility\r\n\r\nIsolated H/L candidates passed unbound gates, H digest bootstrap, two pipe controls, AST and pending-slot cleanup checks; ROOT V2 direct PROCESS_INFORMATION receipt matched ctypes. Formal source binding, SDK ctypes and full budgets remain open. Integrated R56, remaining ABI gaps, provenance and R1-R8 remain open. Formal Native starts 0, quota 1. See R56_DIRECT_HL_CANDIDATES_COMPONENT_ACTUAL_V1.md.\r\n",
}
for name, raw in old.items():
    with (root / (name + ".PRE_V289.snapshot")).open("xb") as fp:
        fp.write(raw)
        fp.flush()
        os.fsync(fp.fileno())
for name, raw in new.items():
    target = root / name
    if hashlib.sha256(target.read_bytes()).hexdigest() != expected[name]:
        raise ValueError("ledger changed during reconciliation: " + name)
    temp = root / (name + ".V289.new")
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
