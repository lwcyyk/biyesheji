"""Price retained completed file-call frames for the recorded 88-file set."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGIN = HERE.parent / "R56_ELEVATED_RUNTIME_PIN_COMPONENT_V1" / "actual.json"
assert hashlib.sha256(ORIGIN.read_bytes()).hexdigest() == "3a7610fe08ba528ceb89ccf6b0e7583cb8808baf06c497bda20f03f8f5460012"
source = json.loads(ORIGIN.read_text(encoding="utf-8-sig"))
rows = source["runtime_sources"]
assert len(rows) == 88
sizes = [row["reference"]["bytes"] for row in rows]
assert all(type(n) is int and n >= 0 for n in sizes)
chunks = sum((n + 65535) // 65536 for n in sizes)
# One successful hash_and_pin uses identity(4), chunk reads, EOF(1), end identity(2).
# One subsequent protected() uses identity(4), descriptor(1), AccessCheck(1).
per_file_fixed = 13
result = {"schema": "r56-direct-file-completed-frame-condition/1",
          "state": "CONDITIONAL_EXACT_CALL_COUNT", "files": len(sizes),
          "total_source_bytes": sum(sizes), "empty_files": sum(n == 0 for n in sizes),
          "chunk_reads": chunks, "fixed_completed_file_calls_per_source": per_file_fixed,
          "retained_acknowledged_file_frames": len(sizes) * per_file_fixed + chunks,
          "extra_access_descriptor_requested_bytes": len(sizes) * 4096,
          "condition": "each listed source is hashed and protected exactly once, each call returns and all prior acknowledged frames remain in FileFacade.pending",
          "excluded": "other sources, close/open records, failures, caller/allocator memory and whole budget",
          "formal_native_starts": 0}
assert result["retained_acknowledged_file_frames"] == 1353
with (HERE / "frame_model_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps(result))
