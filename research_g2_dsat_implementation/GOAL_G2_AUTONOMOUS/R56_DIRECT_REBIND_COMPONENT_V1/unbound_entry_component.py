"""Observe direct fresh-process entry refusal before any formal arguments."""
import hashlib
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
PYTHON = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V1\python.exe")
assert hashlib.sha256(PYTHON.read_bytes()).hexdigest() == "50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869"
manifest = json.loads((HERE / "build_actual.json").read_text(encoding="utf-8"))
rows = {}
for role, filename in (("ROOT", "root_provider.py"), ("H", "trusted_h.py"), ("L", "targeted_validator.py")):
    target = HERE / filename
    assert hashlib.sha256(target.read_bytes()).hexdigest() == manifest["sources"][filename]["sha256"]
    process = subprocess.Popen([str(PYTHON), "-I", "-S", "-B", "-X", "utf8", str(target)],
                               stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    timed_out = False
    try:
        stdout, stderr = process.communicate(timeout=20)
    except subprocess.TimeoutExpired:
        timed_out = True
        process.terminate()
        stdout, stderr = process.communicate()
    for suffix, raw in (("stdout.raw", stdout), ("stderr.raw", stderr)):
        with (HERE / ("unbound_" + role + "." + suffix)).open("xb") as fp:
            fp.write(raw)
    rows[role] = {"pid": process.pid, "exit": process.returncode, "timeout": timed_out,
                  "communicate_completed": True, "stdout_bytes": len(stdout), "stderr_bytes": len(stderr),
                  "unbound_guard_observed": b"DIRECT_COMPONENTS_UNQUALIFIED" in stderr}
passed = all(row["exit"] != 0 and not row["timeout"] and row["stdout_bytes"] == 0 and
             row["unbound_guard_observed"] for row in rows.values())
result = {"schema": "r56-direct-unbound-entry-component/1", "state": "PASS_REFUSAL_CONTROL" if passed else "UNKNOWN_OR_FAIL",
          "roles": rows, "synthetic_children": 3, "formal_native_starts": 0,
          "scope_limit": "fresh process guard only; no formal command, policy, grant or target work"}
with (HERE / "unbound_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps(result))
