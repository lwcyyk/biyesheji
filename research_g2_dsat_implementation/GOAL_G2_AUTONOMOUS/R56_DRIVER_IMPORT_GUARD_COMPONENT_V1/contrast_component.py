"""Run one baseline and one guarded local oracle process; never auto-retry."""
import hashlib
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
PYTHON = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V1\python.exe")
assert hashlib.sha256(PYTHON.read_bytes()).hexdigest() == "50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869"
rows = {}
for mode in ("baseline", "guarded"):
    process = subprocess.Popen([str(PYTHON), "-I", "-S", "-B", "-X", "utf8", str(HERE / "contrast_worker.py"), mode],
                               stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    timed_out = False
    try:
        stdout, stderr = process.communicate(timeout=120)
    except subprocess.TimeoutExpired:
        timed_out = True
        process.terminate()
        stdout, stderr = process.communicate()
    for suffix, raw in (("stdout.raw", stdout), ("stderr.raw", stderr)):
        with (HERE / ("contrast_" + mode + "." + suffix)).open("xb") as fp:
            fp.write(raw)
    try:
        worker = json.loads(stdout)
    except (ValueError, UnicodeDecodeError):
        worker = {"state": "UNKNOWN", "issue": "OUTPUT_UNPARSEABLE"}
    rows[mode] = {"pid": process.pid, "exit": process.returncode, "timeout": timed_out,
                  "communicate_completed": True, "stdout_bytes": len(stdout), "stderr_bytes": len(stderr),
                  "worker": worker}
passed = all(row["exit"] == 0 and not row["timeout"] and row["stderr_bytes"] == 0 and
             row["worker"].get("state") == "PASS_LOCAL_ORACLE" for row in rows.values())
if passed:
    baseline, guarded = rows["baseline"]["worker"], rows["guarded"]["worker"]
    fields = ("variant_id", "status", "ERROR_KNOWN", "ERROR_RECORDED", "ERROR_COMMITTED",
              "ERROR_PERSISTENCE_UNKNOWN", "status_store_returned", "diagnostic_store_returned",
              "subject_return", "subject_exception", "protocols", "result_statuses")
    same = all(all(a[key] == b[key] for key in fields) for a, b in zip(baseline["rows"], guarded["rows"]))
    passed = same and baseline["ctypes_loaded"] and not guarded["ctypes_loaded"] and guarded["guard_hits"] == 20
else:
    same = False
result = {"schema": "r56-driver-import-guard-local-contrast/1",
          "state": "PASS_LOCAL_CONTRAST" if passed else "UNKNOWN_OR_FAIL", "semantic_fields_equal": same,
          "rows": rows, "worker_sha256": hashlib.sha256((HERE / "contrast_worker.py").read_bytes()).hexdigest(),
          "synthetic_children": 2, "formal_native_starts": 0, "original28_and54": "NOT_RUN",
          "scope_limit": "two isolated local surrogate suites, fake budgets, no ROOT/H/Job or formal approval"}
with (HERE / "contrast_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, ensure_ascii=True, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "semantic_fields_equal": same,
                  "roles": {mode: {"exit": row["exit"], "state": row["worker"].get("state"),
                                    "stderr_bytes": row["stderr_bytes"]} for mode, row in rows.items()}}))
