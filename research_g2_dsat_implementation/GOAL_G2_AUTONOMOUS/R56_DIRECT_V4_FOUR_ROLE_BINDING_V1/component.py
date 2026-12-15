"""Run each V4 role once in a fixture that stops before admission."""
import hashlib
import json
from pathlib import Path
import subprocess

here = Path(__file__).resolve().parent
python = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V1\python.exe")
assert hashlib.sha256(python.read_bytes()).hexdigest() == "50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869"
results = {}
for role in ("ROOT", "H", "L", "W"):
    process = subprocess.Popen([str(python), "-I", "-S", "-B", "-X", "utf8", str(here / "worker.py"), role],
                               stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    timed_out = False
    try:
        stdout, stderr = process.communicate(timeout=30)
    except subprocess.TimeoutExpired:
        timed_out = True
        process.terminate()
        stdout, stderr = process.communicate()
    for suffix, raw in (("stdout.raw", stdout), ("stderr.raw", stderr)):
        with (here / (role + "." + suffix)).open("xb") as fp:
            fp.write(raw)
    try:
        worker = json.loads(stdout)
    except (ValueError, UnicodeDecodeError):
        worker = {"state": "UNKNOWN", "issue": "UNPARSEABLE_WORKER_OUTPUT"}
    results[role] = {"pid": process.pid, "exit": process.returncode, "timeout": timed_out,
                     "communicate_completed": True, "stdout_bytes": len(stdout), "stderr_bytes": len(stderr),
                     "worker": worker}
    process._handle.Close()
    results[role]["original_handle_closed"] = True
passed = all(row["exit"] == 0 and not row["timeout"] and row["stderr_bytes"] == 0 and
             row["worker"].get("state") == "PASS_SCOPED_COMPONENT" and
             row["worker"].get("ctypes_loaded") is False and
             row["worker"].get("probe", {}).get("bound_main_reached_parser") is True and
             row["worker"]["probe"].get("admission_called") is False and
             row["worker"]["probe"].get("work_called") is False for row in results.values())
record = {"schema": "r56-direct-v4-four-role-binding/1", "state": "PASS_SCOPED_COMPONENT" if passed else "UNKNOWN_OR_FAIL",
          "worker_sha256": hashlib.sha256((here / "worker.py").read_bytes()).hexdigest(),
          "roles": results, "formal_native_starts": 0,
          "scope_limit": "four non-formal separate processes; candidate sources are unprotected; admission and formal work deliberately not entered"}
with (here / "actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(record, fp, ensure_ascii=True, indent=2)
    fp.write("\n")
print(json.dumps({"state": record["state"], "roles": {r: {"exit": v["exit"], "timeout": v["timeout"],
      "state": v["worker"].get("state")} for r, v in results.items()}}, ensure_ascii=True))
