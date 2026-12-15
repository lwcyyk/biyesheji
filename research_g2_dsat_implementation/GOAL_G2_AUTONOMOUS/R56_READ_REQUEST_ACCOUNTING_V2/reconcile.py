"""Append the actual counterexample and request-accounting successor."""
import datetime
import hashlib
import json
import os
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parent
receipt = json.loads((root / "R56_DIRECT_COMPONENT_SCOPE_V3" / "ledger_receipt.json").read_text(encoding="utf-8"))
expected = receipt["new_sha256"]
old = {name: (root / name).read_bytes() for name in expected}
for name, data in old.items():
    assert hashlib.sha256(data).hexdigest() == expected[name], "ledger changed: " + name
counter = json.loads((root / "R56_READ_REQUEST_ACCOUNTING_V1" / "counterexample_actual.json").read_text(encoding="utf-8"))
audit = json.loads((here / "audit_actual.json").read_text(encoding="utf-8"))
assert counter["state"] == "COUNTEREXAMPLE_CONFIRMED" and len(counter["rows"]) == 4
assert audit["state"] == "PASS_SCOPED_CONTROLS" and len(audit["controls"]) == 14

def ref(path):
    raw = path.read_bytes()
    return {"path": str(path), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def create(path, data):
    with path.open("xb") as fp:
        fp.write(data)
        fp.flush()
        os.fsync(fp.fileno())

report = ref(root / "R56_READ_REQUEST_ACCOUNTING_COMPONENT_ACTUAL_V1.md")
items = [ref(root / "R56_READ_REQUEST_ACCOUNTING_V1" / name) for name in ("counterexample.py", "counterexample_actual.json")]
items += [ref(here / name) for name in ("derive.py", "root_provider.py", "trusted_h.py", "targeted_validator.py", "build_actual.json", "audit.py", "audit_actual.json")]
key = "r56_read_request_accounting_component_actual_v1"
event = {"schema": "r56-read-request-accounting-component/1", "at": datetime.datetime.now().astimezone().isoformat(),
         "scheduler_status_observed": "active", "state": "CANDIDATE_WITH_JOINT_ACCOUNT_PENDING",
         "report": report, "items": items, "prior_88": "UNKNOWN_NO_RETRY", "protected_publication": False,
         "cross_process_loader_connected": False, "full_formal_R1_R8_proved": False,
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
       "EXECUTION_LOG.md": old["EXECUTION_LOG.md"] + b"\r\n\r\n## V301 - Read-request accounting counterexample and successor\r\n\r\nH and L/W ordinary reads counted returned bytes after reading; seven-byte synthetic controls requested eight and charged seven, or zero on a raised read. V4 candidates precharge requested bytes, and 14 synthetic normal, short, failed and boundary controls passed. Cross-role budget, protected loader and full acceptance remain open. Prior 88 UNKNOWN remains without retry. Formal Native starts 0, quota 1. See R56_READ_REQUEST_ACCOUNTING_COMPONENT_ACTUAL_V1.md.\r\n"}
for name, raw in old.items():
    create(root / (name + ".PRE_V301.snapshot"), raw)
for name, raw in new.items():
    assert hashlib.sha256((root / name).read_bytes()).hexdigest() == expected[name]
    temp = root / (name + ".V301.new")
    create(temp, raw)
    os.replace(temp, root / name)
record = {"state": "COMPLETE", "event": key, "old_sha256": expected,
          "new_sha256": {name: hashlib.sha256(raw).hexdigest() for name, raw in new.items()},
          "report": report, "formal_Native_starts": 0, "quota_remaining": 1}
create(here / "ledger_receipt.json", (json.dumps(record, ensure_ascii=False, indent=2) + "\n").encode())
print(json.dumps({"state": record["state"], "event": key}))
