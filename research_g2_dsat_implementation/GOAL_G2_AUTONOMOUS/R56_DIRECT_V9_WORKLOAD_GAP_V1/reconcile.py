"""Record the failed W fixture, retained outputs and independent gap checks."""
import datetime
import hashlib
import json
import os
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parent
prior = json.loads((root / "R56_DIRECT_V9_PREINIT_CUSTODY_V1" / "ledger_receipt.json").read_text(encoding="utf-8"))
expected = prior["new_sha256"]
old = {name: (root / name).read_bytes() for name in expected}
for name, raw in old.items():
    assert hashlib.sha256(raw).hexdigest() == expected[name], "ledger changed: " + name
attempt_dir = root / "R56_DIRECT_V9_HELD_WORKLOAD_V1"
attempt = json.loads((attempt_dir / "actual.json").read_text(encoding="utf-8"))
analysis = json.loads((here / "analysis_actual.json").read_text(encoding="utf-8"))
sources = json.loads((here / "six_source_actual.json").read_text(encoding="utf-8"))
plan = json.loads((here / "gap_plan_actual.json").read_text(encoding="utf-8"))
supervisor = json.loads((here / "supervisor_audit_actual.json").read_text(encoding="utf-8"))
assert attempt["state"] == "UNKNOWN_OR_FAIL" and analysis["state"] == "INCOMPLETE_PRESERVED_NO_RETRY"
assert analysis["child_exit_code"] == "UNKNOWN_NOT_RECORDED" and len(analysis["retained_first_variant_artifacts"]) == 8
assert sources["state"] == "PASS_SCOPED_READBACK" and len(sources["source_rows"]) == 6
assert plan["state"] == "STATIC_DELTA_ONLY_NOT_AN_ATTEMPT" and supervisor["state"] == "PASS_SCOPED_AST_CONTROLS"

def ref(path):
    raw = path.read_bytes()
    return {"path": str(path), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def create(path, raw):
    with path.open("xb") as fp:
        fp.write(raw)
        fp.flush()
        os.fsync(fp.fileno())

report = ref(root / "R56_DIRECT_V9_HELD_WORKLOAD_GAP_ACTUAL_V1.md")
attempt_names = ("derive_child.py", "child_loader.py", "prepare_plan.py", "source_plan.json", "derive_parent.py",
                 "parent.py", "component.py", "actual.json", "parent.stdout.raw", "parent.stderr.raw", "W.stdout.raw", "W.stderr.raw")
items = [ref(attempt_dir / name) for name in attempt_names]
for row in analysis["retained_first_variant_artifacts"]:
    item = ref(Path(row["path"]))
    assert item["bytes"] == row["bytes"] and item["sha256"] == row["sha256"]
    items.append(item)
names = ("verify_sources.py", "six_source_actual.json", "analyze.py", "analysis_actual.json",
         "_bz2.stdout.raw", "_bz2.stderr.raw", "_lzma.stdout.raw", "_lzma.stderr.raw", "gap_plan.py", "gap_plan_actual.json",
         "derive_supervisor.py", "supervisor_candidate.py.txt", "supervisor_candidate_actual.json",
         "supervisor_audit.py", "supervisor_audit_actual.json")
items += [ref(here / name) for name in names]
key = "r56_direct_v9_held_workload_gap_actual_v1"
event = {"schema": "r56-direct-v9-held-workload-gap-event/1", "at": datetime.datetime.now().astimezone().isoformat(),
         "scheduler_status_observed": "active", "state": "WORKLOAD_UNKNOWN_INCOMPLETE_NO_RETRY",
         "report": report, "items": items, "first_variant_snapshots": 1, "unheld_sources": 6,
         "child_exit": "UNKNOWN_NOT_RECORDED", "retained_artifacts": 8, "six_source_readback": "PASS_SCOPED",
         "supervisor_draft_executed": False, "formal_entry_qualified": False, "full_joint_cost_proved": False,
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
       "EXECUTION_LOG.md": old["EXECUTION_LOG.md"] + b"\r\n\r\n## V309 - Held-source W workload stops on six unheld modules\r\n\r\nOne non-formal W local-surrogate attempt stopped after its first variant snapshot exposed six unheld module paths; eight outputs and raw streams were retained. The old supervisor did not serialize the W exit code, which remains UNKNOWN; no automatic retry occurred. An independent six-source readback passed and a static supervisor successor preserved failure fields in synthetic controls. Full dynamic image binding and joint resources remain open. Prior 88 UNKNOWN remains without retry. Formal Native starts 0, quota 1. See R56_DIRECT_V9_HELD_WORKLOAD_GAP_ACTUAL_V1.md.\r\n"}
for name, raw in old.items():
    create(root / (name + ".PRE_V309.snapshot"), raw)
for name, raw in new.items():
    assert hashlib.sha256((root / name).read_bytes()).hexdigest() == expected[name]
    temp = root / (name + ".V309.new")
    create(temp, raw)
    os.replace(temp, root / name)
receipt = {"state": "COMPLETE", "event": key, "old_sha256": expected,
           "new_sha256": {name: hashlib.sha256(raw).hexdigest() for name, raw in new.items()},
           "report": report, "formal_Native_starts": 0, "quota_remaining": 1,
           "failed_workload_retry_count": 0}
create(here / "ledger_receipt.json", (json.dumps(receipt, ensure_ascii=False, indent=2) + "\n").encode())
print(json.dumps({"state": receipt["state"], "event": key}))
