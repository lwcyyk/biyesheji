"""Add observed W Driver imports to the earlier conditional image price."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
GOAL = HERE.parent
prior_path = GOAL / "R56_DIRECT_LOADER_PROBE_V2" / "actual.json"
price_path = GOAL / "R56_DIRECT_LOADER_PROBE_V2" / "price_actual.json"
worker_path = HERE / "actual.json"
prior = json.loads(prior_path.read_text(encoding="utf-8"))
price = json.loads(price_path.read_text(encoding="utf-8"))
current = json.loads(worker_path.read_text(encoding="utf-8"))
assert prior["state"] == "PASS_SCOPED_COMPONENT" and price["state"] == "CONDITIONAL_SUBTOTAL"
assert current["state"] == "PASS_IMPORT_OBSERVATION" and current["worker"]["ctypes_loaded"]
old_images = prior["rows"]["L"]["worker"]["image_observation"]["images"]
new_images = current["worker"]["image_observation"]["images"]
old = {row["path"].casefold(): row for row in old_images}
new = {row["path"].casefold(): row for row in new_images}
assert len(old) == 17 and len(new) == 28 and set(old) <= set(new)
added = [new[key] for key in sorted(set(new) - set(old))]
assert all(row["state"] == "METADATA_ONLY" and type(row["bytes"]) is int for row in added)
body = sum(row["bytes"] for row in added)
source_requests = current["worker"]["explicit_source_read_requested"]
image_buffers = current["worker"]["image_observation"]["explicit_buffer_requests"]
subtotal = price["conditional_subtotal"] + body + len(added) + source_requests + image_buffers
assert (body, source_requests, image_buffers, subtotal) == (11201824, 267644, 61444, 33622141)
result = {"schema": "r56-direct-w-driver-import-conditional-price/1", "state": "CONDITIONAL_OVER_CAP",
          "baseline_sha256": hashlib.sha256(price_path.read_bytes()).hexdigest(),
          "W_observation_sha256": hashlib.sha256(worker_path.read_bytes()).hexdigest(),
          "baseline": price["conditional_subtotal"], "W_added_images": added,
          "W_added_image_body_bytes": body, "W_added_image_eof_requests": len(added),
          "W_source_read_requests": source_requests, "W_image_query_buffers": image_buffers,
          "conditional_subtotal": subtotal, "limit": 33554432, "conditional_excess": subtotal - 33554432,
          "condition": "all named image paths are fully read once with one EOF request and the observed explicit role requests are charged",
          "actual_formal_overrun": "UNKNOWN", "formal_native_starts": 0,
          "excluded": "other sources, preinitialization, implicit I/O, output and failure cleanup"}
with (HERE / "price_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, ensure_ascii=True, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "added_images": len(added), "added_bytes": body,
                  "subtotal": subtotal, "conditional_excess": subtotal - 33554432,
                  "actual_formal_overrun": "UNKNOWN"}))
