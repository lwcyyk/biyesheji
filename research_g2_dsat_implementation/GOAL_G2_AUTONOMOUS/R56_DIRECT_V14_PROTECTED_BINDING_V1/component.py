"""Collect one protected-source binding probe per role, without formal work."""
import hashlib
import json
from pathlib import Path
import subprocess

here = Path(__file__).resolve().parent
python = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V1\python.exe")
assert hashlib.sha256(python.read_bytes()).hexdigest() == "50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869"
rows = {}
if (here / "launch.slot").exists():
    raise RuntimeError("BINDING_ATTEMPT_ALREADY_RECORDED")
with (here / "launch.slot").open("xb") as slot:
    slot.write(b"ONE_FOUR_ROLE_BINDING_ATTEMPT\n")
    slot.flush()
for role in ("ROOT", "H", "L", "W"):
    process = subprocess.Popen([str(python), "-I", "-S", "-B", "-X", "utf8", str(here / "worker.py"), role],
                               stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    timeout = False
    try:
        stdout, stderr = process.communicate(timeout=30)
    except subprocess.TimeoutExpired:
        timeout = True
        process.terminate()
        stdout, stderr = process.communicate()
    for suffix, raw in (("stdout.raw", stdout), ("stderr.raw", stderr)):
        with (here / (role + "." + suffix)).open("xb") as fp:
            fp.write(raw)
    try:
        worker = json.loads(stdout)
    except (ValueError, UnicodeDecodeError):
        worker = {"state": "UNKNOWN", "issue": "UNPARSEABLE_OUTPUT"}
    rows[role] = {"pid": process.pid, "exit": process.returncode, "timeout": timeout,
                  "communicate_completed": True, "stdout_bytes": len(stdout), "stderr_bytes": len(stderr),
                  "worker": worker}
    process._handle.Close()
    rows[role]["original_handle_closed"] = True
    if timeout or process.returncode != 0 or stderr or worker.get("state") != "PASS_SCOPED_PROTECTED_BINDING":
        break
passed = len(rows) == 4 and all(row["exit"] == 0 and not row["timeout"] and row["stderr_bytes"] == 0
             and row["worker"].get("state") == "PASS_SCOPED_PROTECTED_BINDING"
             and row["worker"].get("formal_admission_called") is False
             and row["worker"].get("ctypes_loaded") is False for row in rows.values())
result = {"schema": "r56-v14-protected-binding-probe/1", "state": "PASS_SCOPED_COMPONENT" if passed else "UNKNOWN_OR_FAIL",
          "roles": rows, "formal_native_starts": 0,
          "scope_limit": "ordinary role probes with protected published sources; no external issuer, preinitialization custody, mapped-image equivalence, real admission or full budget"}
with (here / "actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, ensure_ascii=True, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "roles": {r: {"exit": x["exit"],
      "state": x["worker"].get("state"), "stderr_bytes": x["stderr_bytes"]} for r, x in rows.items()}}, ensure_ascii=True))
