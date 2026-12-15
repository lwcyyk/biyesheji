"""Supervise the synthetic no-process-creation attribute-list control."""
import hashlib
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
PYTHON = Path(r"C:\Users\a1887\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe")
process = subprocess.Popen([str(PYTHON), "-I", "-S", "-B", str(HERE / "clock_worker.py")],
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
try:
    stdout, stderr = process.communicate(timeout=20)
except subprocess.TimeoutExpired:
    process.terminate()
    stdout, stderr = process.communicate()
    raise RuntimeError("ATTRIBUTE_WORKER_TIMEOUT")
for name, raw in (("clock.stdout.raw", stdout), ("clock.stderr.raw", stderr)):
    with (HERE / name).open("xb") as fp:
        fp.write(raw)
assert process.returncode == 0 and stderr == b""
observed = json.loads(stdout)
assert observed["state"] == "PASS_SCOPED_COMPONENT" and not observed["ctypes_loaded"]
result = {"schema": "r56-direct-native-clock-component/1", "state": "PASS_SCOPED_COMPONENT",
          "worker_pid": process.pid, "worker_exit": process.returncode, "communicate_completed": True,
          "stdout_bytes": len(stdout), "stderr_bytes": len(stderr), "worker": observed,
          "worker_sha256": hashlib.sha256((HERE / "clock_worker.py").read_bytes()).hexdigest(),
          "synthetic_children": 1, "formal_native_starts": 0,
          "scope_limit": "real H HostBudget for one work and one cleanup call; full runtime budget remains open"}
with (HERE / "clock_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps(result))
