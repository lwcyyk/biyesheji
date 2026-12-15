"""Append the child-entry and exact-scope component event to the ledgers."""
import datetime
import hashlib
import json
import os
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parent
prior = json.loads((root / "R56_DIRECT_W_MAPPING_COMPONENT_V1" / "ledger_receipt.json").read_text(encoding="utf-8"))
expected = prior["new_sha256"]
old = {name: (root / name).read_bytes() for name in expected}
for name, raw in old.items():
    assert hashlib.sha256(raw).hexdigest() == expected[name], "ledger changed: " + name
audit = json.loads((here / "audit_actual.json").read_text(encoding="utf-8"))
prior_audit = json.loads((root / "R56_DIRECT_CHILD_ENTRY_SCOPE_COMPONENT_V1" / "actual.json").read_text(encoding="utf-8"))
assert audit["state"] == "PASS_SCOPED_STATIC_AND_CONTROL_FLOW" and len(audit["scope_cases"]) == 32
assert prior_audit["state"] == "PASS_SCOPED_AUDIT" and len(prior_audit["path_cases"]) == 8

def ref(path):
    data = path.read_bytes()
    return {"path": str(path), "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}

def create(path, raw):
    with path.open("xb") as fp:
        fp.write(raw)
        fp.flush()
        os.fsync(fp.fileno())

report = ref(root / "R56_DIRECT_CHILD_ENTRY_SCOPE_COMPONENT_ACTUAL_V1.md")
items = [ref(here / n) for n in ("derive.py", "root_provider.py", "trusted_h.py", "targeted_validator.py",
                                  "build_actual.json", "audit.py", "audit_actual.json")]
items += [ref(root / "R56_DIRECT_CHILD_ENTRY_SCOPE_COMPONENT_V1" / n) for n in ("audit.py", "audit_v2.py", "actual.json")]
key = "r56_direct_child_entry_scope_component_actual_v1"
event = {"schema": "r56-direct-child-entry-scope-component/1", "at": datetime.datetime.now().astimezone().isoformat(),
         "scheduler_status_observed": "active", "state": "CANDIDATE_WITH_PENDING_LOADER_AND_UNKNOWN_88",
         "report": report, "items": items, "prior_88": "UNKNOWN_NO_RETRY", "actual_child_entry_connected": False,
         "protected_publication": False, "full_formal_R1_R8_proved": False,
         "formal_Native_starts": 0, "formal_Native_quota_remaining": 1, "whole_goal_completed": False}

def insert(raw, value):
    assert key not in json.loads(raw.decode("utf-8-sig"))
    end = raw.rfind(b"}")
    assert end >= 0 and not raw[end + 1:].strip()
    out = raw[:end].rstrip() + b",\n  " + json.dumps(key).encode() + b": " + json.dumps(value, ensure_ascii=False, indent=2).encode() + b"\n" + raw[end:]
    json.loads(out.decode("utf-8-sig"))
    return out

new = {"GOAL_STATE.json": insert(old["GOAL_STATE.json"], event),
       "SOURCE_LOCK.json": insert(old["SOURCE_LOCK.json"], {"event": event, "items": items}),
       "EXECUTION_LOG.md": old["EXECUTION_LOG.md"] + b"\r\n\r\n## V300 - Child entry and exact component scope\r\n\r\nThree V2 child-command shapes invoke unbound role sources; exact protected component names fail H/L source scope. An unpublished V3 successor adds thirteen exact path names and passed scoped AST and pre-IO controls. The cross-process loader, protected source custody and full budgets remain open; earlier 88 UNKNOWN remains without retry. Formal Native starts 0, quota 1. See R56_DIRECT_CHILD_ENTRY_SCOPE_COMPONENT_ACTUAL_V1.md.\r\n"}
for name, raw in old.items():
    create(root / (name + ".PRE_V300.snapshot"), raw)
for name, raw in new.items():
    assert hashlib.sha256((root / name).read_bytes()).hexdigest() == expected[name]
    temp = root / (name + ".V300.new")
    create(temp, raw)
    os.replace(temp, root / name)
receipt = {"state": "COMPLETE", "event": key, "old_sha256": expected,
           "new_sha256": {name: hashlib.sha256(raw).hexdigest() for name, raw in new.items()},
           "report": report, "formal_Native_starts": 0, "quota_remaining": 1}
create(here / "ledger_receipt.json", (json.dumps(receipt, ensure_ascii=False, indent=2) + "\n").encode())
print(json.dumps({"state": receipt["state"], "event": key}))
