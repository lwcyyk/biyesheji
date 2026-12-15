"""Source-pinned arithmetic verification; no candidate import or process dispatch."""
from pathlib import Path
from hashlib import sha256
import json

HERE = Path(__file__).resolve().parent
BASE = HERE.parent

def ref(path):
    body = path.read_bytes()
    return {"path": str(path), "bytes": len(body), "sha256": sha256(body).hexdigest()}

def pinned(path, digest):
    item = ref(path)
    assert item["sha256"] == digest, str(path)
    return item

def main():
    root = BASE / "G2_V572_ROOT_S_ISSUER_BINDING_V1/ROOT/root_candidate.c"
    core = root.with_name("core_trace_guard_diagnostic.c")
    deferred = Path(r"D:\毕业设计\auth-lifecycle\native\g2_deferred_receipt_publication_v1.h")
    sources = {
        "root": pinned(root, "110643f0d911ce63c45d64cf7e92c31ccc7a3d1f33635cf93b04d428ddd46508"),
        "core": pinned(core, "d1e593207dc5e4390a70663d23737c57675ec9093eab8f60bd1558a81d191b2d"),
        "deferred": pinned(deferred, "e4cd584feffb0a1ac780e3231d8a499f3fa9bad0d4692a66d330e7982404a851"),
    }
    bound_path = BASE / "G2_V578_ROOT_RECEIPT_SERIALIZER_PROOF_V1/bound.actual.json"
    pinned(bound_path, "c3a7f30242ca55b497c0d9271e95a4bacfa60276d6994a5b5579b3f23be7f3a4")
    n = json.loads(bound_path.read_bytes())["current_body_upper"]
    assert n == 128513
    write_chunks = (n + 8191) // 8192
    read_chunks = (n + 131071) // 131072
    claim = {"schema": "g2-deferred-receipt-readback/1", "manifest_sha256": "0" * 64,
             "file_id": "0" * 48, "bytes": n, "body_sha256": "0" * 64}
    claim_bytes = len((json.dumps(claim, separators=(",", ":")) + "\n").encode("ascii"))
    assert claim_bytes == 286
    rows = []
    for live in range(65):
        for descriptor in (0, 1):
            ordinary = 16 + write_chunks + read_chunks + live + descriptor
            delayed = 27 + write_chunks + live + descriptor
            rows.append({"live": live, "descriptor": descriptor,
                         "arithmetic_ordinary": ordinary, "arithmetic_deferred": delayed,
                         "one_free_slot_possible_with_zero_pending": live + 1 <= 64})
    possible = [r for r in rows if r["one_free_slot_possible_with_zero_pending"]]
    envelopes = {"ordinary": max(r["arithmetic_ordinary"] for r in rows),
                 "deferred": max(r["arithmetic_deferred"] for r in rows)}
    success = {"ordinary": max(r["arithmetic_ordinary"] for r in possible),
               "deferred": max(r["arithmetic_deferred"] for r in possible)}
    assert envelopes == {"ordinary": 98, "deferred": 108}
    assert success == {"ordinary": 97, "deferred": 107}
    costs = {}
    for branch, value in success.items():
        costs[branch] = {"selected_calls_upper": value, "trace_rows_upper": value + 1,
                         "native_entries_upper": 6 * value + 2, "clock_reads_upper": 3 * value + 2,
                         "conservative_native_envelope": 6 * envelopes[branch],
                         "conservative_clock_envelope": 3 * envelopes[branch]}
        assert costs[branch]["native_entries_upper"] <= costs[branch]["conservative_native_envelope"]
        assert costs[branch]["clock_reads_upper"] <= costs[branch]["conservative_clock_envelope"]
    metadata_identity = 24 + 24 + 8 + 2 * (512 + 4)
    assert metadata_identity == 1088
    result = {
        "schema": "g2-v579-source-post-snapshot-tariff/2",
        "state": "PASS_SCOPED_SOURCE_ARITHMETIC_WITH_REVIEWED_FINITE_FAILURE_ARGUMENT",
        "sources": sources, "body_bound": ref(bound_path), "body_upper": n,
        "write_chunks": write_chunks, "ordinary_hash_chunks": read_chunks,
        "claim_upper_at_body_bound": claim_bytes, "arithmetic_outer_selected_envelopes": envelopes,
        "reachable_success_premise": "L + pending_untracked + 1 <= handle_cap <= 64; hence L <= 63",
        "finite_failure_costs": costs,
        "close_admission_retry_extra": {"native_entries": 2, "clock_reads": 2, "trace_rows": 1,
                                        "source_read_requests": 0, "write_requests": 0},
        "request_bytes_upper": {
            "ordinary": {"source_read": n + 1, "metadata": 2 * metadata_identity + 48, "write": n},
            "deferred_producer": {"source_read": claim_bytes + 1, "metadata": 3 * metadata_identity + 96,
                                  "write": n + claim_bytes},
            "independent_keeper_body_read_additional": n + 1,
        },
        "receipt_files": {"ordinary_success": 1, "deferred_success": 2,
                          "ordinary_failure_range": [0, 1], "deferred_failure_range": [0, 2]},
        "unknown_subtree": {"branch": "ordinary_only", "replaces_release_all": True,
                            "extra_selected_and_native": 1, "publication_plus_sleep_selected_upper": 34,
                            "custody_duration": "UNKNOWN", "original_ROOT_terminal": "UNKNOWN"},
        "model_scope": "130 arithmetic combinations; source-reviewed premises; zero OS candidate runs",
        "capacity_model_cases": len(rows),
        "review_independence": "same-family", "acceptance_status": "provisional",
        "checker_independently_reviewed": False,
        "full_R7_R8": "OPEN", "full_R1_R8": "OPEN", "formal_resource_approved": False,
        "formal_native_starts": 0, "formal_native_remaining": 1,
        "candidate_source_or_cap_changes": 0, "candidate_process_starts": 0,
        "limits": ["complete pre-snapshot consumption and all-actor joint resource admission OPEN",
                   "independent keeper authority/readback plus raw/failure retention costs OPEN",
                   "post-snapshot implicit OS allocations and UNKNOWN custody lifetime OPEN"],
    }
    with (HERE / "tariff.source.actual.v2.json").open("x", encoding="utf-8", newline="\n") as out:
        json.dump(result, out, ensure_ascii=True, indent=2)
        out.write("\n")
    print(json.dumps({"state": result["state"], "costs": costs, "candidate_process_starts": 0}))

if __name__ == "__main__":
    main()
