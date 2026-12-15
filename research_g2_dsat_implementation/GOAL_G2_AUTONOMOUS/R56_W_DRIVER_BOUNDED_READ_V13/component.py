"""Verify already staged V13 fixture and bind four nonformal roles."""
import ast
import hashlib
import json
from pathlib import Path
import subprocess
here = Path(__file__).resolve().parent
record = json.loads((here / "build_actual.json").read_text(encoding="utf-8"))
assert record["state"] == "CANDIDATE_DEFAULT_CLOSED"
fixture = here / "fixture"
stage = json.loads((here / "fixture_stage.json").read_text(encoding="utf-8"))["objects"]
assert len(stage) == 16
for ref in stage:
    data = (fixture / ref["leaf"]).read_bytes()
    assert len(data) == ref["bytes"] and hashlib.sha256(data).hexdigest() == ref["sha256"]
loader_tree = ast.parse((here / "direct_loader.py").read_bytes())
gate = next(n.value for n in loader_tree.body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "_QUALIFIED_LOADER_READY" for t in n.targets))
assert isinstance(gate, ast.Constant) and gate.value is False
python = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V1\python.exe")
assert hashlib.sha256(python.read_bytes()).hexdigest() == "50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869"
rows = {}
if (here / "launch.slot").exists():
    raise RuntimeError("BINDING_ATTEMPT_ALREADY_RECORDED")
with (here / "launch.slot").open("xb") as slot:
    slot.write(b"ONE_V13_BINDING_ATTEMPT\n")
    slot.flush()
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
    if timed_out or process.returncode != 0 or stderr or worker.get("state") != "PASS_SCOPED_COMPONENT":
        break

for ref in stage:
    data = (fixture / ref["leaf"]).read_bytes()
    assert len(data) == ref["bytes"] and hashlib.sha256(data).hexdigest() == ref["sha256"]
passed = len(rows) == 4 and all(row["exit"] == 0 and not row["timeout"] and row["stderr_bytes"] == 0 and
             row["worker"].get("state") == "PASS_SCOPED_COMPONENT" and
             row["worker"].get("admission_called") is False and
             row["worker"].get("default_closed") is True for row in rows.values())
result = {"schema": "r56-v13-bounded-loader-fixture/1", "state": "PASS_SCOPED_COMPONENT" if passed else "UNKNOWN_OR_FAIL",
          "rows": rows, "fixture_source_rehash_matched": True, "loader_default_closed": True,
          "formal_native_starts": 0, "protected_publication": False,
          "scope_limit": "ordinary staged fixture only; no initialization-before-custody, formal authority, complete native counters, deadlines or joint resource proof"}
with (here / "actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, ensure_ascii=True, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "roles": {r: {"exit": x["exit"],
      "state": x["worker"].get("state"), "stderr_bytes": x["stderr_bytes"]} for r, x in rows.items()}}, ensure_ascii=True))
