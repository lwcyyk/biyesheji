"""Isolated in-memory V427 checks, with no project entry point or Windows Job."""
import ast
import base64
import binascii
import ctypes
import datetime
import hashlib
import importlib
import json
import os
import sys
import threading
import time
import traceback
import types
import zlib
from pathlib import Path, PureWindowsPath

ROOT = Path(__file__).resolve().parent
SLOT = ROOT / "model_controls.slot.json"
OUTPUT = ROOT / "model_controls.actual.json"
SOURCE = json.loads((ROOT / "stage.json").read_bytes())
DRIVER = ROOT / "test_dsat_runner_poison_classification.py"
SUPERVISOR = ROOT / "run_dsat_poison28_supervisor_r427.py"
MAX_EVENTS = 256
MAX_MODEL_SEAL_BYTES = 8 * 12288

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def pinned(path, digest):
    raw = path.read_bytes()
    assert sha(raw) == digest, path
    return raw

def seal(path, value):
    data = (json.dumps(value, indent=2, ensure_ascii=True) + "\n").encode()
    with path.open("xb", buffering=0) as stream:
        assert stream.write(data) == len(data)
        os.fsync(stream.fileno())

def t20():
    raw = pinned(DRIVER, SOURCE["driver"]["sha256"])
    namespace = dict(globals(), __name__="r427_fixture", __file__=str(DRIVER))
    exec(compile(raw, str(DRIVER), "exec"), namespace)
    manifest = json.loads(pinned(Path(namespace["MANIFEST_FILE"]), namespace["MANIFEST_SHA256"]))
    prefix = pinned(Path(namespace["PREFIX_FILE"]), namespace["PREFIX_SHA256"])
    original_manifest = json.loads(pinned(Path(namespace["ORIGINAL_MANIFEST"]),
        "42f922a615ce0f651cb178f496682f8ed53fa3e6fe87712194e81c6c8c173d1c"))
    inputs = {"manifest": manifest, "prefix": prefix, "original_manifest": original_manifest,
              "sut_source": pinned(Path(namespace["SUT_FILE"]), namespace["SUT_SHA256"]),
              "input_pins": {str(DRIVER): sha(raw)}}
    target = namespace["load_frozen_target"](inputs)

    class ScopedAudit(namespace["FaultSchedule"]):
        def check(self):
            super().check()
            assert len(self.events) < MAX_EVENTS

    audit = ScopedAudit()
    audit.deadline = time.perf_counter() + 5
    receipts = {}
    evidence_bytes = 0
    def model_seal(_inputs, charged_audit, leaf, value):
        nonlocal evidence_bytes
        assert charged_audit.phase == "T20_WITNESS"
        assert leaf in namespace["T20_LEAVES"] and leaf not in receipts
        wire = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                          allow_nan=False).encode() + b"\n"
        assert len(wire) <= namespace["T20_RECORD_CAP"]
        evidence_bytes += len(wire)
        assert evidence_bytes <= MAX_MODEL_SEAL_BYTES
        receipts[leaf] = {"bytes": len(wire), "sha256": sha(wire), "record": json.loads(wire)}
        return sha(wire)
    namespace["emit_owned_evidence"] = model_seal
    suite = namespace["PoisonClassification28"](target, audit, inputs)
    report = {"state": "UNKNOWN_NO_RETRY", "receipt_mode": "IN_MEMORY_SERIALIZATION",
              "records": receipts, "fixture_starts": 1}
    try:
        suite.execute("R40-PC-T20")
        assert len(receipts) == 8
        for variant in ("V01", "V02"):
            previous = None
            for phase in namespace["T20_PHASES"]:
                item = receipts[f"T20_{variant}_{phase}.json"]
                row = item["record"]
                assert row["previous_phase_file_sha256"] == previous and row["observer_complete"]
                previous = item["sha256"]
            assert receipts[f"T20_{variant}_PRIMARY.json"]["record"]["facts"]["recorded_model_writes"] == 0
            assert receipts[f"T20_{variant}_RECOVERY.json"]["record"]["facts"]["finalize_full_acceptance"] is False
        report["state"] = "PASS_TWO_MODELED_VARIANTS_EIGHT_SERIALIZATION_POINTS"
    except Exception as error:
        report["issue"] = {"type": type(error).__name__, "message": str(error),
                           "trace": traceback.format_exc()}
    report.update(events=len(audit.events), bytes=evidence_bytes, witness_rows=len(suite.witnesses))
    return report

def memory():
    raw = pinned(SUPERVISOR, SOURCE["supervisor"]["sha256"])
    tree = ast.parse(raw)
    names = ("IO_FIELDS", "IO_COUNTERS", "PROCESS_MEMORY_COUNTERS_EX", "AdmissionError",
             "require", "error_record", "ResourceObserver")
    selected = []
    for node in tree.body:
        if getattr(node, "name", None) in names or (isinstance(node, ast.Assign) and
            any(getattr(t, "id", None) == "IO_FIELDS" for t in node.targets)):
            selected.append(node)
    ns = dict(ctypes=ctypes, DWORD=ctypes.c_ulong, SIZE_T=ctypes.c_size_t, ULONGLONG=ctypes.c_uint64)
    exec(compile(ast.Module(body=selected, type_ignores=[]), str(SUPERVISOR), "exec"), ns)
    class Clock:
        fail = False
        def now(self):
            if self.fail:
                raise OSError(7, "synthetic clock query")
            return 127
    class Api:
        fail = False
        def check(self, name, *args):
            if self.fail and name == "K32GetProcessMemoryInfo":
                raise OSError(6, "synthetic memory query")
    observer = object.__new__(ns["ResourceObserver"])
    observer.api, observer.deadline, observer.last_good_memory = Api(), Clock(), {}
    positive = observer.process_snapshot(1, "child")
    observer.api.fail = True
    missing_memory = observer.process_snapshot(1, "child")
    observer.api.fail, observer.deadline.fail = False, True
    missing_clock = observer.process_snapshot(1, "child")
    assert isinstance(positive["memory"], dict)
    assert missing_memory["memory_error"]["operation"] == "GetProcessMemoryInfo"
    assert missing_clock["memory_error"]["operation"] == "QueryPerformanceCounter"
    assert observer.last_good_memory["child"]["qpc"] == 127
    return {"state": "PASS_MODEL_MEMORY_FAILURE_ATTRIBUTION", "positive": positive,
            "missing_memory": missing_memory, "missing_clock": missing_clock,
            "last_good": observer.last_good_memory}

if __name__ == "__main__":
    seal(SLOT, {"plan": "one V428 in-memory T20 serialization control", "formal_dispatches_max": 0,
                "memory_native_calls_max": 0, "T20_physical_evidence_writes_max": 0,
                "T20_model_max_events": MAX_EVENTS, "T20_model_max_phase_bytes": MAX_MODEL_SEAL_BYTES})
    result = {"original_28_54": "NOT_RUN", "formal_native_starts": 0,
              "job_creations": 0, "native_measurements": 0}
    for test in (t20,):
        try:
            result[test.__name__] = test()
        except Exception as error:
            result[test.__name__] = {"state": "UNKNOWN_NO_RETRY", "error": type(error).__name__,
                                      "issue": str(error), "trace": traceback.format_exc()}
    seal(OUTPUT, result)
    print(json.dumps({key: value.get("state") for key, value in result.items() if isinstance(value, dict)}))

