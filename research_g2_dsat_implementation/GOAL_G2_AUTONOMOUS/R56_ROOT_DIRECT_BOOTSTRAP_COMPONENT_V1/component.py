"""Supervise four synthetic ROOT bootstrap controls without retries."""
import hashlib
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
PYTHON = Path(r"C:\Users\a1887\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe")
FIXTURE = HERE.parent / "R56_H_DIRECT_BOOTSTRAP_COMPONENT_V1"
assert hashlib.sha256((FIXTURE / "valid.raw").read_bytes()).hexdigest() == hashlib.sha256(b"0123456789abcdef" * 4).hexdigest()


def run(name, filename, access, mode):
    with (FIXTURE / filename).open(access, buffering=0) as stdin:
        process = subprocess.Popen([str(PYTHON), "-I", "-S", "-B", str(HERE / "worker.py"), mode],
                                   stdin=stdin, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            stdout, stderr = process.communicate(timeout=15)
        except subprocess.TimeoutExpired:
            process.terminate()
            stdout, stderr = process.communicate()
            raise RuntimeError("ROOT_BOOTSTRAP_WORKER_TIMEOUT")
    for suffix, raw in (("stdout.raw", stdout), ("stderr.raw", stderr)):
        with (HERE / (name + "." + suffix)).open("xb") as fp:
            fp.write(raw)
    assert process.returncode == 0 and not stderr
    result = json.loads(stdout)
    assert not result["ctypes_loaded"]
    return {"pid": process.pid, "exit": process.returncode, "communicate_completed": True, "result": result}


rows = {"readonly": run("readonly", "valid.raw", "rb", "normal"),
        "writable": run("writable", "valid.raw", "r+b", "normal"),
        "short": run("short", "short.raw", "rb", "normal"),
        "after_native": run("after_native", "valid.raw", "rb", "after_native")}
ok, writable, short, interrupted = (rows[name]["result"] for name in rows)
assert ok["state"] == "PASS" and ok["digest"] == "0123456789abcdef" * 4
assert ok["counter"] == {"calls": 7, "read_bytes": 121} and ok["proof"]["stdin_close_returned"]
assert writable["state"] == "REFUSED" and writable["error"] == "ROOT_MANIFEST_DIGEST_ACCESS" and writable["position"] == 0
assert short["state"] == "REFUSED" and short["error"] == "ROOT_MANIFEST_DIGEST_REGULAR64" and short["counter"]["calls"] == 2
assert interrupted["state"] == "UNKNOWN" and interrupted["position"] == 0
assert interrupted["pending_state"] == "CALL_DISPATCHING" and interrupted["retained_frame"]["stage"] == 2
result = {"schema": "r56-root-direct-bootstrap-component/1", "state": "PASS_SCOPED_COMPONENT",
          "source_sha256": hashlib.sha256((HERE / "root_bootstrap_direct.py").read_bytes()).hexdigest(),
          "rows": rows, "synthetic_children": 4, "formal_native_starts": 0,
          "scope_limit": "synthetic files and unprotected injected ABI; formal pre-import custody and full ROOT remain unproved"}
with (HERE / "actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "children": 4, "readonly_counter": ok["counter"],
                  "writable_refused_before_read": True, "fault_original": interrupted["state"]}))
