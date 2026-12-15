"""Reconcile compression image mapping and the independent failure fixture."""
import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parent
raw = (here / "actual.json").read_bytes()
record = json.loads(raw)
six_raw = (root / "R56_DIRECT_V9_WORKLOAD_GAP_V1" / "six_source_actual.json").read_bytes()
six = json.loads(six_raw)
supervisor_raw = (root / "R56_SUPERVISOR_FAILURE_CAPTURE_REAL_V1" / "actual.json").read_bytes()
supervisor = json.loads(supervisor_raw)
assert record["state"] == "PASS_SCOPED_COMPONENT" and record["parent_exit"] == 0
parent, row = record["parent"], record["parent"]["children"]["W"]
final = row["final"]
assert len(parent["sources"]) == len(row["mapped_rows"]) == final["image_observation"]["count"] == 19
assert parent["source_handles_held_through_all_children"] and parent["section_handles_held_through_all_children"]
assert parent["live_after"] == parent["retained"] == parent["file_pending"] == 0
assert row["exit"] == 0 and not row["timeout"] and row["stderr_bytes"] == 0
assert row["communicate_completed"] and row["original_handle_closed"]
assert final["probe"]["driver_guard_hits"] == 1 and final["probe"]["driver_main_called"] is False
assert final["probe"]["formal_admission_called"] is False and not final["ctypes_loaded"]
assert final["mapping"]["negative_ntstatus"] == 0xC00000D4
sources = {item["path"].casefold(): item for item in parent["sources"]}
assert len(sources) == 19
assert all(item["protected"] and not item["ordinary_mask"] & 0xD0156 for item in sources.values())
mapped = {item["path"].casefold(): item for item in row["mapped_rows"]}
assert set(mapped) == set(sources)
for key, item in mapped.items():
    assert item["identity"] == sources[key]["identity"] and item["same_ntstatus"] == 0
    assert item["section_access"] == 4 and item["inheritance_cleared"] and item["view_unmapped"] and item["section_closed"]
extensions = {item["module"]: item for item in six["source_rows"] if item["module"] in ("_bz2", "_lzma")}
assert set(extensions) == {"_bz2", "_lzma"}
for item in extensions.values():
    observed = sources[item["path"].casefold()]
    assert observed["identity"] == item["identity"] and observed["sha256"] == item["sha256"]
assert supervisor["state"] == "PASS_SCOPED_COMPONENT" and supervisor["child"]["exit"] == 7
assert supervisor["child"]["original_handle_closed"] and supervisor["parse_error"] == "JSONDecodeError"
assert supervisor["both_streams_collected"] and supervisor["failed_w_workload_rerun"] is False
parts = {"keeper_sdk_read_requests": parent["counter"]["read_bytes"],
         "child_named_source_read_requests": final["explicit_source_read_requested"],
         "child_image_query_buffers": final["image_observation"]["explicit_buffer_requests"],
         "child_mapping_query_buffers": 19 * 60, "child_stdin_high_level_cap": 32769}
assert parts == {"keeper_sdk_read_requests": 21847079, "child_named_source_read_requests": 244735,
                 "child_image_query_buffers": 43012, "child_mapping_query_buffers": 1140,
                 "child_stdin_high_level_cap": 32769}
subtotal = sum(parts.values())
assert subtotal == 22168735
result = {"schema": "r56-compression-image-mapping-audit/1", "state": "PASS_SCOPED_RECONCILIATION",
          "mapping_actual_sha256": hashlib.sha256(raw).hexdigest(),
          "six_source_readback_sha256": hashlib.sha256(six_raw).hexdigest(),
          "supervisor_fixture_sha256": hashlib.sha256(supervisor_raw).hexdigest(),
          "image_sources": 19, "same_backing_checks": 19, "mismatch_controls": 1,
          "compression_extensions": [{"module": name, "path": item["path"], "identity": item["identity"]}
                                     for name, item in sorted(extensions.items())],
          "keeper_calls": parent["counter"]["calls"], "keeper_peak_tracked_handles": parent["peak_handles"],
          "partial_request_account": parts, "partial_subtotal": subtotal,
          "remaining_before_other_costs": 33554432 - subtotal,
          "formal_native_starts": 0, "failed_w_workload_rerun": False,
          "scope_limit": "one import-only mapping fixture and one harmless failure child; no W workload retry, issuer or full joint budget"}
with (here / "audit_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, ensure_ascii=False, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "images": 19, "subtotal": subtotal,
                  "remaining": result["remaining_before_other_costs"]}))
