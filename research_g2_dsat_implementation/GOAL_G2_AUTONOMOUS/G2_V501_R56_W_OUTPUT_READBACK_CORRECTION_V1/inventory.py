"""Read back the retained V500 synthetic W outputs with bounded traversal."""
import hashlib
import json
import os
from pathlib import Path
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent / "G2_V500_R56_V26_VOLUME_ROOT_GUARD_COMPONENT_V1" / "outputs"
MAX_FILES, MAX_DIRS, MAX_BYTES = 256, 32, 1048576


def need(value, reason):
    if not value:
        raise ValueError(reason)


def main():
    pending = [ROOT]
    directories, files = [], []
    calls = requested = 0
    while pending:
        directory = pending.pop()
        need(directory == ROOT or directory.is_relative_to(ROOT), "DIRECTORY_SCOPE")
        calls += 1
        with os.scandir(directory) as listing:
            for entry in listing:
                calls += 1
                info = entry.stat(follow_symlinks=False)
                need(not stat.S_ISLNK(info.st_mode) and not getattr(info, "st_file_attributes", 0) & 0x400,
                     "REPARSE_OBJECT")
                path = Path(entry.path)
                if stat.S_ISDIR(info.st_mode):
                    pending.append(path)
                elif stat.S_ISREG(info.st_mode):
                    # Windows DirEntry.stat can omit device, inode and link count.
                    calls += 1
                    actual = path.stat(follow_symlinks=False)
                    need(stat.S_ISREG(actual.st_mode) and not getattr(actual, "st_file_attributes", 0) & 0x400 and
                         actual.st_nlink == 1 and 0 <= actual.st_size <= MAX_BYTES, "FILE_SHAPE")
                    files.append((path, actual))
                else:
                    raise ValueError("OBJECT_KIND")
        calls += 1
        directories.append(str(directory.relative_to(ROOT)) or ".")
        need(len(directories) <= MAX_DIRS and len(files) <= MAX_FILES, "OBJECT_COUNT")
    rows, total = [], 0
    for path, enumerated in sorted(files, key=lambda row: str(row[0]).casefold()):
        total += enumerated.st_size
        need(total <= MAX_BYTES, "RETAINED_BYTES")
        calls += 1
        with path.open("rb", buffering=0) as stream:
            calls += 1
            before = os.fstat(stream.fileno())
            size = before.st_size
            need((before.st_dev, before.st_ino, before.st_size, before.st_nlink) ==
                 (enumerated.st_dev, enumerated.st_ino, enumerated.st_size, 1), "ENUMERATION_CHANGED")
            calls += 1
            requested += size + 1
            body = stream.read(size + 1)
            calls += 1
            after = os.fstat(stream.fileno())
            need(len(body) == size and
                 (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns, before.st_nlink) ==
                 (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_nlink),
                 "FILE_CHANGED")
        calls += 1
        rows.append({"relative": str(path.relative_to(ROOT)), "bytes": len(body),
                     "sha256": hashlib.sha256(body).hexdigest(), "device": before.st_dev,
                     "file_index": str(before.st_ino), "link_count": before.st_nlink})
    result = {"state": "PASS_POSTRUN_SYNTHETIC_OUTPUT_READBACK", "directories": sorted(directories),
              "files": rows, "total_retained_bytes": total, "named_calls": calls,
              "read_requested_bytes": requested, "formal_starts": 0, "protected_writes": 0,
              "scope": "Post-termination readback of workspace fixtures; original run ownership is in the W receipt."}
    print(json.dumps(result, ensure_ascii=True, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
