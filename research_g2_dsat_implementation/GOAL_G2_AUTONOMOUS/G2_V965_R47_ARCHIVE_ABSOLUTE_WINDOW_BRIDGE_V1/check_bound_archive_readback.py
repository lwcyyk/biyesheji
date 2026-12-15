"""Compare the V953 fresh clock to an outer-clock archive using real files."""

import _winapi as win
from hashlib import sha256
import json
from pathlib import Path


here = Path(__file__).resolve().parent
root = here.parent


def read(path, digest):
    data = path.read_bytes()
    assert sha256(data).hexdigest() == digest, path
    return data


def definitions(path, digest):
    namespace = {"__name__": "_v965_component", "__file__": str(path)}
    exec(compile(read(path, digest), str(path), "exec"), namespace)
    return namespace


old_path = root / "G2_V953_R47_SIX_SLOT_SHARED_WAIT_INTEGRATION_V1" / "check_six_slot_wait.py"
v953 = definitions(old_path, "f3a0939454a53ca8e3f8a2c9bf9ef9cd6e4e54434f0317ed1581a0059e4ea5b5")
adapter_path = here / "bound_archive_readback.py"
adapter_digest = "9404f144d25c208369f962866054283632fb6b5a2d189d4bc9bcd5dde1c89690"
adapter = definitions(adapter_path, adapter_digest)["BoundArchiveReadback"]
load = v953["load"]
old, old_ref = load(root / "G2_V932_R47_OVERLAPPED_ARCHIVE_FILE_READBACK_V1" / "check_overlapped_readback.py",
                    "fa4e5e6ba1ecb86f84391704696f164b29c24424fc9956358c7d74f1347a564b", "_v965_overlapped")
physical, physical_ref = load(root / "G2_V924_R47_PHYSICAL_ARCHIVE_ABI_FIX_V1" / "archive_files.py",
                              "7972f97ea1fdf63f84e2803fe66b602104a043899afe723db21eff2a414aba1f", "_v965_physical")
meter, meter_ref = load(root / "G2_V952_R47_SHARED_WAIT_CALL_BUDGET_CONTROL_V1" / "bounded_wait_candidate.py",
                        "5bcacba27ba975ceb581f391ec2ec59795543ef301a4d530c4eccb63c698b03d", "_v965_budget")

source = root / "G2_V925_R47_BOUNDED_READBACK_REPORT_V1"
archive_path = source / "bounded_report_controls.actual.json"
archive_digest = "ada7f92c0abd1723b4b7176511416856ac9dc30de565d58437fa20c77a8ce4b6"
archived = json.loads(read(archive_path, archive_digest))["cases"]["complete"]
directory = Path(archived["case_root"])
assert directory == source / "fixture" / "V856-complete-report"
report_name = v953["REPORT_SLOT"]
report = archived["report_readback"]
stored = json.loads(read(directory / report_name, report["sha256"]))
catalogue = {**stored["archive"]["file_observations"], report_name: report}
slots = {name: {key: item[key] for key in ("identity", "bytes", "sha256")} for name, item in catalogue.items()}
assert set(slots) == {*physical.SLOTS, report_name}
assert all(item["bytes"] <= physical.SLOTS.get(name, 65536) for name, item in slots.items())
frequency = physical.query_counter("QueryPerformanceFrequency")
api = old.native(physical)


def budget(cap):
    return v953["Reservation"](cap, meter.observe_event)


def make_reader(leaf, expected, reservation):
    return old.ArchiveReader(directory / leaf, expected, physical, api, reservation.wait, frequency)


def with_window(factory, start, work, hard, name):
    return adapter(physical.counter, factory, old.exact_read, start, work, hard,
                   lambda value: old.save(here / name, value))


expired_start = physical.counter()
expired_due = expired_start + 1
assert expired_due <= physical.counter()
legacy_waits = budget(48)
legacy = old.read_six(lambda leaf, expected: make_reader(leaf, expected, legacy_waits), slots, physical, frequency)
assert legacy["state"] == old.PASS and legacy["start_qpc"] >= expired_due
expired = with_window(lambda leaf, expected: make_reader(leaf, expected, budget(0)),
                      expired_start, expired_due, expired_start + 5 * frequency, "expired_first.actual.json").run(slots, budget(0).wait)
