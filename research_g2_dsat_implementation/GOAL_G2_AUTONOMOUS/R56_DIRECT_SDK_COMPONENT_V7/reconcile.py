"""Append one source-bound event to current ledgers, retaining exact snapshots."""
import datetime
import hashlib
import json
import os
from pathlib import Path

root = Path(r"D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS")
here = root / "R56_DIRECT_SDK_COMPONENT_V7"
expected = {
    "GOAL_STATE.json": "d8920efb7e7ef188d063977fa8cfa5079484ad1d01d6fa03c5f34b3cafeed9f5",
    "SOURCE_LOCK.json": "e34f3717d99aafa6006559f8133aabef551c053b65e35ac1b50246475611e233",
    "EXECUTION_LOG.md": "9e1645d57076e451a1a92c55c16737e01f159c078eee624b97e8093805772b47",
}
key = "r56_direct_sdk_duplicate_component_actual_v1"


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
report = file_ref(root / "R56_DIRECT_SDK_DUPLICATE_COMPONENT_ACTUAL_V1.md")
items = [file_ref(here / p) for p in ("direct_sdk.py", "worker.py", "component.py", "actual.json", "receiver.py", "transfer_worker.py", "transfer_component.py", "transfer_actual.json", "receiver.stdout.raw", "receiver.stderr.raw", "race_worker.py", "race_component.py", "race_actual.json", "race.stdout.raw", "race.stderr.raw")]
items += [file_ref(root / "R56_DIRECT_SDK_COMPONENT_V6" / p) for p in ("direct_sdk.py", "receiver.py", "transfer_worker.py", "transfer_component.py", "transfer_actual.json")]
items += [file_ref(root / "R56_DIRECT_SDK_COMPONENT_V5" / p) for p in ("direct_sdk.py", "worker.py", "component.py", "actual.json")]
event = {
    "schema": "r56-direct-sdk-duplicate-component/1", "event_key": key,
    "at": datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(),
    "scheduler_status_observed": "active", "prior_checkpoint": "V293",
    "state": "PARTIAL_WITH_UNKNOWN_88", "attempt88": "UNKNOWN_NO_RETRY", "linked_token_used": True, "linked_token_impersonation": False,
    "elevated_path_qualified": False, "formal_R56_abi_equivalence_proved": False,
    "actual_formal_savings": "UNKNOWN", "formal_issuer_qualified": False,
    "full_formal_R1_R8_proved": False, "formal_Native_starts": 0,
    "formal_Native_quota_remaining": 1, "whole_goal_completed": False,
    "report": report, "source_refs": items,
}
new = {
    "GOAL_STATE.json": insert_property(old["GOAL_STATE.json"], key, event),
    "SOURCE_LOCK.json": insert_property(old["SOURCE_LOCK.json"], key, {"event": event, "report": report, "items": items}),
    "EXECUTION_LOG.md": old["EXECUTION_LOG.md"] + b"\r\n\r\n## V294 - Direct SDK local and remote duplicate components\r\n\r\nLocal duplicate and ordinary-token rejection passed. Synthetic remote transfer confirmed same directory File ID and receiver close, while the formal remote slot remains unconfirmed. Managed duplicate/close overlap passed; historical 88 UNKNOWN remains without retry. Integrated R56, remaining ABI gaps, provenance and R1-R8 remain open. Formal Native starts 0, quota 1. See R56_DIRECT_SDK_DUPLICATE_COMPONENT_ACTUAL_V1.md.\r\n",
}
for name, raw in old.items():
    with (root / (name + ".PRE_V294.snapshot")).open("xb") as fp:
        fp.write(raw)
        fp.flush()
        os.fsync(fp.fileno())
for name, raw in new.items():
    target = root / name
    if hashlib.sha256(target.read_bytes()).hexdigest() != expected[name]:
        raise ValueError("ledger changed during reconciliation: " + name)
    temp = root / (name + ".V294.new")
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
