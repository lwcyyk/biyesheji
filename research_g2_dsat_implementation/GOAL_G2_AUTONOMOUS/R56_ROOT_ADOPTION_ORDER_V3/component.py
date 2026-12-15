"""Stage source-bound fixtures and run four default-closed binding controls."""
import ast
import hashlib
import json
from pathlib import Path
import subprocess

here = Path(__file__).resolve().parent
record = json.loads((here / "build_actual.json").read_text(encoding="utf-8"))
assert record["state"] == "CANDIDATE_DEFAULT_CLOSED"
loader_raw = (here / "direct_loader.py").read_bytes()
assert len(loader_raw) == record["sources"]["direct_loader.py"]["bytes"]
assert hashlib.sha256(loader_raw).hexdigest() == record["sources"]["direct_loader.py"]["sha256"]
loader_tree = ast.parse(loader_raw)
gate = next(node for node in loader_tree.body if isinstance(node, ast.Assign)
            and any(isinstance(t, ast.Name) and t.id == "_QUALIFIED_LOADER_READY" for t in node.targets))
assert isinstance(gate.value, ast.Constant) and gate.value.value is False
main = next(node for node in loader_tree.body if isinstance(node, ast.FunctionDef) and node.name == "main")
assert isinstance(main.body[0], ast.If) and ast.unparse(main.body[0].test) == "not _QUALIFIED_LOADER_READY"

for filename, role in (("root_provider.py", "H"), ("trusted_h.py", "L"), ("targeted_validator.py", "W")):
    raw = (here / filename).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == record["sources"][filename]["sha256"]
    tree = ast.parse(raw)
    assignments = [n for n in ast.walk(tree) if isinstance(n, ast.Assign) and isinstance(n.value, ast.List)
                   and any(isinstance(t, ast.Name) and t.id == "argv" for t in n.targets)]
    matches = [n for n in assignments if any(isinstance(v, ast.Name) and v.id == "DIRECT_LOADER" for v in n.value.elts)]
    assert len(matches) == 1
    parts = [ast.unparse(v) for v in matches[0].value.elts]
    index = parts.index("DIRECT_LOADER")
    assert parts[index+1:index+3] == ["'--r56-role'", repr(role)]

fixture = here / "fixture"
fixture.mkdir(exist_ok=False)
stage = []
for leaf, ref in record["loader_source_refs"].items():
    data = Path(ref["path"]).read_bytes()
    assert len(data) == ref["bytes"] and hashlib.sha256(data).hexdigest() == ref["sha256"]
    with (fixture / leaf).open("xb") as fp:
        fp.write(data)
    stage.append({"leaf": leaf, "bytes": len(data), "sha256": ref["sha256"]})
with (fixture / "direct_loader.py").open("xb") as fp:
    fp.write(loader_raw)
stage.append({"leaf": "direct_loader.py", "bytes": len(loader_raw), "sha256": hashlib.sha256(loader_raw).hexdigest()})
with (here / "fixture_stage.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump({"schema": "r56-loader-ordinary-fixture-stage/1", "objects": stage,
               "protected_publication": False}, fp, ensure_ascii=True, indent=2)
    fp.write("\n")

python = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V1\python.exe")
assert hashlib.sha256(python.read_bytes()).hexdigest() == "50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869"
rows = {}
for role in ("ROOT", "H", "L", "W"):
    process = subprocess.Popen([str(python), "-I", "-S", "-B", "-X", "utf8",
                                str(here / "fixture_worker.py"), role, str(fixture)],
                               stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    timed_out = False
    try:
        stdout, stderr = process.communicate(timeout=30)
    except subprocess.TimeoutExpired:
        timed_out = True
        process.terminate()
        stdout, stderr = process.communicate()
    for suffix, data in (("stdout.raw", stdout), ("stderr.raw", stderr)):
        with (here / (role + "." + suffix)).open("xb") as fp:
            fp.write(data)
    try:
        worker = json.loads(stdout)
    except (ValueError, UnicodeDecodeError):
        worker = {"state": "UNKNOWN", "issue": "UNPARSEABLE_OUTPUT"}
    rows[role] = {"pid": process.pid, "exit": process.returncode, "timeout": timed_out,
                  "communicate_completed": True, "stdout_bytes": len(stdout), "stderr_bytes": len(stderr),
                  "worker": worker}
    process._handle.Close()
    rows[role]["original_handle_closed"] = True

for ref in stage:
    data = (fixture / ref["leaf"]).read_bytes()
    assert len(data) == ref["bytes"] and hashlib.sha256(data).hexdigest() == ref["sha256"]
passed = all(row["exit"] == 0 and not row["timeout"] and row["stderr_bytes"] == 0 and
             row["worker"].get("state") == "PASS_SCOPED_COMPONENT" and
             row["worker"].get("admission_called") is False and
             row["worker"].get("default_closed") is True for row in rows.values())
result = {"schema": "r56-direct-loader-fixture/1", "state": "PASS_SCOPED_COMPONENT" if passed else "UNKNOWN_OR_FAIL",
          "rows": rows, "fixture_source_rehash_matched": True, "loader_default_closed": True,
          "formal_native_starts": 0, "protected_publication": False,
          "scope_limit": "ordinary staged fixture only; no initialization-before-custody, formal authority, complete native counters, deadlines or joint resource proof"}
with (here / "actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, ensure_ascii=True, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "roles": {r: {"exit": x["exit"],
      "state": x["worker"].get("state"), "stderr_bytes": x["stderr_bytes"]} for r, x in rows.items()}}, ensure_ascii=True))
