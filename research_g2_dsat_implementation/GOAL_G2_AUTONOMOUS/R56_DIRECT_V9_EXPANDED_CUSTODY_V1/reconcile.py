"""Append the expanded four-role import-only custody observation."""
import datetime
import hashlib
import json
import os
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parent
prior = json.loads((root / "R56_DIRECT_V9_COMPRESSION_MAPPING_V1" / "ledger_receipt.json").read_text(encoding="utf-8"))
expected = prior["new_sha256"]
old = {name: (root / name).read_bytes() for name in expected}
for name, raw in old.items():
    assert hashlib.sha256(raw).hexdigest() == expected[name], "ledger changed: " + name
actual = json.loads((here / "actual.json").read_text(encoding="utf-8"))
audit = json.loads((here / "audit_actual.json").read_text(encoding="utf-8"))
assert actual["state"] == "PASS_SCOPED_COMPONENT" and audit["state"] == "PASS_SCOPED_RECONCILIATION"
assert audit["held_images"] == 19 and sum(audit["additional_source_categories"].values()) == 74
assert audit["same_backing_checks"] == 76 and audit["mismatch_controls"] == 4
assert audit["partial_subtotal"] == 25502253 and audit["keeper_peak_tracked_handles"] == 132
assert audit["failed_w_workload_rerun"] is False

def ref(path):
    raw = path.read_bytes()
    return {"path": str(path), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def create(path, raw):
    with path.open("xb") as fp:
        fp.write(raw)
        fp.flush()
        os.fsync(fp.fileno())

report = ref(root / "R56_DIRECT_V9_EXPANDED_CUSTODY_ACTUAL_V1.md")
names = ["derive_child.py", "child_loader.py", "prepare_plan.py", "source_plan.json", "derive_parent.py",
         "parent.py", "component.py", "actual.json", "audit.py", "audit_actual.json", "parent.stdout.raw", "parent.stderr.raw"]
names += [role + "." + suffix for role in ("ROOT", "H", "L", "W") for suffix in ("stdout.raw", "stderr.raw")]
items = [ref(here / name) for name in names]
key = "r56_direct_v9_expanded_custody_actual_v1"
event = {"schema": "r56-direct-v9-expanded-custody-event/1", "at": datetime.datetime.now().astimezone().isoformat(),
         "scheduler_status_observed": "active", "state": "PARTIAL_EXPANDED_IMPORT_ONLY_CUSTODY_PASS",
         "report": report, "items": items, "held_images": 19, "held_additional_sources": 74,
         "same_backing_checks": 76, "unprotected_fixture_sources": 1, "formal_entry_qualified": False,
         "full_dynamic_closure_proved": False, "full_joint_cost_proved": False,
         "failed_w_workload": "UNKNOWN_INCOMPLETE_NO_RETRY", "prior_88": "UNKNOWN_NO_RETRY",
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
       "EXECUTION_LOG.md": old["EXECUTION_LOG.md"] + b"\r\n\r\n## V311 - Expanded V9 source custody and compression imports\r\n\r\nOne ordinary keeper held 19 image files and 74 additional sources before four import-only children. All 76 image-backing comparisons, four mismatch controls and observed module-path checks passed. The previous W workload and 88-source seal remain UNKNOWN and were not retried; full dynamic closure, formal issuer and joint resource bounds remain open. Formal Native starts 0, quota 1. See R56_DIRECT_V9_EXPANDED_CUSTODY_ACTUAL_V1.md.\r\n"}
for name, raw in old.items():
    create(root / (name + ".PRE_V311.snapshot"), raw)
for name, raw in new.items():
    assert hashlib.sha256((root / name).read_bytes()).hexdigest() == expected[name]
    temp = root / (name + ".V311.new")
    create(temp, raw)
    os.replace(temp, root / name)
receipt = {"state": "COMPLETE", "event": key, "old_sha256": expected,
           "new_sha256": {name: hashlib.sha256(raw).hexdigest() for name, raw in new.items()},
           "report": report, "formal_Native_starts": 0, "quota_remaining": 1,
           "failed_w_workload_retry_count": 0}
create(here / "ledger_receipt.json", (json.dumps(receipt, ensure_ascii=False, indent=2) + "\n").encode())
print(json.dumps({"state": receipt["state"], "event": key}))
