"""Bind thesis claims to frozen receipts and recompute their cited differences."""

import hashlib
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RESULT = ROOT / "G2_THESIS_EVIDENCE_INDEX_V3.json"
INPUTS = {
    "cc02": ("CC02_FORMAL_ACTUAL_TWO_CASE_FINAL_ACCEPTANCE_V2.json",
             "566b3f5fb8174cfd835f7d03b4c527e63ac190283b26a8d6bd0dfe21abc6ebcc"),
    "transfer": ("R56_V3_EMPIRICAL_ACCEPTANCE_V1.json",
                 "545a79b2c7546915276468d737441eb12873dda6443c0cc5f2e33e4bacfd216d"),
    "working_set": ("G2_PRE_RESUME_WS_CURRENT_BUILD_V2_ACCEPTANCE.json",
                    "cf13d98c0e5702b5dab8dadcc558cc2815c681b9f0f4d36472c83ac402cc53eb"),
    "pinned_read": ("R56_DIRECT_V23_PINNED_READ_ACCEPTANCE_V1.json",
                    "43a1c36f930b6daa279050fa7f93dd273ca25b0fe0ecbc3d7c912e92b874fa5e"),
    "commit": ("G2_JOB_COMMIT_COMPONENT_ACCEPTANCE_V1.json",
               "a34819ba7cfd4deabc3dbde986ed49b8b0f771d34c22839b845dd9d0b50f22a8"),
    "protected_images": ("G2_V415_PROTECTED_CODE_AND_DRAFT_ACCEPTANCE_V1.json",
                         "cf4bf87bb887fb83589348cc6f3e12183c6b57f25d1c6c9db50bdbd2e9c430de"),
    "diagnostic_entry": ("G2_V416_KEEPER_ENTRY_DIAGNOSTIC_ACCEPTANCE_V1.json",
                         "87aac52d1dfd2ee1ecabe6892dcb96ba767f53f9242f8da44f4e7dfa2e46111e"),
    "entry_capacity": ("G2_V418_R6_ALLOCATION_FRONTIER_ACCEPTANCE_V1.json",
                       "3fe54d620e24c7bf0a152a883509c64511102d5f3f86fe19ffbbf98e2e91e417"),
    "pipe": ("G2_V422_ENTRY_PIPE_LATE_RETURN_ACCEPTANCE_V1.json",
             "eb70e0206da721abd5adbaa7c22ef6c5a96d10fe3a783e1bfc694f8000fb3127"),
    "terminal": ("G2_V423_OUTER_TERMINAL_EPOCH_ACCEPTANCE_V1.json",
                 "fac25b97db8fc2545f2edd71e69bac2996fa3032ccce520cdaf0bf53adf338c0"),
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pin(path):
    body = path.read_bytes()
    return {"path": str(path), "bytes": len(body), "sha256": sha(body)}


def checked(path, expected):
    body = path.read_bytes()
    assert sha(body) == expected, path
    return json.loads(body)


def linked(reference):
    path = Path(reference["path"])
    assert ROOT in path.parents and pin(path) == reference
    return json.loads(path.read_bytes())


def main():
    assert not RESULT.exists()
    docs, refs = {}, {}
    for key, (name, digest) in INPUTS.items():
        path = ROOT / name
        docs[key] = checked(path, digest)
        refs[key] = pin(path)
    recovery = docs["cc02"]
    checks = {row["check"]: row["state"] for row in recovery["checks"]}
    assert len(recovery["checks"]) == 156 and all(row["state"] == "PASS" for row in recovery["checks"])
    for case in ("CASE_A", "CASE_B"):
        assert checks[f"{case} exact early resource refusal"] == "PASS"
        assert checks[f"{case} independent fresh recovery exact bytes"] == "PASS"
        assert checks[f"recovery:{case} original terminal, EOF, closed"] == "PASS"
    assert [row["case"] for row in recovery["formal_cases"]] == ["CASE_A", "CASE_B"]

    sources = docs["transfer"]
    assert sources["keeper_sources_first_final_closed"] == 109 and sources["independent_copy_final_live"] == 0
    assert sources["all_originals_terminal"] and sources["all_streams_EOF"]
    assert sources["V3_attempts_started"] == 1 and sources["V3_remaining"] == sources["formal_source_read_credit"] == 0
    diagnostic = docs["diagnostic_entry"]["new_cases"]
    assert diagnostic["good"]["frame_bound"] and not diagnostic["bad"]["frame_bound"]
    assert diagnostic["bad"]["entry_exit"] == 4
    assert diagnostic["good"]["closed_inherited"] == diagnostic["bad"]["closed_inherited"] == 25
    for row in diagnostic.values():
        assert linked(row["receipt"])["original_keeper_handle_closed"]
    images = docs["protected_images"]
    assert images["protected_code_publications"] == 3 and images["publication_and_runtime_issuers_are_distinct"]
    assert len({row["identity"] for row in images["actual_code_files"].values()}) == 3
    assert all(row["win32"] == 5 for row in images["windows_ordinary_write_open_denials"])

    io = docs["pinned_read"]["actual"]
    first = io["comparison"]["V22_DOUBLE_READ"]
    second = io["comparison"]["V23_PINNED_READ"]
    diff = {key: first[key] - second[key] for key in first}
    assert diff == io["observed_reduction"]
    assert diff["explicit_calls"] == 14 and diff["explicit_requests"] == 62479
    assert diff["body_and_eof_requests"] == io["input"]["bytes"] + 1
    assert docs["pinned_read"]["quota"]["local_control_starts"] == 1
    frontier = docs["entry_capacity"]["case_lengths"]
    assert {(a["entry_rows"], a["joint_margin_under_old_outer"]) for a in frontier} == {
        (653, 84), (654, -69), (1000, -53007)}
    assert frontier[-1]["max_outer_if_every_other_named_term_fixed"] == 29937
    assert docs["entry_capacity"]["interpretation"]["actual_joint_runtime_overrun"] == "UNKNOWN"

    memory = docs["working_set"]
    for row in memory["cases"]:
        assert row["peak_working_bytes"] - row["limit"]["maximum"] == 4096
        assert row["limit"]["maximum"] == (32 << 20) and row["touched_bytes"] == (48 << 20)
        assert all(stream["eof"] for stream in row["streams"].values())
    assert len(memory["cases"]) == 2 and memory["R5_tree_continuous_enforcement"] == "UNKNOWN"
    commit = docs["commit"]
    phases = {step["step"]: step for step in commit["documented_phases"]}
    assert not phases["JOINT"]["committed"] and phases["JOINT"]["win32"] == 1455
    assert phases["AFTER"]["committed"] and phases["AFTER"]["requested"] == phases["JOINT"]["requested"]
    assert not phases["SINGLE"]["committed"] and phases["SINGLE"]["win32"] == 1455
    d = commit["resource_attribution"]
    assert d["reported_peak_job"] - d["joint_limit"] == d["peak_over_reported_job_setting"] == 28602368
    assert commit["whole_experiment_integrity"] == "UNKNOWN_NO_RETRY"
    assert not any(commit["role_terminal"]["B"][stream]["eof"] for stream in ("stdout", "stderr"))

    measurement = linked(docs["pipe"]["measurement"])
    assert measurement["state"] == "OBSERVED_NATIVE_LATE_RETURN_WITH_FULL_PRE_CUTOFF_PEEK"
    assert measurement["return_late_ms"] == 201.7581 and measurement["stdout_bytes_equal"] == 196656
    assert measurement["original_delayed_capture_classification_retained"] == "UNKNOWN_NO_RETRY"
    assert measurement["results"]["early_exit"] == 0 and measurement["results"]["late_exit"] == 2
    runs = [linked(row["evidence"]) for row in docs["terminal"]["actual"].values()]
    assert len(runs) == 3 and {row["verdict"] for row in runs} == {
        "TIMELY_LOCAL_COMPLETION_OBSERVED", "LATE_TERMINAL_PROVED", "UNKNOWN"}
    # Use actual raw bytes in addition to digest equality.
    directory = ROOT / "G2_V423_OUTER_TERMINAL_EPOCH_V1"
    projection = []
    for row in runs:
        streams = tuple((directory / (row["schedule"] + "." + tag + ".raw")).read_bytes()
                        for tag in ("stdout", "stderr"))
        assert all(sha(raw) == row[tag]["sha256"] for raw, tag in zip(streams, ("stdout", "stderr")))
        projection.append((row["exit"], *streams))
    assert len(set(projection)) == 1 and projection[0][0] == 0
    assert next(row for row in runs if row["verdict"] == "LATE_TERMINAL_PROVED")["waits"][0]["result"] == 258

    final = {
        "schema": "g2-engineering-evidence-to-thesis/3",
        "state": "ANALYZED_SCOPED_CASES_FORMAL_G2_INCOMPLETE",
        "sources": refs,
        "claim_links": {
            "pre_Writer_recovery_in_two_cases": ["cc02"],
            "scoped_continuous_custody_and_separate_protected_publication": [
                "transfer", "diagnostic_entry", "protected_images"],
            "body_read_efficiency_and_conditional_joint_capacity": ["pinned_read", "entry_capacity"],
            "working_set_and_commit_are_different_observations": ["working_set", "commit"],
            "complete_raw_payload_does_not_fix_deadline_verdict": ["pipe", "terminal"],
        },
        "note": "Checks and sources describe validation coverage, not independent replications.",
        "validated_deltas": {"pinned_read": diff, "WS_over_setting_each": 4096, "job_peak_over_setting": 28602368,
                             "entry_conditional_joint_1000_row_gap": 53007, "observed_late_write_return_ms": 201.7581},
        "projection_counterexample": {
            "input_family": "three fixed local process schedules with identical exit code and raw stdout/stderr",
            "measurement": "ability to distinguish deadline states using the observed inputs",
            "equal_observations": ["exit", "stdout_raw", "stderr_raw"],
            "distinct_expected_states": ["timely local completion", "proven late terminal", "unknown"],
            "baseline_cannot_discriminate_equal_projection": True,
            "existing_general_reference": "Independent original process handles with bracketing monotonic time samples",
            "novelty_claim_against_the_general_reference": False,
        },
        "retained_unknown": ["V412 B dual EOF", "V422 original delayed fixture classification", "formal full bounds"],
        "causal_scope": "Fixed machine and builds, single observation per case unless the original artifact records otherwise.",
        "reproducibility": "CANNOT_VERIFY_REPEATED_RUN_NOT_PERFORMED; original executable commands and raw evidence retained",
        "scope_status": {"formal_native_starts": 0, "formal_native_remaining": 1,
                         "R56_14_20": "NOT_RUN", "original_28_54": "NOT_RUN", "full_G2": "INCOMPLETE"},
        "new_experiment_starts": 0,
    }
    raw = (json.dumps(final, indent=2, ensure_ascii=False) + "\n").encode()
    with RESULT.open("xb", buffering=0) as record:
        assert record.write(raw) == len(raw)
        os.fsync(record.fileno())
    print(json.dumps({"state": final["state"], "verified_claims": len(final["claim_links"]),
                      "frozen_source_receipts": len(refs), "new_experiment_starts": 0}))


if __name__ == "__main__":
    main()
