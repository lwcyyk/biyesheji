"""Reconcile measured R47 ordinary resource groups without crossing attempt boundaries."""

from hashlib import sha256
import json
import os
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CASES = ROOT / "G2_V979_R47_R957_CURRENT_MODEL_LIVE_TAIL_MARKERS_V1"


def file_ref(path, raw):
    return {"path": str(path), "bytes": len(raw), "sha256": sha256(raw).hexdigest()}


def pinned(path, digest):
    raw = path.read_bytes()
    result = file_ref(path, raw)
    assert result["sha256"] == digest, path
    return raw, result


def document(path, expected=None):
    raw = path.read_bytes()
    result = file_ref(path, raw)
    if expected is not None:
        assert result["sha256"] == expected, path
    return json.loads(raw), result


def unique_event(events, name):
    row, = (item["value"] for item in events if item["stage"] == name)
    return row


def file_evidence(path, case, ceiling):
    assert path.is_relative_to(case)
    with path.open("rb", buffering=0) as stream:
        before = os.fstat(stream.fileno())
        assert 0 <= before.st_size <= ceiling and before.st_nlink == 1
        raw = stream.read(before.st_size + 1)
        after = os.fstat(stream.fileno())
        assert len(raw) == before.st_size
        assert (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) == (
            after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns)
    return {**file_ref(path, raw), "device": str(before.st_dev), "file_index": str(before.st_ino), "links": before.st_nlink}


fixture, fixture_ref = document(CASES / "fixture.frozen.json",
                               "83da2a2b81c1b9324fdd9f4527ee061cad522280cfe81218b79b14739cb4ca6f")
assert fixture["formal_R47_starts"] == fixture["formal_native_starts"] == 0
r5, r5_ref = document(ROOT / "G2_V981_R47_CURRENT_R5_ENFORCEMENT_SCOPE_V1" / "R5_enforcement_scope.actual.json",
                     "c71325bf1d33820ee817a66a15305c721c67acda116b6237d5d150b2734cf361")
