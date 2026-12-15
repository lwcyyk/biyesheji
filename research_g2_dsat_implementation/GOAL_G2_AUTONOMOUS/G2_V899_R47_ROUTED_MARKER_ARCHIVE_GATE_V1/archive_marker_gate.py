"""Qualify the final archive marker using an independent same-epoch readback."""


def require(ok, issue):
    if not ok:
        raise ValueError(issue)


def assess_marker(archive, close_clock, expected, observed):
    """The caller binds the writer and reader to the same clock and archive attempt."""
    start, rate = close_clock["start_qpc"], close_clock["frequency_hz"]
    require(type(start) is int and start > 0 and type(rate) is int and rate > 0
            and observed["start_qpc"] == start and observed["frequency_hz"] == rate,
            "R47_MARKER_EPOCH")
    require(all(observed[key] == expected[key] for key in ("identity", "sha256", "bytes"))
            and observed["eof"] is True and observed["close_returned"] is True,
            "R47_MARKER_ORIGINAL")
    opened, closed = observed["independent_open_qpc"], observed["independent_close_qpc"]
    raw, summary_close = close_clock["after_raw_archive_qpc"], close_clock["after_summary_close_qpc"]
    require(all(type(tick) is int for tick in (raw, summary_close, opened, closed))
            and start <= raw <= summary_close <= opened <= closed, "R47_MARKER_ORDER")
    upstream = archive.get("state") or archive.get("disposition")
    require(upstream in ("SUCCESS_RECEIPT_AND_ORIGINAL_STREAMS_BOUND", "UNKNOWN_NO_RETRY"),
            "R47_MARKER_ARCHIVE_STATE")
    collected = raw - start < 115 * rate
    complete = closed - start < 120 * rate
    return {"disposition": "OBSERVED_ARCHIVE_AND_MARKER_CLOSE_BEFORE_DUE" if (
                upstream == "SUCCESS_RECEIPT_AND_ORIGINAL_STREAMS_BOUND" and collected and complete)
                else "UNKNOWN_NO_RETRY",
            "archive_upstream": upstream, "raw_archive_before_collection_due": collected,
            "marker_read_close_before_hard_due": complete,
            "marker_writer_release_qpc_upper": opened, "marker_read_close_qpc_upper": closed}
