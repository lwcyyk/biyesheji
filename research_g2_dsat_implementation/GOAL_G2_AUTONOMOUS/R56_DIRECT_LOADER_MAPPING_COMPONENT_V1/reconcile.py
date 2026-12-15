"""Append one source-bound event to current ledgers, retaining exact snapshots."""
import datetime
import hashlib
import json
import os
from pathlib import Path

root = Path(r"D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS")
here = root / "R56_DIRECT_LOADER_MAPPING_COMPONENT_V1"
expected = {
    "GOAL_STATE.json": "ea5c18de5686fb94b249ad062f18bbb4f3ed07d872421bd7a797e6fe54d63af2",
    "SOURCE_LOCK.json": "3df3f8922a19fd5ae59ef01ca8cafffeed0dd593dbd4a15999c8d2ec8752967a",
    "EXECUTION_LOG.md": "567736858e451754c663cdb0e97e087aa853f2dd3f37d8bb5ce70b64fbe86435",
}
key = "r56_direct_loader_image_mapping_component_actual_v1"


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
report = file_ref(root / "R56_DIRECT_LOADER_IMAGE_MAPPING_COMPONENT_ACTUAL_V1.md")
items = [file_ref(here / p) for p in ("child_loader.py", "parent.py", "component.py", "actual.json", "price.py", "price_actual.json", "parent.stdout.raw", "parent.stderr.raw", "ROOT.stdout.raw", "ROOT.stderr.raw", "H.stdout.raw", "H.stderr.raw", "L.stdout.raw", "L.stderr.raw")]
items += [file_ref(root / "R56_ABI_IMAGE_BACKING_COMPONENT_V1" / p) for p in ("g2_platform_abi.c", "build.ps1", "build/g2_platform_abi.cp312-win_amd64.pyd", "worker.py", "component.py", "stdout.raw", "stderr.raw", "initial_failure_actual.json")]
items += [file_ref(root / "R56_ABI_IMAGE_BACKING_COMPONENT_V2" / p) for p in ("worker.py", "component.py", "stdout.raw", "stderr.raw", "actual.json")]
event = {
    "schema": "r56-direct-loader-image-mapping-component/1", "event_key": key,
    "at": datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(),
    "scheduler_status_observed": "active", "prior_checkpoint": "V296",
    "state": "PARTIAL_WITH_UNKNOWN_88", "attempt88": "UNKNOWN_NO_RETRY", "linked_token_used": False,
    "elevated_path_qualified": False, "formal_R56_abi_equivalence_proved": False,
    "actual_formal_savings": "UNKNOWN", "formal_issuer_qualified": False,
    "full_formal_R1_R8_proved": False, "formal_Native_starts": 0,
    "formal_Native_quota_remaining": 1, "whole_goal_completed": False,
    "report": report, "source_refs": items,
}
new = {
    "GOAL_STATE.json": insert_property(old["GOAL_STATE.json"], key, event),
    "SOURCE_LOCK.json": insert_property(old["SOURCE_LOCK.json"], key, {"event": event, "report": report, "items": items}),
    "EXECUTION_LOG.md": old["EXECUTION_LOG.md"] + b"\r\n\r\n## V297 - Direct loader three-role image backing component\r\n\r\nOne ordinary keeper held 17 source files and read-only sections through ROOT/H/L probes; 51 same-backing checks and three mismatch controls passed without ctypes. Candidate ABI remained unprotected; preexisting writers, full budgets and prior 88 UNKNOWN remain open. Integrated R56, remaining ABI gaps, provenance and R1-R8 remain open. Formal Native starts 0, quota 1. See R56_DIRECT_LOADER_IMAGE_MAPPING_COMPONENT_ACTUAL_V1.md.\r\n",
}
for name, raw in old.items():
    with (root / (name + ".PRE_V297.snapshot")).open("xb") as fp:
        fp.write(raw)
        fp.flush()
        os.fsync(fp.fileno())
for name, raw in new.items():
    target = root / name
    if hashlib.sha256(target.read_bytes()).hexdigest() != expected[name]:
        raise ValueError("ledger changed during reconciliation: " + name)
    temp = root / (name + ".V297.new")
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
