"""Reconcile expanded image/source custody and four child records."""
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
assert len(images) == 19 and len(extras) == len(planned) == 74
assert not set(images) & set(extras) and set(extras) == set(planned)
assert all(row["protected"] and not row["ordinary_mask"] & 0xD0156 for row in images.values())
for key, row in extras.items():
    ref = planned[key]
    assert row["sha256"] == ref["sha256"] and row["bytes"] == ref["bytes"]
    if ref["category"] != "UNPROTECTED_FIXTURE":
        assert row["identity"] == ref["expected_identity"] and row["protected"]
        assert row["owner"] in ("S-1-5-18", "S-1-5-32-544", "S-1-5-80-956008885-3418522649-1831038044-1853292631-2271478464")
        assert not row["ordinary_mask"] & 0xD0156
categories = {name: sum(row["category"] == name for row in extras.values()) for name in (
    "PROTECTED_RUNTIME_SOURCE", "PROTECTED_V9_SOURCE", "PROTECTED_PROJECT_INPUT", "UNPROTECTED_FIXTURE")}
assert categories == {"PROTECTED_RUNTIME_SOURCE": 55, "PROTECTED_V9_SOURCE": 15,
                      "PROTECTED_PROJECT_INPUT": 3, "UNPROTECTED_FIXTURE": 1}
for extra_image in plan["additional_images"]:
    observed = images[extra_image["path"].casefold()]
    assert observed["identity"] == extra_image["identity"] and observed["sha256"] == extra_image["sha256"]
held = set(images) | set(extras)
role_rows = {}
for name, row in roles.items():
    final = row["final"]
    assert row["state"] == "TERMINAL_CAPTURED" and row["exit"] == 0 and not row["timeout"]
    assert row["stderr_bytes"] == 0 and row["communicate_completed"] and row["original_handle_closed"]
    assert row["original_fingerprint"]["pid"] == row["pid"] and row["original_fingerprint"]["exited"] == 0
    assert final["probe"]["role"] == name and final["probe"]["loader_default_closed"]
    assert final["probe"]["formal_admission_called"] is False and final["probe"]["driver_main_called"] is False
    assert final["probe"]["driver_guard_hits"] == (1 if name == "W" else 0)
    assert not final["ctypes_loaded"] and final["mapping"]["negative_ntstatus"] == 0xC00000D4
    assert len(row["mapped_rows"]) == 19 and {x["path"].casefold() for x in row["mapped_rows"]} == set(images)
    for item in row["mapped_rows"]:
        assert item["identity"] == images[item["path"].casefold()]["identity"] and item["same_ntstatus"] == 0
        assert item["section_access"] == 4 and item["inheritance_cleared"] and item["view_unmapped"] and item["section_closed"]
    coverage = final["module_source_coverage"]
    assert coverage["source_path_count"] == 93 and not coverage["unheld_origins"]
    assert not coverage["relative_origins"] and not coverage["existing_caches"]
    assert all(item["path"].casefold() in held for item in coverage["origins"])
    role_rows[name] = {"pid": row["pid"], "distinct_origin_paths": len({x["path"].casefold() for x in coverage["origins"]}),
                       "frozen_or_builtin_entries": len(coverage["frozen_or_builtin"]), "unheld": 0,
                       "existing_caches": 0, "same_backing_checks": 19, "exit": row["exit"]}
parts = {"keeper_sdk_read_requests": parent["counter"]["read_bytes"],
         "child_named_source_read_requests": sum(row["final"]["explicit_source_read_requested"] for row in roles.values()),
         "child_image_query_buffers": sum(row["final"]["image_observation"]["explicit_buffer_requests"] for row in roles.values()),
         "child_mapping_query_buffers": sum(len(row["mapped_rows"]) * 60 for row in roles.values()),
         "child_stdin_high_level_caps": 4 * 32769}
assert parts == {"keeper_sdk_read_requests": 24436449, "child_named_source_read_requests": 758120,
                 "child_image_query_buffers": 172048, "child_mapping_query_buffers": 4560,
                 "child_stdin_high_level_caps": 131076}
subtotal = sum(parts.values())
assert subtotal == 25502253
result = {"schema": "r56-v9-expanded-custody-audit/1", "state": "PASS_SCOPED_RECONCILIATION",
          "input_sha256": hashlib.sha256(raw).hexdigest(), "source_plan_sha256": hashlib.sha256(plan_raw).hexdigest(),
          "held_images": 19, "additional_source_categories": categories, "roles": role_rows,
          "same_backing_checks": 76, "mismatch_controls": 4, "keeper_calls": parent["counter"]["calls"],
          "keeper_peak_tracked_handles": parent["peak_handles"], "partial_request_account": parts,
          "partial_subtotal": subtotal, "remaining_before_other_costs": 33554432 - subtotal,
          "formal_native_starts": 0, "failed_w_workload_rerun": False,
          "scope_limit": "four import-only probes, ordinary keeper and unprotected fixture; full dynamic closure, issuer and total budget unproved"}
with (here / "audit_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, ensure_ascii=False, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "same": 76, "subtotal": subtotal,
                  "remaining": result["remaining_before_other_costs"], "peak": parent["peak_handles"]}))
