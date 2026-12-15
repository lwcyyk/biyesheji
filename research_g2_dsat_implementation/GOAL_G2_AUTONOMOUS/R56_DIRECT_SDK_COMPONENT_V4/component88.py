"""Supervise one ordinary-process, 88-source direct-SDK component."""
import hashlib
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
PYTHON = Path(r"C:\Users\a1887\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe")
process = subprocess.Popen([str(PYTHON), "-I", "-S", "-B", str(HERE / "worker88.py")],
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
timed_out = False
try:
    stdout, stderr = process.communicate(timeout=45)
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
    worker = {"state": "UNKNOWN", "failures": [{"stage": "parse", "message": "worker output unavailable"}]}
passed = (not timed_out and process.returncode == 0 and not stderr and
          worker.get("state") == "PASS_SCOPED_COMPONENT" and worker.get("pinned_count") == 88 and
          worker.get("file_completed_total") == 1353 and worker.get("file_pending_peak") == 1 and
          worker.get("live_after_close") == 0 and worker.get("concurrent_token_peak") == 90 and
          not worker.get("ctypes_loaded"))
result = {"schema": "r56-direct-sdk-88-source-component/1",
          "state": "PASS_SCOPED_COMPONENT" if passed else "UNKNOWN_OR_FAIL",
          "worker_pid": process.pid, "worker_exit": process.returncode, "worker_timeout": timed_out,
          "communicate_completed": True, "stdout_bytes": len(stdout), "stderr_bytes": len(stderr),
          "worker": worker, "worker_sha256": hashlib.sha256((HERE / "worker88.py").read_bytes()).hexdigest(),
          "synthetic_children": 1, "formal_native_starts": 0,
          "scope_limit": "one ordinary process; no formal ROOT, elevated role, authority continuity or full resources"}
with (HERE / "actual88.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, ensure_ascii=True, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "worker_exit": process.returncode,
                  "worker_timeout": timed_out, "pinned_count": worker.get("pinned_count"),
                  "completed": worker.get("file_completed_total"), "pending_peak": worker.get("file_pending_peak"),
                  "failure": worker.get("failures")}))
