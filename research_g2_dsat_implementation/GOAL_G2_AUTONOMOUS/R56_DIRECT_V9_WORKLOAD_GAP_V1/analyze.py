"""Seal first-variant outputs and static PE imports after the failed fixture."""
import _sha2
import _winapi
import json
import msvcrt
import os
from pathlib import Path
import re
import subprocess

here = Path(__file__).resolve().parent
goal = here.parent
attempt = goal / "R56_DIRECT_V9_HELD_WORKLOAD_V1"
record_raw = (attempt / "actual.json").read_bytes()
record = json.loads(record_raw)
parent = record["parent"]
assert record["state"] == parent["state"] == "UNKNOWN_OR_FAIL"
assert parent["failures"] and parent["failures"][0]["source_count"] == 17
assert parent["failures"][0]["extra_source_count"] == 72 and parent["failures"][0]["child_roles"] == ["W"]
assert parent["live_after"] == parent["retained"] == parent["file_pending"] == 0
assert "children" not in parent
messages = [json.loads(line) for line in (attempt / "W.stdout.raw").read_bytes().splitlines()]
mapped = [row["row"] for row in messages if row.get("phase") == "MAPPING_ROW"]
variants = [row["snapshot"] for row in messages if row.get("phase") == "VARIANT"]
assert len(mapped) == 17 and all(row["same_ntstatus"] == 0 and row["section_closed"] for row in mapped)
assert len(variants) == 1 and variants[0]["variant_id"] == "R52-MF-T01/BASE"
assert not variants[0]["relative"] and not variants[0]["existing_caches"]
assert {x["module"] for x in variants[0]["unheld"]} == {"_compression", "_bz2", "bz2", "_lzma", "lzma", "shutil"}
stderr = (attempt / "W.stderr.raw").read_bytes()
assert b"AssertionError" in stderr and b"missing_now" in stderr
verified = json.loads((here / "six_source_actual.json").read_text(encoding="utf-8"))
assert verified["state"] == "PASS_SCOPED_READBACK" and len(verified["source_rows"]) == 6
assert {row["path"].casefold() for row in verified["source_rows"]} == {row["path"].casefold() for row in variants[0]["unheld"]}
assert sum(row["bytes"] for row in verified["source_rows"]) == 344123

output_dir = attempt / "outputs" / "R52-MF-T01__BASE"
assert output_dir.is_dir() and not output_dir.is_symlink()
expected_files = {"EARLY_FAILURE.json", "RESOURCE_LEDGER.json", "RESULTS.json", "SOURCE_LOCK.json",
                  "STATE_WITNESS.json", "TEST_MANIFEST.json", "stderr.log", "stdout.log"}
entries = list(output_dir.iterdir())
assert {path.name for path in entries} == expected_files
artifacts = []
for path in sorted(entries):
    assert path.is_file() and not path.is_symlink()
    with path.open("rb", buffering=0) as stream:
        before = os.fstat(stream.fileno())
        body = stream.read(before.st_size + 1)
        after = os.fstat(stream.fileno())
    assert len(body) == before.st_size and (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) == (
        after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns)
    artifacts.append({"path": str(path), "bytes": len(body), "sha256": _sha2.sha256(body).hexdigest(),
                      "file_device": before.st_dev, "file_inode": before.st_ino})

objdump = Path(r"C:\Strawberry\c\bin\objdump.exe")
objdump_hash = _sha2.sha256(objdump.read_bytes()).hexdigest()
imports = []
for row in verified["source_rows"]:
    if row["module"] not in ("_bz2", "_lzma"):
        continue
    path = Path(row["path"])
    handle = _winapi.CreateFile(str(path), 0x80000000, 1, 0, 3, 0x80, 0)
    try:
        fd = msvcrt.open_osfhandle(handle, os.O_RDONLY | os.O_BINARY)
    except BaseException:
        _winapi.CloseHandle(handle)
        raise
    try:
        before = os.fstat(fd)
        body = os.read(fd, row["bytes"] + 1)
        assert len(body) == row["bytes"] and _sha2.sha256(body).hexdigest() == row["sha256"]
        result = subprocess.run([str(objdump), "-p", str(path)], stdin=subprocess.DEVNULL,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=20, check=False)
        assert result.returncode == 0 and not result.stderr
        names = re.findall(rb"DLL Name:\s*([^\r\n]+)", result.stdout)
        assert names
        after = os.fstat(fd)
        assert (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) == (
            after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns)
        for suffix, data in (("stdout.raw", result.stdout), ("stderr.raw", result.stderr)):
            with (here / (row["module"] + "." + suffix)).open("xb") as fp:
                fp.write(data)
        imports.append({"module": row["module"], "path": str(path), "sha256": row["sha256"],
                        "imports": [x.decode("ascii").strip() for x in names], "exit": result.returncode,
                        "same_handle_metadata": True})
    finally:
        os.close(fd)
assert len(imports) == 2
base = 25078805
minimum_extra = 344123 + 6
result = {"schema": "r56-held-workload-gap-analysis/1", "state": "INCOMPLETE_PRESERVED_NO_RETRY",
          "attempt_sha256": _sha2.sha256(record_raw).hexdigest(), "observed_variant_snapshots": 1,
          "first_variant": variants[0]["variant_id"], "module_origin_gap": variants[0]["unheld"],
          "mapping_rows_before_work": len(mapped), "formal_native_starts": 0,
          "whole_workload_result": "UNKNOWN_INCOMPLETE", "child_exit_code": "UNKNOWN_NOT_RECORDED",
          "keeper_exit": record["parent_exit"], "keeper_tracked_handles_after": parent["live_after"],
          "retained_first_variant_artifacts": artifacts, "six_source_readback": str(here / "six_source_actual.json"),
          "source_body_bytes": 344123, "source_plus_eof_minimum": minimum_extra,
          "conditional_prior_subtotal_plus_source_minimum": base + minimum_extra,
          "conditional_remaining_before_other_costs": 33554432 - (base + minimum_extra),
          "objdump_sha256": objdump_hash, "static_pe_imports": imports,
          "scope_limit": "failed local surrogate preserved; PE imports are static declarations, not actual post-workload image binding or complete budget"}
with (here / "analysis_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, ensure_ascii=False, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "unheld": len(variants[0]["unheld"]),
                  "artifacts": len(artifacts), "source_bytes": result["source_body_bytes"],
                  "child_exit": result["child_exit_code"]}))
