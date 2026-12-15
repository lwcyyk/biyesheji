"""Append one source-bound event to current ledgers, retaining exact snapshots."""
import datetime
import hashlib
import json
import os
from pathlib import Path

root = Path(r"D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS")
here = root / "R56_ABI_NTQUERY_OBJECT_COMPONENT_V1"
expected = {
    "GOAL_STATE.json": "a69895e1f744fdd93a59dcad16091c51d4b2564a3a4583a594f0e09a082ebcf0",
    "SOURCE_LOCK.json": "4b0ee5c57bdb7933f7d0babd43aa9ff857b3c80e07cacccdd3fb7d5538b7cab7",
    "EXECUTION_LOG.md": "7cd32c9134f8c3ab649bc5347df1259e3760fc903b893a2bdb1a09330c02c491",
}
key = "r56_abi_flush_seek_ntquery_component_actual_v1"


def file_ref(path):
    raw = path.read_bytes()
    return {"path": str(path), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def insert_property(raw, key, value):
    document = json.loads(raw.decode("utf-8-sig"))
    if key in document:
        raise ValueError("event exists")
    end = raw.rfind(b"}")
    if end < 0 or raw[end + 1:].strip():
        raise ValueError("unexpected JSON boundary")
    fragment = json.dumps(key, ensure_ascii=False).encode("utf-8") + b": " + json.dumps(value, ensure_ascii=False, indent=2).encode("utf-8")
    result = raw[:end].rstrip() + b",\n  " + fragment + b"\n" + raw[end:]
    json.loads(result.decode("utf-8-sig"))
    return result


old = {name: (root / name).read_bytes() for name in expected}
for name, raw in old.items():
    if hashlib.sha256(raw).hexdigest() != expected[name]:
        raise ValueError("ledger changed: " + name)
report = file_ref(root / "R56_ABI_FLUSH_SEEK_NTQUERY_COMPONENT_ACTUAL_V1.md")
items = [file_ref(directory / p) for directory in (root / "R56_ABI_FLUSH_SEEK_COMPONENT_V1", here) for p in ("g2_platform_abi.c", "component.py", "actual.json", "build.ps1", "build/g2_platform_abi.cp312-win_amd64.pyd")]
event = {
    "schema": "r56-flush-seek-ntquery-components/1", "event_key": key,
    "at": datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(),
    "scheduler_status_observed": "active", "prior_checkpoint": "V276",
    "state": "PASS_SCOPED_COMPONENT", "linked_token_used": False,
    "elevated_path_qualified": False, "formal_R56_abi_equivalence_proved": False,
    "actual_formal_savings": "UNKNOWN", "formal_issuer_qualified": False,
    "full_formal_R1_R8_proved": False, "formal_Native_starts": 0,
    "formal_Native_quota_remaining": 1, "whole_goal_completed": False,
    "report": report, "source_refs": items,
}
new = {
    "GOAL_STATE.json": insert_property(old["GOAL_STATE.json"], key, event),
    "SOURCE_LOCK.json": insert_property(old["SOURCE_LOCK.json"], key, {"event": event, "report": report, "items": items}),
    "EXECUTION_LOG.md": old["EXECUTION_LOG.md"] + b"\r\n\r\n## V277 - Flush, zero-seek and object query components\r\n\r\nTwo isolated successors compiled; owned synthetic-file components observed fixed flush, zero-seek and 56-byte NtQueryObject results, failure controls and same-handle reference comparison. Integrated R56, remaining ABI gaps, provenance and R1-R8 remain open. Formal Native starts 0, quota 1. See R56_ABI_FLUSH_SEEK_NTQUERY_COMPONENT_ACTUAL_V1.md.\r\n",
}
for name, raw in old.items():
    with (root / (name + ".PRE_V277.snapshot")).open("xb") as fp:
        fp.write(raw)
        fp.flush()
        os.fsync(fp.fileno())
for name, raw in new.items():
    target = root / name
    if hashlib.sha256(target.read_bytes()).hexdigest() != expected[name]:
        raise ValueError("ledger changed during reconciliation: " + name)
    temp = root / (name + ".V277.new")
    with temp.open("xb") as fp:
        fp.write(raw)
        fp.flush()
        os.fsync(fp.fileno())
    os.replace(temp, target)
receipt = {"state": "COMPLETE", "event": key, "old_sha256": expected,
           "new_sha256": {n: hashlib.sha256(b).hexdigest() for n, b in new.items()},
           "formal_Native_starts": 0, "quota_remaining": 1, "report": report}
with (here / "ledger_receipt.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(receipt, fp, ensure_ascii=False, indent=2)
    fp.write("\n")
    fp.flush()
    os.fsync(fp.fileno())
print(json.dumps(receipt, ensure_ascii=True))
