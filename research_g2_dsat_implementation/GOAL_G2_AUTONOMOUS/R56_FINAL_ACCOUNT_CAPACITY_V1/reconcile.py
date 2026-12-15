"""Append conditional V12 final-account bounds and path observations."""
import datetime
import hashlib
import json
import os
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parent
prior = json.loads((root / "R56_JOINT_READ_ACCOUNT_V2" / "ledger_receipt.json").read_text(encoding="utf-8"))
expected = prior["new_sha256"]
old = {name: (root / name).read_bytes() for name in expected}
for name, raw in old.items():
    assert hashlib.sha256(raw).hexdigest() == expected[name], "ledger changed: " + name
analysis = json.loads((here / "actual.json").read_text(encoding="utf-8"))
audit = json.loads((here / "audit_actual.json").read_text(encoding="utf-8"))
spelling = json.loads((here / "image_spelling_actual.json").read_text(encoding="utf-8"))
assert analysis["state"] == "CONDITIONAL_ENVELOPES_AND_ALIAS_COUNTEREXAMPLE"
assert audit["state"] == "PASS_CONDITIONAL_ANALYSIS" and audit["conditional_max_bytes"] == {"H": 1111, "L": 1155, "ROOT": 605}
assert len(spelling["rows"]) == 2 and spelling["rows"][0]["state"] == "OBSERVED"
assert spelling["rows"][0]["actual_query_equals_exact"] and spelling["rows"][0]["original_handle_closed"]
assert spelling["rows"][1]["state"] == "CREATE_FAILED" and spelling["rows"][1]["winerror"] == 3
assert spelling["failed_w_workload_rerun"] is False

def ref(path):
    raw = path.read_bytes()
    return {"path": str(path), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def create(path, raw):
    with path.open("xb") as fp:
        fp.write(raw)
        fp.flush()
        os.fsync(fp.fileno())

report = ref(root / "R56_FINAL_ACCOUNT_CAPACITY_ACTUAL_V1.md")
names = ("analyze.py", "actual.json", "audit.py", "audit_actual.json", "H.raw", "L.raw", "ROOT_PARTIAL.raw", "ROOT_OVER.raw",
         "H_alias_rejected.raw", "image_spelling_probe.py", "image_spelling_actual.json", "short.stdout.raw", "short.stderr.raw",
         "long.stdout.raw", "long.stderr.raw")
items = [ref(here / name) for name in names]
key = "r56_final_account_capacity_actual_v1"
event = {"schema": "r56-final-account-capacity-event/1", "at": datetime.datetime.now().astimezone().isoformat(),
         "scheduler_status_observed": "active", "state": "CONDITIONAL_FINAL_REPORT_BOUNDS_WITH_PATH_GAP",
         "report": report, "items": items, "conditional_max_bytes": audit["conditional_max_bytes"],
         "actual_policy_limits": "UNKNOWN", "actual_formal_image_spelling": "UNKNOWN", "failure_paths": "UNKNOWN",
         "full_joint_cost_proved": False, "failed_w_workload": "UNKNOWN_INCOMPLETE_NO_RETRY", "prior_88": "UNKNOWN_NO_RETRY",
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
       "EXECUTION_LOG.md": old["EXECUTION_LOG.md"] + b"\r\n\r\n## V315 - Conditional V12 final-account capacity\r\n\r\nUnder explicit fixed-image, two-export and finite-counter assumptions, serialized H/L/ROOT final reports have conditional maxima 1111/1155/605 bytes. A synthetically long Path-equivalent image is refused at 7111 bytes; a short real alias resolved to the fixed spelling while the long alias creation failed Win32 3. Actual formal image spelling, policy maxima, failure and full 2 MiB/32 MiB budgets remain open. Earlier W and 88 UNKNOWN states remain without retry. Formal Native starts 0, quota 1. See R56_FINAL_ACCOUNT_CAPACITY_ACTUAL_V1.md.\r\n"}
for name, raw in old.items():
    create(root / (name + ".PRE_V315.snapshot"), raw)
for name, raw in new.items():
    assert hashlib.sha256((root / name).read_bytes()).hexdigest() == expected[name]
    temp = root / (name + ".V315.new")
    create(temp, raw)
    os.replace(temp, root / name)
receipt = {"state": "COMPLETE", "event": key, "old_sha256": expected,
           "new_sha256": {name: hashlib.sha256(raw).hexdigest() for name, raw in new.items()},
           "report": report, "formal_Native_starts": 0, "quota_remaining": 1,
           "failed_w_workload_retry_count": 0}
create(here / "ledger_receipt.json", (json.dumps(receipt, ensure_ascii=False, indent=2) + "\n").encode())
print(json.dumps({"state": receipt["state"], "event": key}))
