"""Build an unprotected research-only runtime copy; leave all sources intact."""
import hashlib
import json
import os
from pathlib import Path

here = Path(__file__).resolve().parent
tree = here / "tree"
baseline = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_PY312_FROZEN_V1")
stock = Path(r"C:\Users\a1887\.cache\codex-runtimes\codex-primary-runtime\dependencies\python")
assert not tree.exists() and not (here / "assembly.json").exists()
assert baseline.is_dir() and stock.is_dir()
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

extra = ["Lib/base64.py", "Lib/dataclasses.py", "Lib/datetime.py", "Lib/hashlib.py",
         "Lib/typing.py", "Lib/copy.py", "Lib/weakref.py", "Lib/inspect.py",
         "Lib/dis.py", "Lib/opcode.py", "Lib/ctypes/__init__.py", "Lib/ctypes/_endian.py",
         "Lib/ctypes/wintypes.py", "DLLs/_ctypes.pyd", "DLLs/libffi-8.dll"]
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
