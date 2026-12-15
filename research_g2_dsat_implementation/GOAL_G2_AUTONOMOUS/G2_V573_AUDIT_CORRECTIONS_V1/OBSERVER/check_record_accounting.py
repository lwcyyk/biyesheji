"""Controlled recorder test. It never enters observer main or creates a child."""
import ast
import hashlib
import json
import os
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
SDK = Path(r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py")


def main():
    raw = SDK.read_bytes()
    assert len(raw) == 187148
    assert hashlib.sha256(raw).hexdigest() == "1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d"
    sdk = types.ModuleType("_v573_record_sdk")
    sdk.__file__ = str(SDK)
    sys.modules[sdk.__name__] = sdk
    exec(compile(raw, str(SDK), "exec"), sdk.__dict__)
    source = HERE / "observe_issuer_readiness.py"
    tree = ast.parse(source.read_bytes())
    helper = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "raw_record")
    module = ast.Module(body=[helper], type_ignores=[])

    def check(value, reason):
        if not value:
            raise ValueError(reason)

    namespace = {"os": os, "sha256": hashlib.sha256, "check": check}
    exec(compile(module, str(source), "exec"), namespace)
    limits = sdk.default_limits()
    limits["R4"]["files"] = 1
    limits["R3"]["handles"] = 1
    limits["R2"].update(work_calls=32, tail_calls=32, work_read_bytes=65536, tail_read_bytes=65536)
    budget = sdk.new_budget(limits)
    api = types.SimpleNamespace(budget=budget)
    record = namespace["raw_record"](api, HERE / "fixed-record.bin", b"G2\n", 16)
    actual = (HERE / "fixed-record.bin").read_bytes()
    assert actual == b"G2\n" and record["sha256"] == hashlib.sha256(actual).hexdigest()
    measured = budget.snapshot()
    assert measured["created_files"] == measured["peak_handles"] == 1
    assert measured["live_handles"] == 0 and measured["tail_calls"] == 4
    assert measured["tail_write_requests"] == 3 and not budget.retained
    refused = False
    try:
        namespace["raw_record"](api, HERE / "must-remain-absent.bin", b"X", 16)
    except sdk.HostRefusal as error:
        refused = str(error) == "CC02_CREATION_LIMIT"
    assert refused and not (HERE / "must-remain-absent.bin").exists()

    class CloseFailure:
        def write(self, body):
            return len(body)

        def fileno(self):
            return 123

        def close(self):
            raise OSError("SIMULATED_CLOSE_FAILURE")

    fake = CloseFailure()
    fake_path = types.SimpleNamespace(open=lambda *args, **kwargs: fake)
    simulated = sdk.new_budget(limits)
    sim_namespace = {"os": types.SimpleNamespace(fsync=lambda value: None),
                     "sha256": hashlib.sha256, "check": check}
    exec(compile(module, str(source), "exec"), sim_namespace)
    uncertain = False
    try:
        sim_namespace["raw_record"](types.SimpleNamespace(budget=simulated), fake_path, b"Y", 16)
    except OSError as error:
        uncertain = str(error) == "SIMULATED_CLOSE_FAILURE"
    assert uncertain and simulated.retained == [fake] and simulated.live_handles == 1
    result = {
        "state": "PASS_CONTROLLED_RECORDER_CREATION_AND_HANDLE_ACCOUNTING",
        "actual_fixed_file": record, "actual_normal_meter": measured,
        "second_creation_refused_before_open": refused,
        "simulated_close_failure": {
            "classification": "simulation_only",
            "retained_object_count": len(simulated.retained),
            "retained_handle_reservation": simulated.live_handles,
        },
        "child_process_starts": 0, "readiness_repeated": False, "formal_native_starts": 0,
    }
    with (HERE / "record_accounting.actual.json").open("x", encoding="utf-8") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
