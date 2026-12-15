"""Bind a supervisor failure frame to independent terminal and witness evidence."""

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


def verify_terminal(terminal, stdout, stderr, stderr_cap):
    require(type(terminal) is dict and terminal.get("same_original_handle") is True and
            terminal.get("original_close_returned") is True and
            terminal.get("stdout_EOF") is True and terminal.get("stderr_EOF") is True and
            type(terminal.get("exit_code")) is int and terminal["exit_code"] != 0,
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


def verify_prefix(body, marker):
    prefix = body[:marker["bytes"]]
    prior, count, last = EMPTY_HEAD, 0, None
    for line in prefix.splitlines(keepends=True):
        require(line.endswith(b"\n"), "R47_OUTER_FAILURE_PREFIX_LINE")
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
    require(count == marker["sequence"] and prior == marker["sha256"], "R47_OUTER_FAILURE_PREFIX_HEAD")
    return last


def same_file_stamp(info):
    return (info.st_dev, info.st_ino, info.st_size, info.st_nlink, info.st_mtime_ns)


def verify_failure(terminal, stdout, stderr, *, policy_sha256, witness_path,
                   witness_cap, stderr_cap, hold_read):
    """Consume only a separately attested terminal and that original's raw streams.

    The caller provides the policy digest, scoped witness path and pinned reader.
    No absence, failing role receipt or suffix is promoted to a completed run.
    """
    original = verify_terminal(terminal, stdout, stderr, stderr_cap)
    require(type(witness_cap) is int and 0 < witness_cap <= 2097152 and hex64(policy_sha256),
            "R47_OUTER_FAILURE_POLICY_SCOPE")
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
    last_stage = verify_prefix(body, marker)
    require(not frame["final_witness_committed"] or last_stage == "FINAL_RECEIPT",
            "R47_OUTER_FAILURE_FINAL_PREFIX_MISMATCH")
    return {**result, "witness_observation": "SAME_HANDLE_BODY_AND_EOF", "witness_sha256": sha256(body).hexdigest(),
            "retained_bytes": len(body), "retained_unconfirmed_suffix_bytes": len(body)-marker["bytes"],
            "charged_bytes_absent_from_file": charged-len(body), "witness_read_requested": len(body)+1,
            "witness_read_calls": 1 + bool(body), "witness_identity": actual}