r1, r1_ref = document(ROOT / "G2_V874_R47_DRIVER_R1_FIXED_SCOPE_V1" / "fixed_driver_r1.actual.json")
assert r1["state"] == "PASS_STATIC_FIXED_DRIVER_R1_PROJECTION"
draft, draft_ref = document(ROOT / "G2_V858_R47_RESOURCE_EVIDENCE_DRAFT_V1" / "resource.evidence.unapproved.json")
pins = {
    "normal": "565bedca8f48df3e2d371560cd227eae0b11139569708088c7f1092f980b91be",
    "first_failure": "35040187ae5172d20024d5b1580b7a57b4d8ea086ae524e880723d05f797b1c8",
}
measurements = {}
for name, digest in pins.items():
    case = CASES / name
    audit, audit_ref = document(case / "live_tail_readback.actual.json", digest)
    assert audit["state"] == "LIVE_CURRENT_MODEL_MARKER_ORIGINAL_READBACK_PASS"
    assert audit["reader"]["eof"] and audit["reader"]["close_returned"]
    assert audit["body"]["identity"] == audit["reader"]["identity"]
    terminal, terminal_ref = document(case / "fixture.terminal.actual.json")
    summary, summary_ref = document(case / "archive.summary.actual.json")
    model, model_ref = document(case / "fixture.actual.json")
    assert terminal_ref == r5["trials"][name]["terminal"] and summary_ref == r5["trials"][name]["summary"]
    assert terminal["same_original_handle"] and terminal["original_close_returned"] and terminal["stdout_EOF"] and terminal["stderr_EOF"]
    assert len(model["exact_ordered_tests"]) == 28 and model["variant_count"] == 54 and len(model["files"]) == 8
    assert model["original_R47_starts"] == model["formal_native_starts"] == 0
    route = summary["receipt"]
    witness_path = case / "supervisor_writes" / "SUPERVISOR_WITNESS.jsonl"
    witness, witness_ref = pinned(witness_path, route["witness_sha256"])
    assert witness_ref == r5["trials"][name]["witness"]
    confirmed = len(witness) if name == "normal" else route["confirmed_prefix_bytes"]
    events = [json.loads(line) for line in witness[:confirmed].splitlines()]
    admitted = unique_event(events, "ADMITTED")
    assigned = unique_event(events, "CHILD_SUSPENDED")
    t20 = unique_event(events, "T20_PHASE_READBACK")
    assert admitted["supervisor_pid"] == terminal["birth"]["pid"]
    assert admitted["source_lock_digest"] == fixture["cases"][name]["inputs"]["sha256"]
    assert assigned["membership_confirmed"]
    pre = admitted["PRE_QPC_COST"]["explicit_io"]["totals"]
    assert pre["read_requested"] == 48923155 and pre["attempts"] == 4625
    assert t20["state"] == "ALL_EIGHT_T20_PHASE_FILES_READ_BACK"
    assert len(t20["files"]) == 8

    if name == "normal":
        assert terminal["exit_code"] == 0 and route["state"] == "SUCCESS_RECEIPT_AND_ORIGINAL_STREAMS_BOUND"
        archive_witness_reads = route["witness_requested"]
        write_distinction = {"confirmed_witness": confirmed, "raw_witness": len(witness)}
    else:
        assert terminal["exit_code"] == 1 and route["disposition"] == "UNKNOWN_NO_RETRY"
        archive_witness_reads = route["witness_read_requested"]
        short, short_ref = document(case / "short_write.actual.json")
        trace = short["trace"]
        assert trace["accepted"] == len(witness) - confirmed == route["retained_unconfirmed_suffix_bytes"] == 512
        assert trace["requested"] == route["uncertain_requested_bytes"]
        write_distinction = {
            "confirmed_witness_before_failed_write": confirmed, "raw_witness_retained": len(witness),
            "final_witness_requested": trace["requested"], "final_witness_returned": trace["accepted"],
            "requested_bytes_without_a_file_copy": trace["requested"] - trace["accepted"],
            "selected_supervisor_post_QPC_write_requests_including_fallback": trace["writer_io"]["totals"]["write_requested"],
            "first_failure_source": short_ref,
        }

    meta = {leaf: file_evidence(case / leaf, case, 131072)
            for leaf in ("fixture.execution.intent.json", "fixture.slot.json", "fixture.actual.json",
                         "archive.summary.actual.json", "archive.tail.actual.json", "fixture.terminal.actual.json",
                         "fixture.stdout.raw", "fixture.stderr.raw", "live_tail_readback.actual.json")}
    for lane in ("stdout", "stderr"):
        observed = terminal[lane]
        assert all(meta[f"fixture.{lane}.raw"][key] == value for key, value in observed.items())
    supervisor = file_evidence(witness_path, case, 524288)
    assert supervisor["sha256"] == witness_ref["sha256"]
    payloads = {}
    for leaf, row in {**model["files"], "STATE_WITNESS.json": model["full_witness"]}.items():
        measured = file_evidence(Path(row["path"]), case, 131072)
        assert measured["sha256"] == row["sha256"] and measured["bytes"] == row["bytes"]
        payloads[leaf] = measured
    assert set(payloads) == {p.name for p in (case / "phase_files" / "run").iterdir()}
    if name == "first_failure":
        for leaf in ("short_write.actual.json", "short_write.joined.actual.json"):
            meta[leaf] = file_evidence(case / leaf, case, 131072)
    unique = [(row["device"], row["file_index"]) for row in [supervisor, *payloads.values(), *meta.values()]]
    assert len(set(unique)) == len(unique)
    groups = {
        "native_model_phase_and_state_files": sum(file["bytes"] for file in payloads.values()),
        "supervisor_raw_witness": supervisor["bytes"],
        "other_fixture_and_outer_archive_files": sum(file["bytes"] for file in meta.values()),
    }
    assert groups["native_model_phase_and_state_files"] == 72424

    marker_reads = sum(item["requested"] for item in audit["reader"]["requests"])
    assert marker_reads == audit["body"]["bytes"] + 1
    reads = {
        "supervisor_pre_QPC_explicit_requests": pre["read_requested"],
        "supervisor_T20_post_QPC_body_and_EOF": t20["read_requested_bytes"],
        "outer_supervisor_raw_stream_reads": sum(row["read_requested"] for row in terminal["outer_meter"]["lanes"].values()),
        "outer_witness_body_and_EOF": archive_witness_reads,
        "outer_tail_marker_body_and_EOF": marker_reads,
    }
    measurements[name] = {
        "original_supervisor": terminal["terminal"], "raw_streams_complete": True,
        "terminal_exit": terminal["exit_code"], "tail": audit_ref,
        "R1_model_counts": {"cases": len(model["exact_ordered_tests"]), "variants": model["variant_count"],
                             "fault_arms": model["model_fault_arms"]},
        "R2_group_reads": reads, "R2_selected_bytes": sum(reads.values()),
        "R2_pre_QPC_attempts": pre["attempts"], "R2_T20_named_calls": t20["file_io_calls"],
        "R3_R4_selected": {"child_JOB_membership_at_creation": True, "model_fixture_count": model["setup_fixtures"],
                            "model_owned_directory_creations": model["native_emitter_counts"]["EVIDENCE_IO/NATIVE/INITIALIZATION/mkdir"]},
        "R5_scope": r5["trials"][name],
        "R6_Failure_and_R7_witness": write_distinction,
        "R7_selected_files": {"model": payloads, "supervisor": supervisor, "outer_and_local": meta},
        "R7_selected_retention_groups": groups, "R7_selected_retained_at_readback": sum(groups.values()),
        "R8_independent_marker_close_elapsed": (audit["reader"]["independent_close_qpc"] - audit["clock"]["start_qpc"]) / audit["clock"]["frequency_hz"],
    }