assert expired["state"] == "UNKNOWN_NO_RETRY" and expired["open_attempts"] == 0 and not expired["original_retained"]

normal_waits = budget(48)
start = physical.counter()
normal = with_window(lambda leaf, expected: make_reader(leaf, expected, normal_waits), start,
                     start + 2 * frequency, start + 5 * frequency, "normal_unexpected_first.actual.json").run(slots, budget(8).wait)
assert normal["state"] == "PASS_BOUND_ARCHIVE_READBACK" and normal["open_attempts"] == 6
normal_requests = [row for file in normal["files"].values() for row in file["requests"]]
assert sum(row["requested"] for row in normal_requests) == 4759
assert all(item["eof"] and item["closed_qpc"] < normal["work_due_qpc"] for item in normal["files"].values())

work = budget(3)
tail = budget(8)


def meter_exhaustion(leaf, expected):
    reader = make_reader(leaf, expected, work)
    issue = reader.issue

    def issue_and_charge(offset, width, due):
        submitted = issue(offset, width, due)
        if submitted and offset == 0:
            assert reader.pending.submit_status == win.ERROR_IO_PENDING
            assert work.reserve("QueryPerformanceCounter")
            physical.counter()
        return submitted

    reader.issue = issue_and_charge
    return reader


start = physical.counter()
report_first = {report_name: slots[report_name], **{leaf: spec for leaf, spec in slots.items() if leaf != report_name}}
cutoff = with_window(meter_exhaustion, start, start + 2 * frequency, start + 5 * frequency,
                     "pending_first.actual.json").run(report_first, tail.wait)
assert cutoff["state"] == "UNKNOWN_NO_RETRY" and cutoff["open_attempts"] == 1 and not cutoff["original_retained"]
first = json.loads(read(Path(cutoff["first"]["path"]), cutoff["first"]["sha256"]))
assert first["state"] == "UNKNOWN_NO_RETRY" and first["pending_offset"] == 0 and len(first["requests"]) == 1
assert work.observations[-1]["reason"] == "R47_ARCHIVE_WAIT_CALL_BUDGET"
recovery = cutoff["tail"]
assert recovery["same_pending_operation"] and recovery["eof"] and recovery["closed_before_hard_due"]
assert [item["offset"] for item in recovery["requests"]] == [0, slots[report_name]["bytes"]]
assert recovery["requests"][0]["submitted_qpc"] == first["pending_submitted_qpc"]

receipt = {
    "schema": "g2-v965-r47-archive-outer-window-bridge/1", "state": "REAL_SIX_SLOT_OUTER_CLOCK_AND_STICKY_CUTOFF_PASS",
    "scope": "Ordinary workspace originals. This validates readback and original custody, not formal outer supervision.",
    "implementation": {"path": str(adapter_path), "sha256": adapter_digest},
    "dependencies": [old_ref, physical_ref, meter_ref], "frequency_hz": frequency,
    "expired_work_window": {"legacy": legacy, "bridge": expired},
    "normal": normal, "normal_pending_wait_calls": normal_waits.report(),
    "work_wait_exhausted": cutoff, "exhaustion_work_wait_calls": work.report(), "exhaustion_tail_wait_calls": tail.report(),
    "formal_R47_starts": 0, "formal_native_starts": 0, "formal_native_remaining": 1,
    "protected_writes": 0, "automatic_retries": 0,
}
old.save(here / "outer_window_bridge.actual.json", receipt)
print(json.dumps({"state": receipt["state"], "legacy_files_after_outer_deadline": len(legacy["file_observations"]),
                  "bridge_opens_after_outer_deadline": expired["open_attempts"], "normal_files": len(normal["files"]),
                  "same_pending_EOF": recovery["eof"], "first_cutoff": first["state"]}))
