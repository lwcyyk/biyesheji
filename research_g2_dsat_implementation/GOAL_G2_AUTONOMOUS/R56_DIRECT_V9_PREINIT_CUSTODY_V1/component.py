"""Supervise one source keeper; preserve it while any child is not terminal."""
import hashlib
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
PYTHON = Path(r"C:\Users\a1887\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe")
process = subprocess.Popen([str(PYTHON), "-I", "-S", "-B", str(HERE / "parent.py")],
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
slow = False
try:
    stdout, stderr = process.communicate(timeout=45)
except subprocess.TimeoutExpired:
    slow = True
    print("SOURCE_KEEPER_STILL_LIVE_WAITING", flush=True)
    # The keeper may own child/process handles. Keep observing the same one.
    stdout, stderr = process.communicate()
for name, raw in (("parent.stdout.raw", stdout), ("parent.stderr.raw", stderr)):
    with (HERE / name).open("xb") as fp:
        fp.write(raw)
try:
    parent = json.loads(stdout)
except (ValueError, UnicodeDecodeError):
    parent = {"state": "UNKNOWN", "failures": [{"stage": "parent-output", "reason": "UNPARSEABLE"}]}
passed = (process.returncode == 0 and not stderr and parent.get("state") == "PASS_SCOPED_COMPONENT" and
          len(parent.get("sources", [])) == 17 and len(parent.get("additional_sources", [])) == 70 and
          parent.get("additional_sources_held_through_all_children") is True and len(parent.get("children", {})) == 4 and
          parent.get("live_after") == 0 and parent.get("retained") == 0 and
          parent.get("file_pending") == 0 and not parent.get("ctypes_loaded"))
result = {"schema": "r56-direct-loader-image-mapping-component/1",
          "state": "PASS_SCOPED_COMPONENT" if passed else "UNKNOWN_OR_FAIL",
          "parent_pid": process.pid, "parent_exit": process.returncode, "slow_wait": slow,
          "communicate_completed": True, "stdout_bytes": len(stdout), "stderr_bytes": len(stderr),
          "parent": parent, "parent_sha256": hashlib.sha256((HERE / "parent.py").read_bytes()).hexdigest(),
          "supervisor_children": 1, "formal_native_starts": 0,
          "scope_limit": "one ordinary keeper with image and observed-subset source pins; full preinitialization closure remains unproved"}
with (HERE / "actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, ensure_ascii=True, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "parent_exit": process.returncode,
                  "sources": len(parent.get("sources", [])), "roles": list(parent.get("children", {})),
                  "failure": parent.get("failures")}, ensure_ascii=True))
