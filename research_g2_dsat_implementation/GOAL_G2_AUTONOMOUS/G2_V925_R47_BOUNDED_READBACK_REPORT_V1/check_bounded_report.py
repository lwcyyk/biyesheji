"""Measure the fixed-slot report and preserve a first short write in a local fixture."""

from hashlib import sha256
import json
from pathlib import Path
from types import SimpleNamespace


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
FIXTURES = HERE / "fixture"
REPORT = "archive.readback.actual.json"
UNKNOWN = "UNKNOWN_NO_RETRY"


def load(directory, name, expected, **settings):
    path = BASE / directory / name
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == expected, path
    env = {"__file__": str(path), "__name__": "_v925_frozen_support"}
    exec(compile(raw, str(path), "exec", dont_inherit=True), env)
    env.update(settings)
    return SimpleNamespace(**env), {"path": str(path), "bytes": len(raw), "sha256": expected}


class ShortReport:
    def __init__(self, stream):
        self.stream = stream

    def __enter__(self):
        self.stream.__enter__()
        return self

    def __exit__(self, *details):
        return self.stream.__exit__(*details)

    def write(self, raw):
        return self.stream.write(raw[:-1])


def read_report(path, physical, expected, expected_id):
    with path.open("rb", buffering=0) as stream:
        identity = physical.file_id(stream)
        assert identity == expected_id
        payload = stream.read(len(expected))
        assert payload == expected and stream.read(1) == b""
        assert physical.file_id(stream) == identity
    return {"identity": identity, "bytes": len(payload), "sha256": sha256(payload).hexdigest(),
            "eof": True, "read_close_qpc": physical.counter(), "requested_body_and_eof_bytes": len(expected) + 1}


def test_report(case_name, short, data, replay, physical, gate, writer_class):
    class CaseWriter(writer_class):
        def _open(self, path):
            stream = super()._open(path)
            return ShortReport(stream) if short and path.name == REPORT else stream

    case_root = FIXTURES / case_name
    created_writer = []

    def open_writer(directory):
        assert directory == case_root and not created_writer
        writer = CaseWriter(directory)
        created_writer.append(writer)
        return writer

    directory, binding, _, _, observed = replay.create_case(case_name, data, open_writer, physical, gate)
    assert observed["verdict"]["disposition"] == gate.PASS and observed["all_reader_handles_closed"]
    writer, = created_writer
    raw = replay.encode({"schema": "g2-v925-r47-fixed-slot-readback/1", "scope": "fresh_workspace_fixture",
                         "binding": binding, "archive": observed})
    close = None
    try:
        writer.write(REPORT, raw)
        close = physical.counter()
    except OSError as error:
        assert short and str(error) == "OUTER_ARCHIVE_SHORT_WRITE"
    billed = writer.entries[REPORT]
    assert billed["requested_bytes"] == len(raw)
    assert billed["write_returned_bytes"] == len(raw) - int(short)
    assert billed["state"] == (UNKNOWN if short else "CLOSED_WRITTEN")
    expected = raw[:-1] if short else raw
    report = read_report(directory / REPORT, physical, expected, writer.original_ids[REPORT])
    assert short == (close is None)
    due = binding["start_qpc"] + 120 * binding["frequency_hz"]
    on_time = (close is not None
               and observed["independent_close_qpc"] <= close <= report["read_close_qpc"] < due)
    return {"state": "FIXTURE_REPORT_CLOSED_AND_READ_BACK" if on_time else UNKNOWN,
            "case_root": str(directory), "shared_qpc_binding": binding, "hard_due_qpc": due,
            "archive_slots_closed_qpc": observed["independent_close_qpc"], "report_write_close_qpc": close,
            "report_charge": billed, "report_readback": report, "outer_slot_requests_bytes": writer.charged_bytes,
            "archive_and_report_read_request_bytes": observed["requested_body_and_eof_bytes"] + report["requested_body_and_eof_bytes"],
            "retry_count": 0, "formal_acceptance": False}


def main():
    v924 = "G2_V924_R47_PHYSICAL_ARCHIVE_ABI_FIX_V1"
    replay, replay_ref = load(v924, "check_physical_join.py",
                              "6305ab6d1fa7926aaaac66bc0cb2793eb9e6e47dcb3a08900065399572829ba8",
                              REPLAYS=FIXTURES)
    physical, physical_ref = load(v924, "archive_files.py", "7972f97ea1fdf63f84e2803fe66b602104a043899afe723db21eff2a414aba1f")
    gate, gate_ref = replay.definitions(replay.V922 / "same_attempt.py", "a0282c4b7ff6851027fc5f4e9d483acf4103787bdb92baa8338c0f229526b5fa")
    historical, historical_ref = replay.definitions(replay.V922 / "check_same_attempt.py", "c852740bb78202ba47ba4d3466d775de5461afa8d224c6c10ed26972baa95f44")
    retention, retention_ref = replay.definitions(replay.V920 / "retention.py", "0cc0bb9604271f4e44487dcd8312cdb8301b123e07af02664acdae1d768a6d75")
    archive, archive_ref = replay.definitions(replay.ARCHIVE / "archive_receipt_r884.py", "fa787e683fe553ef3c700ea3f06dd3b8fc097f5fa5eb60ab653b4a077b0428cf")
    router, router_ref = replay.definitions(replay.ARCHIVE / "terminal_archive_v884.py", "fca8be11653ffda12e24be9ba7c02d483640addb527dd921bfa2f83c463b749e")
    basis, data, _, _ = historical.fixture("V856", archive, router)
    slot_reserve_bytes = sum(retention.CAPS.values())
    selected = (*physical.SLOTS, REPORT)
    assert all(retention.CAPS[name] == size for name, size in physical.SLOTS.items())
    body_plus_EOF_upper = sum(retention.CAPS[name] + 1 for name in selected)

    FIXTURES.mkdir()
    writer_class = replay.make_writer(retention, physical)
    success = test_report("V856-complete-report", False, data, replay, physical, gate, writer_class)
    failed = test_report("V856-first-report-short-write", True, data, replay, physical, gate, writer_class)
    assert success["state"] == "FIXTURE_REPORT_CLOSED_AND_READ_BACK" and failed["state"] == UNKNOWN
    for case in (success, failed):
        assert case["archive_and_report_read_request_bytes"] <= body_plus_EOF_upper
        assert case["outer_slot_requests_bytes"] <= slot_reserve_bytes

    result = {"schema": "g2-v925-r47-bounded-archive-report-controls/1",
              "state": "BOUNDED_REPORT_CLOSE_AND_FIRST_SHORT_WRITE_CONTROL_PASS",
              "sources": [replay_ref, physical_ref, gate_ref, historical_ref, retention_ref, archive_ref, router_ref, basis],
              "cases": {"complete": success, "first_short_write": failed},
              "conditional_archive_and_report_body_plus_EOF_requests": body_plus_EOF_upper,
              "existing_outer_slot_reserve_bytes": slot_reserve_bytes,
              "audit_record_outside_measured_attempt": True, "hardware_or_call_deadline_enforced": False,
              "historical_clock_credited": False, "formal_R47_starts": 0, "new_role_starts": 0, "protected_writes": 0}
    with (HERE / "bounded_report_controls.actual.json").open("xb") as out:
        encoded = replay.encode(result)
        assert out.write(encoded) == len(encoded)
    print(json.dumps({"state": result["state"], "read_upper": body_plus_EOF_upper,
                      "cases": {name: item["state"] for name, item in result["cases"].items()},
                      "short_write": failed["report_charge"]}))


if __name__ == "__main__":
    main()
