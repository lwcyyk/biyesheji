"""Append one V9 four-role image mapping observation to the ledgers."""
import datetime
import hashlib
import json
import os
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parent
prior = json.loads((root / "R56_DIRECT_V9_PROTECTED_PUBLICATION_V1" / "ledger_receipt.json").read_text(encoding="utf-8"))
expected = prior["new_sha256"]
old = {name: (root / name).read_bytes() for name in expected}
for name, raw in old.items():
    assert hashlib.sha256(raw).hexdigest() == expected[name], "ledger changed: " + name
record = json.loads((here / "actual.json").read_text(encoding="utf-8"))
audit = json.loads((here / "audit_actual.json").read_text(encoding="utf-8"))
assert record["state"] == "PASS_SCOPED_COMPONENT"
assert audit["state"] == "PASS_SCOPED_RECONCILIATION" and audit["same_backing_checks"] == 68
assert audit["mismatch_controls"] == 4 and audit["partial_subtotal"] == 22621293

def ref(path):
    raw = path.read_bytes()
    return {"path": str(path), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def create(path, raw):
    with path.open("xb") as fp:
        fp.write(raw)
        fp.flush()
        os.fsync(fp.fileno())

report = ref(root / "R56_DIRECT_V9_FOUR_ROLE_MAPPING_ACTUAL_V1.md")
names = ["derive.py", "child_loader.py", "parent.py", "component.py", "actual.json", "audit.py", "audit_actual.json",
         "parent.stdout.raw", "parent.stderr.raw"]
names += [role + "." + suffix for role in ("ROOT", "H", "L", "W") for suffix in ("stdout.raw", "stderr.raw")]
items = [ref(here / name) for name in names]
key = "r56_direct_v9_four_role_mapping_actual_v1"
event = {"schema": "r56-direct-v9-four-role-mapping-event/1", "at": datetime.datetime.now().astimezone().isoformat(),
         "scheduler_status_observed": "active", "state": "PARTIAL_FOUR_ROLE_IMAGE_BACKING_PASS",
         "report": report, "items": items, "sources": 17, "same_backing_checks": 68, "mismatch_controls": 4,
         "protected_v9_abi": True, "formal_entry_qualified": False, "full_joint_cost_proved": False,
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
       "EXECUTION_LOG.md": old["EXECUTION_LOG.md"] + b"\r\n\r\n## V307 - V9 protected ABI four-role image backing\r\n\r\nOne ordinary keeper held 17 qualified-at-observation image sources and sections through four non-formal V9 role probes. All 68 same-backing comparisons and four mismatch controls passed, including the protected V9 ABI; W exercised guarded Driver imports. Full preinitialization source custody, issuer and joint resources remain open. Prior 88 UNKNOWN remains without retry. Formal Native starts 0, quota 1. See R56_DIRECT_V9_FOUR_ROLE_MAPPING_ACTUAL_V1.md.\r\n"}
for name, raw in old.items():
    create(root / (name + ".PRE_V307.snapshot"), raw)
for name, raw in new.items():
    assert hashlib.sha256((root / name).read_bytes()).hexdigest() == expected[name]
    temp = root / (name + ".V307.new")
    create(temp, raw)
    os.replace(temp, root / name)
receipt = {"state": "COMPLETE", "event": key, "old_sha256": expected,
           "new_sha256": {name: hashlib.sha256(raw).hexdigest() for name, raw in new.items()},
           "report": report, "formal_Native_starts": 0, "quota_remaining": 1}
create(here / "ledger_receipt.json", (json.dumps(receipt, ensure_ascii=False, indent=2) + "\n").encode())
print(json.dumps({"state": receipt["state"], "event": key}))
