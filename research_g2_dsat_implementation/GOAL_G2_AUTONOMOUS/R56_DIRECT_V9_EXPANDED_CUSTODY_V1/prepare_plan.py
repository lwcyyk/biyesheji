"""Extend V308's plan with the four observed Python compression sources."""
import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
goal = here.parent
prior_raw = (goal / "R56_DIRECT_V9_PREINIT_CUSTODY_V1" / "source_plan.json").read_bytes()
assert hashlib.sha256(prior_raw).hexdigest() == "c14dd636050181f2c05236b56aa5b028bdc5792488710b6102aa31af44aeff83"
six_raw = (goal / "R56_DIRECT_V9_WORKLOAD_GAP_V1" / "six_source_actual.json").read_bytes()
assert hashlib.sha256(six_raw).hexdigest() == "3934fb222900c8a11e3a8b482f6bfbf0964ef31a2488387eced53870956ee4ea"
plan, six = json.loads(prior_raw), json.loads(six_raw)
assert six["state"] == "PASS_SCOPED_READBACK"
sources = [row for row in plan["sources"] if row["category"] != "UNPROTECTED_FIXTURE"]
assert len(sources) == 69
by_name = {row["module"]: row for row in six["source_rows"]}
assert set(by_name) == {"_compression", "_bz2", "bz2", "_lzma", "lzma", "shutil"}
for name in ("_compression", "bz2", "lzma", "shutil"):
    row = by_name[name]
    sources.append({"path": row["path"], "bytes": row["bytes"], "sha256": row["sha256"],
                    "expected_identity": row["identity"], "category": "PROTECTED_RUNTIME_SOURCE"})
child = here / "child_loader.py"
raw = child.read_bytes()
sources.append({"path": str(child), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
                "expected_identity": None, "category": "UNPROTECTED_FIXTURE"})
assert len(sources) == 74 and len({row["path"].casefold() for row in sources}) == 74
images = [{k: by_name[name][k] for k in ("module", "path", "bytes", "sha256", "identity")} for name in ("_bz2", "_lzma")]
assert sum(row["bytes"] for row in images) == 257120
plan.update(sources=sources, source_count=74, source_bytes=sum(row["bytes"] for row in sources),
            additional_images=images, scope_limit="observed source subset plus compression imports; one unprotected fixture; full dynamic closure unproved")
with (here / "source_plan.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(plan, fp, ensure_ascii=True, sort_keys=True, separators=(",", ":"))
    fp.write("\n")
print(json.dumps({"state": plan["state"], "extra_sources": len(sources), "additional_images": len(images),
                  "bytes": plan["source_bytes"], "sha256": hashlib.sha256((here / "source_plan.json").read_bytes()).hexdigest()}))
