"""Verify existing R47 archive references and quantify retained sample bytes."""

from hashlib import sha256
import json
import os
from pathlib import Path


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
ANCHORS = {
    "V851": "128dff37ef9cf9d40bf9e13c9873d6866d41ff2f2a32d7880a70cdc896cc8253",
    "V856": "f1bcc73018480f336354e357c0098dea2d8c8e69da1b74c934a51c8eb99f5e0a",
    "V857": "286f08f94c79b27fecd1e0129e33c42fae067ba760c3b9df4c9b75e3c59ff671",
    "V899": "b5440dbe2fe9e3507ca6dfe933f3611735db98a07ce1283f1d6ebfb8d9a69bb7",
}
ROUTES = {
    "V851": ("intent", "original_terminal", "raw_stdout", "raw_stderr", "after_close_tail", "routing",
             "REFUSED_BEFORE_SUPERVISION", 1, None),
    "V856": ("intent", "original_supervisor_terminal", "stdout", "stderr", "archive_tail", "receipt",
             "SUCCESS_RECEIPT_AND_ORIGINAL_STREAMS_BOUND", 0, "supervisor_witness"),
    "V857": ("startup_intent", "supervisor_terminal", "stdout", "stderr", "archive_tail", "receipt",
             "UNKNOWN_NO_RETRY", 1, "physical_witness"),
}


def pin(path, expected_sha, expected_bytes=None):
    assert path.resolve(strict=True).is_relative_to(BASE), path
    assert expected_bytes is None or 0 <= expected_bytes < 1048576
    with path.open("rb", buffering=0) as stream:
        before = os.fstat(stream.fileno())
        assert before.st_size < 1048576
        assert expected_bytes is None or before.st_size == expected_bytes
        raw = stream.read(before.st_size + 1)
        after = os.fstat(stream.fileno())
    assert (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) == (
        after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns)
    assert before.st_ino and len(raw) == before.st_size and sha256(raw).hexdigest() == expected_sha
    return raw, (str(before.st_dev), str(before.st_ino))


def checked(row):
    return pin(Path(row["path"]), row["sha256"], row["bytes"])


def retained_bytes(rows, verified, keys):
    distinct = {}
    for name in keys:
        key = verified[name][1]
        size = rows[name]["bytes"]
        assert distinct.setdefault(key, size) == size
    return {"distinct_physical_files": len(distinct), "logical_bytes": sum(distinct.values())}


def audit(revision, acceptance):
    i, t, out, err, tail, inner, expected, exit_code, witness = ROUTES[revision]
    evidence = acceptance["evidence"]
    raw = {name: checked(row) for name, row in evidence.items()}
    terminal, summary, after_close = (json.loads(raw[name][0]) for name in (t, "archive_summary", tail))
    assert terminal["intent"] == evidence[i] and summary["terminal"] == evidence[t]
    assert after_close["archive_summary"] == evidence["archive_summary"]
    assert terminal["stdout"] == evidence[out] and terminal["stderr"] == evidence[err]
    assert terminal["stdout_EOF"] is terminal["stderr_EOF"] is True
    assert terminal["same_original_handle"] is terminal["original_close_returned"] is True
    assert terminal["exit_code"] == exit_code
    assert terminal["birth"]["pid"] == terminal["terminal"]["pid"]
    assert terminal["birth"]["created"] == terminal["terminal"]["created"]
    assert int(terminal["terminal"]["exited"]) > int(terminal["terminal"]["created"])
    receipt = summary[inner]
    assert receipt.get("disposition", receipt.get("state")) == expected
    assert receipt["original_terminal"] == terminal["terminal"] and not receipt.get("full_formal_acceptance")
    assert not raw[err][0] and acceptance["formal_28_54"] == "NOT_RUN"

    start = int(after_close["start_qpc"])
    frequency = int(after_close["frequency_hz"])
    closed = int(after_close["after_archive_close_qpc"])
    if revision == "V851":
        clock = summary["raw_clock"]
        archive = int(clock["after_raw_archive_qpc"])
        assert int(clock["start_qpc"]) == start and int(clock["frequency_hz"]) == frequency
        refusal = json.loads(raw[out][0])
        assert refusal == receipt["output_receipt"] and refusal["pid"] == terminal["terminal"]["pid"]
        assert refusal["issue"] == receipt["issue"] == "RESOURCE_LIMIT_NOT_APPROVED"
        assert receipt["witness_read_requested"] == 0 and summary["G2_role_starts"] == 0
        assert start <= archive <= closed < int(after_close["deadline_qpc"])
        selected = {"preflight_issue": receipt["issue"], "witness_read_requested": 0}
    else:
        archive = int(summary["raw_archive_qpc"])
        assert int(summary["start_qpc"]) == start and int(summary["frequency_hz"]) == frequency
        assert after_close["tail_marker_own_close_included"] is False
        size = len(raw[witness][0])
        if revision == "V856":
            assert raw[out][0] == b"" and receipt["witness_bytes"] == size
            assert receipt["witness_requested"] == size + 1
            selected = {"witness_retained": size, "witness_read_requested": size + 1}
        else:
            fault = acceptance["R7_short_write"]
            assert receipt["retained_bytes"] == fault["retained_witness_bytes"] == size
            assert receipt["witness_read_requested"] == size + 1
            assert size - fault["confirmation_prefix_bytes"] == receipt["retained_unconfirmed_suffix_bytes"] == 512
            assert len(raw[out][0]) == fault["fallback_stdout_bytes"]
            selected = {"witness_retained": size, "witness_read_requested": size + 1,
                        "confirmed_prefix": fault["confirmation_prefix_bytes"], "unconfirmed_suffix": 512}
    assert frequency == 10000000 and start <= archive <= closed
    sidecars = (i, t, out, err, "archive_summary", tail)
    return {"upstream_disposition": expected, "exit_code": exit_code, "dual_eof": True,
            "original_closed": True, "start_qpc": start, "frequency_hz": frequency,
            "to_archived_raw_ns": (archive - start) * 100,
            "to_summary_close_observation_ns": (closed - start) * 100,
            "historical_tail_marker_read_close_verified": False,
            "archive_sidecars": retained_bytes(evidence, raw, sidecars),
            "all_named_retained_evidence": retained_bytes(evidence, raw, evidence),
            "selected": selected}


