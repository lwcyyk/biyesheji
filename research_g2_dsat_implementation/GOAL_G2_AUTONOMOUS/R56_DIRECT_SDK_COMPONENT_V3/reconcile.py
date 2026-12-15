"""Append one source-bound event to current ledgers, retaining exact snapshots."""
import datetime
import hashlib
import json
import os
from pathlib import Path

root = Path(r"D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS")
here = root / "R56_DIRECT_SDK_COMPONENT_V3"
expected = {
    "GOAL_STATE.json": "31ca10a898bfe25cd2426e90cf166fef90bb9915d3b89d13686e53340ae30006",
    "SOURCE_LOCK.json": "4a0216217786d4d2e5919407c7e51c0cf70696293d1d6ca94d37cf3b0832f17d",
    "EXECUTION_LOG.md": "197532b9f0d5ce7d2ae56d7cfb80c538fbba4d0180d259e4284089800f9abbe5",
}
key = "r56_direct_sdk_88_source_component_actual_v1"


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
report = file_ref(root / "R56_DIRECT_SDK_88_SOURCE_COMPONENT_ACTUAL_V1.md")
items = [file_ref(here / p) for p in ("direct_sdk.py", "worker88.py", "component88.py", "actual88.json", "stdout.raw", "stderr.raw")]
items += [file_ref(root / "R56_DIRECT_SDK_COMPONENT_V1" / p) for p in ("worker.py", "component.py", "stdout.raw", "stderr.raw")]
items += [file_ref(root / "R56_DIRECT_SDK_COMPONENT_V2" / p) for p in ("direct_sdk.py", "worker.py", "actual.json", "frame_model.py", "frame_model_actual.json")]
items += [file_ref(root / "R56_DIRECT_FILE_FACADE_COMPONENT_V2" / p) for p in ("file_facade.py", "compare_component.py", "compare_actual.json", "worker.py", "actual.json")]
event = {
    "schema": "r56-direct-sdk-88-source-component/1", "event_key": key,
    "at": datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(),
    "scheduler_status_observed": "active", "prior_checkpoint": "V291",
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
    "EXECUTION_LOG.md": old["EXECUTION_LOG.md"] + b"\r\n\r\n## V292 - Direct SDK and 88 source pins\r\n\r\nAn ordinary no-ctypes process held and verified the recorded 88 runtime sources; 1353 successful file calls compacted to peak one pending frame. Earlier CRT sharing diagnostic failure is retained; elevated role and full resources remain open. Integrated R56, remaining ABI gaps, provenance and R1-R8 remain open. Formal Native starts 0, quota 1. See R56_DIRECT_SDK_88_SOURCE_COMPONENT_ACTUAL_V1.md.\r\n",
}
for name, raw in old.items():
    with (root / (name + ".PRE_V292.snapshot")).open("xb") as fp:
        fp.write(raw)
        fp.flush()
        os.fsync(fp.fileno())
for name, raw in new.items():
    target = root / name
    if hashlib.sha256(target.read_bytes()).hexdigest() != expected[name]:
        raise ValueError("ledger changed during reconciliation: " + name)
    temp = root / (name + ".V292.new")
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
