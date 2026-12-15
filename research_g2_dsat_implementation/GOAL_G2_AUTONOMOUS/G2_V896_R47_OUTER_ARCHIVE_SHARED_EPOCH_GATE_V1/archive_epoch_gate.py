"""Compare independent R47 archive observations to the one admitted QPC epoch."""


def require(ok, issue):
    if not ok:
        raise ValueError(issue)


def ticks(value):
    require(type(value) is str and 0 < len(value) <= 19 and value.isascii() and value.isdecimal()
            and value[0] != "0" and int(value) < 2**63, "R47_ARCHIVE_EPOCH_TICK")
    return int(value)


def assess_archive_epoch(archive, terminal, *, intent_clock, summary_clock, close_clock):
    """Bound timing from the observer's QPC samples and preserve the archive disposition.

    The caller authenticates the QPC epoch and the causal order of the raw-archive
    and final-close observations. This function cannot infer a syscall's exact return
    time, or the close of the separate marker attesting the measured archive close.
    """
    require(type(intent_clock) is dict and set(intent_clock) == {"start_qpc", "frequency_hz"}
            and type(summary_clock) is dict and set(summary_clock) == {"start_qpc", "frequency_hz", "raw_archive_qpc"}
            and type(close_clock) is dict and set(close_clock) == {"start_qpc", "frequency_hz", "after_archive_close_qpc"},
            "R47_ARCHIVE_EPOCH_SHAPE")
    start = ticks(intent_clock["start_qpc"])
    hz = intent_clock["frequency_hz"]
    require(type(hz) is int and 0 < hz < 2**63 and all(
        clock["start_qpc"] == intent_clock["start_qpc"] and type(clock["frequency_hz"]) is int
        and clock["frequency_hz"] == hz for clock in (summary_clock, close_clock)), "R47_ARCHIVE_EPOCH_MISMATCH")
    raw = ticks(summary_clock["raw_archive_qpc"])
    closed = ticks(close_clock["after_archive_close_qpc"])
    require(start <= raw <= closed, "R47_ARCHIVE_EPOCH_ORDER")
    require(terminal["same_original_handle"] is True and terminal["original_close_returned"] is True
            and terminal["stdout_EOF"] is True and terminal["stderr_EOF"] is True
            and archive["original_terminal"] == terminal["terminal"], "R47_ARCHIVE_EPOCH_ORIGINALS")
    upstream = archive.get("state") or archive.get("disposition")
    require(upstream in ("SUCCESS_RECEIPT_AND_ORIGINAL_STREAMS_BOUND", "UNKNOWN_NO_RETRY", "REFUSED_BEFORE_SUPERVISION"),
            "R47_ARCHIVE_EPOCH_INPUT_DISPOSITION")
    work_closed = raw - start < 90 * hz
    raw_by_collection = raw - start < 115 * hz
    archived_by_hard = closed - start < 120 * hz
    disposition = "OBSERVED_ARCHIVE_CONTENT_AND_DEADLINE_GATE_PASS" if (
        upstream == "SUCCESS_RECEIPT_AND_ORIGINAL_STREAMS_BOUND" and raw_by_collection and archived_by_hard) else "UNKNOWN_NO_RETRY"
    return {"disposition": disposition, "source_archive_disposition": upstream,
            "supervisor_original_terminal_by_work_due": "BOUNDED_BEFORE_WORK_DUE" if work_closed else "UNKNOWN",
            "raw_archive_before_read_due": raw_by_collection, "measured_archive_close_before_hard_due": archived_by_hard,
            "raw_archive_qpc_upper": str(raw), "after_archive_close_qpc_upper": str(closed),
            "tail_marker_own_close_observed": False, "formal_completion": False}
