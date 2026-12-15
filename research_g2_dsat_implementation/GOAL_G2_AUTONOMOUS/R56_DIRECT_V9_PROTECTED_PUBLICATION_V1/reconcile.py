"""Append protected publication, independent readback and binding evidence."""
import datetime
import hashlib
import json
import os
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parent
prior = json.loads((root / "R56_ROOT_ADOPTION_ORDER_V3" / "ledger_receipt.json").read_text(encoding="utf-8"))
expected = prior["new_sha256"]
old = {name: (root / name).read_bytes() for name in expected}
for name, raw in old.items():
    assert hashlib.sha256(raw).hexdigest() == expected[name], "ledger changed: " + name
launch = json.loads((here / "launch.actual.json").read_text(encoding="utf-8"))
published = json.loads((here / "publication.actual.json").read_text(encoding="utf-8"))
preflight = json.loads((here / "source_preflight.actual.json").read_text(encoding="utf-8"))
plan = json.loads((here / "plan.json").read_text(encoding="utf-8"))
readback_dir = root / "R56_DIRECT_V9_INDEPENDENT_READBACK_V1"
readback = json.loads((readback_dir / "actual.json").read_text(encoding="utf-8"))
binding_dir = root / "R56_DIRECT_V9_PROTECTED_BINDING_V1"
binding = json.loads((binding_dir / "actual.json").read_text(encoding="utf-8"))
assert launch["state"] == "PREPARATION_REPORTED_PASS" and launch["exit_code"] == 0
assert launch["original_process_handle_close_returned"] and launch["file_manifest_matches"]
assert published["state"] == "PREPARED_READONLY_RUNTIME_TREE" and len(published["files"]) == 16
assert preflight["state"] == "PASS" and preflight["held_during_recheck"] == 16
assert readback["state"] == "PASS" and len(readback["objects"]) == 17
assert sum(bool(row.get("eof")) for row in readback["objects"]) == 16
assert readback["tracked_live_handles"] == readback["tracked_retained_handles"] == 0
assert all(row["returned"] for row in readback["raw_closes"])
assert binding["state"] == "PASS_SCOPED_COMPONENT" and set(binding["roles"]) == {"ROOT", "H", "L", "W"}
assert all(row["exit"] == 0 and row["worker"]["loader_default_closed"] and
           not row["worker"]["formal_admission_called"] for row in binding["roles"].values())

def ref(path):
    raw = path.read_bytes()
    return {"path": str(path), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def create(path, raw):
    with path.open("xb") as fp:
        fp.write(raw)
        fp.flush()
        os.fsync(fp.fileno())

report = ref(root / "R56_DIRECT_V9_PROTECTED_PUBLICATION_ACTUAL_V1.md")
names = ("prepare.py", "plan.json", "publish.py", "launch_admin.py", "preparation_actual.json",
         "source_preflight_probe.py", "source_preflight.actual.json", "launch.journal.jsonl", "launch.actual.json",
         "publication.journal.jsonl", "publication.actual.json")
items = [ref(here / name) for name in names]
items += [ref(readback_dir / name) for name in ("derive.py", "probe.py", "actual.json")]
names = ["worker.py", "component.py", "actual.json"]
names += [role + "." + suffix for role in ("ROOT", "H", "L", "W") for suffix in ("stdout.raw", "stderr.raw")]
items += [ref(binding_dir / name) for name in names]
for row in plan["source_files"]:
    item = ref(Path(row["target"]))
    assert item["bytes"] == row["bytes"] and item["sha256"] == row["sha256"]
    items.append(item)
key = "r56_direct_v9_protected_publication_actual_v1"
event = {"schema": "r56-direct-v9-protected-publication-event/1", "at": datetime.datetime.now().astimezone().isoformat(),
         "scheduler_status_observed": "active", "state": "PUBLISHED_AND_INDEPENDENTLY_READ_BACK_LOADER_CLOSED",
         "report": report, "items": items, "protected_files": 16, "protected_bytes": 303009,
         "directory_identity": published["directories"][0]["identity"], "prior_88": "UNKNOWN_NO_RETRY",
         "formal_entry_qualified": False, "complete_failure_and_joint_cost_proved": False,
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
       "EXECUTION_LOG.md": old["EXECUTION_LOG.md"] + b"\r\n\r\n## V306 - V9 protected source publication and readback\r\n\r\nOne elevated preparation published 16 exact V9 files; independent ordinary-token readback checked 17 objects, identities, descriptors and complete file hashes. Four protected-source binding probes stopped before admission with loader default closed. External preinitialization authority, complete budgets and prior 88 UNKNOWN remain open. Formal Native starts 0, quota 1. See R56_DIRECT_V9_PROTECTED_PUBLICATION_ACTUAL_V1.md.\r\n"}
for name, raw in old.items():
    create(root / (name + ".PRE_V306.snapshot"), raw)
for name, raw in new.items():
    assert hashlib.sha256((root / name).read_bytes()).hexdigest() == expected[name]
    temp = root / (name + ".V306.new")
    create(temp, raw)
    os.replace(temp, root / name)
receipt = {"state": "COMPLETE", "event": key, "old_sha256": expected,
           "new_sha256": {name: hashlib.sha256(raw).hexdigest() for name, raw in new.items()},
           "report": report, "formal_Native_starts": 0, "quota_remaining": 1}
create(here / "ledger_receipt.json", (json.dumps(receipt, ensure_ascii=False, indent=2) + "\n").encode())
print(json.dumps({"state": receipt["state"], "event": key}))
