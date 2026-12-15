"""Compare two observed W import paths under the same conditional model."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
GOAL = HERE.parent
base_path = GOAL / "R56_DIRECT_LOADER_PROBE_V2" / "price_actual.json"
base_observation = GOAL / "R56_DIRECT_LOADER_PROBE_V2" / "actual.json"
old_path = GOAL / "R56_DIRECT_W_IMPORT_COMPONENT_V1" / "price_actual.json"
new_path = HERE / "actual.json"
base = json.loads(base_path.read_text(encoding="utf-8"))
old = json.loads(old_path.read_text(encoding="utf-8"))
observation = json.loads(base_observation.read_text(encoding="utf-8"))
new = json.loads(new_path.read_text(encoding="utf-8"))
assert base["state"] == "CONDITIONAL_SUBTOTAL" and old["state"] == "CONDITIONAL_OVER_CAP"
assert new["state"] == "PASS_GUARDED_IMPORT_OBSERVATION"
old_images = observation["rows"]["L"]["worker"]["image_observation"]["images"]
new_worker = new["worker"]
new_images = new_worker["image_observation"]["images"]
old_map = {row["path"].casefold(): row["bytes"] for row in old_images}
new_map = {row["path"].casefold(): row["bytes"] for row in new_images}
assert len(old_map) == 17 and old_map == new_map
subtotal = base["conditional_subtotal"] + new_worker["explicit_source_read_requested"] + new_worker["image_observation"]["explicit_buffer_requests"]
assert subtotal == 22399172 and old["conditional_subtotal"] == 33622141
result = {"schema": "r56-guarded-w-import-conditional-price/1", "state": "CONDITIONAL_COMPARISON",
          "old_W_sha256": hashlib.sha256(old_path.read_bytes()).hexdigest(),
          "guarded_W_sha256": hashlib.sha256(new_path.read_bytes()).hexdigest(),
          "baseline_subtotal": old["conditional_subtotal"], "guarded_subtotal": subtotal,
          "difference": old["conditional_subtotal"] - subtotal,
          "guarded_remaining_before_other_costs": 33554432 - subtotal,
          "same_named_images_and_lengths_as_L": len(old_map),
          "guarded_source_requests": new_worker["explicit_source_read_requested"],
          "guarded_image_buffers": new_worker["image_observation"]["explicit_buffer_requests"],
          "condition": "one full read and EOF per named image, plus observed explicit probe requests",
          "actual_formal_fit": "UNKNOWN", "formal_native_starts": 0,
          "excluded": "physical image identity, protected loading, full W workload, other sources, output and failure cleanup"}
with (HERE / "price_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps(result))
