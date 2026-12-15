"""Observe one ordinary synthetic V9 remote adoption without retry."""
import hashlib
import json
from pathlib import Path
import subprocess

here = Path(__file__).resolve().parent
python = Path(r"C:\Users\a1887\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe")
process = subprocess.Popen([str(python), "-I", "-S", "-B", "-X", "utf8", str(here / "transfer_worker.py")],
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
slow = False
try:
    stdout, stderr = process.communicate(timeout=45)
except subprocess.TimeoutExpired:
    slow = True
    print("ADOPTION_KEEPER_STILL_LIVE_WAITING", flush=True)
    stdout, stderr = process.communicate()
for name, raw in (("transfer_worker.stdout.raw", stdout), ("transfer_worker.stderr.raw", stderr)):
    with (here / name).open("xb") as fp:
        fp.write(raw)
try:
    worker = json.loads(stdout)
except (ValueError, UnicodeDecodeError):
    worker = {"state": "UNKNOWN", "issue": "UNPARSEABLE_WORKER_OUTPUT"}
passed = (process.returncode == 0 and not stderr and worker.get("state") == "PASS_SCOPED_COMPONENT"
          and worker.get("receiver_terminal") is True and worker.get("receiver_exit") == 0
          and worker.get("stdout_eof") is True and worker.get("stderr_eof") is True
          and worker.get("remote_duplicate_calls") == 1 and worker.get("handles_after") == 0
          and worker.get("retained") == 0 and worker.get("ctypes_loaded") is False)
result = {"schema": "r56-v9-real-remote-adoption-component/1", "state": "PASS_SCOPED_COMPONENT" if passed else "UNKNOWN_OR_FAIL",
          "worker_pid": process.pid, "worker_exit": process.returncode, "slow_wait": slow,
          "communicate_completed": True, "stdout_bytes": len(stdout), "stderr_bytes": len(stderr),
          "worker": worker, "worker_sha256": hashlib.sha256((here / "transfer_worker.py").read_bytes()).hexdigest(),
          "receiver_sha256": hashlib.sha256((here / "receiver.py").read_bytes()).hexdigest(),
          "formal_native_starts": 0,
          "scope_limit": "one ordinary synthetic receiver and directory; ACL gate stubbed, no formal authority or preinitialization custody"}
with (here / "actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, ensure_ascii=True, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "worker_exit": process.returncode,
                  "issue": worker.get("issue"), "receiver_terminal": worker.get("receiver_terminal")}, ensure_ascii=True))
