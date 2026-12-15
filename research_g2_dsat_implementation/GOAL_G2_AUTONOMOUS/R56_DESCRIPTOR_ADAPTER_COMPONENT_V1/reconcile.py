"""Append one source-bound event to current ledgers, retaining exact snapshots."""
import datetime
import hashlib
import json
import os
from pathlib import Path

root = Path(r"D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS")
here = root / "R56_DESCRIPTOR_ADAPTER_COMPONENT_V1"
expected = {
    "GOAL_STATE.json": "b68355f0b9ebd87642cd1175a5b0cb1743ff2fb2fecb70c905cec0ed29ce5abd",
    "SOURCE_LOCK.json": "02c3b2ca5b382d31b8a6677df6044ac74376dad7b326829f4590a9c2918b3a24",
    "EXECUTION_LOG.md": "0fb6d97592a8bf65c5964fa838584a4c8c2852713cf6e37bb7bfd2f968820e0a",
}
key = "r56_descriptor_parse_adapter_component_actual_v1"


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
report = file_ref(root / "R56_DESCRIPTOR_PARSE_ADAPTER_COMPONENT_ACTUAL_V1.md")
items = [file_ref(root / p) for p in ("R56_DESCRIPTOR_PARSE_COMPONENT_V1/r56_descriptor.py", "R56_DESCRIPTOR_PARSE_COMPONENT_V1/component.py", "R56_DESCRIPTOR_PARSE_COMPONENT_V1/initial_attempt_actual.json", "R56_DESCRIPTOR_PARSE_COMPONENT_V1/component_v2.py", "R56_DESCRIPTOR_PARSE_COMPONENT_V1/actual_v2.json", "R56_DESCRIPTOR_ADAPTER_COMPONENT_V1/r56_descriptor_adapter.py", "R56_DESCRIPTOR_ADAPTER_COMPONENT_V1/component.py", "R56_DESCRIPTOR_ADAPTER_COMPONENT_V1/actual.json")]
event = {
    "schema": "r56-descriptor-parse-adapter-components/1", "event_key": key,
    "at": datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(),
    "scheduler_status_observed": "active", "prior_checkpoint": "V278",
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
    "EXECUTION_LOG.md": old["EXECUTION_LOG.md"] + b"\r\n\r\n## V279 - Descriptor parser and direct ABI adapter components\r\n\r\nBounded owner and control parsing matched two real object descriptors and 20 SID references; an ABI adapter matched two same-handle raw descriptors. An earlier denied-fixture reopen failed with Win32 5 and is retained. Integrated R56, remaining ABI gaps, provenance and R1-R8 remain open. Formal Native starts 0, quota 1. See R56_DESCRIPTOR_PARSE_ADAPTER_COMPONENT_ACTUAL_V1.md.\r\n",
}
for name, raw in old.items():
    with (root / (name + ".PRE_V279.snapshot")).open("xb") as fp:
        fp.write(raw)
        fp.flush()
        os.fsync(fp.fileno())
for name, raw in new.items():
    target = root / name
    if hashlib.sha256(target.read_bytes()).hexdigest() != expected[name]:
        raise ValueError("ledger changed during reconciliation: " + name)
    temp = root / (name + ".V279.new")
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
