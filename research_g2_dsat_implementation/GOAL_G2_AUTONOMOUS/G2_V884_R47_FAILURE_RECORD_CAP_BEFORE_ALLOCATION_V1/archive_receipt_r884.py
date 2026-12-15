"""Bind supervisor receipts to independent terminal, witness and stream evidence."""

import base64
from hashlib import sha256
import json
import os
import stat


FRAME_CAP = 1024
EMPTY_HEAD = "0" * 64


def require(condition, issue):
    if not condition:
        raise ValueError(issue)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                      allow_nan=False).encode("ascii")


def hex64(value):
    return type(value) is str and len(value) == 64 and all(c in "0123456789abcdef" for c in value)


def filetime(value):
    return (type(value) is str and 0 < len(value) <= 20 and value.isascii() and value.isdecimal()
            and str(int(value)) == value and int(value) < 2**64)


def verify_terminal(terminal, stdout, stderr, stderr_cap, *, success=False):
    require(type(terminal) is dict and terminal.get("same_original_handle") is True and
            terminal.get("original_close_returned") is True and
            terminal.get("stdout_EOF") is True and terminal.get("stderr_EOF") is True and
            type(terminal.get("exit_code")) is int and (terminal["exit_code"] == 0) is success,
            "R47_OUTER_FAILURE_TERMINAL_REQUIRED")
    start, end = terminal["birth"], terminal["terminal"]
    require(type(start.get("pid")) is int and 0 < start["pid"] < 2**32 and
            start["pid"] == end.get("pid") and start.get("created") == end.get("created") and
            start.get("exited") == "0" and filetime(start.get("created")) and filetime(end.get("exited")) and
            0 < int(start["created"]) <= int(end["exited"]), "R47_OUTER_FAILURE_ORIGINAL_MISMATCH")
    for lane, raw, cap in (("stdout", stdout, FRAME_CAP), ("stderr", stderr, stderr_cap)):
        observed = terminal[lane]
        require(type(cap) is int and 0 <= cap <= 2097152 and type(raw) is bytes and len(raw) <= cap and
                len(raw) == observed["bytes"] and sha256(raw).hexdigest() == observed["sha256"],
                "R47_OUTER_FAILURE_ARCHIVED_STREAM:" + lane)
    return end


def verify_prefix(body, marker, *, record_cap=None):
    require(record_cap is None or type(record_cap) is int and record_cap > 0,
            "R47_OUTER_FAILURE_RECORD_CAP")
    limit = slice(None, marker["bytes"]).indices(len(body))[1]
    prior, count, last = EMPTY_HEAD, 0, None
    offset = 0
    while offset < limit:
        edge = min(limit, offset + record_cap) if record_cap is not None else limit
        end = body.find(b"\n", offset, edge)
        require(end >= offset, "R47_OUTER_FAILURE_RECORD_CAP" if edge < limit else "R47_OUTER_FAILURE_PREFIX_LINE")
        carriage = body.find(b"\r", offset, end)
        require(carriage < 0 or carriage == end - 1, "R47_OUTER_FAILURE_PREFIX_LINE")
        line = body[offset:end + 1]
        row = json.loads(line)
        require(type(row) is dict and canonical(row) + b"\n" == line and
                row.get("schema") == "r45-supervisor-witness/1" and
                type(row.get("seq")) is int and row["seq"] == count + 1 and
                row.get("previous_sha256") == prior and type(row.get("stage")) is str,
                "R47_OUTER_FAILURE_PREFIX_RECORD")
        supplied = row.pop("sha256", None)
        require(hex64(supplied) and sha256(canonical(row)).hexdigest() == supplied,
                "R47_OUTER_FAILURE_PREFIX_DIGEST")
        prior, count, last = supplied, count + 1, row["stage"]
        offset = end + 1
        del line, row
    require(count == marker["sequence"] and prior == marker["sha256"], "R47_OUTER_FAILURE_PREFIX_HEAD")
    return last


def same_file_stamp(info):
    return (info.st_dev, info.st_ino, info.st_size, info.st_nlink, info.st_mtime_ns)


