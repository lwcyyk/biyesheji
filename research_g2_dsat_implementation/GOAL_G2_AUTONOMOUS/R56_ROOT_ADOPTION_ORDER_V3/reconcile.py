"""Append adoption counterexamples, V9 candidate and real fixture evidence."""
import datetime
import hashlib
import json
import os
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parent
prior = json.loads((root / "R56_LW_READ_EVIDENCE_V3" / "ledger_receipt.json").read_text(encoding="utf-8"))
expected = prior["new_sha256"]
old = {name: (root / name).read_bytes() for name in expected}
for name, raw in old.items():
    assert hashlib.sha256(raw).hexdigest() == expected[name], "ledger changed: " + name
v7 = json.loads((root / "R56_ROOT_ADOPTION_ORDER_V1" / "counterexample_actual.json").read_text())
v8 = json.loads((root / "R56_ROOT_ADOPTION_ORDER_V2" / "handle_range_counterexample_actual.json").read_text())
audit = json.loads((here / "audit_v2_actual.json").read_text(encoding="utf-8"))
ranges = json.loads((here / "range_actual.json").read_text(encoding="utf-8"))
strict = json.loads((here / "strict_actual.json").read_text(encoding="utf-8"))
fixture = json.loads((here / "actual.json").read_text(encoding="utf-8"))
stage = json.loads((here / "fixture_stage.json").read_text(encoding="utf-8"))
real = json.loads((root / "R56_ROOT_ADOPTION_REAL_COMPONENT_V1" / "actual.json").read_text(encoding="utf-8"))
assert v7["state"] == "SYNTHETIC_CONTROL_FLOW_COUNTEREXAMPLES" and v8["state"] == "SYNTHETIC_COUNTEREXAMPLE_CONFIRMED"
assert audit["state"] == "PASS_SCOPED_CONTROLS" and len(audit["adoption_cases"]) == 5
assert audit["main_host_adoption_precedes_independent_read"] is True
assert ranges["state"] == "PASS_SCOPED_CONTROLS" and len(ranges["rows"]) == 10
assert strict["state"] == "PASS_SCOPED_CONTROLS" and fixture["state"] == "PASS_SCOPED_COMPONENT"
assert real["state"] == "PASS_SCOPED_COMPONENT" and real["worker"]["receiver_receipt"]["closed"] is True

def ref(path):
    raw = path.read_bytes()
    return {"path": str(path), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def create(path, raw):
    with path.open("xb") as fp:
        fp.write(raw)
        fp.flush()
        os.fsync(fp.fileno())

report = ref(root / "R56_ROOT_ADOPTION_ORDER_COMPONENT_ACTUAL_V1.md")
items = [ref(root / "R56_ROOT_ADOPTION_ORDER_V1" / n) for n in ("counterexample.py", "counterexample_actual.json")]
items += [ref(root / "R56_ROOT_ADOPTION_ORDER_V2" / n) for n in ("derive.py", "targeted_validator.py", "trusted_h.py", "root_provider.py", "direct_loader.py", "build_actual.json", "audit.py", "audit_actual.json", "handle_range_counterexample.py", "handle_range_counterexample_actual.json")]
names = ["derive.py", "targeted_validator.py", "trusted_h.py", "root_provider.py", "direct_loader.py", "build_actual.json",
         "audit.py", "audit_actual.json", "audit_v2.py", "audit_v2_actual.json", "range_audit.py", "range_actual.json",
         "strict_audit.py", "strict_actual.json", "fixture_worker.py", "component.py", "fixture_stage.json", "actual.json"]
names += [role + "." + suffix for role in ("ROOT", "H", "L", "W") for suffix in ("stdout.raw", "stderr.raw")]
items += [ref(here / n) for n in names]
for row in stage["objects"]:
    item = ref(here / "fixture" / row["leaf"])
    assert item["bytes"] == row["bytes"] and item["sha256"] == row["sha256"]
    items.append(item)
real_dir = root / "R56_ROOT_ADOPTION_REAL_COMPONENT_V1"
items += [ref(real_dir / n) for n in ("receiver.py", "transfer_worker.py", "component.py", "actual.json", "receiver.stdout.raw", "receiver.stderr.raw", "transfer_worker.stdout.raw", "transfer_worker.stderr.raw")]
key = "r56_root_adoption_order_component_actual_v1"
event = {"schema": "r56-root-adoption-order-component/1", "at": datetime.datetime.now().astimezone().isoformat(),
         "scheduler_status_observed": "active", "state": "CANDIDATE_DEFAULT_CLOSED_WITH_SYNTHETIC_TRANSFER",
         "report": report, "items": items, "prior_88": "UNKNOWN_NO_RETRY", "protected_publication": False,
         "formal_entry_qualified": False, "complete_failure_and_joint_cost_proved": False,
         "formal_Native_starts": 0, "formal_Native_quota_remaining": 1, "whole_goal_completed": False}

def insert(raw, value):
    assert key not in json.loads(raw.decode("utf-8-sig"))
    end = raw.rfind(b"}")
    assert end >= 0 and not raw[end+1:].strip()
    out = raw[:end].rstrip() + b",\n  " + json.dumps(key).encode() + b": " + json.dumps(value, ensure_ascii=False, indent=2).encode() + b"\n" + raw[end:]
    json.loads(out.decode("utf-8-sig"))
    return out

new = {"GOAL_STATE.json": insert(old["GOAL_STATE.json"], event),
       "SOURCE_LOCK.json": insert(old["SOURCE_LOCK.json"], {"event": event, "items": items}),
       "EXECUTION_LOG.md": old["EXECUTION_LOG.md"] + b"\r\n\r\n## V305 - ROOT directory adoption order and real synthetic transfer\r\n\r\nV7 read L/W artifacts before accepting exported directory handles, and synthetic pre-registration failure could clear the remote slot. V9 moves adoption before L/W reads, retains uncertain adoption state, and bounds handle values. Scoped failure controls and one real ordinary-directory remote adoption passed; ACL qualification, external authority and joint budgets remain open. Prior 88 UNKNOWN remains without retry. Formal Native starts 0, quota 1. See R56_ROOT_ADOPTION_ORDER_COMPONENT_ACTUAL_V1.md.\r\n"}
for name, raw in old.items():
    create(root / (name + ".PRE_V305.snapshot"), raw)
for name, raw in new.items():
    assert hashlib.sha256((root / name).read_bytes()).hexdigest() == expected[name]
    temp = root / (name + ".V305.new")
    create(temp, raw)
    os.replace(temp, root / name)
receipt = {"state": "COMPLETE", "event": key, "old_sha256": expected,
           "new_sha256": {name: hashlib.sha256(raw).hexdigest() for name, raw in new.items()},
           "report": report, "formal_Native_starts": 0, "quota_remaining": 1}
create(here / "ledger_receipt.json", (json.dumps(receipt, ensure_ascii=False, indent=2) + "\n").encode())
print(json.dumps({"state": receipt["state"], "event": key}))
