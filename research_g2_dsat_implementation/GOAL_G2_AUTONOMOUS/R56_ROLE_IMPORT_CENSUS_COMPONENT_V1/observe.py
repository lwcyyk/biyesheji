"""Start each non-formal role census once and keep the original process handle."""
import ctypes
import hashlib
import json
import os
import subprocess
from ctypes import wintypes as w
from pathlib import Path

here = Path(__file__).resolve().parent
python = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V1\python.exe")
probe, journal, output = here / "census.py", here / "outer.journal.jsonl", here / "outer.json"
for path in (journal, output):
    if path.exists():
        raise RuntimeError("ROLE_CENSUS_ALREADY_ATTEMPTED")
assert hashlib.sha256(python.read_bytes()).hexdigest() == "50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869"
journal_stream = journal.open("xb", buffering=0)


def log(row):
    raw = (json.dumps(row, separators=(",", ":")) + "\n").encode()
    if journal_stream.write(raw) != len(raw):
        raise RuntimeError("ROLE_CENSUS_JOURNAL_PARTIAL")
    os.fsync(journal_stream.fileno())


kernel = ctypes.WinDLL("kernel32", use_last_error=True)
kernel.GetProcessTimes.argtypes = [w.HANDLE] + [ctypes.POINTER(w.FILETIME)] * 4
kernel.GetProcessTimes.restype = w.BOOL


def times(handle):
    values = [w.FILETIME() for _ in range(4)]
    if not kernel.GetProcessTimes(handle, *(ctypes.byref(x) for x in values)):
        raise ctypes.WinError(ctypes.get_last_error())
    return [str(x.dwLowDateTime | x.dwHighDateTime << 32) for x in values[:2]]


results = []
for role in ("ROOT", "H", "L", "W"):
    for suffix in ("stdout.raw", "stderr.raw"):
        assert not (here / (role + "." + suffix)).exists()
    log({"stage": "CREATE_INTENT", "role": role, "formal_native_starts": 0})
    process = subprocess.Popen([str(python), "-I", "-S", "-B", "-X", "utf8", str(probe), role],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=str(here))
    born, _ = times(process._handle)
    log({"stage": "ORIGINAL_HELD", "role": role, "pid": process.pid, "created": born})
    out, err = process.communicate()
    again, ended = times(process._handle)
    assert born == again and int(ended) >= int(born) > 0
    for suffix, raw in (("stdout.raw", out), ("stderr.raw", err)):
        with (here / (role + "." + suffix)).open("xb", buffering=0) as stream:
            stream.write(raw)
            os.fsync(stream.fileno())
    row = {"role": role, "pid": process.pid, "created": born, "exited": ended,
           "exit_code": process.returncode, "stdout_bytes": len(out), "stderr_bytes": len(err),
           "stdout_sha256": hashlib.sha256(out).hexdigest(), "stderr_sha256": hashlib.sha256(err).hexdigest(),
           "stdout_eof": process.stdout.closed, "stderr_eof": process.stderr.closed,
           "same_original_process_handle": True}
    try:
        row["actual"] = json.loads(out)
    except (UnicodeError, json.JSONDecodeError):
        row["actual"] = {"state": "UNKNOWN_UNPARSEABLE_STDOUT"}
    row["state"] = ("PASS" if process.returncode == 0 and not err and row["stdout_eof"] and row["stderr_eof"]
                    and row["actual"].get("state") == "PASS_ROLE_IMPORT_CENSUS" else "FAIL_OR_UNKNOWN")
    process._handle.Close()
    row["original_process_handle_close_returned"] = True
    results.append(row)
    log({"stage": "TERMINAL", "role": role, "state": row["state"], "exit_code": row["exit_code"]})
    if row["state"] != "PASS":
        break
overall = {"schema": "r56-role-import-census-outer/1", "state": "PASS" if len(results) == 4 and
           all(row["state"] == "PASS" for row in results) else "FAIL_OR_UNKNOWN", "rows": results,
           "formal_native_starts": 0, "automatic_reruns": 0}
with output.open("xb", buffering=0) as stream:
    stream.write(json.dumps(overall, indent=2).encode())
    os.fsync(stream.fileno())
journal_stream.close()
print(json.dumps({"state": overall["state"], "roles_completed": len(results),
                  "formal_native_starts": 0}, separators=(",", ":")))
