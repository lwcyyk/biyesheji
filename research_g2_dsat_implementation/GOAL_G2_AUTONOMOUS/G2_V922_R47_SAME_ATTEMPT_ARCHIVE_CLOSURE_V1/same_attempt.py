"""Join already observed original-process, archive and marker evidence."""

from hashlib import sha256
import json


LANES = ("stdout", "stderr")
PASS = "OBSERVED_ARCHIVE_AND_MARKER_CLOSE_BEFORE_DUE"
REFUSAL = "OBSERVED_PREFLIGHT_REFUSAL_AND_MARKER_CLOSE_BEFORE_DUE"
UNKNOWN = "UNKNOWN_NO_RETRY"


def require(ok, issue):
    if not ok:
        raise ValueError(issue)


def digest(raw):
    return sha256(raw).hexdigest()


def hex_width(value, width):
    return type(value) is str and len(value) == width and all(char in "0123456789abcdef" for char in value)


def ticks(value):
    return type(value) is int and 0 < value < 1 << 63


def filetime(value):
    return (type(value) is str and 0 < len(value) <= 20 and value.isascii() and value.isdecimal()
            and str(int(value)) == value and 0 < int(value) < 1 << 64)


def unique_fields(items):
    result = dict(items)
    require(len(result) == len(items), "R47_ARCHIVE_DUPLICATE_JSON_MEMBER")
    return result


def document(raw, limit):
    require(type(raw) is bytes and 0 < len(raw) <= limit, "R47_ARCHIVE_DOCUMENT_WIDTH")
    def refuse_constant(_):
        raise ValueError("R47_ARCHIVE_NUMBER_ENCODING")
    value = json.loads(raw, object_pairs_hook=unique_fields, parse_constant=refuse_constant)
    require(type(value) is dict, "R47_ARCHIVE_DOCUMENT_SHAPE")
    return value


def terminal_scope(binding, terminal, streams):
    birth, ended = terminal["birth"], terminal["terminal"]
    require(type(birth["pid"]) is int and 0 < birth["pid"] < 1 << 32 and birth["pid"] == ended["pid"]
            and birth["pid"] == binding["supervisor_pid"] and birth["created"] == ended["created"]
            and birth["created"] == binding["supervisor_created"] and birth["exited"] == "0"
            and filetime(ended["created"]) and filetime(ended["exited"]) and int(ended["exited"]) > int(ended["created"])
            and terminal["same_original_handle"] is True and terminal["original_close_returned"] is True,
            "R47_ARCHIVE_TERMINAL_ORIGINAL")
    require(set(streams) == set(LANES), "R47_ARCHIVE_STREAM_SET")
    for lane in LANES:
        raw, ref = streams[lane], terminal[lane]
        require(type(raw) is bytes and len(raw) <= 1024 and terminal[lane + "_EOF"] is True
                and type(ref["bytes"]) is int and ref["bytes"] == len(raw) and ref["sha256"] == digest(raw),
                "R47_ARCHIVE_STREAM_ORIGINAL")
    return ended


def disposition(upstream, exit_code):
    require(type(exit_code) is int and 0 <= exit_code < 1 << 32, "R47_ARCHIVE_EXIT_CODE")
    route = upstream.get("state", upstream.get("disposition"))
    if route == "SUCCESS_RECEIPT_AND_ORIGINAL_STREAMS_BOUND" and exit_code == 0:
        return PASS
    if route == "REFUSED_BEFORE_SUPERVISION" and exit_code == 1 and upstream["witness_read_requested"] == 0:
        return REFUSAL
    require(route == UNKNOWN and exit_code != 0, "R47_ARCHIVE_DISPOSITION_SCOPE")
    return UNKNOWN


def assess(binding, routed, terminal_bytes, streams, summary_bytes, marker_bytes, expected_marker, observed):
    """The qualified caller supplies binding, routed archive and physical observations."""
    run, start, frequency = binding["attempt"], binding["start_qpc"], binding["frequency_hz"]
    require(hex_width(run,64) and ticks(start) and ticks(frequency), "R47_ARCHIVE_BOUND_ATTEMPT")
    terminal = document(terminal_bytes,16384)
    ended = terminal_scope(binding,terminal,streams)
    formal = routed.get("full_formal_acceptance", routed.get("formal_completion"))
    require(routed["original_terminal"] == ended and formal is False, "R47_ARCHIVE_UPSTREAM_ORIGINAL")
    possible = disposition(routed,terminal["exit_code"])
    summary = document(summary_bytes,65536)
    require(summary == {"attempt":run,"terminal_sha256":digest(terminal_bytes),"route":routed}, "R47_ARCHIVE_SUMMARY_BINDING")
    marker = document(marker_bytes,8192)
    require(set(marker) == {"attempt","summary_sha256","start_qpc","frequency_hz",
                            "after_raw_archive_qpc","after_summary_close_qpc"}, "R47_ARCHIVE_MARKER_SHAPE")
    require(marker["attempt"] == run and marker["summary_sha256"] == digest(summary_bytes), "R47_ARCHIVE_MARKER_BINDING")
    require(type(expected_marker["bytes"]) is int and expected_marker["bytes"] == len(marker_bytes)
            and expected_marker["sha256"] == digest(marker_bytes) and hex_width(expected_marker["identity"],48)
            and all(observed[key] == expected_marker[key] for key in ("identity","bytes","sha256"))
            and observed["eof"] is True and observed["close_returned"] is True, "R47_ARCHIVE_MARKER_ORIGINAL")
    require(marker["start_qpc"] == observed["start_qpc"] == start
            and marker["frequency_hz"] == observed["frequency_hz"] == frequency
            and all(ticks(record[key]) for record in (marker,observed) for key in ("start_qpc","frequency_hz")),
            "R47_ARCHIVE_SHARED_EPOCH")
    raw, summary_closed = (marker[key] for key in ("after_raw_archive_qpc","after_summary_close_qpc"))
    opened, closed = (observed[key] for key in ("independent_open_qpc","independent_close_qpc"))
    require(all(ticks(tick) for tick in (raw,summary_closed,opened,closed))
            and start <= raw <= summary_closed <= opened <= closed, "R47_ARCHIVE_OBSERVATION_ORDER")
    on_time = raw-start < 115*frequency and closed-start < 120*frequency
    return {"disposition":possible if on_time else UNKNOWN,"on_time":on_time,"original_terminal":ended,
            "tail_marker_close_upper_qpc":closed,"formal_acceptance":False}