normal, failure = (measurements[name] for name in ("normal", "first_failure"))
assert normal["terminal_exit"] == 0 and failure["terminal_exit"] == 1
coverage = {}
for row in draft["records"]:
    coverage[row["resource"]] = {"formal_value": None, "required_policy_fields": row["known_required_policy_limit_fields"],
                                "formal_remaining": row["remaining"]}
coverage["R1"]["pinned_source_projection"] = r1["selected_bounds"]
coverage["R5"]["commit_control"] = r5["live_empty_job_control"]
output = {
    "schema": "g2-v983-r47-v979-paired-current-resource-owners/1",
    "state": "PAIRED_ORDINARY_RESOURCE_GROUPS_AND_FORMAL_EVIDENCE_GAPS_BOUND",
    "sources": [fixture_ref, r5_ref, r1_ref, draft_ref],
    "trials": measurements, "resource_coverage": coverage,
    "scope_R2": "Five disjoint selected request groups from each trial; excludes interpreter/loader and unnamed operations. Both trials are separate.",
    "scope_R6_R7": "Confirmed serialized bytes and request accounting are separate axes. Retention is measured at independent readback of selected artifacts, not a formal lifetime cap.",
    "formal_resources_approved": {f"R{i}": None for i in range(1,9)},
    "formal_R47_starts": 0, "formal_native_starts": 0, "formal_native_remaining": 1,
    "role_starts": 0, "protected_writes": 0, "automatic_retries": 0,
}
with (HERE / "resource_pairs.actual.json").open("xb") as stream:
    stream.write((json.dumps(output, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    stream.flush()
    os.fsync(stream.fileno())
print(json.dumps({"state": output["state"], "R2_selected_reads": [normal["R2_selected_bytes"], failure["R2_selected_bytes"]],
                  "R7_retained_at_readback": [normal["R7_selected_retained_at_readback"], failure["R7_selected_retained_at_readback"]]}))
