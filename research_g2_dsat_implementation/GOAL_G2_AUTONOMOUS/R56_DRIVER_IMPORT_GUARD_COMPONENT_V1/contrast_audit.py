"""Compare stored synthetic artifacts and local counter deltas read-only."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
record_path = HERE / "contrast_actual.json"
raw = record_path.read_bytes()
record = json.loads(raw)
assert record["state"] == "PASS_LOCAL_CONTRAST" and record["semantic_fields_equal"]
baseline, guarded = (record["rows"][mode]["worker"] for mode in ("baseline", "guarded"))
assert baseline["variant_count"] == guarded["variant_count"] == 20
rows, compared, differing = [], 0, 0
for left, right in zip(baseline["rows"], guarded["rows"]):
    assert left["variant_id"] == right["variant_id"]
    variant = left["variant_id"].replace("/", "__")
    assert variant and all(ch.isalnum() or ch in "_-" for ch in variant)
    left_dir, right_dir = HERE / "baseline_output" / variant, HERE / "guarded_output" / variant
    left_entries, right_entries = list(left_dir.iterdir()), list(right_dir.iterdir())
    assert all(path.is_file() and not path.is_symlink() for path in left_entries + right_entries)
    left_files = {path.name: path for path in left_entries}
    right_files = {path.name: path for path in right_entries}
    assert left_files.keys() == right_files.keys()
    changed = []
    for name in sorted(left_files):
        a, b = left_files[name], right_files[name]
        before_a, before_b = a.stat(), b.stat()
        a_raw, b_raw = a.read_bytes(), b.read_bytes()
        after_a, after_b = a.stat(), b.stat()
        assert (before_a.st_dev, before_a.st_ino, before_a.st_size, before_a.st_mtime_ns) == (after_a.st_dev, after_a.st_ino, after_a.st_size, after_a.st_mtime_ns)
        assert (before_b.st_dev, before_b.st_ino, before_b.st_size, before_b.st_mtime_ns) == (after_b.st_dev, after_b.st_ino, after_b.st_size, after_b.st_mtime_ns)
        compared += 1
        if a_raw != b_raw:
            differing += 1
            changed.append({"name": name, "baseline_bytes": len(a_raw), "guarded_bytes": len(b_raw),
                            "baseline_sha256": hashlib.sha256(a_raw).hexdigest(),
                            "guarded_sha256": hashlib.sha256(b_raw).hexdigest()})
    rows.append({"variant_id": left["variant_id"], "files": len(left_files), "different": changed})
budget_delta = {key: guarded["budget"][key] - baseline["budget"][key] for key in baseline["budget"]}
read_delta = guarded["pre_io"]["read_bytes"] - baseline["pre_io"]["read_bytes"]
result = {"schema": "r56-driver-guard-local-artifact-contrast/1", "state": "OBSERVED_COMPARISON",
          "contrast_sha256": hashlib.sha256(raw).hexdigest(), "variants": len(rows),
          "artifacts_compared": compared, "artifacts_different": differing,
          "budget_delta_guarded_minus_baseline": budget_delta, "pre_io_read_bytes_delta": read_delta,
          "rows": rows, "formal_native_starts": 0, "original28_and54": "NOT_RUN",
          "scope_limit": "two synthetic local sandboxes; differences are retained and not attributed to a single cause"}
with (HERE / "contrast_audit_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, ensure_ascii=True, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "variants": len(rows), "artifacts_compared": compared,
                  "artifacts_different": differing, "budget_delta": budget_delta,
                  "read_bytes_delta": read_delta}))
