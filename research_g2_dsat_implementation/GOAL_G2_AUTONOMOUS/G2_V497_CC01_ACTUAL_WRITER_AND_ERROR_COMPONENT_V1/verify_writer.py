"""Exercise frozen CC01 main error handling and Evidence.write with in-memory streams."""
import hashlib
import json
from pathlib import Path

SOURCE = Path(r"D:\毕业设计\auth-lifecycle\tests\test_job_membership_native_qualification.py")
SOURCE_SHA = "bdfcd8a6ff0a66536aa6640aa588ed638e3174939c2c91ed5667ce65da2d3d73"


def need(value, reason):
    if not value:
        raise AssertionError(reason)


def policy_with_early_approval(g):
    rows = []
    for index, (name, unit) in enumerate(zip(g["RESOURCE_NAMES"], g["RESOURCE_UNITS"]), 1):
        limit = {"P": {"io": 10000, "read_bytes": 33554432}} if index == 2 else {"placeholder": 1}
        rows.append({"resource_id": "R" + str(index), "original_name": name, "unit": unit,
                     "approval_status": "APPROVED", "approved_limit": limit})
    return json.dumps({"resources": rows, "approved": True, "execution_authorized": True,
                       "native_probe_authorized": True}, separators=(",", ":")).encode()


def main_failure(g, supplied, *, failure_at=None):
    real_runtime = g["runtime"]
    original_read = g.get("read_input")
    original_entered = g["entered_main"]
    calls = []
    sentinel = OSError("synthetic " + str(failure_at))

    def reader(name, *args):
        calls.append(name)
        g["INPUT"]["calls"] += 1
        if name == failure_at:
            raise sentinel
        raw = supplied[name]
        g["INPUT"]["bytes"] += len(raw)
        return raw

    def setup():
        real_runtime()
        g["read_input"] = reader

    g["runtime"] = setup
    try:
        try:
            g["main"](["--policy", "policy", "--approval", "approval", "--approval-sha256", "0" * 64])
        except BaseExceptionGroup as group:
            errors = group.exceptions
        else:
            raise AssertionError("MAIN_ACCEPTED")
        need(len(errors) == 2 and isinstance(errors[1], g["Refusal"]) and
             errors[1].args[0] == "CC01_INPUT_EVIDENCE", "MAIN_ERROR_GROUP")
        if failure_at is not None:
            need(errors[0] is sentinel, "ORIGINAL_EXCEPTION_CHANGED")
        else:
            need(isinstance(errors[0], g["Refusal"]) and errors[0].args[0] == "RESOURCE_LIMIT_NOT_APPROVED",
                 "EARLY_RESOURCE_ERROR")
        return {"original_type": type(errors[0]).__name__, "original_preserved": failure_at is None or errors[0] is sentinel,
                "reads": calls, "evidence": dict(errors[1].args[1])}
    finally:
        g["runtime"], g["read_input"], g["entered_main"] = real_runtime, original_read, original_entered


class FakeMeter:
    def __init__(self):
        self.calls = []

    def take(self, name, value):
        self.calls.append((name, value))


class FakeStream:
    def __init__(self, mode):
        self.mode = mode
        self.closed = False
        self.write_calls = 0
        self.saved = b""
        self.write_error = OSError("synthetic write failure")
        self.close_error = OSError("synthetic close failure")

    def write(self, body):
        self.write_calls += 1
        if self.mode == "write_error":
            raise self.write_error
        accepted = len(body) - 1 if self.mode == "partial" else len(body)
        self.saved += body[:accepted]
        return accepted

    def flush(self):
        return None

    def fileno(self):
        return 0

    def close(self):
        if self.mode == "close_error":
            raise self.close_error
        self.closed = True


