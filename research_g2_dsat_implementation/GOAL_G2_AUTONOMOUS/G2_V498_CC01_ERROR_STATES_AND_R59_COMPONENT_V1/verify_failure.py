"""Inspect frozen main error evidence using synthetic raw inputs and writer states."""
import hashlib
import json
from pathlib import Path

SOURCE = Path(r"D:\毕业设计\auth-lifecycle\tests\test_job_membership_native_qualification.py")
SOURCE_SHA = "bdfcd8a6ff0a66536aa6640aa588ed638e3174939c2c91ed5667ce65da2d3d73"


def need(value, reason):
    if not value:
        raise AssertionError(reason)


def fake_read_main(g, policy_raw, approval_raw, expected):
    original_runtime = g["runtime"]
    original_read = g["read_input"]
    reads = []

    def fake_read(name, *args):
        reads.append(name)
        raw = policy_raw if name == "policy" else approval_raw
        g["INPUT"]["calls"] += 1
        g["INPUT"]["bytes"] += len(raw)
        return raw

    def setup():
        original_runtime()
        g["read_input"] = fake_read

    g["runtime"] = setup
    try:
        try:
            g["main"](["--policy", "policy", "--approval", "approval", "--approval-sha256", "0" * 64])
        except BaseExceptionGroup as group:
            errors = group.exceptions
        else:
            raise AssertionError("MAIN_ACCEPTED")
        need(len(errors) == 2 and isinstance(errors[0], g["Refusal"]) and errors[0].args[0] == expected and
             isinstance(errors[1], g["Refusal"]) and errors[1].args[0] == "CC01_INPUT_EVIDENCE",
             "ERROR_GROUP")
        return {"refusal": expected, "reads": reads, "evidence": dict(errors[1].args[1])}
    finally:
        g["runtime"], g["read_input"] = original_runtime, original_read


class FakeWriter:
    def __init__(self, protocol, close_fails):
        self.records = {"SOURCE_AND_PLATFORM_LOCK.json": {"protocol": protocol}}
        self.streams = {"SOURCE_AND_PLATFORM_LOCK.json": {"close_attempted": False}}
        self.close_fails = close_fails
        self.close_count = 0
        self.close_error = OSError("synthetic close")

    def close_stream(self, name):
        self.close_count += 1
        self.streams[name]["close_attempted"] = True
        if self.close_fails:
            raise self.close_error


def writer_phase_main(g, *, received, protocol, close_fails):
    original_runtime = g["runtime"]
    original_entered = g["entered_main"]
    sentinel = OSError("synthetic writer phase")
    writer = FakeWriter(protocol, close_fails)

    def enter(_argv):
        g["WRITE"] = writer
        g["INPUT"]["cc01_input_state"]["writer_received"] = received
        raise sentinel

    def setup():
        original_runtime()
        g["entered_main"] = enter

    g["runtime"] = setup
    try:
        try:
            g["main"]([])
        except BaseExceptionGroup as group:
            errors = group.exceptions
        else:
            raise AssertionError("MAIN_ACCEPTED")
        need(errors[0] is sentinel and writer.close_count == 1, "ORIGINAL_OR_CLOSE_COUNT")
        if protocol == "CONFIRMED":
            need(len(errors) == 1, "CONFIRMED_WRITER_DESCRIPTOR")
            return {"original_preserved": True, "extra_descriptor": False, "close_count": writer.close_count}
        need(isinstance(errors[1], g["Refusal"]) and errors[1].args[0] == "CC01_INPUT_EVIDENCE",
             "WRITER_DESCRIPTOR")
        state = dict(errors[1].args[1])
        expected_recovery = "EVIDENCE_UNKNOWN" if received else "EVIDENCE_INCOMPLETE"
        need(state["stage"] == "WRITER_PHASE_ERROR" and state["recovery"] == expected_recovery,
             "WRITER_STATE")
        if close_fails:
            need(len(errors) == 3 and errors[2] is writer.close_error, "CLOSE_ERROR_LOST")
        else:
            need(len(errors) == 2, "UNEXPECTED_ERROR")
        return {"original_preserved": True, "extra_descriptor": True, "evidence": state,
                "close_count": writer.close_count, "close_error_preserved": not close_fails or errors[2] is writer.close_error}
    finally:
        g["runtime"], g["entered_main"] = original_runtime, original_entered


def main():
    raw = SOURCE.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == SOURCE_SHA, "FROZEN_SOURCE_CHANGED")
    g = {"__name__": "_cc01_error_component", "__file__": str(SOURCE)}
    exec(compile(raw, str(SOURCE), "exec"), g)
    g["runtime"]()
    cases = {}
    rows = [{"resource_id": "R" + str(index), "original_name": name, "unit": unit,
             "approval_status": "APPROVED", "approved_limit": None}
            for index, (name, unit) in enumerate(zip(g["RESOURCE_NAMES"], g["RESOURCE_UNITS"]), 1)]
    policy = json.dumps({"resources": rows}, separators=(",", ":")).encode()
    row = fake_read_main(g, policy, b"unused", "RESOURCE_LIMIT_NOT_APPROVED")
    need(row["reads"] == ["policy"] and row["evidence"]["approval_raw"] == "UNREAD" and
         row["evidence"]["policy_observed_bytes"] == len(policy), "EIGHT_NULL_ORDER")
    cases["eight_null_resources"] = row

    oversized = b" " * 1048576
    row = fake_read_main(g, oversized, b"a" * 210, "CC01_INPUT_DOMAIN_EXCEEDED")
    need(row["reads"] == ["policy"] and row["evidence"]["policy_observed_bytes"] == 1048576 and
         row["evidence"]["approval_raw"] == "UNREAD", "R59_OVERSIZE_ORDER")
    cases["r59_policy_1048576_approval_210"] = row

    cases["writer_prefix_unknown"] = writer_phase_main(g, received=True, protocol="UNKNOWN", close_fails=False)
    cases["writer_before_receipt"] = writer_phase_main(g, received=False, protocol="UNKNOWN", close_fails=False)
    cases["writer_close_error"] = writer_phase_main(g, received=True, protocol="UNKNOWN", close_fails=True)
    cases["writer_confirmed_prefix"] = writer_phase_main(g, received=True, protocol="CONFIRMED", close_fails=False)
    return {"state": "PASS_CC01_EARLY_AND_WRITER_ERROR_COMPONENTS", "source_sha256": SOURCE_SHA, "cases": cases,
            "scope": "Actual frozen main/admit with synthetic byte reads and injected in-memory writer states. No Native, Job, real Writer, protected write or formal attempt.",
            "formal_starts": 0, "protected_writes": 0}


if __name__ == "__main__":
    print(json.dumps(main(), ensure_ascii=True, separators=(",", ":")))
