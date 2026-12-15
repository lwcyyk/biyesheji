"""Validate the late-return facts without changing the failed capture assertion."""

import hashlib
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "G2_V422_ENTRY_PIPE_LATE_RETURN_V1"
BINARY_SHA = "e2548ae00613626b9b30277c20419229d84c833be6f1d1ca130142f8d94b7680"
RAW_SHA = "0cdae6653395a7a9fe326a4b816796ed1ca860422f4f8f438370804016bc8a66"


def pin(path):
    data = path.read_bytes()
    return {"path": str(path), "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def main():
    cfg = json.loads((OUT / "build.json").read_bytes())
    assert cfg["state"] == "STRICT_BUILD_FIXED_PIPE_DELAY_CONTROL"
    assert cfg["binary"] == pin(Path(cfg["binary"]["path"]))
    assert cfg["binary"]["sha256"] == BINARY_SHA
    assert cfg["output_bound"] == 196656
    captured = {}
    for name in ("drain_immediately", "drain_after_cutoff"):
        path = OUT / (name + ".actual.json")
        data = json.loads(path.read_bytes())
        assert data["actual_starts"] == 1 and data["formal_native_starts"] == 0
        assert data["stdout_eof"] and data["stderr_eof"] and data["original_closed"]
        assert data["created"] == data["terminal"][0] and int(data["terminal"][1]) > int(data["created"])
        for label in ("stdout", "stderr"):
            actual = pin(OUT / (name + "." + label + ".raw"))
            assert {k: actual[k] for k in ("bytes", "sha256")} == data[label]
        frames = [json.loads(raw) for raw in (OUT / (name + ".stderr.raw")).read_bytes().splitlines()]
        assert frames == [data["armed"], data["write_observation"]]
        write = data["write_observation"]
        assert write["timings_known"] and write["win32_returned"] and write["win32_error"] == 0
        assert write["native_writes"] == 1 and write["requested"] == write["returned"] == 196656
        assert write["charged_requested"] == write["known_returned"] == data["stdout"]["bytes"] == 196656
        assert data["expected_stdout_sha256"] == data["stdout"]["sha256"] == RAW_SHA
        assert write["before"] < data["first_nonconsuming_prefix"]["qpc_after"] < data["armed"]["cutoff"]
        assert data["first_nonconsuming_prefix"]["win32"] == 0
        captured[name] = data
    a, b = (captured[n] for n in ("drain_immediately", "drain_after_cutoff"))
    assert a["state"] == "PASS_SCOPED" and a["exit"] == 0 and a["write_observation"]["entry_accepted"]
    assert a["write_observation"]["after"] < a["armed"]["cutoff"]
    assert b["state"] == "UNKNOWN_NO_RETRY" and b["issue"]["message"] == "DELAYED_NATIVE_COMPLETION"
    assert b["first_nonconsuming_prefix"]["bytes"] == b["before_drain"]["bytes"] == 196656
    assert b["before_drain"]["wait"] == 258 and b["before_drain"]["win32"] == 0
    end, cut, rate = b["write_observation"]["after"], b["armed"]["cutoff"], b["armed"]["qpc_frequency"]
    assert cut < b["before_drain"]["qpc"] <= end
    assert b["exit"] == 2 and not b["write_observation"]["entry_accepted"]
    assert b["write_observation"]["issue"] == "ENTRY_STDOUT_DEADLINE"
    record = {
        "state": "OBSERVED_NATIVE_LATE_RETURN_WITH_FULL_PRE_CUTOFF_PEEK",
        "original_delayed_capture_classification_retained": "UNKNOWN_NO_RETRY",
        "classification_detail": "The capture required a partial peek for backpressure; actual peek exposed every byte. "
                                 "The bounded late-native-return facts are independently verified.",
        "case_policy": "one start per schedule; no retry",
        "stdout_bytes_equal": 196656, "stdout_sha256": RAW_SHA,
        "delayed_cutoff_qpc": cut, "delayed_actual_return_qpc": end,
        "return_late_ms": round((end - cut) * 1000 / rate, 4),
        "all_bytes_observed_pre_cutoff_qpc": b["first_nonconsuming_prefix"]["qpc_after"],
        "pre_drain_qpc": b["before_drain"]["qpc"], "pre_drain_original_wait": 258,
        "results": {"early_exit": a["exit"], "late_exit": b["exit"], "raw_sha_equal": True,
                    "late_win32": True, "late_entry_success": False},
        "causal_scope": "A full nonconsuming peek does not establish the return of a synchronous write. "
                        "A successful Win32 return and intact stdout also do not establish deadline compliance.",
        "formal_native_starts": 0, "formal_R8_all_paths": "UNKNOWN",
        "raw_inputs": [pin(OUT/(name+suffix)) for name in captured
                       for suffix in (".actual.json", ".stdout.raw", ".stderr.raw")],
    }
    path = OUT / "scoped_measurement.reconciliation.json"
    raw = (json.dumps(record, indent=2) + "\n").encode()
    with path.open("xb", buffering=0) as out:
        assert out.write(raw) == len(raw)
        os.fsync(out.fileno())
    print(json.dumps({"state": record["state"], "return_late_ms": record["return_late_ms"],
                      "stdout_bytes": 196656, "scope": "one local controlled pipe pair"}))


if __name__ == "__main__":
    main()
