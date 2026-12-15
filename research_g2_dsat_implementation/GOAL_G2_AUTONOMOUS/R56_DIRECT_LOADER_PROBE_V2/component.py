"""Supervise three separate, probe-only direct-loader processes."""
import hashlib
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
PYTHON = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V1\python.exe")
assert hashlib.sha256(PYTHON.read_bytes()).hexdigest() == "50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869"
rows = {}
for role in ("ROOT", "H", "L"):
    process = subprocess.Popen([str(PYTHON), "-I", "-S", "-B", "-X", "utf8", str(HERE / "loader_probe.py"), role],
                               stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    timed_out = False
    try:
        stdout, stderr = process.communicate(timeout=25)
    except subprocess.TimeoutExpired:
        timed_out = True
        process.terminate()
        stdout, stderr = process.communicate()
    for suffix, raw in (("stdout.raw", stdout), ("stderr.raw", stderr)):
        with (HERE / (role + "." + suffix)).open("xb") as fp:
            fp.write(raw)
    try:
        worker = json.loads(stdout)
    except (ValueError, UnicodeDecodeError):
        worker = {"state": "UNKNOWN", "issue": "OUTPUT_UNPARSEABLE"}
    rows[role] = {"pid": process.pid, "exit": process.returncode, "timeout": timed_out,
                  "communicate_completed": True, "stdout_bytes": len(stdout), "stderr_bytes": len(stderr),
                  "worker": worker}
passed = all(row["exit"] == 0 and not row["timeout"] and row["stderr_bytes"] == 0 and
             row["worker"].get("state") == "PASS_SCOPED_COMPONENT" and
             not row["worker"].get("ctypes_loaded") for row in rows.values())
result = {"schema": "r56-direct-loader-probe-component/1", "state": "PASS_SCOPED_COMPONENT" if passed else "UNKNOWN_OR_FAIL",
          "rows": rows, "loader_sha256": hashlib.sha256((HERE / "loader_probe.py").read_bytes()).hexdigest(),
          "synthetic_children": 3, "formal_native_starts": 0,
          "scope_limit": "protected interpreter and probe-only local source paths; no pre-initialization custody or mapped-image equivalence"}
with (HERE / "actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, ensure_ascii=True, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "roles": {role: {"exit": row["exit"],
      "state": row["worker"].get("state"), "stderr_bytes": row["stderr_bytes"]} for role, row in rows.items()}}))