def verify_failure(terminal, stdout, stderr, *, policy_sha256, witness_path,
                   witness_cap, stderr_cap, hold_read, record_cap=None):
    """Consume only a separately attested terminal and that original's raw streams.

    The caller provides the policy digest, scoped witness path and pinned reader.
    No absence, failing role receipt or suffix is promoted to a completed run.
    """
    original = verify_terminal(terminal, stdout, stderr, stderr_cap)
    require(type(witness_cap) is int and 0 < witness_cap <= 2097152 and hex64(policy_sha256),
            "R47_OUTER_FAILURE_POLICY_SCOPE")
    if record_cap is None:
        record_cap = witness_cap
    require(type(record_cap) is int and 0 < record_cap <= witness_cap, "R47_OUTER_FAILURE_RECORD_CAP")
    require(stdout.endswith(b"\n") and stdout.count(b"\n") == 1, "R47_OUTER_FAILURE_SINGLETON")
    frame = json.loads(stdout)
    require(type(frame) is dict and canonical(frame) + b"\n" == stdout and
            frame.get("schema") == "r47-outer-failure/1" and frame.get("policy_sha256") == policy_sha256 and
            frame.get("supervisor_pid") == original["pid"] and frame.get("supervisor_created") == original["created"],
            "R47_OUTER_FAILURE_FRAME_ORIGINAL")
    marker = frame["prefix"]
    charged, uncertain = frame["witness_charged"], frame["witness_uncertain"]
    require(type(marker) is dict and set(marker) == {"bytes", "sequence", "sha256"} and
            all(type(v) is int for v in (marker["bytes"], marker["sequence"], charged, uncertain)) and
            0 <= marker["sequence"] <= marker["bytes"] <= charged <= witness_cap and
            0 <= uncertain <= charged-marker["bytes"] and hex64(marker["sha256"]) and
            type(frame["witness_close_returned"]) is bool and type(frame["final_witness_committed"]) is bool,
            "R47_OUTER_FAILURE_LENGTH_SCOPE")
    result = {"disposition": "UNKNOWN_NO_RETRY", "original_terminal": original,
              "supervisor_exit_code": terminal["exit_code"], "charged_bytes": charged,
              "confirmed_prefix_bytes": marker["bytes"], "uncertain_requested_bytes": uncertain,
              "witness_close_returned": frame["witness_close_returned"], "formal_completion": False}
    expected = frame["witness_object"]
    if expected is None:
        require(charged == marker["sequence"] == 0 and marker["sha256"] == EMPTY_HEAD and
                not frame["final_witness_committed"], "R47_OUTER_FAILURE_MISSING_WITNESS_REFERENCE")
        return {**result, "witness_observation": "NO_BOUND_WITNESS_REFERENCE", "witness_read_requested": 0}
    require(type(expected) is dict and set(expected) == {"device", "file_index"},
            "R47_OUTER_FAILURE_WITNESS_REFERENCE")
    with hold_read(witness_path) as stream:
        before = os.fstat(stream.fileno())
        actual = {"device": str(before.st_dev), "file_index": str(before.st_ino)}
        require(actual == expected and stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and
                marker["bytes"] <= before.st_size <= charged,
                "R47_OUTER_FAILURE_WITNESS_ORIGINAL")
        body = stream.read(before.st_size) if before.st_size else b""
        require(len(body) == before.st_size and stream.read(1) == b"" and
                same_file_stamp(os.fstat(stream.fileno())) == same_file_stamp(before),
                "R47_OUTER_FAILURE_WITNESS_READBACK")
    last_stage = verify_prefix(body, marker, record_cap=record_cap)
    require(not frame["final_witness_committed"] or last_stage == "FINAL_RECEIPT",
            "R47_OUTER_FAILURE_FINAL_PREFIX_MISMATCH")
    return {**result, "witness_observation": "SAME_HANDLE_BODY_AND_EOF", "witness_sha256": sha256(body).hexdigest(),
            "retained_bytes": len(body), "retained_unconfirmed_suffix_bytes": len(body)-marker["bytes"],
            "charged_bytes_absent_from_file": charged-len(body), "witness_read_requested": len(body)+1,
            "witness_read_calls": 1 + bool(body), "witness_identity": actual}


MODEL_JOIN_FIELDS = {
    "CHILD_SUSPENDED": "child_suspended",
    "RESOURCE_AFTER_EXIT": "child_terminal_and_job",
    "T20_PHASE_READBACK": "T20",
}
MODEL_JOIN_SAMPLE_STAGES = {"RESOURCE_BEFORE", "RESOURCE_SAMPLE", "RESOURCE_AFTER_EXIT"}


