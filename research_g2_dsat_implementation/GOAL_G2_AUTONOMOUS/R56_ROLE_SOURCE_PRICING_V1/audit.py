"""Price observed path sets under explicit full-body-read assumptions."""
import hashlib
import json
import os
from pathlib import Path

here = Path(__file__).resolve().parent
base = here.parent
output = here / "actual.json"
assert not output.exists()
outer_path = base / "R56_ROLE_IMPORT_CENSUS_COMPONENT_V1" / "outer.json"
minimal_path = base / "R56_MINIMAL_RUNTIME_ORIGIN_COMPONENT_V1" / "outer.json"
plan_path = base / "R56_RUNTIME_PUBLICATION_V1" / "plan.json"
outer, minimal, plan = (json.loads(path.read_bytes()) for path in (outer_path, minimal_path, plan_path))
assert outer["state"] == "PASS" and len(outer["rows"]) == 4 and minimal["state"] == "PASS"
assert all(row["state"] == "PASS" and row["stdout_eof"] and row["stderr_eof"] and
           row["original_process_handle_close_returned"] for row in outer["rows"] + minimal["rows"])
assert all(not row["actual"]["missing_file_origins"] for row in minimal["rows"])
catalogue = {row["target"].casefold(): row for row in plan["source_files"]}
assert len(catalogue) == 88
roles, runtime_union, system_sets, system_sizes = [], set(), [], {}
for row in outer["rows"]:
    actual = row["actual"]
    module_paths = {x["path"].casefold() for x in actual["modules"]}
    image_paths = {x["path"].casefold() for x in actual["images"]}
    selected = (module_paths | image_paths) & catalogue.keys()
    runtime_union |= selected
    system = {x["path"].casefold() for x in actual["images"] if x["path"].casefold() not in catalogue}
    system_sets.append(system)
    for image in actual["images"]:
        key = image["path"].casefold()
        if key in catalogue:
            assert image["bytes"] == catalogue[key]["bytes"]
        elif key in system:
            assert type(image["bytes"]) is int and image["bytes"] >= 0
            assert key not in system_sizes or system_sizes[key] == image["bytes"]
            system_sizes[key] = image["bytes"]
    missing = [x for x in actual["modules"] if x["bytes"] is None]
    roles.append({"role": row["role"], "runtime_files": len(selected),
                  "runtime_body_bytes": sum(catalogue[x]["bytes"] for x in selected),
                  "observed_system_images": len(system),
                  "system_image_path_bytes": sum(system_sizes[x] for x in system),
                  "missing_module_file_names": [x["name"] for x in missing]})
assert [row["runtime_body_bytes"] for row in roles] == [9433699, 9433699, 9433967, 9013232]
system_union = set.union(*system_sets)
system_common = set.intersection(*system_sets)
assert len(system_union) == len(system_common) == 21
runtime_bytes = sum(catalogue[x]["bytes"] for x in runtime_union)
system_bytes = sum(system_sizes[x] for x in system_union)
per_role_total = sum(row["runtime_body_bytes"] for row in roles)
dedup_total = runtime_bytes + system_bytes
assert len(runtime_union) == 80 and runtime_bytes == 9454602 and system_bytes == 25093880
assert per_role_total == 37314597 and dedup_total == 34548482
cap = 33554432
result = {"schema": "r56-role-source-pricing/1", "state": "CONDITIONAL_PATH_SET_PRICING",
          "roles": roles, "four_role_runtime_body_total": per_role_total,
          "four_role_runtime_gap_if_each_read": per_role_total - cap,
          "runtime_union_files": len(runtime_union), "runtime_union_bytes": runtime_bytes,
          "system_path_union_files": len(system_union), "system_path_union_bytes": system_bytes,
          "one_read_each_path_total": dedup_total, "one_read_each_path_gap": dedup_total - cap,
          "assumptions": ["all named observed runtime file paths need full-body source reads",
                          "all 21 observed system image paths need one full-body source read for the union comparison",
                          "the source-read contract includes these reads in one 32 MiB allocation"],
          "limits": ["fixture imports and image snapshots are not full formal execution closure",
                     "system image paths were statted, not bound to loader objects or hashed in this census",
                     "deduplication here is by case-folded path, not verified file identity",
                     "minimal H/L runtime-only import blocks did not show a missing __file__ path"],
          "actual_formal_excess": "UNKNOWN", "formal_native_starts": 0}
with output.open("x", encoding="utf-8", newline="\n") as stream:
    json.dump(result, stream, indent=2)
    stream.flush()
    os.fsync(stream.fileno())
print(json.dumps(result, separators=(",", ":")))
