"""Freeze a bounded prebirth source set from prior observed module paths."""
import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
goal = here.parent
paths = {
    "roles": (goal / "R56_DIRECT_V4_FOUR_ROLE_BINDING_V1/actual.json", "40366553c0246c6db61b4282335158c0c27278c90e6044ebbbbddab97a366698"),
    "w": (goal / "R56_DIRECT_W_IMPORT_COMPONENT_V2/actual.json", "7e9668362fcfab71be3d87502a39af6184bba7f449145a03e04bba0dbc9abcb7"),
    "runtime_plan": (goal / "R56_RUNTIME_PUBLICATION_V1/plan.json", "1ae081f0af13dcfc8dded99302aefb8e1cb3e55ec9bcf1f9e2b08a43dcc4c00f"),
    "runtime_pins": (goal / "R56_ELEVATED_RUNTIME_PIN_COMPONENT_V1/actual.json", "3a7610fe08ba528ceb89ccf6b0e7583cb8808baf06c497bda20f03f8f5460012"),
    "project": (goal / "R56_PROJECT_INPUT_PUBLICATION_V1/publication.actual.json", "7bb7575147aefbea5763bc1484ee21239f28479b78a57920c3691e98b760f659"),
    "v9": (goal / "R56_DIRECT_V9_PROTECTED_PUBLICATION_V1/publication.actual.json", "80ded054e436200c6bfc13e2d33f8a0b6d6e20c09b85fee0f97bbaf8f803322e"),
    "v9_readback": (goal / "R56_DIRECT_V9_INDEPENDENT_READBACK_V1/actual.json", "be9ea19eb8609dd353a7a59bff36724776824b2b1359a52d28698880d3672125"),
}
docs = {}
for name, (path, expected) in paths.items():
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == expected
    docs[name] = json.loads(raw)
assert docs["roles"]["state"] == "PASS_SCOPED_COMPONENT" and docs["w"]["state"] == "PASS_GUARDED_IMPORT_OBSERVATION"
assert docs["runtime_pins"]["state"].startswith("PASS") and docs["v9_readback"]["state"] == "PASS"
runtime_plan = {row["target"].casefold(): row for row in docs["runtime_plan"]["source_files"]}
runtime_refs = {row["reference"]["path"].casefold(): row for row in docs["runtime_pins"]["runtime_sources"]}
assert len(runtime_plan) == len(runtime_refs) == 88
origins = set()
for row in docs["roles"]["roles"].values():
    origins.update(row["worker"]["loaded_module_origins"])
origins.update(docs["w"]["worker"]["loaded_module_origins"])
matched = {path.casefold() for path in origins if path.casefold() in runtime_plan}
unmatched = sorted(path for path in origins if path.casefold() not in runtime_plan)
assert len(matched) == 50 and len(unmatched) == 2
assert all(Path(path).name.casefold() == "g2_platform_abi.cp312-win_amd64.pyd" for path in unmatched)
pth = next(key for key, row in runtime_plan.items() if row["relative"].casefold() == "python312._pth")
assert pth not in matched
matched.add(pth)
sources = []
for key in sorted(matched):
    plan, ref = runtime_plan[key], runtime_refs[key]
    assert plan["sha256"] == ref["reference"]["sha256"] == ref["observed"]["sha256"]
    assert plan["bytes"] == ref["reference"]["bytes"] == ref["observed"]["bytes"]
    sources.append({"path": ref["reference"]["path"], "bytes": plan["bytes"], "sha256": plan["sha256"],
                    "expected_identity": ref["observed"]["identity"], "category": "PROTECTED_RUNTIME_SOURCE"})
readback = {row["path"].casefold(): row for row in docs["v9_readback"]["objects"]}
for row in docs["v9"]["files"]:
    if Path(row["path"]).name.casefold() == "g2_platform_abi.cp312-win_amd64.pyd":
        continue
    observation = readback[row["path"].casefold()]
    assert observation["sha256"] == row["sha256"] and observation["facts"]["identity"] == row["identity"]
    sources.append({"path": row["path"], "bytes": row["bytes"], "sha256": row["sha256"],
                    "expected_identity": row["identity"], "category": "PROTECTED_V9_SOURCE"})
for row in docs["project"]["files"]:
    sources.append({"path": row["path"], "bytes": row["bytes"], "sha256": row["sha256"],
                    "expected_identity": row["identity"], "category": "PROTECTED_PROJECT_INPUT"})
child = here / "child_loader.py"
child_raw = child.read_bytes()
sources.append({"path": str(child), "bytes": len(child_raw), "sha256": hashlib.sha256(child_raw).hexdigest(),
                "expected_identity": None, "category": "UNPROTECTED_FIXTURE"})
assert len(sources) == 70 and len({row["path"].casefold() for row in sources}) == 70
assert {category: sum(row["category"] == category for row in sources) for category in
        ("PROTECTED_RUNTIME_SOURCE", "PROTECTED_V9_SOURCE", "PROTECTED_PROJECT_INPUT", "UNPROTECTED_FIXTURE")} == {
            "PROTECTED_RUNTIME_SOURCE": 51, "PROTECTED_V9_SOURCE": 15,
            "PROTECTED_PROJECT_INPUT": 3, "UNPROTECTED_FIXTURE": 1}
record = {"schema": "r56-v9-prebirth-source-plan/1", "state": "OBSERVED_SUBSET_ONLY",
          "sources": sources, "source_count": len(sources), "source_bytes": sum(row["bytes"] for row in sources),
          "historical_origin_count": len(origins), "historical_unmatched_abi_paths": unmatched,
          "formal_native_starts": 0, "scope_limit": "observed module subset, bootstrap _pth, V9 sources, project inputs and unprotected fixture; full dynamic closure unproved"}
with (here / "source_plan.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(record, fp, ensure_ascii=True, sort_keys=True, separators=(",", ":"))
    fp.write("\n")
print(json.dumps({"state": record["state"], "sources": len(sources), "bytes": record["source_bytes"],
                  "sha256": hashlib.sha256((here / "source_plan.json").read_bytes()).hexdigest()}))