def writer_control(g, mode):
    name = "SOURCE_AND_PLATFORM_LOCK.json"
    stream = FakeStream(mode)
    meter = FakeMeter()
    writer = g["Evidence"].__new__(g["Evidence"])
    writer.context = {"context": "synthetic"}
    writer.caps = {name: 4096}
    writer.records = {}
    writer.streams = {name: {"stream": stream, "close_attempted": False}}
    writer.meter = meter
    calls = []
    original_io = g["io"]
    fsync_error = OSError("synthetic fsync failure")

    def fake_io(operation, function, *args, **kwargs):
        calls.append(operation)
        if operation == "write.fsync":
            if mode == "fsync_error":
                raise fsync_error
            return None
        return function(*args, **kwargs)

    g["io"] = fake_io
    failure = None
    data = b'{"value":"sample"}'
    expected = g["canonical"]({"context": "synthetic", "value": "sample"})
    try:
        try:
            writer.write(name, data)
        except BaseException as error:
            failure = error
        need(meter.calls == [("payload", len(expected))] and stream.write_calls == 1,
             "WRITER_PAYLOAD_DEBIT")
        record = writer.records[name]
        need(record["requested"] == len(expected) and writer.streams[name]["close_attempted"],
             "WRITER_RECORD")
        if mode == "success":
            need(failure is None and record["protocol"] == "CONFIRMED" and record["returned"] == len(expected)
                 and stream.closed and stream.saved == expected, "WRITER_SUCCESS")
            try:
                writer.write(name, data)
            except g["Refusal"] as error:
                need(error.args[0] == "ARTIFACT_ONCE", "SECOND_WRITE_REASON")
            else:
                raise AssertionError("SECOND_WRITE_ACCEPTED")
            need(len(meter.calls) == 1 and stream.write_calls == 1, "SECOND_WRITE_DEBIT")
        elif mode == "partial":
            need(isinstance(failure, g["Refusal"]) and failure.args[0] == "PARTIAL_WRITE" and
                 record["returned"] == len(expected) - 1 and record["protocol"] == "UNKNOWN" and stream.closed,
                 "PARTIAL_WRITE_EVIDENCE")
        elif mode == "write_error":
            need(failure is stream.write_error and record["returned"] == "UNKNOWN" and
                 record["protocol"] == "UNKNOWN" and stream.closed, "WRITE_ERROR_EVIDENCE")
        elif mode == "fsync_error":
            need(failure is fsync_error and record["returned"] == len(expected) and
                 record["protocol"] == "UNKNOWN" and stream.closed, "FSYNC_ERROR_EVIDENCE")
        else:
            need(failure is stream.close_error and record["returned"] == len(expected) and
                 record["protocol"] == "UNKNOWN" and not stream.closed, "CLOSE_ERROR_EVIDENCE")
        return {"mode": mode, "record": dict(record), "meter_calls": list(meter.calls),
                "stream_write_calls": stream.write_calls, "closed": stream.closed, "io_sequence": calls}
    finally:
        g["io"] = original_io


def main():
    raw = SOURCE.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == SOURCE_SHA, "FROZEN_SOURCE_CHANGED")
    g = {"__name__": "_cc01_writer_component", "__file__": str(SOURCE)}
    exec(compile(raw, str(SOURCE), "exec"), g)
    g["runtime"]()
    results = {}
    for label, sample in (("A_shape", b'{"x":0}'), ("B_shape", b'{"y":1}')):
        row = main_failure(g, {"policy": sample, "approval": b"unused"})
        state = row["evidence"]
        need(row["reads"] == ["policy"] and state["policy_raw"] == "RAW_CAPTURED" and
             state["policy_observed_bytes"] == 7 and state["approval_raw"] == "UNREAD" and
             state["recovery"] == "EVIDENCE_INCOMPLETE" and not state["writer_received"], "SEVEN_BYTE_DESCRIPTOR")
        results[label] = row
    row = main_failure(g, {"policy": b"", "approval": b""}, failure_at="policy")
    need(row["original_preserved"] and row["evidence"]["policy_raw"] == "EVIDENCE_UNKNOWN" and
         row["evidence"]["policy_observed_bytes"] is None and row["evidence"]["recovery"] == "EVIDENCE_UNKNOWN",
         "POLICY_READ_UNKNOWN")
    results["policy_read_failure"] = row
    row = main_failure(g, {"policy": policy_with_early_approval(g), "approval": b""}, failure_at="approval")
    need(row["original_preserved"] and row["reads"] == ["policy", "approval"] and
         row["evidence"]["policy_raw"] == "RAW_CAPTURED" and row["evidence"]["approval_raw"] == "EVIDENCE_UNKNOWN" and
         row["evidence"]["approval_observed_bytes"] is None and row["evidence"]["recovery"] == "EVIDENCE_UNKNOWN",
         "APPROVAL_READ_UNKNOWN")
    results["approval_read_failure"] = row

    real_read = g["read_input"]
    g["read_input"] = lambda *_args, **_kwargs: b"x"
    try:
        try:
            g["pinned"]({"path": "synthetic", "bytes": 1, "sha256": hashlib.sha256(b"y").hexdigest()})
        except g["Refusal"] as error:
            need(error.args[0] == "SOURCE_LOCK_MISMATCH", "PIN_REFUSAL")
        else:
            raise AssertionError("BAD_PIN_ACCEPTED")
    finally:
        g["read_input"] = real_read
    results["actual_pinned_digest_mismatch"] = "SOURCE_LOCK_MISMATCH"

    results["writer"] = {mode: writer_control(g, mode)
                         for mode in ("success", "partial", "write_error", "fsync_error", "close_error")}
    return {"state": "PASS_CC01_MAIN_AND_WRITER_COMPONENTS", "source_sha256": SOURCE_SHA, "cases": results,
            "scope": "Frozen main, admit, pinned and Evidence.write with synthetic byte sources, a fake stream and a fake fsync. No real Writer, Native call, Job, credential, protected file write, or formal attempt.",
            "formal_starts": 0, "protected_writes": 0}


if __name__ == "__main__":
    print(json.dumps(main(), ensure_ascii=True, separators=(",", ":")))
