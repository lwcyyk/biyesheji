"""Supervise one synthetic remote-handle transfer without automatic retry."""
import hashlib
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
PYTHON = Path(r"C:\Users\a1887\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe")
process = subprocess.Popen([str(PYTHON), "-I", "-S", "-B", str(HERE / "transfer_worker.py")],
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
timed_out = False
try:
    stdout, stderr = process.communicate(timeout=35)
except subprocess.TimeoutExpired:
    timed_out = True
    process.terminate()
    stdout, stderr = process.communicate()
for name, raw in (("transfer_worker.stdout.raw", stdout), ("transfer_worker.stderr.raw", stderr)):
    with (HERE / name).open("xb") as fp:
        fp.write(raw)
try:
    worker = json.loads(stdout)
except (ValueError, UnicodeDecodeError):
    worker = {"state": "UNKNOWN", "issue": "WORKER_OUTPUT_UNPARSEABLE"}
passed = (not timed_out and process.returncode == 0 and not stderr and
          worker.get("state") == "PASS_SCOPED_COMPONENT" and worker.get("receiver_terminal") and
          worker.get("receiver_exit") == 0 and worker.get("stdout_eof") and worker.get("stderr_eof") and
          worker.get("handles_after") == 0 and worker.get("retained") == 0 and
          worker.get("remote_duplicate_calls") == 1 and not worker.get("ctypes_loaded") and
          worker.get("local_resolution", {}).get("remote") == "ROOT_CONFIRMATION_PENDING")
result = {"schema": "r56-direct-sdk-remote-transfer-component/1",
          "state": "PASS_SCOPED_COMPONENT" if passed else "UNKNOWN_OR_FAIL",
          "worker_pid": process.pid, "worker_exit": process.returncode, "worker_timeout": timed_out,
          "communicate_completed": True, "stdout_bytes": len(stdout), "stderr_bytes": len(stderr),
          "worker": worker, "worker_sha256": hashlib.sha256((HERE / "transfer_worker.py").read_bytes()).hexdigest(),
          "supervisor_children": 1, "formal_native_starts": 0,
          "scope_limit": "synthetic recipient and directory; receipt channel and loader are not formally qualified"}
with (HERE / "transfer_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, ensure_ascii=True, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "worker_exit": process.returncode,
                  "worker_timeout": timed_out, "worker": worker}, ensure_ascii=True))