def main():
    refs, source = {}, {}
    for revision, checksum in ANCHORS.items():
        path = BASE / f"G2_{revision}_PARTIAL_ACCEPTANCE_V1.json"
        raw, _ = pin(path, checksum)
        source[revision] = json.loads(raw)
        refs[revision] = {"path": str(path), "bytes": len(raw), "sha256": checksum}
    observations = {revision: audit(revision, source[revision]) for revision in ROUTES}
    archive = source["V899"]["r47"]
    replay_raw, _ = checked(archive["actual"])
    replay = json.loads(replay_raw)
    assert replay["state"] == "PASS_R47_ROUTED_ARCHIVE_AND_MARKER_GATE" and replay["formal_R47_starts"] == 0
    for lane in ("stdout", "stderr"):
        checked(archive["writer"][lane])
    for name, case in replay["cases"].items():
        assert name in ("V856", "V857") and case["clock"]["start_qpc"] != observations[name]["start_qpc"]
        assert case["classification"]["archive_upstream"] == observations[name]["upstream_disposition"]
        assert case["inspect"]["close_returned"] is True and case["classification"]["marker_read_close_before_hard_due"] is True
        for field in ("marker", "summary"):
            checked(archive["per_case"][name][field])
        observations[name]["separate_replay_marker_close_verified"] = True
        observations[name]["separate_replay_start_qpc"] = case["clock"]["start_qpc"]
    assert replay["cases"]["V857"]["classification"]["disposition"] == "UNKNOWN_NO_RETRY"
    observations["V851"]["separate_replay_marker_close_verified"] = False
    result = {"schema": "g2-v907-r47-archived-evidence-reconciliation/1",
              "state": "THREE_ARCHIVED_ROUTES_VERIFIED_WITH_DISTINCT_EPOCHS",
              "basis": refs, "original_cases": observations,
              "formal_R7_upper_bytes": None, "formal_R47_starts": 0, "new_role_starts": 0,
              "scope": "Existing workspace records only. Distinct physical files are counted within each case, and replay clocks do not prove the earlier marker closure."}
    with (HERE / "archive_evidence.actual.json").open("x", encoding="utf-8", newline="\n") as output:
        json.dump(result, output, ensure_ascii=False, indent=2)
        output.write("\n")
    print(json.dumps({key: (item["upstream_disposition"], item["archive_sidecars"]["logical_bytes"],
                            item["all_named_retained_evidence"]["logical_bytes"]) for key, item in observations.items()}))


if __name__ == "__main__":
    main()
