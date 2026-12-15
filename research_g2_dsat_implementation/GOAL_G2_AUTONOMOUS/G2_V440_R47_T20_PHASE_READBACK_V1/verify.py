"""Read back the V436 phase index on exact, bounded artifact files."""
import hashlib
import json
import os
from pathlib import Path
import stat

LIMITS = {
    "T20_V01_SETUP.json":3072,"T20_V01_PRIMARY.json":6144,"T20_V01_RECOVERY.json":49152,
    "T20_V01_CLEANUP.json":2048,"T20_V02_SETUP.json":3072,"T20_V02_PRIMARY.json":6144,
    "T20_V02_RECOVERY.json":24576,"T20_V02_CLEANUP.json":2048,
}
PHASES = ("SETUP", "PRIMARY", "RECOVERY", "CLEANUP")
TAGS = {"V01": "failed_result_then_terminal", "V02": "unknown_result_terminal_refused"}
COLUMNS = ["owner", "realm", "phase", "op", "outcome"]
MAX_EVENTS = {"SETUP":64, "PRIMARY":64, "RECOVERY":512, "CLEANUP":64}

def need(ok, why):
    if not ok:
        raise ValueError(why)

def verify(directory, seal_index):
    directory = Path(directory)
    need(directory.is_absolute(), "T20_RESULT_ROOT")
    need(seal_index["state"] == "ALL_EIGHT_PHASE_SEALS", "T20_RESULT_INDEX_INCOMPLETE")
    files = seal_index["files"]
    need(set(files) == set(LIMITS), "T20_RESULT_INDEX_SET")
    path_info = directory.lstat()
    need(stat.S_ISDIR(path_info.st_mode) and not getattr(path_info, "st_file_attributes", 0) & 0x400,
         "T20_RESULT_ROOT_REPARSE")
    result, requested, distinct = {}, 0, set()
    for variant, tag in TAGS.items():
        preceding, previous_end = None, 0
        for phase in PHASES:
            leaf = f"T20_{variant}_{phase}.json"
            ref = files[leaf]
            cap = LIMITS[leaf]
            need(type(ref["bytes"]) is int and 0 < ref["bytes"] <= cap
                 and ref["observer_complete"] is True, "T20_RESULT_INDEX_WIDTH_OR_OBSERVATION")
            path = directory / leaf
            first = path.lstat()
            need(stat.S_ISREG(first.st_mode) and first.st_nlink == 1
                 and not getattr(first, "st_file_attributes", 0) & 0x400, "T20_RESULT_FILE_SHAPE")
            key = (first.st_dev, first.st_ino, first.st_size, first.st_mtime_ns)
            with path.open("rb", buffering=0) as stream:
                begin = os.fstat(stream.fileno())
                need((begin.st_dev, begin.st_ino, begin.st_size, begin.st_mtime_ns) == key
                     and begin.st_size == ref["bytes"], "T20_RESULT_HANDLE_ID")
                requested += ref["bytes"] + 1
                raw = stream.read(ref["bytes"])
                need(len(raw) == ref["bytes"] and stream.read(1) == b"", "T20_RESULT_EOF")
                end = os.fstat(stream.fileno())
                need((end.st_dev, end.st_ino, end.st_size, end.st_mtime_ns) == key, "T20_RESULT_CHANGED")
            need(key[:2] not in distinct, "T20_RESULT_PHYSICAL_ALIAS")
            distinct.add(key[:2])
            digest = hashlib.sha256(raw).hexdigest()
            need(digest == ref["sha256"], "T20_RESULT_SHA_CHANGED")
            row = json.loads(raw)
            identity = f"R40-PC-T20/{variant}"
            need(row["schema"] == "r431-t20-phase/1" and row["variant_id"] == identity
                 and row["phase"] == phase and row["model_variant_tag"] == tag and row["observer_complete"] is True
                 and row["previous_phase_file_sha256"] == preceding, "T20_RESULT_PHASE_CHAIN")
            start, finish = row["event_index_before"], row["event_index_after"]
            count = row["admitted"]
            need(type(start) is int and type(finish) is int and previous_end <= start <= finish
                 and finish - start == count == len(row["event_rows"]) == row["adapter_entries"]
                 and 0 <= count <= MAX_EVENTS[phase] and row["entries_without_event"] == 0, "T20_RESULT_EVENT_COVERAGE")
            need(row["event_kind_columns"] == COLUMNS
                 and all(type(kind) is list and len(kind) == len(COLUMNS)
                         and all(type(v) is str for v in kind) for kind in row["event_kinds"]),
                 "T20_RESULT_EVENT_KINDS")
            for ordinal, (kind_index, request, accepted, extras) in enumerate(row["event_rows"], start+1):
                need(type(kind_index) is int and 0 <= kind_index < len(row["event_kinds"])
                     and type(request) is int and request >= 0 and (accepted is None or type(accepted) is int)
                     and type(extras) is dict and set(extras) <= {"returned", "parent_event_index"},
                     "T20_RESULT_EVENT_ROW")
                if "parent_event_index" in extras:
                    need(type(extras["parent_event_index"]) is int and start < extras["parent_event_index"] < ordinal,
                         "T20_RESULT_NESTED_PARENT_EVENT")
            facts = row["facts"]
            if phase == "PRIMARY":
                need(facts["recorded_model_writes"] == 0 and facts["original_result"]["RESULT_DURABLE"] is not True,
                     "T20_RESULT_ORIGINAL_ACK")
            if phase == "RECOVERY":
                need(facts["finalize_full_acceptance"] is False and facts["original_result_durable"] is not True,
                     "T20_RESULT_RECOVERY_ACK")
            if phase == "CLEANUP":
                need(facts["fixture_cleanup_returned"] is True, "T20_RESULT_CLEANUP")
            previous_end, preceding = finish, digest
            result[leaf] = {"sha256": digest, "bytes": len(raw), "same_handle_file_index": str(key[1]), "events": count}
    return {"state":"ALL_EIGHT_PHASE_SEALS_READ_BACK", "read_requested_bytes":requested, "files":result,
            "scope":"named phase file readback; process exit and whole 28/54 acceptance separate"}
