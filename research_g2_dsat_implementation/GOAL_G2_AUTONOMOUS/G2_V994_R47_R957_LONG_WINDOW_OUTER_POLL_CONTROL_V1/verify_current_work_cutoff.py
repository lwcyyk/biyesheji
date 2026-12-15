"""Join the recorded ninety-second Job cutoff, real exits and original stream evidence."""

from hashlib import sha256
import json
import os
from pathlib import Path


HERE = Path(__file__).resolve().parent
CASE = HERE / "timeout"


def file_ref(path, body):
    return {"path": str(path), "bytes": len(body), "sha256": sha256(body).hexdigest()}


def read(path):
    body = path.read_bytes()
    return json.loads(body), file_ref(path, body)


fixture, fixture_ref = read(HERE / "fixture.frozen.json")
assert fixture_ref["sha256"] == "bf5df7e9e2033ef0911f8f069064ab6b265ff3f5587e708872c8df82bf00aaa3"
assert [fixture["work_seconds"], fixture["archive_read_seconds"], fixture["hard_seconds"]] == [90, 115, 120]
assert fixture["formal_R47_starts"] == 0 and fixture["automatic_retries"] == 0
control, control_ref = read(CASE / "original_job_termination.actual.json")
term, term_ref = read(CASE / "fixture.terminal.actual.json")
model, model_ref = read(CASE / "fixture.actual.json")
assert control["state"] == "V993_ORIGINAL_JOB_TERMINATION_DIAGNOSTIC" and control["supervisor_exit"] == term["exit_code"] == 1
assert term["stdout_EOF"] and term["stderr_EOF"] and term["same_original_handle"] and term["original_close_returned"]
assert term["supervisor_source_sha256"] == "58c270928f05632c1ec98010de4ed0d2dd994f7c8394162fc6507a25f30bc16d"
assert term["birth"]["pid"] == term["terminal"]["pid"] and term["birth"]["created"] == term["terminal"]["created"]
assert int(term["terminal"]["exited"]) > int(term["birth"]["created"])
for lane in ("stdout", "stderr"):
    saved = term[lane]
    path = Path(saved["path"])
    assert path == CASE / ("fixture." + lane + ".raw")
    assert file_ref(path, path.read_bytes()) == saved
assert model["state"] == "PASS_NONFORMAL_R47_MODEL_28_AND_54_WITH_BOUND_T20" and model["original_R47_starts"] == 0
assert len(model["exact_ordered_tests"]) == 28 and model["variant_count"] == 54 and len(model["files"]) == 8

cut = control["termination"]
start, frequency = control["start_qpc"], control["frequency_hz"]
assert cut["termination_api_confirmed"] and cut["requested_exit"] == 1
assert start + 90 * frequency <= cut["entered_qpc"] <= cut["returned_qpc"] < start + 115 * frequency
assert control["instrumentation_extra_native_qpc_calls"] == 2

witness_path = CASE / "supervisor_writes" / "SUPERVISOR_WITNESS.jsonl"
witness = witness_path.read_bytes()
rows = list(map(json.loads, witness.splitlines()))
admit, = (line["value"] for line in rows if line["stage"] == "ADMITTED")
child, = (line["value"] for line in rows if line["stage"] == "CHILD_SUSPENDED")
terminal_memory, = (line["value"] for line in rows if line["stage"] == "RESOURCE_AFTER_EXIT")
last = rows[-1]
assert last["stage"] == "FINAL_RECEIPT"
final = last["value"]
assert admit["QPC_start"] == final["QPC_start"] == start and int(admit["QPC_frequency"]) == frequency
assert final["supervisor_pid"] == term["terminal"]["pid"]
assert str(final["supervisor_creation_time"]) == term["terminal"]["created"]
assert child["membership_confirmed"] and child["child_pid"] == final["child_pid"]
assert child["child_creation_time"] == final["child_creation_time"]
assert final["termination_requested"] and final["termination_confirmed"] and final["child_exit_code"] == 1
assert cut["returned_qpc"] <= terminal_memory["qpc"] <= final["QPC_end"] < start + 115 * frequency
assert all(final["stdio_eof_confirmed"].values())
assert final["job_io_after"]["total_processes"] == 1 and final["job_io_after"]["active_processes"] == 0
assert final["owned_handle_cleanup"]["job_closed"]

