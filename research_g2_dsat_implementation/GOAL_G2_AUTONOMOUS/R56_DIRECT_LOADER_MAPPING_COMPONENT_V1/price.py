"""Price named explicit requests in the completed image-mapping component."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
raw = (HERE / "actual.json").read_bytes()
record = json.loads(raw)
assert record["state"] == "PASS_SCOPED_COMPONENT"
parent = record["parent"]
children = parent["children"]
assert set(children) == {"ROOT", "H", "L"}
parent_read = parent["counter"]["read_bytes"]
source_requests = sum(row["final"]["explicit_source_read_requested"] for row in children.values())
image_buffers = sum(row["final"]["image_observation"]["explicit_buffer_requests"] for row in children.values())
mapping_buffers = sum(len(row["mapped_rows"]) * (4 + 56) for row in children.values())
stdin_high_level_caps = 3 * 32769
subtotal = parent_read + source_requests + image_buffers + mapping_buffers + stdin_high_level_caps
assert (parent_read, source_requests, image_buffers, mapping_buffers, stdin_high_level_caps, subtotal) == (
    21571293, 590189, 116748, 3060, 98307, 22379597)
result = {"schema": "r56-direct-loader-mapping-partial-price/1", "state": "PARTIAL_REQUEST_ACCOUNT",
          "input_sha256": hashlib.sha256(raw).hexdigest(), "parent_sdk_read_requests": parent_read,
          "child_source_requests": source_requests, "child_image_query_buffers": image_buffers,
          "child_mapping_query_buffers": mapping_buffers, "child_stdin_high_level_caps": stdin_high_level_caps,
          "subtotal": subtotal, "remaining_before_other_costs": 33554432 - subtotal,
          "parent_sdk_calls": parent["counter"]["calls"],
          "child_mapping_native_calls": sum(row["final"]["mapping"]["explicit_native_calls"] for row in children.values()),
          "actual_child_stdin_bytes": sum(row["final"]["mapping"]["stdin_bytes"] for row in children.values()),
          "excluded": "parent and child initialization, actual buffered-pipe native request sizes, stdout/stderr, other sources, W and failure cleanup",
          "whole_budget": "UNKNOWN", "formal_native_starts": 0}
with (HERE / "price_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps(result))
