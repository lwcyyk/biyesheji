"""Append L/W receipt counterexamples, V7 candidate and fixture evidence."""
import datetime
import hashlib
import json
import os
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parent
prior = json.loads((root / "R56_DIRECT_LOADER_CANDIDATE_V1" / "ledger_receipt.json").read_text(encoding="utf-8"))
expected = prior["new_sha256"]
old = {name: (root / name).read_bytes() for name in expected}
for name, raw in old.items():
    assert hashlib.sha256(raw).hexdigest() == expected[name], "ledger changed: " + name
projection = json.loads((root / "R56_LW_READ_EVIDENCE_V1" / "counterexample_actual.json").read_text())
boolean = json.loads((root / "R56_LW_READ_EVIDENCE_V2" / "root_bool_counterexample_actual.json").read_text())
audit = json.loads((here / "audit_actual.json").read_text(encoding="utf-8"))
strict = json.loads((here / "strict_actual.json").read_text(encoding="utf-8"))
actual = json.loads((here / "actual.json").read_text(encoding="utf-8"))
stage = json.loads((here / "fixture_stage.json").read_text(encoding="utf-8"))
assert projection["state"] == "SYNTHETIC_PROJECTION_COLLISION"
assert boolean["state"] == "COUNTEREXAMPLE_CONFIRMED" and len(boolean["rows"]) == 2
assert audit["state"] == "PASS_SCOPED_CONTROLS" and len(audit["cross_checks"]) == 16
assert strict["state"] == "PASS_SCOPED_CONTROLS" and len(strict["rows"]) == 9
assert actual["state"] == "PASS_SCOPED_COMPONENT" and len(stage["objects"]) == 16
assert sum(r["worker"]["charge"]["read_bytes"] for r in actual["rows"].values()) == 672617

def ref(path):
    raw = path.read_bytes()
    return {"path": str(path), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def create(path, raw):
    with path.open("xb") as fp:
        fp.write(raw)
        fp.flush()
        os.fsync(fp.fileno())

report = ref(root / "R56_LW_READ_EVIDENCE_COMPONENT_ACTUAL_V1.md")
items = [ref(root / "R56_LW_READ_EVIDENCE_V1" / n) for n in ("counterexample.py", "counterexample_actual.json")]
items += [ref(root / "R56_LW_READ_EVIDENCE_V2" / n) for n in ("derive.py", "targeted_validator.py", "trusted_h.py", "root_provider.py", "direct_loader.py", "build_actual.json", "audit.py", "audit_actual.json", "root_bool_counterexample.py", "root_bool_counterexample_actual.json")]
names = ["derive.py", "targeted_validator.py", "trusted_h.py", "root_provider.py", "direct_loader.py", "build_actual.json",
         "audit.py", "audit_actual.json", "strict_audit.py", "strict_actual.json", "fixture_worker.py", "component.py",
         "fixture_stage.json", "actual.json"]
names += [role + "." + suffix for role in ("ROOT", "H", "L", "W") for suffix in ("stdout.raw", "stderr.raw")]
items += [ref(here / n) for n in names]
for row in stage["objects"]:
    item = ref(here / "fixture" / row["leaf"])
    assert item["bytes"] == row["bytes"] and item["sha256"] == row["sha256"]
    items.append(item)
key = "r56_lw_read_evidence_component_actual_v1"
event = {"schema": "r56-lw-read-evidence-component/1", "at": datetime.datetime.now().astimezone().isoformat(),
         "scheduler_status_observed": "active", "state": "CANDIDATE_DEFAULT_CLOSED_WITH_PARTIAL_SNAPSHOTS",
         "report": report, "items": items, "prior_88": "UNKNOWN_NO_RETRY", "protected_publication": False,
         "formal_entry_qualified": False, "failure_and_joint_cost_proved": False, "formal_Native_starts": 0,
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
       "EXECUTION_LOG.md": old["EXECUTION_LOG.md"] + b"\r\n\r\n## V304 - L/W read snapshots and strict receipt checks\r\n\r\nSynthetic V5 report projections concealed differing read counters; V6 added snapshots and cross-checks but a bool/int alias counterexample remained. V7 added strict types, passed scoped receipt controls and four ordinary loader fixtures. Protected issuance, failure closure and complete joint accounting remain open. Prior 88 UNKNOWN remains without retry. Formal Native starts 0, quota 1. See R56_LW_READ_EVIDENCE_COMPONENT_ACTUAL_V1.md.\r\n"}
for name, raw in old.items():
    create(root / (name + ".PRE_V304.snapshot"), raw)
for name, raw in new.items():
    assert hashlib.sha256((root / name).read_bytes()).hexdigest() == expected[name]
    temp = root / (name + ".V304.new")
    create(temp, raw)
    os.replace(temp, root / name)
receipt = {"state": "COMPLETE", "event": key, "old_sha256": expected,
           "new_sha256": {name: hashlib.sha256(raw).hexdigest() for name, raw in new.items()},
           "report": report, "formal_Native_starts": 0, "quota_remaining": 1}
create(here / "ledger_receipt.json", (json.dumps(receipt, ensure_ascii=False, indent=2) + "\n").encode())
print(json.dumps({"state": receipt["state"], "event": key}))
