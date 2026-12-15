"""One-shot CREATE_NEW preparation of the R56 runtime; no target execution.

This is a preparation candidate. It requires the actual elevated Python 3.14
owner token checked by the existing SDK. A partial tree is retained on error.
"""
APPROVAL_REQUIRED_FOR_PREPARATION = True

import ctypes
import json
import os
import sys
import traceback
import types
from _sha2 import sha256
from pathlib import Path, PureWindowsPath

HERE = Path(__file__).resolve().parent
PLAN = HERE / "plan.json"
JOURNAL = HERE / "publication.journal.jsonl"
OUTPUT = HERE / "publication.actual.json"
SDK = Path(r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py")
PLAN_BYTES = 52167
PLAN_SHA = "e6493da64987dfb403c9dbdc74006638f06bf9d3cec719dc12a0b48eaabae59e"
SDK_BYTES = 187148
PUBLISHER_BYTES = 13089
SDK_SHA = "1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d"
TARGET = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R47_PY312_SOURCE_ONLY_V1")
if JOURNAL.exists() or OUTPUT.exists():
    raise RuntimeError("PUBLICATION_ATTEMPT_ALREADY_RECORDED")


def bounded_read(path, expected):
    with path.open("rb", buffering=0) as stream:
        raw = stream.read(expected + 1)
    if len(raw) != expected:
        raise RuntimeError("PREPARATION_INPUT_LENGTH")
    return raw


approval_raw = bounded_read(HERE / "approval.actual.json", 1663)
if sha256(approval_raw).hexdigest() != "cbc6a0e9e0eb66f01c52388de2f1aad82dfb863ed648ea738c2dceff4a4718b3":
    raise RuntimeError("R47_APPROVAL_EVENT_CHANGED")
approval = json.loads(approval_raw)
if not (APPROVAL_REQUIRED_FOR_PREPARATION and approval.get("decision") == "APPROVE"
        and approval.get("decision_item") == "G2_R47_V458_PREPARATION_CAPS"
        and approval.get("files") == 129 and approval.get("create_new_attempts_max") == 1
        and Path(approval["target_root"]) == TARGET and approval.get("formal_run_authorized_by_this_event") is False):
    raise RuntimeError("R47_APPROVAL_SCOPE")
plan_raw = bounded_read(PLAN, PLAN_BYTES)
if sha256(plan_raw).hexdigest() != PLAN_SHA:
    raise RuntimeError("PUBLICATION_PLAN_CHANGED")
plan = json.loads(plan_raw)
if (plan.get('state') != 'APPROVED_R47_PREPARATION_ONLY'
        or plan.get('approval_event_sha256') != sha256(approval_raw).hexdigest()
        or plan.get('preparation_limits') != approval.get('approved_preparation_limits')):
    raise RuntimeError('R47_PLAN_APPROVAL_BINDING')
sdk_raw = bounded_read(SDK, SDK_BYTES)
if sha256(sdk_raw).hexdigest() != SDK_SHA:
    raise RuntimeError("PUBLICATION_SDK_CHANGED")
sdk = types.ModuleType("_r56_runtime_publication_sdk")
sdk.__file__ = str(SDK)
sys.modules[sdk.__name__] = sdk
exec(compile(sdk_raw, str(SDK), "exec"), sdk.__dict__)

if plan["schema"] != "r56-protected-runtime-publication/1" or Path(plan["target_root"]) != TARGET:
    raise RuntimeError("PUBLICATION_PLAN_SCOPE")
source_root = Path(plan["source_root"])
rows = plan["source_files"]
directories = [Path(value) for value in plan["directories"]]
if (len(rows) != 129 or plan["files"] != 129 or len(directories) != 14 or
        plan["payload_bytes"] != 20774150 or sum(row["bytes"] for row in rows) != 20774150):
    raise RuntimeError("PUBLICATION_TREE_SHAPE")
seen = set()
for row in rows:
    rel = PureWindowsPath(row["relative"])
    if (not rel.parts or rel.is_absolute() or rel.drive or
            any(part in (".", "..") or ":" in part or part.endswith((".", " ")) for part in rel.parts)):
        raise RuntimeError("PUBLICATION_RELATIVE_PATH")
    key = str(rel).casefold()
    if key in seen or Path(row["source"]) != source_root.joinpath(*rel.parts) or Path(row["target"]) != TARGET.joinpath(*rel.parts):
        raise RuntimeError("PUBLICATION_FILE_BINDING")
    if type(row["bytes"]) is not int or row["bytes"] < 0 or len(row["sha256"]) != 64:
        raise RuntimeError("PUBLICATION_FILE_METADATA")
    seen.add(key)
for path in directories:
    if path != TARGET and not path.is_relative_to(TARGET):
        raise RuntimeError("PUBLICATION_DIRECTORY_SCOPE")
if len(set(str(path).casefold() for path in directories)) != len(directories) or directories[0] != TARGET:
    raise RuntimeError("PUBLICATION_DIRECTORY_BINDING")

limits = sdk.default_limits()
limits["R2"]["work_calls"] = 10000
limits["R2"]["work_read_bytes"] = 67108864
limits["R6"]["write_bytes"] = 25165824 - 262144  # independent launcher reserve
limits["R7"]["retained_bytes"] = 33554432
# These bounded file reads happened before the SDK budget existed.
prebudget_calls = 14  # two existence checks and four open/read/close sequences
prebudget_requested = PLAN_BYTES + 1 + SDK_BYTES + 1 + PUBLISHER_BYTES + 1 + 512 + 1664
limits["R2"]["work_calls"] -= prebudget_calls + 256  # independent launcher reserve
limits["R2"]["work_read_bytes"] -= prebudget_requested + 524288  # independent launcher reserve
if plan["payload_bytes"] + 1048576 > limits["R7"]["retained_bytes"]:
    raise RuntimeError("PUBLICATION_RETAINED_RESERVE")
api = sdk.Win32(sdk.new_budget(limits))
kernel = ctypes.WinDLL("kernel32", use_last_error=True)
kernel.SetFilePointerEx.argtypes = [ctypes.c_void_p, ctypes.c_int64, ctypes.c_void_p, ctypes.c_uint32]
kernel.SetFilePointerEx.restype = ctypes.c_int32
file_sd = "O:BAG:BAD:P(A;;FA;;;SY)(A;;FA;;;BA)(A;;RC;;;OW)(A;;FRFX;;;" + sdk.OWNER_SID + ")"
dir_sd = "O:BAG:BAD:P(A;OICI;FA;;;SY)(A;OICI;FA;;;BA)(A;OICI;RC;;;OW)(A;OICI;FRFX;;;" + sdk.OWNER_SID + ")"
result = {"schema": "r56-protected-runtime-publication-actual/1", "state": "UNKNOWN",
          "plan_sha256": PLAN_SHA, "target_root": str(TARGET), "prebudget_calls": prebudget_calls,
          "prebudget_requested": prebudget_requested, "publisher_source_bytes": PUBLISHER_BYTES,
          "launcher_reserve": {"work_calls": 256, "read_bytes": 524288, "write_bytes": 262144},
          "directories": [], "files": [], "credential_reads": 0, "formal_native_starts": 0,
          "copied_interpreter_starts": 0, "formal_caps_unchanged": True,
          "scope": "PREPARATION_ONLY", "cleanup_issues": []}
ordinary, journal = None, None
source_handles, parents = [], []


def log_event(value, *, tail=False):
    raw = (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True) + "\n").encode()
    sdk.need(len(raw) <= 2048, "PUBLICATION_JOURNAL_ROW_LIMIT")
    api.budget.charge("publication_journal_write_and_fsync", calls=2, write=len(raw), tail=tail)
    sdk.need(journal.write(raw) == len(raw), "PUBLICATION_JOURNAL_PARTIAL")
    os.fsync(journal.fileno())


