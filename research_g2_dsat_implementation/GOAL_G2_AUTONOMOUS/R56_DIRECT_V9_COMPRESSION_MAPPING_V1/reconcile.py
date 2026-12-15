"""Append compression mapping and harmless failure-capture evidence."""
import datetime
import hashlib
import json
import os
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parent
prior = json.loads((root / "R56_DIRECT_V9_WORKLOAD_GAP_V1" / "ledger_receipt.json").read_text(encoding="utf-8"))
expected = prior["new_sha256"]
old = {name: (root / name).read_bytes() for name in expected}
for name, raw in old.items():
    assert hashlib.sha256(raw).hexdigest() == expected[name], "ledger changed: " + name
actual = json.loads((here / "actual.json").read_text(encoding="utf-8"))
audit = json.loads((here / "audit_actual.json").read_text(encoding="utf-8"))
supervisor_dir = root / "R56_SUPERVISOR_FAILURE_CAPTURE_REAL_V1"
supervisor = json.loads((supervisor_dir / "actual.json").read_text(encoding="utf-8"))
assert actual["state"] == "PASS_SCOPED_COMPONENT" and audit["state"] == "PASS_SCOPED_RECONCILIATION"
assert audit["same_backing_checks"] == 19 and audit["partial_subtotal"] == 22168735
assert supervisor["state"] == "PASS_SCOPED_COMPONENT" and supervisor["child"]["exit"] == 7
assert supervisor["failed_w_workload_rerun"] is False

def ref(path):
    raw = path.read_bytes()
    return {"path": str(path), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def create(path, raw):
    with path.open("xb") as fp:
        fp.write(raw)
        fp.flush()
        os.fsync(fp.fileno())

report = ref(root / "R56_DIRECT_V9_COMPRESSION_MAPPING_ACTUAL_V1.md")
names = ("derive.py", "child_loader.py", "parent.py", "component.py", "actual.json", "audit.py", "audit_actual.json",
         "parent.stdout.raw", "parent.stderr.raw", "W.stdout.raw", "W.stderr.raw")
items = [ref(here / name) for name in names]
items += [ref(supervisor_dir / name) for name in ("component.py", "actual.json", "child.stdout.raw", "child.stderr.raw")]
key = "r56_direct_v9_compression_mapping_actual_v1"
event = {"schema": "r56-direct-v9-compression-mapping-event/1", "at": datetime.datetime.now().astimezone().isoformat(),
         "scheduler_status_observed": "active", "state": "PARTIAL_IMAGE_AND_FAILURE_CAPTURE_COMPONENTS",
         "report": report, "items": items, "same_backing_checks": 19, "compression_extensions": 2,
         "failed_workload": "UNKNOWN_INCOMPLETE_NO_RETRY", "prior_88": "UNKNOWN_NO_RETRY",
         "formal_entry_qualified": False, "full_joint_cost_proved": False, "formal_Native_starts": 0,
         "formal_Native_quota_remaining": 1, "whole_goal_completed": False}

def insert(raw, value):
    assert key not in json.loads(raw.decode("utf-8-sig"))
    end = raw.rfind(b"}")
    assert end >= 0 and not raw[end+1:].strip()
    out = raw[:end].rstrip() + b",\n  " + json.dumps(key).encode() + b": " + json.dumps(value, ensure_ascii=False, indent=2).encode() + b"\n" + raw[end:]
    json.loads(out.decode("utf-8-sig"))
    return out

new = {"GOAL_STATE.json": insert(old["GOAL_STATE.json"], event),
       "SOURCE_LOCK.json": insert(old["SOURCE_LOCK.json"], {"event": event, "items": items}),
       "EXECUTION_LOG.md": old["EXECUTION_LOG.md"] + b"\r\n\r\n## V310 - Compression image mapping and real failure-record control\r\n\r\nA separate import-only fixture mapped 19 images, including the two protected compression extensions, against held sections; all same-backing checks passed. A harmless real child exiting 7 exercised selected supervisor failure-record nodes and retained its original handle and streams. The earlier W workload and 88-source seal remain UNKNOWN and were not retried. Formal authority and joint resources remain open. Formal Native starts 0, quota 1. See R56_DIRECT_V9_COMPRESSION_MAPPING_ACTUAL_V1.md.\r\n"}
for name, raw in old.items():
    create(root / (name + ".PRE_V310.snapshot"), raw)
for name, raw in new.items():
    assert hashlib.sha256((root / name).read_bytes()).hexdigest() == expected[name]
    temp = root / (name + ".V310.new")
    create(temp, raw)
    os.replace(temp, root / name)
receipt = {"state": "COMPLETE", "event": key, "old_sha256": expected,
           "new_sha256": {name: hashlib.sha256(raw).hexdigest() for name, raw in new.items()},
           "report": report, "formal_Native_starts": 0, "quota_remaining": 1,
           "failed_w_workload_retry_count": 0}
create(here / "ledger_receipt.json", (json.dumps(receipt, ensure_ascii=False, indent=2) + "\n").encode())
print(json.dumps({"state": receipt["state"], "event": key}))
