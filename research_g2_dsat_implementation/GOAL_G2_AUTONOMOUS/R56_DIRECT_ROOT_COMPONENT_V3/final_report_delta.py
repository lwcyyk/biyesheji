"""Calculate the canonical JSON byte increment of the new final field."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
source = HERE / "root_provider_direct_candidate.py"
assert hashlib.sha256(source.read_bytes()).hexdigest() == "70e537c315f2b7acbb97b8399f900530ba9c029ce6e5627dba25b1410ecaae5f"


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                      allow_nan=False).encode("utf-8") + b"\n"


rows = []
for count in (0, 1, 2, 10):
    status = {"local": "RELEASED", "remote": "ROOT_CONFIRMATION_PENDING" if count else "NONE",
              "remote_count": count}
    before = canonical({"a": 1})
    after = canonical({"a": 1, "direct_local_resolution": status})
    increment = len(after) - len(before)
    rows.append({"remote_count": count, "new_field_bytes_including_comma": increment,
                 "maximum_other_report_bytes_for_4096_cap": 4096 - increment})
assert [row["new_field_bytes_including_comma"] for row in rows] == [80, 101, 101, 102]
result = {"schema": "r56-direct-final-report-field-delta/1", "state": "EXACT_FIELD_INCREMENT",
          "rows": rows, "full_original_report_bound": "UNKNOWN",
          "whole_report_fits": "UNKNOWN", "formal_native_starts": 0,
          "scope_limit": "canonical byte increment only; legal count domain and baseline report bounds require separate proof"}
with (HERE / "final_report_delta_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps(result))
