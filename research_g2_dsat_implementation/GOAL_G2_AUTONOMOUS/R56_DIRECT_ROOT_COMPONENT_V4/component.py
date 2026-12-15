"""Supervise one synthetic ROOT bootstrap and empty-Job component."""
import hashlib
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
PYTHON = Path(r"C:\Users\a1887\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe")
fixture = HERE.parent / "R56_H_DIRECT_BOOTSTRAP_COMPONENT_V1" / "valid.raw"
assert hashlib.sha256(fixture.read_bytes()).hexdigest() == hashlib.sha256(b"0123456789abcdef" * 4).hexdigest()
with fixture.open("rb", buffering=0) as stdin:
    process = subprocess.Popen([str(PYTHON), "-I", "-S", "-B", str(HERE / "worker.py")],
                               stdin=stdin, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        stdout, stderr = process.communicate(timeout=25)
    except subprocess.TimeoutExpired:
        process.terminate()
        stdout, stderr = process.communicate()
        raise RuntimeError("ROOT_DIRECT_WORKER_TIMEOUT")
for name, raw in (("stdout.raw", stdout), ("stderr.raw", stderr)):
    with (HERE / name).open("xb") as fp:
        fp.write(raw)
assert process.returncode == 0 and not stderr
worker = json.loads(stdout)
assert worker["state"] == "PASS_SCOPED_COMPONENT" and not worker["ctypes_loaded"]
result = {"schema": "r56-direct-root-bootstrap-job-component/1", "state": "PASS_SCOPED_COMPONENT",
          "worker_pid": process.pid, "worker_exit": process.returncode, "communicate_completed": True,
          "worker": worker, "worker_sha256": hashlib.sha256((HERE / "worker.py").read_bytes()).hexdigest(),
          "synthetic_children": 1, "formal_native_starts": 0,
          "scope_limit": "unprotected candidate components, synthetic digest and empty Job; no formal ROOT or child"}
with (HERE / "actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "worker_exit": process.returncode,
                  "bootstrap_counter": worker["bootstrap_counter"], "job_census": worker["job_census"],
                  "ctypes_loaded": worker["ctypes_loaded"]}))
