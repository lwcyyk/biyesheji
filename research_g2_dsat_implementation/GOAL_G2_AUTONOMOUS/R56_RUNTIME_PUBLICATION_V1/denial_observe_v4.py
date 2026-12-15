"""One ordinary-token test of the same-byte publisher loader."""
import ctypes
import hashlib
import json
import os
import subprocess
from ctypes import wintypes as w
from pathlib import Path

here = Path(__file__).resolve().parent
fixture = here / "denial_fixture_v4"
script = fixture / "publish_v4.py"
python = Path(r"C:\Program Files\Python314\python.exe")
assert hashlib.sha256(script.read_bytes()).hexdigest() == "f26dde0cd19a658b87cb980d8801b905d24a197ee2fa5a6ee25844c8a7e625f5"
assert hashlib.sha256(python.read_bytes()).hexdigest() == "467014615a5255aca450ae88100dd2caf887da87657f00e3c2171ec44a685aec"
for name in ("denial_v4.stdout.raw", "denial_v4.stderr.raw", "denial_v4.terminal.json"):
    assert not (here / name).exists()
assert not (fixture / "publication.actual.json").exists()
assert not Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V1").exists()
loader = (
    "import sys;from pathlib import Path;from _sha2 import sha256;"
    "p=Path(sys.argv[1]);f=p.open('rb',buffering=0);b=f.read(11990);f.close();"
    "assert len(b)==11989 and sha256(b).hexdigest()=='f26dde0cd19a658b87cb980d8801b905d24a197ee2fa5a6ee25844c8a7e625f5';"
    "exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})"
)
kernel = ctypes.WinDLL("kernel32", use_last_error=True)
kernel.GetProcessTimes.argtypes = [w.HANDLE] + [ctypes.POINTER(w.FILETIME)] * 4
kernel.GetProcessTimes.restype = w.BOOL


def process_times(handle):
    values = [w.FILETIME() for _ in range(4)]
    if not kernel.GetProcessTimes(handle, *(ctypes.byref(item) for item in values)):
        raise ctypes.WinError(ctypes.get_last_error())
    return [str(item.dwLowDateTime | item.dwHighDateTime << 32) for item in values[:2]]


process = subprocess.Popen([str(python), "-I", "-S", "-B", "-X", "utf8", "-c", loader, str(script)],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=str(fixture))
born, _ = process_times(process._handle)
out, err = process.communicate()
born_again, ended = process_times(process._handle)
assert born == born_again and int(ended) >= int(born) > 0
for name, raw in (("denial_v4.stdout.raw", out), ("denial_v4.stderr.raw", err)):
    with (here / name).open("xb", buffering=0) as stream:
        stream.write(raw)
        os.fsync(stream.fileno())
actual = json.loads((fixture / "publication.actual.json").read_bytes())
target_absent = not Path(actual["target_root"]).exists()
result = {"schema": "r56-publication-denial-fixture/1", "pid": process.pid, "creation_time": born,
          "exit_time": ended, "exit_code": process.returncode, "stdout_bytes": len(out),
          "stderr_bytes": len(err), "stdout_sha256": hashlib.sha256(out).hexdigest(),
          "stderr_sha256": hashlib.sha256(err).hexdigest(), "stdout_eof": process.stdout.closed,
          "stderr_eof": process.stderr.closed, "same_original_process_handle": True,
          "issue": actual.get("issue"), "target_absent": target_absent,
          "journal_absent": not (fixture / "publication.journal.jsonl").exists(),
          "tracked_handles_after": actual["tracked_handles_after"],
          "retained_unknown_objects": actual["retained_unknown_objects"], "formal_native_starts": 0}
result["state"] = ("PASS_EXPECTED_ELEVATION_REFUSAL" if process.returncode == 1 and not out and not err
                   and result["stdout_eof"] and result["stderr_eof"] and target_absent and result["journal_absent"]
                   and result["tracked_handles_after"] == result["retained_unknown_objects"] == 0
                   and actual.get("issue", {}).get("message") == "CC02_ACTUAL_ADMIN_HOST_REQUIRED"
                   else "FAIL_OR_UNKNOWN")
process._handle.Close()
result["original_process_handle_close_returned"] = True
with (here / "denial_v4.terminal.json").open("xb", buffering=0) as stream:
    stream.write(json.dumps(result, indent=2).encode())
    os.fsync(stream.fileno())
print(json.dumps(result, separators=(",", ":")))
