"""Price only the observed two-profile image-path difference."""
import hashlib
import json
import os
from pathlib import Path

here = Path(__file__).resolve().parent
base = here.parent
outer = json.loads((here / "outer.json").read_bytes())
wide = json.loads((base / "R56_ROLE_IMPORT_CENSUS_COMPONENT_V1" / "outer.json").read_bytes())
price = json.loads((base / "R56_ROLE_SOURCE_PRICING_V1" / "actual.json").read_bytes())
assert outer["state"] == "PASS" and [row["profile"] for row in outer["rows"]] == ["baseline", "ctypes"]
before = {row["path"].casefold(): row for row in outer["rows"][0]["images"]}
after = {row["path"].casefold(): row for row in outer["rows"][1]["images"]}
added = [after[key] for key in sorted(after.keys() - before.keys())]
removed = [before[key] for key in sorted(before.keys() - after.keys())]
assert len(before) == 17 and len(after) == 28 and len(added) == 11 and not removed
assert sum(row["bytes"] for row in added) == 11201824
wide_paths = {item["path"].casefold() for row in wide["rows"] for item in row["actual"]["images"]}
assert all(row["path"].casefold() in wide_paths for row in added)
pyd = Path(r"D:\G2-CC02-FormalHostCode-V1\g2_platform_abi_935353e17715ad15_rx.cp312-win_amd64.pyd")
raw = pyd.read_bytes()
assert len(raw) == 28160 and hashlib.sha256(raw).hexdigest() == "935353e17715ad15c08f6335a5ce3a6beb36a5822aa5dd7335176e9e7f91a0ca"
prior = price["one_read_each_path_total"]
candidate = prior - sum(row["bytes"] for row in added) + len(raw)
assert prior == 34548482 and candidate == 23374818
result = {"schema": "r56-ctypes-image-delta/1", "state": "OBSERVED_PAIR_AND_CONDITIONAL_ARITHMETIC",
          "baseline_images": len(before), "ctypes_images": len(after), "added": added, "removed": removed,
          "added_path_bytes": sum(row["bytes"] for row in added), "all_added_also_in_wide_sample": True,
          "existing_abi_pyd": {"path": str(pyd), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()},
          "conditional_full_path_once_before": prior, "conditional_after_full_removal_plus_existing_pyd": candidate,
          "conditional_margin_before_other_costs": 33554432 - candidate,
          "limitations": ["baseline and ctypes are non-formal import fixtures, not the full R56 program",
                          "R56 SDK explicitly loads user32 and userenv and uses ctypes APIs",
                          "the existing ABI is for a different actor and has not replaced R56 semantics",
                          "actual replacement image set, file identity, source guards and all other costs are unproved"],
          "actual_formal_savings": "UNKNOWN", "formal_native_starts": 0}
with (here / "price.json").open("x", encoding="utf-8", newline="\n") as stream:
    json.dump(result, stream, indent=2)
    stream.flush()
    os.fsync(stream.fileno())
print(json.dumps(result, separators=(",", ":")))
