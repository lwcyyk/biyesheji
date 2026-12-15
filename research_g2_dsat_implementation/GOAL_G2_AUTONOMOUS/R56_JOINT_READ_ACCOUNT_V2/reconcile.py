"""Append V12 partial joint-read accounting evidence to the ledgers."""
import datetime
import hashlib
import json
import os
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parent
prior = json.loads((root / "R56_W_BOOTSTRAP_EOF_V2" / "ledger_receipt.json").read_text(encoding="utf-8"))
expected = prior["new_sha256"]
old = {name: (root / name).read_bytes() for name in expected}
for name, raw in old.items():
    assert hashlib.sha256(raw).hexdigest() == expected[name], "ledger changed: " + name
counterexample = json.loads((root / "R56_JOINT_READ_ACCOUNT_V1" / "counterexample_actual.json").read_text())
audit = json.loads((here / "audit_actual.json").read_text(encoding="utf-8"))
final = json.loads((here / "final_account_actual.json").read_text(encoding="utf-8"))
fixture = json.loads((here / "actual.json").read_text(encoding="utf-8"))
stage = json.loads((here / "fixture_stage.json").read_text(encoding="utf-8"))
assert counterexample["state"] == "SYNTHETIC_PROJECTION_COLLISION" and counterexample["large_joint_charge"] == 41943040
assert audit["state"] == "PASS_SCOPED_CONTROLS" and len(audit["cases"]) == 13 and len(audit["root_return_cases"]) == 4
assert final["state"] == "PASS_SCOPED_CONTROLS" and len(final["cases"]) == 7
assert fixture["state"] == "PASS_SCOPED_COMPONENT" and len(stage["objects"]) == 16

def ref(path):
    raw = path.read_bytes()
    return {"path": str(path), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def create(path, raw):
    with path.open("xb") as fp:
        fp.write(raw)
        fp.flush()
        os.fsync(fp.fileno())

report = ref(root / "R56_JOINT_READ_ACCOUNT_ACTUAL_V1.md")
items = [ref(root / "R56_JOINT_READ_ACCOUNT_V1" / name) for name in ("counterexample.py", "counterexample_actual.json")]
names = ["derive.py", "targeted_validator.py", "trusted_h.py", "root_provider.py", "direct_loader.py", "build_actual.json",
         "audit.py", "audit_actual.json", "final_account_audit.py", "final_account_actual.json",
         "fixture_worker.py", "component.py", "fixture_stage.json", "actual.json"]
names += [role + "." + suffix for role in ("ROOT", "H", "L", "W") for suffix in ("stdout.raw", "stderr.raw")]
items += [ref(here / name) for name in names]
for row in stage["objects"]:
    item = ref(here / "fixture" / row["leaf"])
    assert item["bytes"] == row["bytes"] and item["sha256"] == row["sha256"]
    items.append(item)
key = "r56_joint_read_account_actual_v1"
event = {"schema": "r56-joint-read-account-event/1", "at": datetime.datetime.now().astimezone().isoformat(),
         "scheduler_status_observed": "active", "state": "CANDIDATE_DEFAULT_CLOSED_WITH_PARTIAL_NAMED_ACCOUNT",
         "report": report, "items": items, "external_and_implicit_costs": "UNKNOWN", "protected_publication": False,
         "formal_entry_qualified": False, "full_joint_cost_proved": False,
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
       "EXECUTION_LOG.md": old["EXECUTION_LOG.md"] + b"\r\n\r\n## V314 - Partial four-role named read accounting\r\n\r\nV11 synthetic projections concealed individually valid charges whose four-role sum exceeded 32 MiB. Default-closed V12 records strict ROOT/H/L/W named charges, refuses known over-limit and missing cases, and labels external/implicit costs UNKNOWN. Boundary, output and four-role binding controls passed; full report capacity, external authority and total budget remain unproved. Earlier W and 88 UNKNOWN states remain without retry. Formal Native starts 0, quota 1. See R56_JOINT_READ_ACCOUNT_ACTUAL_V1.md.\r\n"}
for name, raw in old.items():
    create(root / (name + ".PRE_V314.snapshot"), raw)
for name, raw in new.items():
    assert hashlib.sha256((root / name).read_bytes()).hexdigest() == expected[name]
    temp = root / (name + ".V314.new")
    create(temp, raw)
    os.replace(temp, root / name)
receipt = {"state": "COMPLETE", "event": key, "old_sha256": expected,
           "new_sha256": {name: hashlib.sha256(raw).hexdigest() for name, raw in new.items()},
           "report": report, "formal_Native_starts": 0, "quota_remaining": 1,
           "failed_w_workload_retry_count": 0}
create(here / "ledger_receipt.json", (json.dumps(receipt, ensure_ascii=False, indent=2) + "\n").encode())
print(json.dumps({"state": receipt["state"], "event": key}))
