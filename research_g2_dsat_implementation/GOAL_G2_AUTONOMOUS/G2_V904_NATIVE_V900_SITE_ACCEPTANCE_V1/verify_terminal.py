"""Cross-check the frozen V900 terminal, raw streams, and public fixtures."""

import base64
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
SITE = HERE.parent / "G2_V898_NATIVE_FIXTURE_NESTED_CUSTODY_V1"
FIXTURE = SITE / "G2_NATIVE_FORMAL_ATTEMPT_999999"
SUCCESS = "PASS_PHYSICAL_FIXTURE_HANDOFF_AND_FORMAL_REFUSAL"


def ref(path, raw):
    return {"path": str(path), "bytes": len(raw), "sha256": sha256(raw).hexdigest()}


def pinned(path, digest):
    with path.open("rb", buffering=0) as stream:
        raw = stream.read(65537)
    assert len(raw) <= 65536 and sha256(raw).hexdigest() == digest
    return json.loads(raw), ref(path, raw)


def write(path, data):
    with path.open("xb") as stream:
        assert stream.write(data) == len(data)
    return ref(path, data)


def identity(value, width):
    return type(value) is str and len(value) == width and all(ch in "0123456789abcdef" for ch in value)


def main():
    package, frozen_ref = pinned(SITE / "package_v900.frozen.json",
                                "03487bc2d9ac71030d6e0a470d63cc8794eebc073ef4af99b67268fe84df3fcc")
    for key in ("scope", "role", "inputs", "wrapper", "site_command", "V895_intent", "V895_terminal", "ordinary_preflight"):
        row = package[key]
        path = Path(row["path"])
        with path.open("rb", buffering=0) as stream:
            assert ref(path, stream.read(row["bytes"] + 1)) == row, key
    assert package["expected_success"] == SUCCESS and package["diagnostic_max"] == 1
    intent, intent_ref = pinned(SITE / "handoff.intent.json",
                                "d519c9358ba4b3f36cc7c8cd4a7f0de5af3178e7f3daf36fda65a531a0eeddf9")
    actual, terminal_ref = pinned(SITE / "handoff.actual.json",
                                  "985d95f39da77b5e12c41a9107348e9e8176223eb5a805c3de69264881cbdb21")
    console = package["console"]
    expected_console = {"pid": console["pid"], "created": console["created"], "exited": "0"}
    assert intent["console"] == actual["console"] == expected_console
    assert intent["wrapper_sha"] == package["wrapper"]["sha256"]
    assert intent["role_source_sha256"] == package["role"]["sha256"]
    assert intent["state"] == "V900_NESTED_SCOPE_SINGLE_DIAGNOSTIC"
    assert actual["schema"] == "g2-v900-nested-scope-fixture-terminal/1"
    assert actual["state"] == SUCCESS and actual["issue"] is None
    assert actual["diagnostic_starts"] == intent["diagnostic_start_max"] == 1
    assert actual["formal_native_starts"] == intent["formal_native_starts"] == actual["automatic_retries"] == 0
    assert actual["formal_native_remaining"] == 1 and package["formal_dispatch_allowed"] is False

    original = actual["direct_original"]
    birth, terminal = original["birth"], original["terminal"]
    assert birth["pid"] == terminal["pid"] and birth["created"] == terminal["created"] and birth["exited"] == "0"
    assert int(terminal["exited"]) > int(terminal["created"]) > int(console["created"])
    assert original["exit_code"] == 0 and original["original_close_returned"] is True
    assert original["stdout_eof"] is original["stderr_eof"] is True
    stdout = base64.b64decode(original["stdout_base64"], validate=True)
    stderr = base64.b64decode(original["stderr_base64"], validate=True)
    assert not stderr and 0 < len(stdout) <= package["bounds"]["outer_lane_payload"]
    assert 8192 < original["stream_request_bytes"] <= 2 * package["bounds"]["outer_lane_read_requests"]
    child = actual["child_receipt"]
    assert json.loads(stdout) == child and child["state"] == SUCCESS
    assert child["child_original"]["pid"] == birth["pid"] and str(child["child_original"]["created"]) == birth["created"]
    assert child["child_original"]["exited"] == 0 and child["child_original"]["in_job"] is False
    assert child["child_original"]["image"] == r"C:\Program Files\Python314\python.exe"
    assert child["ordinary_fixture_processes"] == 1
    assert child["protected_production_writes"] == child["credential_reads"] == child["formal_native_starts"] == 0
    assert child["actual_unapproved_plan_refusal"] == "PRECOMMIT_PUBLISH_FORMAL_SCOPE"
    assert child["checks"]["formal_check_of_test_body"] == "POSITIVE_MANIFEST_INSTANCE"

    assert child["fixture_directory"] == child["guard"]["path"] == str(FIXTURE)
    parent_id = child["guard"]["identity"]
    assert identity(parent_id, 48) and identity(child["guard"]["descriptor_sha256"], 64)
    assert child["guard"]["ordinary_maximum"] == 0
    leaf_names = ("manifest.json", "execution_plan.json", "issuer_commit.json")
    rows = child["actual_fixture_documents"]
    assert tuple(row["leaf"] for row in rows) == leaf_names
    ids = {parent_id}
    checked = []
    for index, row in enumerate(rows):
        leaf = row["leaf"]
        expected = {"schema": "g2-public-file-handoff-fixture/1", "fixture_only": True, "leaf": leaf,
                    "payload": "PUBLIC" * (1800 if index < 2 else 400)}
        payload = (json.dumps(expected, ensure_ascii=True, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode("ascii")
        recorded = row["reference"]
        assert all(recorded[key] == value for key, value in ref(FIXTURE / leaf, payload).items())
        assert identity(recorded["identity"], 48) and recorded["identity"] not in ids
        assert recorded["identity"][:16] == parent_id[:16]
        assert row["lease_original_continuous"] is row["separate_receiver_original"] is True
        assert row["selected_meter"]["write_requests"] == len(payload)
        ids.add(recorded["identity"])
        checked.append({"leaf": leaf, "reference": recorded, "reconstructed_fixture_digest_matches": True})

    assert FIXTURE.is_dir()
    try:
        names = sorted(path.name for path in FIXTURE.iterdir())
    except PermissionError as error:
        assert error.winerror == 5
        ordinary_enum = {"state": "ACCESS_DENIED", "winerror": error.winerror}
    else:
        assert names == sorted(leaf_names)
        ordinary_enum = {"state": "NAMES_ONLY", "names": names}

    before, after = (child[k] for k in ("role_meter_before_last_output", "terminal_child_meter_before_report"))
    assert child["fixture_scope_entry_live_handles"] == child["fixture_scope_exit_live_handles"] == before["live_handles"] == 7
    assert after["live_handles"] == 0 and after["calls"] - before["calls"] == 7
    assert after["created_files"] == child["fixture_scope_created_files"] == 3 and after["created_directories"] == 1
    assert after["write_requests"] == sum(row["reference"]["bytes"] for row in rows) == 24317
    bound = package["bounds"]
    for key, cap in (("calls", "diagnostic_R2_work_calls"), ("read_requests", "diagnostic_R2_work_read_requests"),
                     ("tail_calls", "diagnostic_R2_tail_calls"), ("tail_read_requests", "diagnostic_R2_tail_read_requests"),
                     ("peak_handles", "diagnostic_R3_handles"), ("write_requests", "diagnostic_R6_write_requests")):
        assert 0 <= after[key] <= bound[cap]
    report = {"schema": "g2-v904-v900-site-terminal-verification/1", "state": "V900_DIAGNOSTIC_VERIFIED",
              "package": frozen_ref, "intent": intent_ref, "terminal": terminal_ref,
              "process": {"birth": birth, "terminal": terminal, "exit_code": 0, "original_close_returned": True},
              "streams": {"stdout": write(HERE / "fixture.stdout.raw", stdout),
                          "stderr": write(HERE / "fixture.stderr.raw", stderr), "both_eof": True},
              "document_checks": checked, "ordinary_independent_enumeration": ordinary_enum,
              "fixture_child_meter_before_report": after, "stream_request_bytes": original["stream_request_bytes"],
              "test_refusals": [child["actual_unapproved_plan_refusal"], child["checks"]["formal_check_of_test_body"]],
              "independent_physical_reopen_performed": False, "diagnostic_starts": 1, "diagnostic_remaining": 0,
              "formal_native_starts": 0, "formal_native_remaining": 1,
              "scope": "Physical fixture evidence plus unapproved-plan refusal. Terminal and deterministic payloads independently checked; ordinary physical reopen was not required for the frozen site fixture."}
    write(HERE / "verified_terminal.json", (json.dumps(report, indent=2, ensure_ascii=False) + "\n").encode())
    print(json.dumps({k: report[k] for k in ("state", "diagnostic_remaining", "formal_native_remaining", "ordinary_independent_enumeration")}))


if __name__ == "__main__":
    main()
