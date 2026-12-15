"""Reconcile all image identities and named requests in one V9 keeper run."""
import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
raw = (here / "actual.json").read_bytes()
record = json.loads(raw)
assert record["state"] == "PASS_SCOPED_COMPONENT" and record["parent_exit"] == 0
parent = record["parent"]
roles = parent["children"]
assert parent["state"] == "PASS_SCOPED_COMPONENT" and set(roles) == {"ROOT", "H", "L", "W"}
assert parent["source_handles_held_through_all_children"] and parent["section_handles_held_through_all_children"]
assert parent["live_after"] == parent["retained"] == parent["file_pending"] == 0
sources = {row["path"].casefold(): row for row in parent["sources"]}
assert len(sources) == 17
categories = {name: sum(row["category"] == name for row in sources.values())
              for name in ("SYSTEM", "PROTECTED_RUNTIME", "PROTECTED_V9_ABI")}
assert categories == {"SYSTEM": 12, "PROTECTED_RUNTIME": 4, "PROTECTED_V9_ABI": 1}
for row in sources.values():
    assert row["protected"] and not row["ordinary_mask"] & 0xD0156
    assert row["owner"] in ("S-1-5-18", "S-1-5-32-544", "S-1-5-80-956008885-3418522649-1831038044-1853292631-2271478464")

for name, row in roles.items():
    final = row["final"]
    assert row["exit"] == 0 and not row["timeout"] and row["stderr_bytes"] == 0
    assert row["communicate_completed"] and row["original_handle_closed"]
    assert final["probe"]["role"] == name and final["probe"]["loader_default_closed"]
    assert final["probe"]["formal_admission_called"] is False and final["probe"]["driver_main_called"] is False
    assert final["probe"]["driver_guard_hits"] == (1 if name == "W" else 0)
    assert final["ctypes_loaded"] is False and final["mapping"]["negative_ntstatus"] == 0xC00000D4
    assert len(row["mapped_rows"]) == 17 and len(final["mapping"]["rows"]) == 17
    assert {x["path"].casefold() for x in row["mapped_rows"]} == set(sources)
    assert {x["path"].casefold() for x in final["image_observation"]["images"]} == set(sources)
    for mapping in row["mapped_rows"]:
        source = sources[mapping["path"].casefold()]
        assert mapping["identity"] == source["identity"] and mapping["same_ntstatus"] == 0
        assert mapping["section_access"] == 4 and mapping["inheritance_cleared"]
        assert mapping["view_unmapped"] and mapping["section_closed"]

parts = {"keeper_sdk_read_requests": parent["counter"]["read_bytes"],
         "child_named_source_read_requests": sum(row["final"]["explicit_source_read_requested"] for row in roles.values()),
         "child_image_query_buffers": sum(row["final"]["image_observation"]["explicit_buffer_requests"] for row in roles.values()),
         "child_mapping_query_buffers": sum(len(row["mapped_rows"]) * 60 for row in roles.values()),
         "child_stdin_high_level_caps": 4 * 32769}
assert parts == {"keeper_sdk_read_requests": 21572353, "child_named_source_read_requests": 758120,
                 "child_image_query_buffers": 155664, "child_mapping_query_buffers": 4080,
                 "child_stdin_high_level_caps": 131076}
subtotal = sum(parts.values())
assert subtotal == 22621293
result = {"schema": "r56-v9-four-role-image-mapping-audit/1", "state": "PASS_SCOPED_RECONCILIATION",
          "input_sha256": hashlib.sha256(raw).hexdigest(), "source_categories": categories,
          "same_backing_checks": 68, "mismatch_controls": 4, "sections_closed": 68,
          "keeper_calls": parent["counter"]["calls"], "keeper_peak_tracked_handles": parent["peak_handles"],
          "named_partial_request_account": parts, "partial_subtotal": subtotal,
          "remaining_before_other_costs": 33554432 - subtotal,
          "excluded": "keeper/child initialization, native buffered-pipe request sizes, stdout/stderr, non-image sources, full role work, failures and cleanup",
          "formal_joint_budget": "UNKNOWN", "formal_native_starts": 0,
          "scope_limit": "one ordinary keeper and four non-formal children; no preexisting writable-map exclusion or full source trust"}
with (here / "audit_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "same": 68, "negative": 4,
                  "subtotal": subtotal, "remaining": result["remaining_before_other_costs"]}))
