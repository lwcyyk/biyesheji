"""Route an independently observed R47 original to the applicable archive check."""

import json


PREFLIGHT_FIELDS = {"schema", "state", "issue", "pid", "outer_start", "frequency_hz",
                    "preflight_begin", "clock_calls", "explicit_io"}
IO_FIELDS = {"attempts", "close_returns", "files_opened", "read_requested", "read_returned", "refusals"}
CLOCK_FIELDS = {"QueryPerformanceCounter", "QueryPerformanceFrequency"}


def positive_qpc(value):
    return (type(value) is str and 0 < len(value) <= 19 and value.isascii() and value.isdecimal()
            and value[0] != "0" and int(value) < 1 << 63)


def verify_preflight(archive, terminal, original, frame, clock):
    require = archive.require
    require(terminal["exit_code"] == 1 and set(frame) == PREFLIGHT_FIELDS and
            frame["state"] == "REFUSED_BEFORE_SUPERVISION" and type(frame["pid"]) is int
            and frame["pid"] == original["pid"], "R47_OUTER_PREFLIGHT_ORIGINAL")
    issue = frame["issue"]
    require(type(issue) is str and 0 < len(issue) <= 64
            and all(char in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_" for char in issue), "R47_OUTER_PREFLIGHT_ISSUE")
    require(type(clock) is dict and set(clock) == {"start_qpc", "frequency_hz", "after_raw_archive_qpc"}
            and all(positive_qpc(value) for value in clock.values())
            and frame["outer_start"] == clock["start_qpc"] and frame["frequency_hz"] == clock["frequency_hz"],
            "R47_OUTER_PREFLIGHT_CLOCK")
    start, end = int(clock["start_qpc"]), int(clock["after_raw_archive_qpc"])
    begin = frame["preflight_begin"]
    require(start <= end and (begin is None or positive_qpc(begin) and start <= int(begin) <= end),
            "R47_OUTER_PREFLIGHT_CLOCK_BRACKET")

    io, queries = frame["explicit_io"], frame["clock_calls"]
    require(type(io) is dict and set(io) == IO_FIELDS and type(queries) is dict and set(queries) == CLOCK_FIELDS
            and all(type(count) is int and 0 <= count < 1 << 127 for count in (*io.values(), *queries.values())),
            "R47_OUTER_PREFLIGHT_COUNTER_SHAPE")
    require(io["read_returned"] <= io["read_requested"] and
            io["close_returns"] <= io["files_opened"] <= io["attempts"]
            and queries["QueryPerformanceFrequency"] <= 1
            and (begin is not None or not any(io.values())), "R47_OUTER_PREFLIGHT_COUNTER_JOIN")
    return {"disposition": "REFUSED_BEFORE_SUPERVISION", "issue": issue, "original_terminal": original,
            "supervisor_exit_code": terminal["exit_code"], "output_receipt": frame,
            "witness_read_requested": 0, "full_formal_acceptance": False}


def archive_original(archive, terminal, stdout, stderr, *, policy_sha256, supervisor_sha256,
                     witness_path, witness_cap, record_cap, stderr_cap, child_stream_caps, hold_read,
                     clock=None, model_join_sample_limit=None):
    """Use the V839 checks and recognize the independent R845 preflight receipt."""
    archive.require(type(terminal) is dict and type(terminal.get("exit_code")) is int,
                    "R47_OUTER_TERMINAL_SCOPE")
    if terminal["exit_code"] == 0:
        archive.require(stdout == b"", "R47_OUTER_SUCCESS_STDOUT_NOT_EMPTY")
        return archive.verify_success(terminal, stdout, stderr, policy_sha256=policy_sha256,
                                      supervisor_sha256=supervisor_sha256, witness_path=witness_path,
                                      witness_cap=witness_cap, record_cap=record_cap, stderr_cap=stderr_cap,
                                      child_stream_caps=child_stream_caps, hold_read=hold_read,
                                      model_join_sample_limit=model_join_sample_limit)

    original = archive.verify_terminal(terminal, stdout, stderr, stderr_cap)
    archive.require(stdout.endswith(b"\n") and stdout.count(b"\n") == 1, "R47_OUTER_REFUSAL_SINGLETON")
    frame = json.loads(stdout)
    archive.require(type(frame) is dict and archive.canonical(frame) + b"\n" == stdout,
                    "R47_OUTER_REFUSAL_FRAME")
    if frame.get("schema") == "r47-preflight-refusal/1":
        return verify_preflight(archive, terminal, original, frame, clock)
    return archive.verify_failure(terminal, stdout, stderr, policy_sha256=policy_sha256,
                                  witness_path=witness_path, witness_cap=witness_cap,
                                  stderr_cap=stderr_cap, hold_read=hold_read, record_cap=record_cap)
