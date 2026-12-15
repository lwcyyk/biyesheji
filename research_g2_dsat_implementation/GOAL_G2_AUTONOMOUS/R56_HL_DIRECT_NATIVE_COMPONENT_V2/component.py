"""Supervise one H/L direct-native synthetic worker."""
import hashlib
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
PYTHON = Path(r"C:\Users\a1887\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe")
worker = HERE / "worker.py"
process = subprocess.Popen([str(PYTHON), "-I", "-S", "-B", str(worker)],
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
try:
    stdout, stderr = process.communicate(timeout=20)
except subprocess.TimeoutExpired:
    process.terminate()
    stdout, stderr = process.communicate()
    raise RuntimeError("SYNTHETIC_WORKER_TIMEOUT")
for name, raw in (("stdout.raw", stdout), ("stderr.raw", stderr)):
    with (HERE / name).open("xb") as fp:
        fp.write(raw)
assert process.returncode == 0 and stderr == b""
observed = json.loads(stdout)
assert observed["state"] == "PASS_SCOPED_COMPONENT" and not observed["ctypes_loaded"]
result = {"schema": "r56-hl-direct-native-component/1", "state": "PASS_SCOPED_COMPONENT",
          "worker_pid": process.pid, "worker_exit": process.returncode, "communicate_completed": True,
          "stdout_bytes": len(stdout), "stderr_bytes": len(stderr), "worker": observed,
          "source_sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
                            for name in ("r56_direct_memory.py", "r56_native_direct.py", "worker.py")},
          "synthetic_children": 1, "formal_native_starts": 0,
          "scope_limit": "unprotected candidate and mock budgets; actual H/L source binding, Jobs, failure-tail pricing and full runs remain open"}
with (HERE / "actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "roles": [row["role"] for row in observed["rows"]],
                  "ctypes_loaded": observed["ctypes_loaded"], "worker_exit": process.returncode}))
