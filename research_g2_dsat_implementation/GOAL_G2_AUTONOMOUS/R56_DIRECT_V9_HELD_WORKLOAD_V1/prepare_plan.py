"""Extend the observed source plan with two local fixture inputs."""
import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
prior = here.parent / "R56_DIRECT_V9_PREINIT_CUSTODY_V1" / "source_plan.json"
raw = prior.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "c14dd636050181f2c05236b56aa5b028bdc5792488710b6102aa31af44aeff83"
plan = json.loads(raw)
sources = [row for row in plan["sources"] if row["category"] != "UNPROTECTED_FIXTURE"]
assert len(sources) == 69
for path, digest in ((here / "child_loader.py", None),
    (Path(r"D:\毕业设计\research_g2_dsat_implementation\2026-11-17_r52\R52_LOCAL_FIXTURE_SPEC.json"), "5b797999f4bfcc2b18c9dfe10bbb84e2c4bf3a9c4a9aea47f9136ae00c425ef0"),
    (Path(r"D:\毕业设计\research_g2_dsat_implementation\2026-11-15_r42\R42_28_TEST_MANIFEST.json"), "aaf20e86f733b2eaa7b09254bfaca86b4d23ca69ef4ebf6fc001e11b9db0219d")):
    data = path.read_bytes()
    actual = hashlib.sha256(data).hexdigest()
    if digest is not None:
        assert actual == digest
    sources.append({"path": str(path), "bytes": len(data), "sha256": actual,
                    "expected_identity": None, "category": "UNPROTECTED_FIXTURE"})
assert len(sources) == 72 and len({row["path"].casefold() for row in sources}) == 72
plan.update(sources=sources, source_count=72, source_bytes=sum(row["bytes"] for row in sources),
            scope_limit="observed protected subset and three unprotected local fixture inputs; full dynamic closure remains unproved")
with (here / "source_plan.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(plan, fp, ensure_ascii=True, sort_keys=True, separators=(",", ":"))
    fp.write("\n")
print(json.dumps({"state": plan["state"], "source_count": len(sources), "bytes": plan["source_bytes"],
                  "sha256": hashlib.sha256((here / "source_plan.json").read_bytes()).hexdigest()}))
