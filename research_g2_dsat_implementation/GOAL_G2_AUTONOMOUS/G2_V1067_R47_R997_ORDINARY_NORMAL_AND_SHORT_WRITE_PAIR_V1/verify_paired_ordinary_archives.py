"""Verify the two current ordinary model archives from their raw files."""

from hashlib import sha256
import json
import os
from pathlib import Path


HERE = Path(__file__).resolve().parent
R997 = "e7a4d60304e613f710bceaf03a354f0384cf0533447e6621c607dd9fdeb4dd59"


def reference(path):
    raw = path.read_bytes()
    return raw, {"path": str(path), "bytes": len(raw), "sha256": sha256(raw).hexdigest()}


def document(folder, name):
    raw, record = reference(folder / name)
    return json.loads(raw), record


def scope_ref(basis, item):
    path = Path(item["path"])
    assert path.is_relative_to(basis)
    raw, record = reference(path)
    assert all(record[key] == item[key] for key in ("path", "bytes", "sha256"))
    return raw


fixture, frozen = document(HERE, "fixture.frozen.json")
assert frozen["sha256"] == "8a8a672a685736a862cfc59c8ca705aa2f8100c6aad1ed32a02afe3e98d1d1e4"
assert fixture["formal_R47_starts"] == fixture["formal_native_starts"] == 0
trials = {}
for name in ("normal", "first_failure"):
    folder = HERE / name
    term, terminal_ref = document(folder, "fixture.terminal.actual.json")
    summary, summary_ref = document(folder, "archive.summary.actual.json")
    tail, tail_ref = document(folder, "archive.tail.actual.json")
    model, model_ref = document(folder, "fixture.actual.json")
    assert term["supervisor_source_sha256"] == R997
    assert term["original_close_returned"] and term["same_original_handle"] and term["stdout_EOF"] and term["stderr_EOF"]
    assert term["birth"]["pid"] == term["terminal"]["pid"] and term["birth"]["created"] == term["terminal"]["created"]
    assert term["birth"]["exited"] == "0" and int(term["terminal"]["exited"]) > int(term["terminal"]["created"])
    stdout = scope_ref(folder, term["stdout"])
    assert scope_ref(folder, term["stderr"]) == b""
    assert tail["archive_summary"] == summary_ref and summary["terminal"] == terminal_ref
    assert model["state"] == "PASS_NONFORMAL_R47_MODEL_28_AND_54_WITH_BOUND_T20"
    assert len(model["exact_ordered_tests"]) == 28 and model["variant_count"] == 54 and len(model["files"]) == 8
    assert model["original_R47_starts"] == 0 and not model["process_dispatch_refusals"]
    scope_ref(folder, model["full_witness"])
    for phase in model["files"].values():
        scope_ref(folder, phase)
    witness, witness_ref = reference(folder / "supervisor_writes" / "SUPERVISOR_WITNESS.jsonl")
    admitted = json.loads(witness.split(b"\n", 1)[0])
    assert admitted["stage"] == "ADMITTED"
    assert admitted["value"]["supervisor_pid"] == term["birth"]["pid"]
    assert admitted["value"]["supervisor_creation_time"] == int(term["birth"]["created"]) or str(
        admitted["value"]["supervisor_creation_time"]) == term["birth"]["created"]
    cost = admitted["value"]["PRE_QPC_COST"]["explicit_io"]["totals"]
    assert cost["read_requested"] == fixture["expected_selected_pre_qpc_read_requests"] == 48923204
    assert cost["attempts"] == 4628
    receipt = summary["receipt"]
    assert receipt["witness_sha256"] == witness_ref["sha256"]
    trial = {"terminal": terminal_ref, "archive_summary": summary_ref, "tail": tail_ref, "model": model_ref,
             "raw_witness": witness_ref, "original_pid": term["birth"]["pid"], "exit_code": term["exit_code"],
             "stdout_bytes": len(stdout), "stderr_bytes": 0, "dual_eof": True,
             "bounded_model_results": {"cases": 28, "variants": 54, "T20_phases": 8},
             "supervisor_pre_qpc_selected_read_requests": cost["read_requested"], "supervisor_pre_qpc_selected_attempts": cost["attempts"],
             "elapsed_through_archive_close_seconds": ((int(tail["after_archive_close_qpc"]) - int(tail["start_qpc"])) / tail["frequency_hz"]),
             "ordinary_supervisor_attempts_remaining": 0, "ordinary_model_attempts_remaining": 0}
    if name == "normal":
        assert term["exit_code"] == 0 and stdout == b""
        assert receipt["state"] == "SUCCESS_RECEIPT_AND_ORIGINAL_STREAMS_BOUND" and receipt["full_formal_acceptance"] is False
        assert len(witness) == receipt["witness_bytes"]
        final = json.loads(witness.splitlines()[-1])
        assert final["stage"] == "FINAL_RECEIPT" and final["value"]["child_exit_code"] == 0
        assert final["value"]["SIMULTANEOUS_TREE_PEAK"] == "UNKNOWN"
        trial["archive_disposition"] = receipt["state"]
        trial["memory"] = {"process_peaks": final["value"]["process_memory_peak"], "job": final["value"]["job_memory_peak"],
                           "simultaneous_tree_peak": "UNKNOWN"}
    else:
        join, join_ref = document(folder, "short_write.joined.actual.json")
        short, short_ref = document(folder, "short_write.actual.json")
        frame = json.loads(stdout)
        trace = short["trace"]
        assert join["state"] == "PASS_R47_FIXED_MODEL_FINAL_SHORT_WRITE_CUSTODY"
        assert tail["state"] == receipt["disposition"] == "UNKNOWN_NO_RETRY"
        assert term["exit_code"] == short["supervisor_exit"] == 1
        assert frame["child_terminal"] and all(frame["child_stdio_eof"].values())
        assert frame["final_witness_committed"] is False and trace["witness_close_returned"]
        start = trace["confirmed"]
        assert len(witness) == start + trace["accepted"] == receipt["retained_bytes"]
        archive_path = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R47_PY312_SOURCE_ONLY_V1\r47_code\archive_receipt_r839.py")
        archive_bytes = archive_path.read_bytes()
        assert sha256(archive_bytes).hexdigest() == "72b747609516a39a8ab73bf789ce219f8b9780d0bd760046bd2512f27f35f908"
        verifier = {"__name__": "_v977_pinned_archive_verifier", "__file__": str(archive_path)}
        exec(compile(archive_bytes, str(archive_path), "exec"), verifier)
        recomputed = verifier["verify_failure"](term, stdout, b"", policy_sha256=frame["policy_sha256"],
            witness_path=Path(witness_ref["path"]), witness_cap=524288, stderr_cap=64,
            hold_read=lambda path: path.open("rb", buffering=0))
        assert recomputed == receipt and verifier["verify_prefix"](witness, frame["prefix"]) != "FINAL_RECEIPT"
        assert sha256(witness[start:]).hexdigest() == trace["prefix_sha256"]
        assert trace["requested"] == frame["witness_uncertain"] == receipt["uncertain_requested_bytes"] == 18081
        assert trace["accepted"] == receipt["retained_unconfirmed_suffix_bytes"] == 512
        trial.update(archive_disposition="UNKNOWN_NO_RETRY", short_trace=short_ref,
                     independent_prefix_join=join_ref, final_requested=18081, final_written=512,
                     confirmed_prefix_bytes=start, uncertainty_retained=True)
    trials[name] = trial

assert trials["normal"]["original_pid"] != trials["first_failure"]["original_pid"]
result = {
    "schema": "g2-v1067-r47-r997-model-original-pair/1", "state": "BOTH_CURRENT_ORDINARY_MODEL_ARCHIVES_VERIFIED",
    "fixture": frozen, "supervisor_sha256": R997, "trials": trials,
    "scope": "Original model outputs and ordinary archive evidence. This audit neither recovers the original tail marker's independent close time nor qualifies formal R47 dispatch.",
    "formal_R47_starts": 0, "formal_native_starts": 0, "formal_native_remaining": 1,
    "protected_writes": 0, "automatic_retries": 0,
}
with (HERE / "paired_model_readback.actual.json").open("xb") as stream:
    stream.write((json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    stream.flush()
    os.fsync(stream.fileno())
print(json.dumps({"state": result["state"], "normal_exit": 0, "failure_exit": 1, "same_build_selected_pre_QPC": 48923204}))