def collect_model_join(join, stage, value, sample_limit):
    field = MODEL_JOIN_FIELDS.get(stage)
    if field is not None:
        require(field not in join and type(value) is dict, "R47_OUTER_MODEL_JOIN_STAGE")
        join[field] = value
    if stage in MODEL_JOIN_SAMPLE_STAGES:
        require(type(value) is dict and type(value.get("JOB_AGGREGATE_IO")) is dict,
                "R47_OUTER_MODEL_JOIN_SAMPLE_SHAPE")
        samples = join["all_continuous_job_samples"]
        require(len(samples) < sample_limit, "R47_OUTER_MODEL_JOIN_SAMPLE_LIMIT")
        samples.append({"stage": stage, "aggregate": value["JOB_AGGREGATE_IO"]})


def normal_events(body, record_cap, child_stream_caps, *, model_join=None, model_join_sample_limit=None):
    offset, expected_seq, previous = 0, 1, EMPTY_HEAD
    lanes = {name: {"bytes": 0, "frames": 0, "sha256": "", "last_witness_seq": 0}
             for name in child_stream_caps}
    hashers = {name: sha256() for name in lanes}
    t20_count = 0
    while offset < len(body):
        end = body.find(b"\n", offset, min(offset + record_cap, len(body)))
        require(end >= 0, "R47_OUTER_NORMAL_RECORD_BOUND")
        line = body[offset:end]
        event = json.loads(line)
        require(type(event) is dict and canonical(event) == line and
                set(event) == {"schema", "seq", "previous_sha256", "stage", "value", "sha256"} and
                event["schema"] == "r45-supervisor-witness/1" and type(event["seq"]) is int and
                event["seq"] == expected_seq and event["previous_sha256"] == previous,
                "R47_OUTER_NORMAL_RECORD_CHAIN")
        verified_hash = event.pop("sha256")
        require(hex64(verified_hash) and sha256(canonical(event)).hexdigest() == verified_hash,
                "R47_OUTER_NORMAL_RECORD_DIGEST")
        stage, value = event["stage"], event["value"]
        if stage == "FINAL_RECEIPT":
            require(end + 1 == len(body) and t20_count == 1, "R47_OUTER_NORMAL_FINAL_LOCATION")
            for name, lane in lanes.items():
                lane["sha256"] = hashers[name].hexdigest()
            return value, {"sequence": expected_seq-1, "bytes": offset, "sha256": previous}, verified_hash, lanes
        if stage == "T20_PHASE_READBACK":
            require(type(value) is dict and value.get("state") == "ALL_EIGHT_T20_PHASE_FILES_READ_BACK",
                    "R47_OUTER_NORMAL_T20_STAGE")
            t20_count += 1
        if stage in ("CHILD_STDOUT", "CHILD_STDERR"):
            name = stage.removeprefix("CHILD_").lower()
            lane = lanes[name]
            require(type(value) is dict and set(value) == {"raw_bytes", "base64"} and
                    type(value["raw_bytes"]) is int and 0 <= value["raw_bytes"] <= child_stream_caps[name] - lane["bytes"] and
                    type(value["base64"]) is str and len(value["base64"]) == 4 * ((value["raw_bytes"] + 2) // 3),
                    "R47_OUTER_NORMAL_RAW_WIDTH:" + name)
            raw = base64.b64decode(value["base64"], validate=True)
            require(len(raw) == value["raw_bytes"] and base64.b64encode(raw).decode("ascii") == value["base64"],
                    "R47_OUTER_NORMAL_RAW_BYTES:" + name)
            hashers[name].update(raw)
            lane["bytes"] += len(raw)
            lane["frames"] += 1
            lane["last_witness_seq"] = expected_seq
        if model_join is not None:
            collect_model_join(model_join, stage, value, model_join_sample_limit)
        previous, expected_seq, offset = verified_hash, expected_seq + 1, end + 1
    raise ValueError("R47_OUTER_NORMAL_FINAL_MISSING")


def verify_success(terminal, stdout, stderr, *, policy_sha256, supervisor_sha256, witness_path,
                   witness_cap, record_cap, stderr_cap, child_stream_caps, hold_read,
                   model_join_sample_limit=None):
    """Verify the normal receipt and optionally return the records needed for the model join."""
    original = verify_terminal(terminal, stdout, stderr, stderr_cap, success=True)
    require(hex64(supervisor_sha256) and hex64(policy_sha256) and
            terminal.get("supervisor_source_sha256") == supervisor_sha256 and
            type(witness_cap) is int and type(record_cap) is int and 0 < record_cap <= witness_cap <= 2097152 and
            type(child_stream_caps) is dict and set(child_stream_caps) == {"stdout", "stderr"} and
            all(type(size) is int and size >= 0 for size in child_stream_caps.values()),
            "R47_OUTER_NORMAL_SCOPE")
    model_join = None
    if model_join_sample_limit is not None:
        require(type(model_join_sample_limit) is int and 0 < model_join_sample_limit <= witness_cap,
                "R47_OUTER_MODEL_JOIN_SAMPLE_LIMIT")
        model_join = {"all_continuous_job_samples": []}
    with hold_read(witness_path) as stream:
        before = os.fstat(stream.fileno())
        require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and 0 < before.st_size <= witness_cap,
                "R47_OUTER_NORMAL_WITNESS_SHAPE")
        body = stream.read(before.st_size)
        require(len(body) == before.st_size and stream.read(1) == b"" and
                same_file_stamp(os.fstat(stream.fileno())) == same_file_stamp(before),
                "R47_OUTER_NORMAL_WITNESS_READBACK")
    identity = {"device": str(before.st_dev), "file_index": str(before.st_ino)}
    final, prefix, head, lanes = normal_events(body, record_cap, child_stream_caps, model_join=model_join,
                                              model_join_sample_limit=model_join_sample_limit)
    require(type(final) is dict and final["policy_digest"] == policy_sha256 and
            final["supervisor_pid"] == original["pid"] and str(final["supervisor_creation_time"]) == original["created"],
            "R47_OUTER_NORMAL_RECEIPT_ORIGINAL")
    require(type(final["child_exit_code"]) is int and final["child_exit_code"] == 0 and
            final["termination_confirmed"] is True and final["termination_requested"] is False and
            final["exit_status"] == "EXITED" and final["primary_error"] is None and final["cleanup_errors"] == [] and
            final["owned_api_cleanup_status"] == "CLEANUP_CONFIRMED" and
            final["T20_readback"] == "ALL_EIGHT_T20_PHASE_FILES_READ_BACK" and
            all(final["stdio_eof_confirmed"][name] is True for name in lanes), "R47_OUTER_NORMAL_CHILD_RESULT")
    custody = final["owned_handle_cleanup"]
    require(custody["job_closed"] is True and custody["process_close_confirmed"] is True and
            custody["thread_close_confirmed"] is True and custody["remaining_pipe_handles"] == [] and
            custody["t20_reader"] == {"close_returns": 9, "pending": None}, "R47_OUTER_NORMAL_CHILD_CUSTODY")
    accounting = final["accounting"]
    witness = accounting["witness_file"]
    require(witness["relative_path"] == "SUPERVISOR_WITNESS.jsonl" and
            witness["ownership"] == "EXCLUSIVE_XB_IN_POLICY_OUTPUT_ROOT" and
            witness.get("opened_file_identity") == identity, "R47_OUTER_NORMAL_WITNESS_ORIGINAL")
    output = final["output_bytes"]
    require(accounting["run_id"] == policy_sha256 and
            accounting["receipt_id"] == policy_sha256 + "/FINAL_RECEIPT/" + str(prefix["sequence"] + 1) and
            accounting["witness_prefix_before_receipt"] == prefix and
            output["charged_before_receipt"] == output["confirmed_before_receipt"] == prefix["bytes"],
            "R47_OUTER_NORMAL_PREFIX_JOIN")
    for name, lane in lanes.items():
        report = accounting["raw_prefixes"][name]
        require(report["pending"] is None and report["witness_committed"] == lane and
                output["child_stdio_raw"][name] == lane["bytes"] and
                all(report[part + "_" + key] == lane[key]
                    for part in ("read", "accepted", "persisted") for key in ("bytes", "frames", "sha256")),
                "R47_OUTER_NORMAL_RAW_JOIN:" + name)
    result = {"state": "SUCCESS_RECEIPT_AND_ORIGINAL_STREAMS_BOUND", "original_terminal": original,
              "witness_identity": identity, "witness_bytes": len(body), "witness_sha256": sha256(body).hexdigest(),
              "witness_requested": len(body)+1, "final_receipt_sha256": head, "child_raw_streams": lanes,
              "full_formal_acceptance": False}
    if model_join is not None:
        require(all(field in model_join for field in MODEL_JOIN_FIELDS.values()), "R47_OUTER_MODEL_JOIN_STAGE_MISSING")
        model_join["child_original"] = {"pid": final["child_pid"], "created": final["child_creation_time"]}
        result["model_join"] = model_join
    return result