verifier_path = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R47_PY312_SOURCE_ONLY_V1\r47_code\archive_receipt_r839.py")
verifier_source = verifier_path.read_bytes()
assert sha256(verifier_source).hexdigest() == "72b747609516a39a8ab73bf789ce219f8b9780d0bd760046bd2512f27f35f908"
verifier = {"__name__": "_v994_pinned_chain_checker", "__file__": str(verifier_path)}
exec(compile(verifier_source, str(verifier_path), "exec"), verifier)
assert verifier["verify_prefix"](witness, {"bytes": len(witness), "sequence": last["seq"], "sha256": last["sha256"]}) == "FINAL_RECEIPT"
with witness_path.open("rb", buffering=0) as stream:
    stamp = os.fstat(stream.fileno())
    assert stamp.st_nlink == 1 and stream.read(len(witness) + 1) == witness
    after = os.fstat(stream.fileno())
    assert (stamp.st_dev, stamp.st_ino, stamp.st_size, stamp.st_mtime_ns) == (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns)

marker_path = CASE / "live_tail_readback.actual.json"
if marker_path.exists():
    marker, marker_ref = read(marker_path)
    assert marker["clock"]["start_qpc"] == start and marker["reader"]["independent_close_qpc"] < start + 120 * frequency
    archiving = {"state": marker["marker_verdict"]["disposition"], "same_attempt_marker": marker_ref}
else:
    assert term["stdout"]["bytes"] == term["stderr"]["bytes"] == 0
    assert not (CASE / "archive.summary.actual.json").exists()
    archiving = {"state": "UNKNOWN_NO_RETRY", "issue": "NONZERO_EXIT_WITH_COMMITTED_WITNESS_AND_NO_STANDALONE_FAILURE_STDOUT",
                 "same_attempt_marker": None}
result = {
    "schema": "g2-v994-r47-current-90s-cutoff-custody/1", "state": "LIVE_90S_OWNED_JOB_CUTOFF_AND_ORIGINAL_TERMINALS_OBSERVED",
    "fixture": fixture_ref, "V993_first_stop": fixture["V993_first_stop"],
    "cutoff_observation": control_ref, "original_supervisor_terminal": term_ref, "model": model_ref,
    "original_child": {"pid": child["child_pid"], "created": child["child_creation_time"], "exit_code": final["child_exit_code"]},
    "raw_witness": file_ref(witness_path, witness),
    "supervisor_raw_stream_refs": {lane: term[lane] for lane in ("stdout", "stderr")},
    "child_dual_EOF": final["stdio_eof_confirmed"], "supervisor_dual_EOF": True, "original_job_closed": True,
    "elapsed_to_terminate_call_seconds": (cut["entered_qpc"] - start) / frequency,
    "elapsed_to_terminate_return_seconds": (cut["returned_qpc"] - start) / frequency,
    "elapsed_to_final_pre_serialization_seconds": (final["QPC_end"] - start) / frequency,
    "outer_collector_meter": term["outer_meter"], "archive_tail": archiving,
    "ordinary_attempts_remaining": 0, "formal_R47_starts": 0, "formal_native_starts": 0,
    "formal_native_remaining": 1, "protected_writes": 0, "automatic_retries": 0,
}
with (HERE / "live_work_cutoff.actual.json").open("xb") as stream:
    stream.write((json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    stream.flush()
    os.fsync(stream.fileno())
print(json.dumps({"state": result["state"], "call_seconds": result["elapsed_to_terminate_call_seconds"], "archive_tail": archiving["state"]}))
