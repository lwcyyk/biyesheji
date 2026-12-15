"""Build an unprotected research-only runtime copy; leave all sources intact."""
import hashlib
import json
import os
from pathlib import Path

here = Path(__file__).resolve().parent
tree = here / "tree"
baseline = here.parent / "R56_RUNTIME_CLOSURE_STAGE_V1" / "tree"
stock = Path(r"C:\Users\a1887\.cache\codex-runtimes\codex-primary-runtime\dependencies\python")
assert not tree.exists() and not (here / "assembly.json").exists()
assert baseline.is_dir() and stock.is_dir()
previous = json.loads((baseline.parent / "assembly.json").read_bytes())
for item in previous["files"]:
    data = (baseline / item["relative"]).read_bytes()
    assert len(data) == item["bytes"] and hashlib.sha256(data).hexdigest() == item["sha256"]
assert sum(1 for folder, _, files in os.walk(baseline, followlinks=False) for _ in files) == len(previous["files"])
tree.mkdir()
items = []


def safe_source(path):
    facts = path.lstat()
    if path.is_symlink() or getattr(facts, "st_file_attributes", 0) & 0x400:
        raise RuntimeError("REPARSE_SOURCE_REFUSED:" + str(path))


def copy_exact(source, relative, kind):
    safe_source(source)
    destination = tree / relative
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        raise RuntimeError("DUPLICATE_DESTINATION:" + str(relative))
    data = source.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    with destination.open("xb", buffering=0) as stream:
        stream.write(data)
        os.fsync(stream.fileno())
    reread = destination.read_bytes()
    if reread != data:
        raise RuntimeError("COPY_READBACK_MISMATCH:" + str(relative))
    items.append({"source": str(source), "relative": str(relative), "kind": kind,
                  "bytes": len(data), "sha256": digest})


for folder, directories, files in os.walk(baseline, followlinks=False):
    folder = Path(folder)
    safe_source(folder)
    for name in directories:
        safe_source(folder / name)
    for name in sorted(files):
        path = folder / name
        copy_exact(path, path.relative_to(baseline), "BASELINE")

extra = ["Lib/__future__.py"]
for name in extra:
    relative = Path(name)
    if (tree / relative).exists():
        raise RuntimeError("EXTRA_ALREADY_IN_BASELINE:" + name)
    copy_exact(stock / relative, relative, "EXTRA_CANDIDATE")

result = {"schema": "r56-runtime-closure-stage/1", "state": "ASSEMBLED_UNPROTECTED_RESEARCH_ONLY",
          "baseline": str(baseline), "stock": str(stock), "tree": str(tree),
          "files": items, "total_bytes": sum(x["bytes"] for x in items),
          "extra_bytes": sum(x["bytes"] for x in items if x["kind"] == "EXTRA_CANDIDATE"),
          "acl_qualified": False, "formal_native_starts": 0}
with (here / "assembly.json").open("x", encoding="utf-8", newline="\n") as stream:
    json.dump(result, stream, indent=2)
    stream.flush()
    os.fsync(stream.fileno())
print(json.dumps({k: v for k, v in result.items() if k != "files"}, separators=(",", ":")))
