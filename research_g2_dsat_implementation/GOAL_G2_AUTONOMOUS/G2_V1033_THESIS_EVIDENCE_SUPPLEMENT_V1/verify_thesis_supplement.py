"""Verify the frozen roots and selected quantitative claims in the V5 supplement."""

import argparse
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PAPER = HERE / "G2_THESIS_EVIDENCE_SUPPLEMENT_V5.md"
INDEX = HERE / "thesis_supplement_evidence_index.actual.json"
SOURCES = {
    "close": ("G2_V1020_NATIVE_MANAGER_WIN32_RECEIPT_TAIL_V1/win32_receipt_tail_controls.actual.json",
              "f2948139e05709bb5130d9017f6796896f1d8b2ff66bc84cbe33f362f35695c7"),
    "pipe": ("G2_V1024_NATIVE_MANAGER_WIN32_DUAL_STREAM_TAIL_V1/dual_stream_tail_controls.actual.json",
             "1cb406e200b0d91e7463c8e22fad3a092c65da48b1b5a628a55ce2f28b4a964a"),
    "retest": ("G2_V1028_NATIVE_MANAGER_CANDIDATE_DUAL_STREAM_COST_V1/candidate_dual_stream_cost.actual.json",
               "2ffbea79920435998abba9b760cbe9382021d29007ed83a13bcb81a3246340fa"),
    "W": ("G2_V947_R56_V941_CURRENT_SERIAL_LEASE_CHAIN_V1/independent_acceptance.actual.json",
          "46025c05add62713e3ccdb83cdc6147cbe6bebee681528f342d1a3712f89f020"),
    "W_reads": ("G2_V1031_R56_V941_ISSUER_ORIGINAL_AND_CONTROL_PEEK_JOIN_V1.actual.json",
                "f8879343fb5d50ba2fabac16103f533ac7446b88f4fa40689cf0ec2f40a4fa5a"),
    "R56_projection": ("G2_V1002_R56_CURRENT_V941_FORMAL_TOPOLOGY_R2_REBIND_V1/R56_current_conditional_topology.actual.json",
                       "ce345ad68f6614a2d8a4d3ea25046106d149d6f5dd89cce52c79ee3e3fcdf1b7"),
    "R47_cutoff": ("G2_V997_R47_R997_FAILURE_FRAME_LIVE_CUTOFF_CONTROL_V1/failure_frame_live_cutoff.actual.json",
                   "f01a1bfba7a118a11437a8b31d0fd8e22520bf7b4bfad6021462f23fb2225b80"),
    "R47_reads": ("G2_V1032_R47_R997_SAME_ATTEMPT_TIMEOUT_OWNER_BUDGET_V1.actual.json",
                  "393ccbf702ef8006e2db82b755cd572e049b1effb01cb38efae709f33f6e1d36"),
    "acceptance": ("G2_V1030_PARTIAL_ACCEPTANCE_V1.json",
                   "495e6f43ec0aafdfdc441daa5cc8db77cfbf2637e06a2cdfbfdf8d670e535893"),
    "ledger": ("G2_V1030_PARTIAL_LEDGER_V1.json",
               "0c34ab1a9d75f296b15e7fe9cb740079409e241b12d0ee262f18998c1abfc3b4"),
}


def load_sources(paper_text):
    records, references = {}, {}
    for name, (relative, expected) in SOURCES.items():
        raw = (ROOT / relative).read_bytes()
        assert sha256(raw).hexdigest() == expected, relative
        assert f"(../{relative})" in paper_text, relative
        records[name] = json.loads(raw)
        references[name] = {"path": relative, "bytes": len(raw), "sha256": expected}
    return records, references


