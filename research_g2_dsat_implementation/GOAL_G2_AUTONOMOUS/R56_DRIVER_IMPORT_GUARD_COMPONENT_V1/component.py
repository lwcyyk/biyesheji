"""Supervise one synthetic Driver import-guard control without retry."""
import hashlib
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
PYTHON = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V1\python.exe")
assert hashlib.sha256(PYTHON.read_bytes()).hexdigest() == "50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869"
process = subprocess.Popen([str(PYTHON), "-I", "-S", "-B", "-X", "utf8", str(HERE / "worker.py")],
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
try:
    stdout, stderr = process.communicate(timeout=25)
except subprocess.TimeoutExpired:
    process.terminate()
    stdout, stderr = process.communicate()
    raise RuntimeError("DRIVER_GUARD_WORKER_TIMEOUT")
for name, raw in (("stdout.raw", stdout), ("stderr.raw", stderr)):
    with (HERE / name).open("xb") as fp:
        fp.write(raw)
assert process.returncode == 0 and not stderr
worker = json.loads(stdout)
assert worker["state"] == "PASS_SCOPED_COMPONENT" and not worker["ctypes_loaded"]
result = {"schema": "r56-driver-import-guard-component/1", "state": "PASS_SCOPED_COMPONENT",
          "worker_pid": process.pid, "worker_exit": process.returncode, "communicate_completed": True,
          "worker": worker, "worker_sha256": hashlib.sha256((HERE / "worker.py").read_bytes()).hexdigest(),
          "synthetic_children": 1, "formal_native_starts": 0,
          "scope_limit": "only frozen Driver early-stop main; source/loader qualification and full W oracle remain open"}
with (HERE / "actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps(result))
