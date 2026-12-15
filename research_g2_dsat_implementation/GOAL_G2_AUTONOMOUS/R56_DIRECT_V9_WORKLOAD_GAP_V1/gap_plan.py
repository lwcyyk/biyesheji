"""Record a static next-source delta without repeating the failed workload."""
import ast
import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
goal = here.parent
analysis = json.loads((here / "analysis_actual.json").read_text(encoding="utf-8"))
source = json.loads((here / "six_source_actual.json").read_text(encoding="utf-8"))
prior_plan = json.loads((goal / "R56_DIRECT_V9_HELD_WORKLOAD_V1" / "source_plan.json").read_text(encoding="utf-8"))
prior_mapping = json.loads((goal / "R56_DIRECT_V9_PREINIT_CUSTODY_V1" / "actual.json").read_text(encoding="utf-8"))
assert analysis["state"] == "INCOMPLETE_PRESERVED_NO_RETRY" and source["state"] == "PASS_SCOPED_READBACK"
assert len(prior_plan["sources"]) == 72 and len(prior_mapping["parent"]["sources"]) == 17
held = {row["path"].casefold() for row in prior_plan["sources"] + prior_mapping["parent"]["sources"]}
rows = source["source_rows"]
assert len(rows) == 6 and all(row["path"].casefold() not in held for row in rows)
by_name = {row["module"]: row for row in rows}
assert set(by_name) == {"_compression", "_bz2", "bz2", "_lzma", "lzma", "shutil"}
images = [by_name[name] for name in ("_bz2", "_lzma")]
python_sources = [by_name[name] for name in ("_compression", "bz2", "lzma", "shutil")]
assert sum(row["bytes"] for row in images) == 257120 and sum(row["bytes"] for row in python_sources) == 87003

argparse_ref = next(row for row in prior_plan["sources"] if row["path"].casefold().endswith("\\lib\\argparse.py"))
argparse_raw = Path(argparse_ref["path"]).read_bytes()
assert hashlib.sha256(argparse_raw).hexdigest() == argparse_ref["sha256"]
driver = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PROJECT_INPUTS_V1\tests\test_dsat_runner_poison_classification.py")
driver_raw = driver.read_bytes()
assert hashlib.sha256(driver_raw).hexdigest() == "d578403369d3e65e8b0dec0748975f14cac9815cb4a80c856097fba269fbb238"
shutil_raw = Path(by_name["shutil"]["path"]).read_bytes()
bz2_raw, lzma_raw = (Path(by_name[name]["path"]).read_bytes() for name in ("bz2", "lzma"))
for name, raw in (("shutil", shutil_raw), ("bz2", bz2_raw), ("lzma", lzma_raw)):
    assert hashlib.sha256(raw).hexdigest() == by_name[name]["sha256"]
driver_tree, argparse_tree = ast.parse(driver_raw), ast.parse(argparse_raw)
main = next(n for n in driver_tree.body if isinstance(n, ast.FunctionDef) and n.name == "main")
assert any(isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "add_argument" for n in ast.walk(main))
container = next(n for n in argparse_tree.body if isinstance(n, ast.ClassDef) and n.name == "_ActionsContainer")
add = next(n for n in container.body if isinstance(n, ast.FunctionDef) and n.name == "add_argument")
assert any(isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "_get_formatter" for n in ast.walk(add))
formatter = next(n for n in argparse_tree.body if isinstance(n, ast.ClassDef) and n.name == "HelpFormatter")
init = next(n for n in formatter.body if isinstance(n, ast.FunctionDef) and n.name == "__init__")
assert any(isinstance(n, ast.Import) and any(alias.name == "shutil" for alias in n.names) for n in ast.walk(init))
def imports(raw):
    names = set()
    for node in ast.walk(ast.parse(raw)):
        if isinstance(node, ast.Import):
            names.update(x.name for x in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module)
    return names
assert {"bz2", "lzma"} <= imports(shutil_raw)
assert {"_compression", "_bz2"} <= imports(bz2_raw)
assert {"_compression", "_lzma"} <= imports(lzma_raw)
assert analysis["source_plus_eof_minimum"] == 344129
result = {"schema": "r56-workload-six-source-gap-plan/1", "state": "STATIC_DELTA_ONLY_NOT_AN_ATTEMPT",
          "failed_attempt_sha256": analysis["attempt_sha256"], "prior_attempt_result": "UNKNOWN_INCOMPLETE_NO_RETRY",
          "new_python_sources": [{k: row[k] for k in ("module", "path", "bytes", "sha256", "identity")} for row in python_sources],
          "new_image_candidates": [{k: row[k] for k in ("module", "path", "bytes", "sha256", "identity")} for row in images],
          "source_bytes": 344123, "source_plus_eof_minimum": 344129,
          "candidate_image_count": 19, "candidate_extra_source_count": 76,
          "candidate_unique_source_count": 95, "named_tracked_handle_projection": 134,
          "projection_conditions": "19 source handles, 19 sections, 76 extra sources, one identification token, 19 inherited duplicates; other handles excluded",
          "import_chain_static": ["Driver.main parser.add_argument", "argparse._ActionsContainer.add_argument _get_formatter",
                                  "argparse.HelpFormatter.__init__ imports shutil", "shutil imports bz2 and lzma",
                                  "bz2/lzma import _compression and native extensions"],
          "source_check": {"driver_sha256": hashlib.sha256(driver_raw).hexdigest(), "argparse_sha256": argparse_ref["sha256"]},
          "mapping_requirement": "hold 19 sections before birth, compare 17 initial images and two new extensions after they load; other dynamically loaded images require independent coverage",
          "formal_native_starts": 0, "scope_limit": "static plan; no new attempt, no actual PE mapping identity, no complete R1-R8 or source closure"}
with (here / "gap_plan_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, ensure_ascii=False, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "images": 19, "extra_sources": 76, "handles": 134}))
