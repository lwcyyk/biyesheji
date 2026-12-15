"""Reconcile one prebirth custody fixture and module-origin observations."""
import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
raw = (here / "actual.json").read_bytes()
record = json.loads(raw)
plan_raw = (here / "source_plan.json").read_bytes()
plan = json.loads(plan_raw)
assert record["state"] == "PASS_SCOPED_COMPONENT" and record["parent_exit"] == 0
parent, roles = record["parent"], record["parent"]["children"]
assert parent["state"] == "PASS_SCOPED_COMPONENT" and set(roles) == {"ROOT", "H", "L", "W"}
assert parent["source_handles_held_through_all_children"] and parent["section_handles_held_through_all_children"]
assert parent["additional_sources_held_through_all_children"]
assert parent["live_after"] == parent["retained"] == parent["file_pending"] == 0
images = {row["path"].casefold(): row for row in parent["sources"]}
extras = {row["path"].casefold(): row for row in parent["additional_sources"]}
planned = {row["path"].casefold(): row for row in plan["sources"]}
assert len(images) == 17 and len(extras) == len(planned) == 70
assert not set(images) & set(extras) and set(extras) == set(planned)
assert all(row["protected"] and not row["ordinary_mask"] & 0xD0156 for row in images.values())
for key, row in extras.items():
    reference = planned[key]
    assert row["sha256"] == reference["sha256"] and row["bytes"] == reference["bytes"]
    if reference["category"] != "UNPROTECTED_FIXTURE":
        assert row["identity"] == reference["expected_identity"] and row["protected"]
        assert row["owner"] in ("S-1-5-18", "S-1-5-32-544", "S-1-5-80-956008885-3418522649-1831038044-1853292631-2271478464")
        assert not row["ordinary_mask"] & 0xD0156
categories = {name: sum(row["category"] == name for row in extras.values()) for name in (
    "PROTECTED_RUNTIME_SOURCE", "PROTECTED_V9_SOURCE", "PROTECTED_PROJECT_INPUT", "UNPROTECTED_FIXTURE")}
assert categories == {"PROTECTED_RUNTIME_SOURCE": 51, "PROTECTED_V9_SOURCE": 15,
                      "PROTECTED_PROJECT_INPUT": 3, "UNPROTECTED_FIXTURE": 1}
held = set(images) | set(extras)
observed = {}
for name, row in roles.items():
    final = row["final"]
    assert row["exit"] == 0 and not row["timeout"] and row["stderr_bytes"] == 0
    assert row["communicate_completed"] and row["original_handle_closed"]
    assert final["probe"]["role"] == name and final["probe"]["loader_default_closed"]
    assert final["probe"]["formal_admission_called"] is False and final["probe"]["driver_main_called"] is False
    assert final["probe"]["driver_guard_hits"] == (1 if name == "W" else 0)
    assert not final["ctypes_loaded"] and final["mapping"]["negative_ntstatus"] == 0xC00000D4
    assert len(row["mapped_rows"]) == 17
    for item in row["mapped_rows"]:
        source = images[item["path"].casefold()]
        assert item["identity"] == source["identity"] and item["same_ntstatus"] == 0
        assert item["section_access"] == 4 and item["inheritance_cleared"] and item["view_unmapped"] and item["section_closed"]
    coverage = final["module_source_coverage"]
    assert coverage["source_path_count"] == 87 and not coverage["unheld_origins"]
    assert not coverage["relative_origins"] and not coverage["existing_caches"]
    assert all(item["path"].casefold() in held for item in coverage["origins"])
    assert all(item["origin_kind"] in ("built-in", "frozen") for item in coverage["frozen_or_builtin"])
    observed[name] = {"pid": row["pid"], "module_origin_entries": len(coverage["origins"]),
                      "distinct_origin_paths": len({item["path"].casefold() for item in coverage["origins"]}),
                      "frozen_or_builtin_entries": len(coverage["frozen_or_builtin"]),
                      "unheld_origins": 0, "existing_caches": 0, "same_backing_checks": 17,
                      "actual_stdin_bytes": final["mapping"]["stdin_bytes"]}
parts = {"keeper_sdk_read_requests": parent["counter"]["read_bytes"],
         "child_named_source_read_requests": sum(row["final"]["explicit_source_read_requested"] for row in roles.values()),
         "child_image_query_buffers": sum(row["final"]["image_observation"]["explicit_buffer_requests"] for row in roles.values()),
         "child_mapping_query_buffers": sum(len(row["mapped_rows"]) * 60 for row in roles.values()),
         "child_stdin_high_level_caps": 4 * 32769}
assert parts == {"keeper_sdk_read_requests": 24029865, "child_named_source_read_requests": 758120,
                 "child_image_query_buffers": 155664, "child_mapping_query_buffers": 4080,
                 "child_stdin_high_level_caps": 131076}
subtotal = sum(parts.values())
assert subtotal == 25078805
result = {"schema": "r56-v9-prebirth-custody-audit/1", "state": "PASS_SCOPED_RECONCILIATION",
          "input_sha256": hashlib.sha256(raw).hexdigest(), "source_plan_sha256": hashlib.sha256(plan_raw).hexdigest(),
          "held_image_sources": len(images), "additional_source_categories": categories,
          "roles": observed, "same_backing_checks": 68, "mismatch_controls": 4,
          "keeper_calls": parent["counter"]["calls"], "keeper_peak_tracked_handles": parent["peak_handles"],
          "partial_request_account": parts, "partial_subtotal": subtotal,
          "remaining_before_other_costs": 33554432 - subtotal,
          "excluded": "keeper preinitialization, Python bootstrap absences/caches beyond observed snapshot, native pipe requests, outputs, full workload, failures and cleanup",
          "formal_joint_budget": "UNKNOWN", "formal_native_starts": 0,
          "scope_limit": "observed module paths and mapped images, ordinary keeper, fixture source is not protected; full dynamic closure and preexisting writable maps unproved"}
with (here / "audit_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, ensure_ascii=False, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "subtotal": subtotal,
                  "remaining": result["remaining_before_other_costs"], "peak_handles": parent["peak_handles"]}))
