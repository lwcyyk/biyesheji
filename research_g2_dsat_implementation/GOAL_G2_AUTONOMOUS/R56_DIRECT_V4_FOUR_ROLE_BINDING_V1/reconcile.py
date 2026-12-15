"""Append four separate V4 fixture observations to the ledgers."""
import datetime
import hashlib
import json
import os
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parent
prior = json.loads((root / "R56_READ_REQUEST_ACCOUNTING_V2" / "ledger_receipt.json").read_text(encoding="utf-8"))
expected = prior["new_sha256"]
old = {name: (root / name).read_bytes() for name in expected}
for name, raw in old.items():
    assert hashlib.sha256(raw).hexdigest() == expected[name], "ledger changed: " + name
record = json.loads((here / "actual.json").read_text(encoding="utf-8"))
assert record["state"] == "PASS_SCOPED_COMPONENT" and set(record["roles"]) == {"ROOT", "H", "L", "W"}
rows = record["roles"]
assert all(row["exit"] == 0 and row["communicate_completed"] and row["original_handle_closed"] and
           row["stderr_bytes"] == 0 and row["worker"]["probe"]["admission_called"] is False for row in rows.values())
assert sum(r["worker"]["explicit_source_read_requested"] for r in rows.values()) == 804729
assert sum(r["worker"]["image_observation"]["explicit_buffer_requests"] for r in rows.values()) == 155664

def ref(path):
    raw = path.read_bytes()
    return {"path": str(path), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def create(path, data):
    with path.open("xb") as fp:
        fp.write(data)
        fp.flush()
        os.fsync(fp.fileno())

report = ref(root / "R56_DIRECT_V4_FOUR_ROLE_BINDING_ACTUAL_V1.md")
names = ["derive.py", "worker.py", "component.py", "actual.json"]
names += [role + "." + suffix for role in ("ROOT", "H", "L", "W") for suffix in ("stdout.raw", "stderr.raw")]
items = [ref(here / name) for name in names]
key = "r56_direct_v4_four_role_binding_actual_v1"
event = {"schema": "r56-direct-v4-four-role-binding-event/1", "at": datetime.datetime.now().astimezone().isoformat(),
         "scheduler_status_observed": "active", "state": "PARTIAL_WITH_LOADER_UNQUALIFIED",
         "report": report, "items": items, "prior_88": "UNKNOWN_NO_RETRY",
         "actual_child_entry_connected": False, "protected_publication": False,
         "full_formal_R1_R8_proved": False, "formal_Native_starts": 0,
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
       "EXECUTION_LOG.md": old["EXECUTION_LOG.md"] + b"\r\n\r\n## V302 - Four separate V4 binding and argument seam probes\r\n\r\nFour ordinary non-formal V4 fixture processes reached an intercepted argument parser after component injection, exited zero and observed no ctypes. Actual admissions, protected loading, formal child commands and joint resources remain unproved. Prior 88 UNKNOWN remains without retry. Formal Native starts 0, quota 1. See R56_DIRECT_V4_FOUR_ROLE_BINDING_ACTUAL_V1.md.\r\n"}
for name, raw in old.items():
    create(root / (name + ".PRE_V302.snapshot"), raw)
for name, raw in new.items():
    assert hashlib.sha256((root / name).read_bytes()).hexdigest() == expected[name]
    temp = root / (name + ".V302.new")
    create(temp, raw)
    os.replace(temp, root / name)
receipt = {"state": "COMPLETE", "event": key, "old_sha256": expected,
           "new_sha256": {name: hashlib.sha256(raw).hexdigest() for name, raw in new.items()},
           "report": report, "formal_Native_starts": 0, "quota_remaining": 1}
create(here / "ledger_receipt.json", (json.dumps(receipt, ensure_ascii=False, indent=2) + "\n").encode())
print(json.dumps({"state": receipt["state"], "event": key}))
