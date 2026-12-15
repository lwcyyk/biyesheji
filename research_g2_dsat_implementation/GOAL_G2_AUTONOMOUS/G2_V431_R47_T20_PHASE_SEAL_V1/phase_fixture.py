"""Fixed two-variant, nonformal T20 model and physical evidence-emitter check."""
import base64
import binascii
import datetime
import hashlib
import importlib
import json
import os
from pathlib import Path, PureWindowsPath
import threading
import time
import traceback
import types
import zlib

ROOT = Path(__file__).resolve().parent
DRIVER = ROOT / "test_dsat_runner_poison_classification.py"
STAGE = ROOT / "stage.json"
MAX_EVENTS = 1024

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def load(path, expected):
    data = path.read_bytes()
    assert sha(data) == expected, path
    return data

def seal(leaf, result):
    data = (json.dumps(result, indent=2, ensure_ascii=True) + "\\n").encode()
    with (ROOT / leaf).open("xb", buffering=0) as stream:
        assert stream.write(data) == len(data)
        os.fsync(stream.fileno())

def check():
    stage = json.loads(STAGE.read_bytes())
    d = load(DRIVER, stage["driver"]["sha256"])
    ns = dict(globals(), __name__="r431_t20_phase_fixture", __file__=str(DRIVER))
    exec(compile(d, str(DRIVER), "exec"), ns)
    assert sum(ns["T20_CAPS"].values()) == 96256
    limits = {"fixture_total": 2, "lock_total": 2, "fault_arms": 8, "observation_events": MAX_EVENTS,
              "native_api_calls": 64, "model_api_calls": MAX_EVENTS, "new_directories": 2,
              "cumulative_native_payload_bytes": 96256}
    class ScopedAudit(ns["FaultSchedule"]):
        def measure_rss(self):
            # This fixed model/evidence control does not measure real process memory.
            return None
    a = ScopedAudit(limits)
    a.deadline = time.perf_counter() + 5
    main_input = {"manifest": json.loads(load(Path(ns["MANIFEST_FILE"]), ns["MANIFEST_SHA256"])),
        "prefix": load(Path(ns["PREFIX_FILE"]), ns["PREFIX_SHA256"]),
        "original_manifest": json.loads(load(Path(ns["ORIGINAL_MANIFEST"]),
            "42f922a615ce0f651cb178f496682f8ed53fa3e6fe87712194e81c6c8c173d1c")),
        "sut_source": load(Path(ns["SUT_FILE"]), ns["SUT_SHA256"]),
        "input_pins": {str(DRIVER): sha(d)}, "output_root": ROOT / "phase_files" / "run"}
    target = ns["load_frozen_target"](main_input)
    ns["reserve_owned_output"](main_input, a)
    test = ns["PoisonClassification28"](target, a, main_input)
    test.execute(ns["T20_CASE"])
    assert len(test.witnesses) == 2
    result = {}
    for tag, variant in ns["T20_IDS"].items():
        previous = None
        for phase in ns["T20_PHASES"]:
            name = f"T20_{variant}_{phase}.json"
            ref = main_input["output_root"] / name
            with ref.open("rb") as stream:
                initial = os.fstat(stream.fileno())
                wire = stream.read(ns["T20_CAPS"][name]+1)
                assert stream.read(1) == b""
                final = os.fstat(stream.fileno())
            assert (initial.st_ino, initial.st_size) == (final.st_ino, final.st_size)
            assert len(wire) == initial.st_size == main_input["output_charged"][name]
            row = json.loads(wire)
            assert row["previous_phase_file_sha256"] == previous and row["observer_complete"]
            previous = sha(wire)
            expanded = []
            for kind, requested, accepted, extra in row["event_rows"]:
                value = dict(zip(row["event_kind_columns"], row["event_kinds"][kind], strict=True))
                expanded.append(dict(value, requested=requested, accepted=accepted,
                                     test_id=ns["T20_CASE"], variant=tag, **extra))
            assert expanded == a.events[row["event_index_before"]:row["event_index_after"]]
            if phase == "PRIMARY":
                assert row["facts"]["recorded_model_writes"] == 0
                assert row["facts"]["original_result"]["RESULT_DURABLE"] is not True
            if phase == "RECOVERY":
                assert row["facts"]["finalize_full_acceptance"] is False
                assert row["facts"]["original_result_durable"] is not True
            if phase == "CLEANUP":
                assert row["facts"]["fixture_cleanup_returned"] is True
            result[name] = {"path": str(ref), "bytes": len(wire), "sha256": previous,
                "events": len(expanded), "file_index": str(initial.st_ino)}
    assert len(result) == 8 and all(item["stream"].closed for item in main_input["native_handles"])
    return dict(state="PASS_TWO_T20_VARIANTS_EIGHT_PHYSICAL_PHASE_FILES",
                files=result, actual_bytes=sum(row["bytes"] for row in result.values()),
                native_emitter_counts={k:v for k,v in a.counts.items() if "/NATIVE/" in k},
                total_events=len(a.events), original_R47_starts=0, formal_native_starts=0,
                interpretation="actual file write/flush/fsync/close and readback; SUT is existing isolated model")

if __name__ == "__main__":
    seal("fixture.slot.json", {"starts_max":1,"scope":"V431 fixed T20 V01 V02 model plus real evidence files",
         "formal_starts_max":0,"OS_job_calls_max":0,"max_observation_events":MAX_EVENTS,
         "phase_payload_max":96256,"phase_readback_max":96272})
    try:
        result=check()
    except BaseException as error:
        result={"state":"UNKNOWN_NO_RETRY","type":type(error).__name__,
                "issue":str(error),"traceback":traceback.format_exc(),"formal_native_starts":0}
    seal("fixture.actual.json", result)
    print(json.dumps(result, ensure_ascii=True))
