"""Conditionally price the observed image paths and explicit probe requests."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
actual = HERE / "actual.json"
data = actual.read_bytes()
record = json.loads(data)
assert record["state"] == "PASS_SCOPED_COMPONENT"
maps = {}
source_requests = image_buffer_requests = source_calls = image_calls = metadata_stats = 0
for role, row in record["rows"].items():
    worker = row["worker"]
    images = worker["image_observation"]["images"]
    assert len(images) == 17 and all(item["state"] == "METADATA_ONLY" for item in images)
    maps[role] = {item["path"].casefold(): item["bytes"] for item in images}
    assert len(maps[role]) == len(images)
    source_requests += worker["explicit_source_read_requested"]
    source_calls += worker["explicit_source_calls"]
    image_buffer_requests += worker["image_observation"]["explicit_buffer_requests"]
    image_calls += worker["image_observation"]["native_calls"]
    metadata_stats += len(images)
assert maps["ROOT"] == maps["H"] == maps["L"]
image_body_bytes = sum(maps["ROOT"].values())
sentinel_bytes = len(maps["ROOT"])
subtotal = image_body_bytes + sentinel_bytes + source_requests + image_buffer_requests
assert (image_body_bytes, sentinel_bytes, source_requests, image_buffer_requests, subtotal) == (
    21390408, 17, 584045, 116748, 22091218)
result = {"schema": "r56-direct-loader-observed-path-price/1", "state": "CONDITIONAL_SUBTOTAL",
          "input_sha256": hashlib.sha256(data).hexdigest(), "roles": ["ROOT", "H", "L"],
          "same_named_image_paths": len(maps["ROOT"]), "image_metadata_lengths": image_body_bytes,
          "one_eof_request_per_image": sentinel_bytes, "source_read_requests": source_requests,
          "image_buffer_requests": image_buffer_requests, "conditional_subtotal": subtotal,
          "remaining_before_other_costs": 33554432 - subtotal,
          "explicit_source_calls": source_calls, "image_query_calls": image_calls,
          "metadata_stat_calls": metadata_stats,
          "condition": "each named image is later fully read once and each source/event request is charged as observed",
          "excluded": "W-specific work, loader/interpreter preinitialization, runtime imports, other sources, output and failure cleanup",
          "physical_identity_and_mapping": "UNKNOWN", "formal_native_starts": 0}
with (HERE / "price_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps(result))
