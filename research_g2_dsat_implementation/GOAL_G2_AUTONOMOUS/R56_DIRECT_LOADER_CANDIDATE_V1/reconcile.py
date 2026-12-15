"""Append V5 loader candidate and ordinary fixture evidence to goal ledgers."""
import datetime
import hashlib
import json
import os
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parent
previous = json.loads((root / "R56_DIRECT_V4_FOUR_ROLE_BINDING_V1" / "ledger_receipt.json").read_text(encoding="utf-8"))
expected = previous["new_sha256"]
old = {name: (root / name).read_bytes() for name in expected}
for name, raw in old.items():
    assert hashlib.sha256(raw).hexdigest() == expected[name], "ledger changed: " + name
actual = json.loads((here / "actual.json").read_text(encoding="utf-8"))
root_audit = json.loads((here / "root_charge_actual.json").read_text(encoding="utf-8"))
stage = json.loads((here / "fixture_stage.json").read_text(encoding="utf-8"))
assert actual["state"] == "PASS_SCOPED_COMPONENT" and set(actual["rows"]) == {"ROOT", "H", "L", "W"}
assert root_audit["state"] == "PASS_SCOPED_AST_CONTROLS" and len(root_audit["cases"]) == 4
assert len(stage["objects"]) == 16 and actual["fixture_source_rehash_matched"]
assert sum(row["worker"]["charge"]["read_bytes"] for row in actual["rows"].values()) == 668571

def ref(path):
    raw = path.read_bytes()
    return {"path": str(path), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def create(path, raw):
    with path.open("xb") as fp:
        fp.write(raw)
        fp.flush()
        os.fsync(fp.fileno())

report = ref(root / "R56_DIRECT_LOADER_CANDIDATE_COMPONENT_ACTUAL_V1.md")
names = ["loader_template.py.txt", "derive.py", "root_provider.py", "trusted_h.py", "targeted_validator.py",
         "direct_loader.py", "build_actual.json", "fixture_worker.py", "component.py", "fixture_stage.json",
         "actual.json", "root_charge_audit.py", "root_charge_actual.json"]
names += [role + "." + suffix for role in ("ROOT", "H", "L", "W") for suffix in ("stdout.raw", "stderr.raw")]
items = [ref(here / name) for name in names]
for row in stage["objects"]:
    item = ref(here / "fixture" / row["leaf"])
    assert item["bytes"] == row["bytes"] and item["sha256"] == row["sha256"]
    items.append(item)
key = "r56_direct_loader_candidate_component_actual_v1"
event = {"schema": "r56-direct-loader-candidate-component/1", "at": datetime.datetime.now().astimezone().isoformat(),
         "scheduler_status_observed": "active", "state": "CANDIDATE_DEFAULT_CLOSED_WITH_PENDING_QUALIFICATION",
         "report": report, "items": items, "prior_88": "UNKNOWN_NO_RETRY", "protected_publication": False,
         "actual_formal_entry_qualified": False, "full_formal_R1_R8_proved": False,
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
       "EXECUTION_LOG.md": old["EXECUTION_LOG.md"] + b"\r\n\r\n## V303 - Default-closed cross-process loader candidate\r\n\r\nV5 role commands target a source-hashing loader; four ordinary fixtures passed default refusal, scoped handle sharing, digest rejection, role binding and prefix-charge checks. ROOT prefix was also checked from its actual AST. Protected publication, external qualification, initialization custody, implicit/native and joint costs remain open. Prior 88 UNKNOWN remains without retry. Formal Native starts 0, quota 1. See R56_DIRECT_LOADER_CANDIDATE_COMPONENT_ACTUAL_V1.md.\r\n"}
for name, raw in old.items():
    create(root / (name + ".PRE_V303.snapshot"), raw)
for name, raw in new.items():
    assert hashlib.sha256((root / name).read_bytes()).hexdigest() == expected[name]
    temp = root / (name + ".V303.new")
    create(temp, raw)
    os.replace(temp, root / name)
receipt = {"state": "COMPLETE", "event": key, "old_sha256": expected,
           "new_sha256": {name: hashlib.sha256(raw).hexdigest() for name, raw in new.items()},
           "report": report, "formal_Native_starts": 0, "quota_remaining": 1}
create(here / "ledger_receipt.json", (json.dumps(receipt, ensure_ascii=False, indent=2) + "\n").encode())
print(json.dumps({"state": receipt["state"], "event": key}))
