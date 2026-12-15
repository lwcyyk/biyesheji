"""Supervise one direct-ABI synthetic Job worker without retries."""
import hashlib
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
PYTHON = Path(r"C:\Users\a1887\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe")
process = subprocess.Popen([str(PYTHON), "-I", "-S", "-B", str(HERE / "job_worker.py")],
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
timed_out = False
try:
    stdout, stderr = process.communicate(timeout=45)
except subprocess.TimeoutExpired:
    timed_out = True
    process.terminate()
    stdout, stderr = process.communicate()
for name, raw in (("job_worker.stdout.raw", stdout), ("job_worker.stderr.raw", stderr)):
    with (HERE / name).open("xb") as fp:
        fp.write(raw)
try:
    worker = json.loads(stdout)
except (ValueError, UnicodeDecodeError):
    worker = {"state": "UNKNOWN", "issue": "WORKER_OUTPUT_UNPARSEABLE"}
ok = (not timed_out and process.returncode == 0 and not stderr and
      worker.get("state") == "PASS_SCOPED_COMPONENT" and worker.get("created") and
      worker.get("terminal") and worker.get("exit") == 0 and
      worker.get("stdout_eof") and worker.get("stderr_eof") and
      worker.get("handles_remaining") == 0 and worker.get("pending_slots") == 0 and
      not worker.get("ownership_unknown") and not worker.get("ctypes_loaded") and
      worker.get("clock_account_matches_native_calls"))
result = {"schema": "r56-direct-native-job-component/1",
          "state": "PASS_SCOPED_COMPONENT" if ok else "UNKNOWN_OR_FAIL",
          "worker_pid": process.pid, "worker_exit": process.returncode,
          "worker_timeout": timed_out, "communicate_completed": True,
          "stdout_bytes": len(stdout), "stderr_bytes": len(stderr), "worker": worker,
          "worker_sha256": hashlib.sha256((HERE / "job_worker.py").read_bytes()).hexdigest(),
          "supervisor_children": 1, "formal_native_starts": 0,
          "scope_limit": "one synthetic Job/child; mock budgets, unprotected loader and no R56 formal run"}
with (HERE / "job_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps(result))