def verify(records, text):
    closure = records["close"]["cases"]
    sufficient = closure["first_partial"]
    short = closure["first_partial_one_tail_call_short"]
    marker = "management.unknown.json"
    assert [case["selected_tail_meter"]["tail_calls"] for case in (sufficient, short)] == [42, 41]
    assert sufficient["files"][marker]["bytes"] == short["files"][marker]["bytes"] == 254
    assert sufficient["files"][marker]["sha256"] == short["files"][marker]["sha256"]
    assert marker not in sufficient["writer_unclosed_at_observation"] and marker in short["writer_unclosed_at_observation"]
    assert short["files"][marker]["read_close_confirmed"]

    pipe = records["pipe"]
    pipe_cases = pipe["cases"]
    dense, fragmented = (pipe_cases[key] for key in ("dense_same_bytes", "fragmented_same_bytes"))
    new_fragmented = records["retest"]["cases"]["fragmented_same_bytes"]
    for lane in ("stdout", "stderr"):
        raw_values = [case["lanes"][lane]["raw"]["sha256"] for case in (dense, fragmented, new_fragmented)]
        assert len(set(raw_values)) == 1
        assert all(case["lanes"][lane]["EOF"] and case["lanes"][lane]["reader_close_confirmed"]
                   for case in (dense, fragmented, new_fragmented))
    counts = [(case["meter"]["tail_calls"], case["meter"]["tail_read_requests"])
              for case in (dense, fragmented, new_fragmented)]
    assert counts == [(7, 2560), (1029, 525824), (3079, 9279)]
    assert round(fragmented["elapsed_ns"] / 1_000_000) == round(new_fragmented["elapsed_ns"] / 1_000_000_000) == 26
    deadline = pipe["deadline_control"]
    assert deadline["read_file_entered_ns"] < deadline["cutoff_ns"] < deadline["read_file_returned_ns"]
    assert not deadline["done_after_cutoff_before_writer_closed"] and deadline["EOF_returned_after_writer_close"]
    assert deadline["selected_close_issue"] == "CC02_DEADLINE"

    workload, w_reads = records["W"], records["W_reads"]
    assert [workload[k] for k in ("template_count", "variant_count", "fault_arms", "callbacks")] == [14, 20, 37, 66]
    assert workload["W_witness"] == w_reads["ordinary_workload_verified"]["same_W_witness"]
    added = w_reads["added_issuer_peek_read_requests"] + w_reads["added_ROOT_H_L_peek_read_requests"]
    assert added == 924 and w_reads["before_selected_ordinary_read_requests"] + added == 27_061_210
    assert w_reads["ordinary_selected_read_requests"] == 27_061_210
    assert w_reads["W_role_BUILTIN_PeekNamedPipe_calls_unpriced"] == 6
    outer = w_reads["current_outer_qualification"]
    old, new = outer["legacy_protected_guard"], outer["V947_issuer_original"]
    assert old["pid"] != new["pid"] and old["created"] != new["created"] and not outer["same_original_join"]
    projection = records["R56_projection"]
    assert projection["conditional_selected_range_requests"] == [33_675_714, 33_675_718]
    assert [value - 32 * 1024 * 1024 for value in projection["conditional_selected_range_requests"]] == [121_282, 121_286]
    assert projection["actual_formal_overrun"] == "UNKNOWN"

    cutoff, r47 = records["R47_cutoff"], records["R47_reads"]
    assert cutoff["archive_tail"]["same_original_failure_frame_bytes"] == 628
    assert cutoff["archive_tail"]["marker_read_close_seconds"] == r47["V997_R8_observed"]["marker_close_elapsed_s"] == 90.8798772
    assert sum(r47["selected_R2_requested_bytes_by_disjoint_item"].values()) == r47["selected_R2_requested_bytes_total"] == 49_167_562
    assert sum(r47["R7_selected_retained_bytes"].values()) == r47["R7_selected_retained_total"] == 316_098
    assert r47["R6_witness"]["final_frame_confirmed_bytes"] == 14_642
    assert r47["T20"]["ordinary_model_phase_files_present"] == 8 and r47["T20"]["supervisor_same_attempt_T20_readback"] == "UNKNOWN"
    assert r47["V997_R8_observed"]["archive_disposition"] == "UNKNOWN_NO_RETRY"

    acceptance, ledger = records["acceptance"], records["ledger"]
    assert ledger["state"] == "COMMITTED" and ledger["revision"] == acceptance["revision"] == "V1030"
    assert ledger["acceptance"]["sha256"] == SOURCES["acceptance"][1]
    assert (acceptance["formal_native_starts"], acceptance["formal_native_remaining"]) == (0, 1)
    assert acceptance["formal_R56"] == acceptance["formal_28_54"] == "NOT_RUN"
    assert all(value is None for value in acceptance["formal_approved_resources"].values())
    assert not acceptance["goal_complete"] and not acceptance["formal_dispatch_allowed"]

    exact_phrases = (
        "42 次收尾调用", "41 次", "254 字节", "7 次调用", "2,560 字节", "1,029 次", "525,824 字节",
        "9,279 字节", "3,079 次", "约 26 毫秒", "约 26 秒", "14 组", "20 变体", "37 次", "66 次",
        "924 字节", "27,061,210 字节", "6 次 CPython", "33,675,714–33,675,718 字节",
        "121,282–121,286 字节", "628 字节", "90.8798772 秒", "49,167,562 字节", "316,098 字节",
        "14,642 字节", "8 份 T20", "正式启动 0 次、剩余 1 次",
    )
    for phrase in exact_phrases:
        assert phrase in text, phrase
    return len(exact_phrases)


def main():
    options = argparse.ArgumentParser()
    options.add_argument("--write-index", action="store_true")
    args = options.parse_args()
    raw = PAPER.read_bytes()
    text = raw.decode("utf-8")
    records, references = load_sources(text)
    phrases = verify(records, text)
    index = {
        "schema": "g2-v1033-thesis-supplement-evidence-index/1",
        "state": "DETERMINISTIC_SUPPLEMENT_CHECKED_FORMAL_GOAL_OPEN",
        "paper": {"path": PAPER.name, "bytes": len(raw), "sha256": sha256(raw).hexdigest()},
        "sources": references,
        "exact_quantitative_phrases_checked": phrases,
        "formal_native_starts": 0, "formal_native_remaining": 1,
        "formal_R56": "NOT_RUN", "formal_R47": "NOT_RUN",
        "formal_complete": False, "new_trial_starts": 0,
    }
    expected = (json.dumps(index, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    if args.write_index:
        with INDEX.open("xb") as out:
            out.write(expected)
    else:
        assert INDEX.read_bytes() == expected, INDEX
    print(json.dumps({"roots_checked": len(references), "phrases_checked": phrases, "new_trial_starts": 0}))


if __name__ == "__main__":
    main()