def check(handle, path, directory=False):
    facts = api.identity(handle, path, directory=directory)
    descriptor = api.descriptor(handle)
    access = api.allowed_mask(descriptor["raw"], ordinary)
    sdk.need(descriptor["owner"] == "S-1-5-32-544" and descriptor["protected"]
             and access & 0xd0156 == 0 and access & 0x20, "PUBLICATION_OBJECT_AUTHORITY")
    return {**facts, "path": str(path), "owner": descriptor["owner"], "protected": descriptor["protected"],
            "ordinary_maximum": access, "descriptor_sha256": descriptor["sha256"]}


def rewind(handle):
    api.budget.charge("SetFilePointerEx_source_rewind")
    if not kernel.SetFilePointerEx(handle.value, 0, None, 0):
        raise ctypes.WinError(ctypes.get_last_error(), "source rewind")


def publish_file(row, source, original):
    target, remaining = Path(row["target"]), row["bytes"]
    checksum = sha256()
    log_event({"stage": "CREATE_FILE_INTENT", "relative": row["relative"]})
    with api.open(target, 0xc0020080, create=True, sddl=file_sd, share=1) as output:
        initial = api.identity(output, target)
        sdk.need(initial["bytes"] == 0, "PUBLICATION_NEW_FILE_NOT_EMPTY")
        while remaining:
            size = min(65536, remaining)
            part = api.read(source, size)
            sdk.need(len(part) == size, "PUBLICATION_SOURCE_SHORT")
            checksum.update(part)
            for offset in range(0, len(part), 8192):
                api.write(output, part[offset:offset + 8192])
            remaining -= len(part)
        sdk.need(api.read(source, 1) == b"" and checksum.hexdigest() == row["sha256"], "PUBLICATION_SOURCE_CHANGED")
        api.source_end_identity(source, original)
        api.flush(output)
    with api.open(target, 0x80020080, share=1) as readback:
        facts = check(readback, target)
        sdk.need(facts["identity"] == initial["identity"] and facts["bytes"] == row["bytes"], "PUBLICATION_TARGET_IDENTITY")
        checksum, remaining = sha256(), row["bytes"]
        while remaining:
            size = min(65536, remaining)
            part = api.read(readback, size)
            sdk.need(len(part) == size, "PUBLICATION_TARGET_SHORT")
            checksum.update(part)
            remaining -= len(part)
        sdk.need(api.read(readback, 1) == b"" and checksum.hexdigest() == row["sha256"], "PUBLICATION_TARGET_HASH")
        api.source_end_identity(readback, facts)
    row_result = {**facts, "relative": row["relative"], "sha256": checksum.hexdigest()}
    result["files"].append(row_result)
    log_event({"stage": "FILE_VERIFIED", "relative": row["relative"], "identity": facts["identity"]})


