"""Supervise one direct process/token worker without retries."""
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
    raise RuntimeError("DIRECT_SDK_WORKER_TIMEOUT")
for name, raw in (("stdout.raw", stdout), ("stderr.raw", stderr)):
    with (HERE / name).open("xb") as fp:
        fp.write(raw)
assert process.returncode == 0 and not stderr
worker = json.loads(stdout)
assert worker["state"] == "PASS_SCOPED_COMPONENT" and not worker["ctypes_loaded"]
result = {"schema": "r56-direct-sdk-local-duplicate-component/1", "state": "PASS_SCOPED_COMPONENT",
          "worker_pid": process.pid, "worker_exit": process.returncode, "communicate_completed": True,
          "worker": worker, "source_sha256": hashlib.sha256((HERE / "direct_sdk.py").read_bytes()).hexdigest(),
          "synthetic_children": 1, "formal_native_starts": 0,
          "scope_limit": "local duplicate and ordinary-role rejection; remote transfer, elevated success and source qualification remain open"}
with (HERE / "actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "worker_exit": process.returncode,
                  "ctypes_loaded": worker["ctypes_loaded"], "duplicate_same_identity": worker["local_duplicate_same_identity"], "actor_rejected": worker["ordinary_actor_refused_before_charge"]}))
