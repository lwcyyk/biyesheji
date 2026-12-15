"""Single independent observer for the unprotected staged import fixture."""
import ctypes
import hashlib
import json
import os
import subprocess
from ctypes import wintypes as w
from pathlib import Path

here = Path(__file__).resolve().parent
probe = here / "imports.py"
python = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V1\python.exe")
assert hashlib.sha256(python.read_bytes()).hexdigest() == "50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869"
for name in ("rebind.journal.jsonl", "rebind.stdout.raw", "rebind.stderr.raw", "rebind.terminal.json"):
    assert not (here / name).exists()


def log(row):
    with (here / "rebind.journal.jsonl").open("ab", buffering=0) as stream:
        stream.write((json.dumps(row, separators=(",", ":")) + "\n").encode())
        os.fsync(stream.fileno())


kernel = ctypes.WinDLL("kernel32", use_last_error=True)
kernel.GetProcessTimes.argtypes = [w.HANDLE] + [ctypes.POINTER(w.FILETIME)] * 4
kernel.GetProcessTimes.restype = w.BOOL


def process_times(handle):
    values = [w.FILETIME() for _ in range(4)]
    if not kernel.GetProcessTimes(handle, *(ctypes.byref(item) for item in values)):
        raise ctypes.WinError(ctypes.get_last_error())
    return [str(item.dwLowDateTime | (item.dwHighDateTime << 32)) for item in values[:2]]


log({"state": "PREPARED", "scope": "ONE_UNPROTECTED_STAGED_RUNTIME_IMPORT_FIXTURE",
     "formal_starts": 0, "automatic_retries": 0})
log({"state": "CREATE_DISPATCHING"})
process = subprocess.Popen([str(python), "-I", "-S", "-B", "-X", "utf8", str(probe)],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=str(here))
born, _ = process_times(process._handle)
log({"state": "ORIGINAL_PROCESS_HELD", "pid": process.pid, "creation_time": born})
out, err = process.communicate()
born_again, ended = process_times(process._handle)
assert born == born_again and int(ended) >= int(born) > 0
for name, data in (("rebind.stdout.raw", out), ("rebind.stderr.raw", err)):
    with (here / name).open("xb", buffering=0) as stream:
        stream.write(data)
        os.fsync(stream.fileno())
result = {"schema": "r56-staged-runtime-import-outer/1", "pid": process.pid,
          "creation_time": born, "exit_time": ended, "exit_code": process.returncode,
          "stdout_bytes": len(out), "stdout_sha256": hashlib.sha256(out).hexdigest(),
          "stderr_bytes": len(err), "stderr_sha256": hashlib.sha256(err).hexdigest(),
          "stdout_eof": process.stdout.closed, "stderr_eof": process.stderr.closed,
          "same_original_process_handle": True, "formal_native_starts": 0}
try:
    result["actual"] = json.loads(out)
except (UnicodeError, json.JSONDecodeError):
    result["actual"] = {"status": "UNKNOWN_UNPARSEABLE_STDOUT"}
result["state"] = ("PASS" if process.returncode == 0 and not err
                   and result["stdout_eof"] and result["stderr_eof"]
                   and result["actual"].get("state") == "PASS_RUNTIME_IMPORT_FIXTURE"
                   else "FAIL_OR_UNKNOWN")
process._handle.Close()
result["original_process_handle_close_returned"] = True
with (here / "rebind.terminal.json").open("xb", buffering=0) as stream:
    stream.write(json.dumps(result, indent=2).encode())
    os.fsync(stream.fileno())
log({"state": "TERMINAL", "result": result["state"], "exit_code": process.returncode})
print(json.dumps(result, separators=(",", ":")), flush=True)
