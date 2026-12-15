"""Record same-handle hashes for both synthetic contrast output sets."""
import hashlib
import json
import os
from pathlib import Path
import stat

HERE = Path(__file__).resolve().parent
contrast_path = HERE / "contrast_actual.json"
contrast = contrast_path.read_bytes()
assert hashlib.sha256(contrast).hexdigest() == "95df575e00af6530723a7889af65b84d2a639662416924783cdf90fceb8d2ca2"
record = json.loads(contrast)
assert record["state"] == "PASS_LOCAL_CONTRAST"
rows = []
for mode in ("baseline", "guarded"):
    for variant in record["rows"][mode]["worker"]["rows"]:
        name = variant["variant_id"].replace("/", "__")
        assert name and all(char.isalnum() or char in "_-" for char in name)
        directory = HERE / (mode + "_output") / name
        for path in sorted(directory.iterdir(), key=lambda item: item.name):
            meta = path.lstat()
            assert stat.S_ISREG(meta.st_mode) and not stat.S_ISLNK(meta.st_mode)
            assert not (getattr(meta, "st_file_attributes", 0) & 0x400)
            with path.open("rb", buffering=0) as stream:
                before = os.fstat(stream.fileno())
                data = stream.read(before.st_size + 1)
                after = os.fstat(stream.fileno())
            first = (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns)
            last = (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns)
            assert first == last and len(data) == before.st_size
            rows.append({"mode": mode, "variant_id": variant["variant_id"], "path": str(path),
                         "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
                         "device": before.st_dev, "file_id": before.st_ino})
assert len(rows) == 152
result = {"schema": "r56-driver-guard-artifact-manifest/1", "state": "PASS_SCOPED_READBACK",
          "contrast_sha256": hashlib.sha256(contrast).hexdigest(), "files": len(rows),
          "bytes": sum(row["bytes"] for row in rows), "rows": rows, "formal_native_starts": 0,
          "scope_limit": "synthetic workspace files, same-handle readback only; persistent protection is not established"}
with (HERE / "artifact_manifest_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, ensure_ascii=True, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "files": result["files"], "bytes": result["bytes"]}))
