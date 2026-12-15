"""Supervise one synthetic child per direct-H-bootstrap control."""
import hashlib
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
PYTHON = Path(r"C:\Users\a1887\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe")
WORKER = HERE / "worker.py"
GOOD = b"0123456789abcdef" * 4
for name, data in (("valid.raw", GOOD), ("invalid_hex.raw", b"G" * 64), ("short.raw", b"0" * 63)):
    with (HERE / name).open("xb") as fp:
        fp.write(data)


def run(name, filename, access, mode):
    with (HERE / filename).open(access, buffering=0) as stdin:
        process = subprocess.Popen([str(PYTHON), "-I", "-S", "-B", str(WORKER), mode],
                                   stdin=stdin, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            stdout, stderr = process.communicate(timeout=15)
        except subprocess.TimeoutExpired:
            process.terminate()
            stdout, stderr = process.communicate()
            raise RuntimeError("SYNTHETIC_CHILD_TIMEOUT")
        assert process.returncode == 0 and stderr == b""
    with (HERE / (name + ".stdout.raw")).open("xb") as fp:
        fp.write(stdout)
    with (HERE / (name + ".stderr.raw")).open("xb") as fp:
        fp.write(stderr)
    result = json.loads(stdout)
    assert not result["ctypes_loaded"]
    return {"pid": process.pid, "exit": process.returncode, "communicate_completed": True,
            "stdout_bytes": len(stdout), "stderr_bytes": len(stderr), "result": result}


rows = {
    "readonly": run("readonly", "valid.raw", "rb", "normal"),
    "writable": run("writable", "valid.raw", "r+b", "normal"),
    "invalid_hex": run("invalid_hex", "invalid_hex.raw", "rb", "normal"),
    "short": run("short", "short.raw", "rb", "normal"),
    "after_native": run("after_native", "valid.raw", "rb", "after_native"),
}
ok, writable, invalid, short, interrupted = (rows[name]["result"] for name in rows)
assert ok["state"] == "PASS" and ok["digest"] == GOOD.decode("ascii")
assert ok["bootstrap"]["eof"] and ok["stdin_closed"] and ok["read_bytes"] == 121
assert writable["state"] == "REFUSED" and writable["error"] == "ROOT_DIGEST_ACCESS" and writable["position"] == 0
assert invalid["state"] == "REFUSED" and invalid["error"] == "ROOT_DIGEST_SHORT_OR_HEX"
assert short["state"] == "REFUSED" and short["error"] == "ROOT_DIGEST_REGULAR64" and short["native_calls"] == 0
assert interrupted["state"] == "UNKNOWN" and interrupted["error_type"] == "MemoryError"
assert interrupted["position"] == 0 and interrupted["native_state"] == "CALL_DISPATCHING"
assert interrupted["retained_frame"]["stage"] == 2 and interrupted["retained_frame"]["raw_return"] == 0

result = {"schema": "r56-h-direct-bootstrap-component/1", "state": "PASS_SCOPED_COMPONENT",
          "source_sha256": hashlib.sha256((HERE / "h_bootstrap_direct.py").read_bytes()).hexdigest(),
          "rows": rows, "synthetic_child_processes": 5, "formal_native_starts": 0,
          "scope_limit": "synthetic files and an unprotected component loader; formal pre-import source custody and full H execution remain unproved"}
with (HERE / "actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, ensure_ascii=True, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "children": len(rows), "ctypes_loaded": False,
                  "readonly_read_bytes": ok["read_bytes"], "writable_refused_before_read": True,
                  "injected_original_outcome": interrupted["state"]}))
