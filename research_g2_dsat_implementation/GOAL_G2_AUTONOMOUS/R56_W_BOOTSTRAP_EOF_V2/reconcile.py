"""Append V11 EOF counterexample and cross-process fixture evidence."""
import datetime
import hashlib
import json
import os
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parent
prior = json.loads((root / "R56_W_BOOTSTRAP_READ_COUNTER_V2" / "ledger_receipt.json").read_text(encoding="utf-8"))
expected = prior["new_sha256"]
old = {name: (root / name).read_bytes() for name in expected}
for name, raw in old.items():
    assert hashlib.sha256(raw).hexdigest() == expected[name], "ledger changed: " + name
counterexample = json.loads((root / "R56_W_BOOTSTRAP_EOF_V1" / "counterexample_actual.json").read_text())
local = json.loads((here / "actual.json").read_text(encoding="utf-8"))
audit = json.loads((here / "audit_v2_actual.json").read_text(encoding="utf-8"))
cross_dir = root / "R56_W_BOOTSTRAP_CROSS_PROCESS_V1"
cross = json.loads((cross_dir / "actual.json").read_text(encoding="utf-8"))
assert counterexample["state"] == "COUNTEREXAMPLE_CONFIRMED"
assert local["state"] == cross["state"] == "PASS_SCOPED_COMPONENT" and audit["state"] == "PASS_SCOPED_COMPONENTS"
assert audit["sample_packet_bytes"] == 306 and audit["sample_read_request_charge"] == 311
assert cross["parent"]["child_exit"] == 0 and cross["parent"]["stdout_eof"] and cross["parent"]["stderr_eof"]
assert cross["failed_w_workload_rerun"] is False

def ref(path):
    raw = path.read_bytes()
    return {"path": str(path), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def create(path, raw):
    with path.open("xb") as fp:
        fp.write(raw)
        fp.flush()
        os.fsync(fp.fileno())

report = ref(root / "R56_W_BOOTSTRAP_EOF_ACTUAL_V1.md")
items = [ref(root / "R56_W_BOOTSTRAP_EOF_V1" / name) for name in ("counterexample.py", "counterexample_actual.json")]
items += [ref(here / name) for name in ("derive.py", "targeted_validator.py", "trusted_h.py", "root_provider.py", "direct_loader.py",
                                         "build_actual.json", "worker.py", "component.py", "stdout.raw", "stderr.raw", "actual.json",
                                         "audit.py", "audit_actual.json", "audit_v2.py", "audit_v2_actual.json")]
items += [ref(cross_dir / name) for name in ("child.py", "parent.py", "component.py", "journal.jsonl", "parent.actual.json",
                                              "child.stdout.raw", "child.stderr.raw", "parent.stdout.raw", "parent.stderr.raw", "actual.json")]
key = "r56_w_bootstrap_eof_actual_v1"
event = {"schema": "r56-w-bootstrap-eof-event/1", "at": datetime.datetime.now().astimezone().isoformat(),
         "scheduler_status_observed": "active", "state": "CANDIDATE_DEFAULT_CLOSED_WITH_CROSS_PROCESS_FIXTURE",
         "report": report, "items": items, "protected_publication": False, "formal_entry_qualified": False,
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
       "EXECUTION_LOG.md": old["EXECUTION_LOG.md"] + b"\r\n\r\n## V313 - W bootstrap EOF and suspended-child frame fixture\r\n\r\nV10 framed reads left a trailing byte unexamined. Default-closed V11 adds a charged broken-pipe EOF check and passed local complete/trailing/open-writer controls. One synthetic suspended child received a single frame after parent write and close; original process exit and both stream EOFs were observed. Formal W admission, external timeout and full joint budgets remain open. Earlier W and 88 UNKNOWN states remain without retry. Formal Native starts 0, quota 1. See R56_W_BOOTSTRAP_EOF_ACTUAL_V1.md.\r\n"}
for name, raw in old.items():
    create(root / (name + ".PRE_V313.snapshot"), raw)
for name, raw in new.items():
    assert hashlib.sha256((root / name).read_bytes()).hexdigest() == expected[name]
    temp = root / (name + ".V313.new")
    create(temp, raw)
    os.replace(temp, root / name)
receipt = {"state": "COMPLETE", "event": key, "old_sha256": expected,
           "new_sha256": {name: hashlib.sha256(raw).hexdigest() for name, raw in new.items()},
           "report": report, "formal_Native_starts": 0, "quota_remaining": 1,
           "failed_w_workload_retry_count": 0}
create(here / "ledger_receipt.json", (json.dumps(receipt, ensure_ascii=False, indent=2) + "\n").encode())
print(json.dumps({"state": receipt["state"], "event": key}))
