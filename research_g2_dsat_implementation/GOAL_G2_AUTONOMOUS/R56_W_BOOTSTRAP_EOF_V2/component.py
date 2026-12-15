"""Run one ordinary V11 EOF fixture and retain both streams."""
import hashlib
import json
from pathlib import Path
import subprocess

here = Path(__file__).resolve().parent
python = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V1\python.exe")
assert hashlib.sha256(python.read_bytes()).hexdigest() == "50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869"
process = subprocess.Popen([str(python), "-I", "-S", "-B", "-X", "utf8", str(here / "worker.py")],
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
timed_out = False
try:
    stdout, stderr = process.communicate(timeout=30)
except subprocess.TimeoutExpired:
    timed_out = True
    process.terminate()
    stdout, stderr = process.communicate()
for name, raw in (("stdout.raw", stdout), ("stderr.raw", stderr)):
    with (here / name).open("xb") as fp:
        fp.write(raw)
try:
    worker = json.loads(stdout)
except (ValueError, UnicodeDecodeError):
    worker = {"state": "UNKNOWN", "issue": "UNPARSEABLE_OUTPUT"}
passed = (not timed_out and process.returncode == 0 and not stderr and
          worker.get("state") == "PASS_SCOPED_COMPONENT" and len(worker.get("real_cases", [])) == 3
          and len(worker.get("fake_cases", [])) == 5 and worker.get("handles_after") == worker.get("pending_after") == 0
          and worker.get("failed_w_workload_rerun") is False)
result = {"schema": "r56-w-bootstrap-eof-pipe-run/1", "state": "PASS_SCOPED_COMPONENT" if passed else "UNKNOWN_OR_FAIL",
          "worker_pid": process.pid, "worker_exit": process.returncode, "timeout": timed_out,
          "communicate_completed": True, "stdout_bytes": len(stdout), "stderr_bytes": len(stderr),
          "worker": worker, "worker_sha256": hashlib.sha256((here / "worker.py").read_bytes()).hexdigest(),
          "formal_native_starts": 0,
          "scope_limit": "one ordinary EOF pipe fixture with fake limits; no W job, formal launch or failed workload retry"}
process._handle.Close()
result["original_handle_closed"] = True
with (here / "actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, ensure_ascii=True, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "exit": process.returncode, "worker": worker.get("state")}))
