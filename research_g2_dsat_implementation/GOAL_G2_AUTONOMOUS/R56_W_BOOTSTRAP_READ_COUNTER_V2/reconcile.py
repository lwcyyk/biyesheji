"""Append W bootstrap accounting counterexample and V10 component evidence."""
import datetime
import hashlib
import json
import os
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parent
prior = json.loads((root / "R56_DIRECT_V9_EXPANDED_CUSTODY_V1" / "ledger_receipt.json").read_text(encoding="utf-8"))
expected = prior["new_sha256"]
old = {name: (root / name).read_bytes() for name in expected}
for name, raw in old.items():
    assert hashlib.sha256(raw).hexdigest() == expected[name], "ledger changed: " + name
counterexample = json.loads((root / "R56_W_BOOTSTRAP_READ_COUNTER_V1" / "counterexample_actual.json").read_text())
real = json.loads((here / "actual.json").read_text(encoding="utf-8"))
fragment = json.loads((here / "fragment_actual.json").read_text(encoding="utf-8"))
fragment_real = json.loads((here / "fragment_real_actual.json").read_text(encoding="utf-8"))
audit = json.loads((here / "audit_actual.json").read_text(encoding="utf-8"))
bounds = json.loads((here / "bounds_actual.json").read_text(encoding="utf-8"))
sender = json.loads((here / "sender_actual.json").read_text(encoding="utf-8"))
packet = json.loads((here / "packet_bound_actual.json").read_text(encoding="utf-8"))
assert counterexample["state"] == "SYNTHETIC_COUNTEREXAMPLE_CONFIRMED"
assert real["state"] == fragment_real["state"] == "PASS_SCOPED_COMPONENT"
assert fragment["state"] == "PASS_SCOPED_CONTROLS" and len(fragment["cases"]) == 6
assert audit["state"] == "PASS_SCOPED_STATIC_AND_COMPONENTS" and bounds["state"] == "CONDITIONAL_BOUND_ONLY"
assert sender["state"] == "PASS_SCOPED_STATIC_AUDIT" and packet["packet_max_bytes_under_conditions"] == 318
assert fragment_real["read_request_charge"] == 6 and fragment_real["failed_w_workload_rerun"] is False

def ref(path):
    raw = path.read_bytes()
    return {"path": str(path), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def create(path, raw):
    with path.open("xb") as fp:
        fp.write(raw)
        fp.flush()
        os.fsync(fp.fileno())

report = ref(root / "R56_W_BOOTSTRAP_READ_COUNTER_ACTUAL_V1.md")
items = [ref(root / "R56_W_BOOTSTRAP_READ_COUNTER_V1" / name) for name in ("counterexample.py", "counterexample_actual.json")]
names = ("derive.py", "targeted_validator.py", "trusted_h.py", "root_provider.py", "direct_loader.py", "build_actual.json",
         "worker.py", "component.py", "stdout.raw", "stderr.raw", "actual.json", "fragment_audit.py", "fragment_actual.json",
         "fragment_real.py", "fragment_real_actual.json", "audit.py", "audit_actual.json", "bounds_audit.py", "bounds_actual.json",
         "sender_audit.py", "sender_actual.json", "packet_bound.py", "packet_bound_actual.json")
items += [ref(here / name) for name in names]
key = "r56_w_bootstrap_read_counter_actual_v1"
event = {"schema": "r56-w-bootstrap-read-counter-event/1", "at": datetime.datetime.now().astimezone().isoformat(),
         "scheduler_status_observed": "active", "state": "CANDIDATE_DEFAULT_CLOSED_WITH_REAL_PIPE_COMPONENTS",
         "report": report, "items": items, "protected_publication": False, "formal_entry_qualified": False,
         "full_joint_cost_proved": False, "failed_w_workload": "UNKNOWN_INCOMPLETE_NO_RETRY",
         "prior_88": "UNKNOWN_NO_RETRY", "formal_Native_starts": 0, "formal_Native_quota_remaining": 1,
         "whole_goal_completed": False}

def insert(raw, value):
    assert key not in json.loads(raw.decode("utf-8-sig"))
    end = raw.rfind(b"}")
    assert end >= 0 and not raw[end+1:].strip()
    out = raw[:end].rstrip() + b",\n  " + json.dumps(key).encode() + b": " + json.dumps(value, ensure_ascii=False, indent=2).encode() + b"\n" + raw[end:]
    json.loads(out.decode("utf-8-sig"))
    return out

new = {"GOAL_STATE.json": insert(old["GOAL_STATE.json"], event),
       "SOURCE_LOCK.json": insert(old["SOURCE_LOCK.json"], {"event": event, "items": items}),
       "EXECUTION_LOG.md": old["EXECUTION_LOG.md"] + b"\r\n\r\n## V312 - W bootstrap ReadFile request accounting\r\n\r\nV9 bootstrap buffered reads omitted read-byte accounting; a synthetic buffered counterexample demonstrated the gap. Default-closed V10 precharges native pipe requests and passed real complete, truncated and split-write pipe controls plus synthetic failure tests. Fragmentation and actual packet-size bounds remain conditional; formal authority and joint budgets remain open. Earlier W and 88 UNKNOWN states remain without retry. Formal Native starts 0, quota 1. See R56_W_BOOTSTRAP_READ_COUNTER_ACTUAL_V1.md.\r\n"}
for name, raw in old.items():
    create(root / (name + ".PRE_V312.snapshot"), raw)
for name, raw in new.items():
    assert hashlib.sha256((root / name).read_bytes()).hexdigest() == expected[name]
    temp = root / (name + ".V312.new")
    create(temp, raw)
    os.replace(temp, root / name)
receipt = {"state": "COMPLETE", "event": key, "old_sha256": expected,
           "new_sha256": {name: hashlib.sha256(raw).hexdigest() for name, raw in new.items()},
           "report": report, "formal_Native_starts": 0, "quota_remaining": 1,
           "failed_w_workload_retry_count": 0}
create(here / "ledger_receipt.json", (json.dumps(receipt, ensure_ascii=False, indent=2) + "\n").encode())
print(json.dumps({"state": receipt["state"], "event": key}))
