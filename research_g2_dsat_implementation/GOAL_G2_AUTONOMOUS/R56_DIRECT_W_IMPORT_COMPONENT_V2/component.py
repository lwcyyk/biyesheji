"""Supervise one frozen-Driver import-only W source census."""
import hashlib
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
PYTHON = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V1\python.exe")
assert hashlib.sha256(PYTHON.read_bytes()).hexdigest() == "50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869"
process = subprocess.Popen([str(PYTHON), "-I", "-S", "-B", "-X", "utf8", str(HERE / "worker.py"), "W"],
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
timed_out = False
try:
    stdout, stderr = process.communicate(timeout=25)
except subprocess.TimeoutExpired:
    timed_out = True
    process.terminate()
    stdout, stderr = process.communicate()
for name, raw in (("stdout.raw", stdout), ("stderr.raw", stderr)):
    with (HERE / name).open("xb") as fp:
        fp.write(raw)
try:
    worker = json.loads(stdout)
except (ValueError, UnicodeDecodeError):
    worker = {"state": "UNKNOWN", "issue": "OUTPUT_UNPARSEABLE"}
passed = (not timed_out and process.returncode == 0 and not stderr and
          worker.get("state") == "PASS_SCOPED_COMPONENT" and not worker.get("ctypes_loaded") and
          worker.get("driver_guard_hits") == 1 and worker.get("driver_main_called") is False)
result = {"schema": "r56-direct-w-driver-guarded-import-component/1",
          "state": "PASS_GUARDED_IMPORT_OBSERVATION" if passed else "UNKNOWN_OR_FAIL",
          "worker_pid": process.pid, "worker_exit": process.returncode, "worker_timeout": timed_out,
          "communicate_completed": True, "worker": worker,
          "worker_sha256": hashlib.sha256((HERE / "worker.py").read_bytes()).hexdigest(),
          "synthetic_children": 1, "formal_native_starts": 0,
          "scope_limit": "W runtime and frozen Driver import statements only; no Driver main or target execution"}
with (HERE / "actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, ensure_ascii=True, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "worker_exit": process.returncode,
                  "ctypes_loaded": worker.get("ctypes_loaded"),
                  "image_count": worker.get("image_observation", {}).get("count")}))