try:
    result["preparer"] = sdk.verified_admin(api, job_free=False)
    ordinary = api.linked_ordinary_token()
    parent = api.open(sdk.CODE_ROOT, 0x120081, directory=True, share=3)
    parents.append(parent)
    parent_facts = check(parent, sdk.CODE_ROOT, True)
    sdk.need(parent_facts["identity"] == plan["expected_parent_identity"], "PUBLICATION_PARENT_IDENTITY")
    sdk.need(not api.exists(TARGET), "PUBLICATION_TARGET_EXISTS")
    # Verify and retain every original source before creating any target object.
    for row in rows:
        handle, facts = sdk.hash_and_pin(api, Path(row["source"]), row["sha256"])
        source_handles.append((handle, facts))
        sdk.need(facts["bytes"] == row["bytes"], "PUBLICATION_SOURCE_LENGTH")
        rewind(handle)
    api.budget.charge("publication_journal_create")
    journal = JOURNAL.open("xb", buffering=0)
    api.budget.hold()
    log_event({"stage": "PREPARED", "plan_sha256": PLAN_SHA, "source_count": len(source_handles)})
    for path in directories:
        log_event({"stage": "CREATE_DIRECTORY_INTENT", "path": str(path)})
        api.create_directory(path, dir_sd)
        handle = api.open(path, 0x120081, directory=True, share=3)
        parents.append(handle)
        facts = check(handle, path, True)
        result["directories"].append(facts)
        log_event({"stage": "DIRECTORY_VERIFIED", "path": str(path), "identity": facts["identity"]})
    for row, (handle, original) in zip(rows, source_handles):
        publish_file(row, handle, original)
    for leaf in ("python._pth", "pyvenv.cfg", "python312.zip"):
        sdk.need(not api.exists(TARGET / leaf), "PUBLICATION_UNEXPECTED_BOOTSTRAP_INPUT")
    sdk.need(len(result["files"]) == 129 and len(result["directories"]) == 14, "PUBLICATION_INCOMPLETE")
    log_event({"stage": "ALL_OBJECTS_VERIFIED", "files": 129, "directories": 14})
    result["state"] = "PREPARED_READONLY_RUNTIME_TREE"
except BaseException as error:
    result["issue"] = {"type": type(error).__name__, "message": str(error)[:1024],
                       "traceback": traceback.format_exc()[-8192:]}
    if journal is not None:
        try:
            log_event({"stage": "FAILED_OR_UNKNOWN", "type": type(error).__name__}, tail=True)
        except BaseException as log_error:
            result["cleanup_issues"].append("JOURNAL:" + type(log_error).__name__)
finally:
    api.budget.cleanup = True
    for handle in list(reversed(parents)) + [item[0] for item in reversed(source_handles)] + ([ordinary] if ordinary else []):
        if handle is not None and not handle.closed:
            try:
                handle.close(tail=True)
            except BaseException as error:
                result["cleanup_issues"].append("HANDLE:" + type(error).__name__)
    if journal is not None:
        try:
            api.budget.charge("publication_journal_close", tail=True)
            journal.close()
            api.budget.released()
        except BaseException as error:
            result["cleanup_issues"].append("JOURNAL_CLOSE:" + type(error).__name__)
    result["counter_before_final_record"] = api.budget.snapshot()
    result["request_account_before_final_record"] = api.budget.request_account()
    result["tracked_handles_after"] = api.budget.live_handles
    result["retained_unknown_objects"] = len(api.budget.retained)
    if result["cleanup_issues"] or api.budget.live_handles or api.budget.retained:
        result["state"] = "UNKNOWN_CLEANUP"

body = (json.dumps(result, ensure_ascii=True, separators=(",", ":")) + "\n").encode()
sdk.need(len(body) <= 262144, "PUBLICATION_FINAL_RECORD_LIMIT")
api.budget.charge("publication_final_record_create_write_fsync_close", calls=4, write=len(body), tail=True)
with OUTPUT.open("xb", buffering=0) as stream:
    sdk.need(stream.write(body) == len(body), "PUBLICATION_FINAL_RECORD_PARTIAL")
    os.fsync(stream.fileno())
raise SystemExit(0 if result["state"] == "PREPARED_READONLY_RUNTIME_TREE" else 1)
