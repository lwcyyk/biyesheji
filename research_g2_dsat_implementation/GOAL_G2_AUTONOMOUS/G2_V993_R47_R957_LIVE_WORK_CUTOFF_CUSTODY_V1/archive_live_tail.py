"""Archive and independently read the model's actual tail marker in its outer window."""

import json
import os
from hashlib import sha256
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def load(path, expected):
    with path.open("rb", buffering=0) as stream:
        raw = stream.read(65537)
    if len(raw) > 65536 or sha256(raw).hexdigest() != expected:
        raise ValueError("V979_PINNED_INPUT")
    ns = {"__name__": "_v979_" + path.stem, "__file__": str(path)}
    exec(compile(raw, str(path), "exec"), ns)
    return ns


def write(path, raw):
    with path.open("xb", buffering=0) as stream:
        if stream.write(raw) != len(raw):
            raise ValueError("V979_RECORD_SHORT_WRITE")
        os.fsync(stream.fileno())


def write_marker(directory, marker, route, raw_done, summary_closed, start, rate):
    inherited = load(ROOT / "G2_V953_R47_SIX_SLOT_SHARED_WAIT_INTEGRATION_V1" / "check_six_slot_wait.py",
                     "f3a0939454a53ca8e3f8a2c9bf9ef9cd6e4e54434f0317ed1581a0059e4ea5b5")
    from_pinned = inherited["load"]
    reader_module, _ = from_pinned(ROOT / "G2_V932_R47_OVERLAPPED_ARCHIVE_FILE_READBACK_V1" / "check_overlapped_readback.py",
                       "fa4e5e6ba1ecb86f84391704696f164b29c24424fc9956358c7d74f1347a564b", "_v979_reader")
    physical, _ = from_pinned(ROOT / "G2_V924_R47_PHYSICAL_ARCHIVE_ABI_FIX_V1" / "archive_files.py",
                       "7972f97ea1fdf63f84e2803fe66b602104a043899afe723db21eff2a414aba1f", "_v979_physical")
    wait_module, _ = from_pinned(ROOT / "G2_V952_R47_SHARED_WAIT_CALL_BUDGET_CONTROL_V1" / "bounded_wait_candidate.py",
                       "5bcacba27ba975ceb581f391ec2ec59795543ef301a4d530c4eccb63c698b03d", "_v979_wait")
    bound = load(ROOT / "G2_V965_R47_ARCHIVE_ABSOLUTE_WINDOW_BRIDGE_V1" / "bound_archive_readback.py",
                 "9404f144d25c208369f962866054283632fb6b5a2d189d4bc9bcd5dde1c89690")["BoundArchiveReadback"]
    gate = load(ROOT / "G2_V899_R47_ROUTED_MARKER_ARCHIVE_GATE_V1" / "archive_marker_gate.py",
                "f8c5f84b47990f258cc5ea21799bb1f06f83c80e0b8879d3a4fa2d6cb54becbc")["assess_marker"]

    lease, work_due, hard_due = 8192, start + 115 * rate, start + 120 * rate
    name = physical.MARKER
    path = directory / name
    raw = (json.dumps(marker, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    if not (len(raw) <= lease and summary_closed < work_due and int(marker["start_qpc"]) == start
            and marker["frequency_hz"] == rate and rate == physical.query_counter("QueryPerformanceFrequency")):
        raise ValueError("V979_MARKER_WINDOW_OR_WIDTH")
    if physical.counter() >= work_due:
        raise ValueError("V979_MARKER_WORK_CUTOFF_BEFORE_WRITE")
    with path.open("xb", buffering=0) as writer:
        if writer.write(raw) != len(raw):
            raise ValueError("V979_MARKER_SHORT_WRITE")
        os.fsync(writer.fileno())
        original = {"bytes": len(raw), "sha256": sha256(raw).hexdigest(), "identity": physical.file_id(writer)}
    writer_closed = physical.counter()

    api = reader_module.native(physical)
    work = inherited["Reservation"](12, wait_module.observe_event)
    tail = inherited["Reservation"](8, wait_module.observe_event)
    opens = []

    def exact_reader(leaf, expected):
        original_reader = reader_module.ArchiveReader(directory / leaf, expected, physical, api, work.wait, rate)
        opens.append(physical.counter())
        return original_reader

    bridge = bound(physical.counter, exact_reader, reader_module.exact_read, start, work_due, hard_due,
                   lambda value: reader_module.save(directory / "marker_readback_first_cutoff.actual.json", value))
    res = bridge.run({name: original}, tail.wait)
    if res["state"] != "PASS_BOUND_ARCHIVE_READBACK":
        reader_module.save(directory / "live_tail_readback.actual.json",
                           {"state": "UNKNOWN_NO_RETRY", "original_write_closed": writer_closed, "readback": res})
        if bridge.original is not None:
            from threading import Event
            Event().wait()
        raise ValueError("V979_MARKER_READBACK")

    observed = dict(res["files"][name], start_qpc=start, frequency_hz=rate,
                    independent_open_qpc=opens[0], independent_close_qpc=res["files"][name]["closed_qpc"], close_returned=True)
    if not summary_closed <= writer_closed <= opens[0] <= observed["independent_close_qpc"] < work_due:
        raise ValueError("V979_MARKER_CLOSURE_ORDER")
    close_clock = {"start_qpc": start, "frequency_hz": rate, "after_raw_archive_qpc": raw_done,
                   "after_summary_close_qpc": summary_closed}
    qualified = gate(route, close_clock, original, observed)
    before = route.get("state", route.get("disposition"))
    expected = "OBSERVED_ARCHIVE_AND_MARKER_CLOSE_BEFORE_DUE" if before == "SUCCESS_RECEIPT_AND_ORIGINAL_STREAMS_BOUND" else "UNKNOWN_NO_RETRY"
    if qualified["disposition"] != expected or not qualified["marker_read_close_before_hard_due"]:
        raise ValueError("V979_MARKER_ROUTE_DISPOSITION")
    return reader_module.save(directory / "live_tail_readback.actual.json", {
        "schema": "g2-v979-r47-current-model-original-tail/1", "state": "LIVE_CURRENT_MODEL_MARKER_ORIGINAL_READBACK_PASS",
        "body": {"path": str(path), **original}, "writer_close_qpc": writer_closed,
        "reader": observed, "clock": close_clock, "work_due_qpc": work_due, "hard_due_qpc": hard_due,
        "marker_verdict": qualified, "work_wait_calls": work.report(), "tail_wait_calls": tail.report(),
        "same_original_marker": True, "formal_R47_starts": 0, "formal_native_starts": 0,
        "scope": "Marker original and final independent read closure. The readback report's own persistence follows the marker close."
    })
