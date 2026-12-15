"""Supervise one synthetic suspended-child handoff without restart."""
import hashlib
import json
from pathlib import Path
import subprocess

here = Path(__file__).resolve().parent
python = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V1\python.exe")
assert hashlib.sha256(python.read_bytes()).hexdigest() == "50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869"
assert hashlib.sha256((here / "parent.py").read_bytes()).hexdigest() == "15e46774d409383d9b5717c97ed4313d35d9088758541c6c87fb719093a6a1a8"
assert hashlib.sha256((here / "child.py").read_bytes()).hexdigest() == "16d3d8a0f0f51435fdaaac5f5c74f484bc899a564919c45337113cb7cf2b34fe"
for name in ("journal.jsonl", "parent.actual.json", "child.stdout.raw", "child.stderr.raw", "actual.json"):
    assert not (here / name).exists()
process = subprocess.Popen([str(python), "-I", "-S", "-B", "-X", "utf8", str(here / "parent.py")],
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
slow = False
try:
    stdout, stderr = process.communicate(timeout=45)
except subprocess.TimeoutExpired:
    slow = True
    print("FRAME_KEEPER_STILL_LIVE_WAITING", flush=True)
    stdout, stderr = process.communicate()
for name, raw in (("parent.stdout.raw", stdout), ("parent.stderr.raw", stderr)):
    with (here / name).open("xb") as fp:
        fp.write(raw)
parent_path = here / "parent.actual.json"
try:
    parent = json.loads(parent_path.read_bytes())
except (OSError, ValueError, UnicodeDecodeError):
    parent = {"state": "UNKNOWN", "issue": "PARENT_RECORD_UNAVAILABLE"}
passed = (process.returncode == 0 and not stderr and parent.get("state") == "PASS_SCOPED_COMPONENT"
          and parent.get("create_calls") == parent.get("write_calls") == parent.get("resume_calls") == 1
          and parent.get("termination_calls") == 0 and parent.get("child_exit") == 0
          and parent.get("stdout_eof") is True and parent.get("stderr_eof") is True
          and all(row["returned"] for row in parent.get("close_results", [])))
result = {"schema": "r56-v11-cross-process-frame-run/1", "state": "PASS_SCOPED_COMPONENT" if passed else "UNKNOWN_OR_FAIL",
          "parent_pid": process.pid, "parent_exit": process.returncode, "slow_wait": slow,
          "communicate_completed": True, "stdout_bytes": len(stdout), "stderr_bytes": len(stderr),
          "parent": parent, "formal_native_starts": 0, "failed_w_workload_rerun": False,
          "scope_limit": "one synthetic suspended child, no Job creation or formal W; environment and full resource qualification remain separate"}
process._handle.Close()
result["parent_original_handle_closed"] = True
with (here / "actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, ensure_ascii=True, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "parent_exit": process.returncode,
                  "child_exit": parent.get("child_exit"), "issue": parent.get("issue")}))
