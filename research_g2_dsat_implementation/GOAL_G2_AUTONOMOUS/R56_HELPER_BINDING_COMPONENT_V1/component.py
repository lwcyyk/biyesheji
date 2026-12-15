"""Supervise one synthetic helper-binding worker without retries."""
import hashlib
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
PYTHON = Path(r"C:\Users\a1887\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe")
process = subprocess.Popen([str(PYTHON), "-I", "-S", "-B", str(HERE / "worker.py")],
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
try:
    stdout, stderr = process.communicate(timeout=20)
except subprocess.TimeoutExpired:
    process.terminate()
    stdout, stderr = process.communicate()
    raise RuntimeError("HELPER_BINDING_WORKER_TIMEOUT")
for name, raw in (("worker.stdout.raw", stdout), ("worker.stderr.raw", stderr)):
    with (HERE / name).open("xb") as fp:
        fp.write(raw)
assert process.returncode == 0 and not stderr
worker = json.loads(stdout)
assert worker["state"] == "PASS_SCOPED_COMPONENT" and not worker["ctypes_loaded"]
result = {"schema": "r56-direct-helper-binding-component/1", "state": "PASS_SCOPED_COMPONENT",
          "worker_pid": process.pid, "worker_exit": process.returncode, "communicate_completed": True,
          "worker": worker, "worker_sha256": hashlib.sha256((HERE / "worker.py").read_bytes()).hexdigest(),
          "synthetic_children": 1, "formal_native_starts": 0,
          "scope_limit": "in-memory reader and unprotected components; formal source/loader qualification remains open"}
with (HERE / "actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps(result))
