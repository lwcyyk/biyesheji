"""One cross-role rejection per synthetic binary; no role is started."""
import _winapi
import ctypes as c
from ctypes import wintypes as w
import hashlib
import json
import msvcrt
import os
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
BIN = HERE.parent / "G2_V529_DISTINCT_ROLE_BUILDS_COMPONENT_V1"
CASES = [("issuer", ["--fixture-entry"] + ["1"] * 7),
         ("entry", ["--fixture-root"] + ["1"] * 4),
         ("root", ["--check"] + ["1"] * 3),
         ("s", ["--fixture-entry"] + ["1"] * 7)]
EXPECTED = {
    "issuer": "b7716d77e8a31f6aaca944d03de6d4b21ffc3bf5341d19c7f6390149aefbbdb2",
    "entry": "adff8c7959bf49c03748e850b597d22cd1095813a5bbeb39e1b2f1974773baec",
    "root": "b01cf9bbf0cdf623dc6ee8243d9226e5378efd435a4086344abd0c1c4aee2f66",
    "s": "864f17b4c2c27ebd6e40bb3f92d83c3607532b758325e4d1f34dec99f34b9ac8",
}
kernel = c.WinDLL("kernel32", use_last_error=True)
times = kernel.GetProcessTimes
times.restype = w.BOOL
times.argtypes = [w.HANDLE, *(c.POINTER(w.FILETIME),) * 4]


def seal(path, data):
    with path.open("xb", buffering=0) as stream:
        if stream.write(data) != len(data):
            raise OSError("SHORT_SEAL")
        os.fsync(stream.fileno())


def stamp(proc):
    values = [w.FILETIME() for _ in range(4)]
    if not times(int(proc._handle), *(c.byref(x) for x in values)):
        raise c.WinError(c.get_last_error())
    return {"pid": proc.pid, "created": str((values[0].dwHighDateTime << 32) | values[0].dwLowDateTime),
            "exited": str((values[1].dwHighDateTime << 32) | values[1].dwLowDateTime)}


def main():
    slot = {"schema": "g2-v530-well-shaped-role-rejection/1", "cases": CASES, "max_processes": 4,
            "automatic_retries": 0, "formal_starts": 0}
    seal(HERE / "role_mismatch.slot.json", (json.dumps(slot, indent=2) + "\n").encode())
    report = {**slot, "state": "UNKNOWN_NO_RETRY", "results": []}
    proc = None
    try:
        for role, arguments in CASES:
            path = BIN / (role + ".exe")
            h = _winapi.CreateFile(str(path), 0x80000000, 1, 0, 3, 0x00200000, 0)
            with os.fdopen(msvcrt.open_osfhandle(h, os.O_RDONLY | os.O_BINARY), "rb", buffering=0) as held:
                before = os.fstat(held.fileno())
                body = held.read(1048577)
                if hashlib.sha256(body).hexdigest() != EXPECTED[role]:
                    raise ValueError("ROLE_IMAGE_HASH")
                row = {"role": role, "arguments": arguments, "create_issued": True}
                report["results"].append(row)
                proc = subprocess.Popen([str(path), *arguments], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                        stderr=subprocess.PIPE, creationflags=subprocess.CREATE_NO_WINDOW)
                row["birth"] = stamp(proc)
                try:
                    out, err = proc.communicate(timeout=10)
                except subprocess.TimeoutExpired:
                    seal(HERE / (role + ".pending.json"),
                         (json.dumps({"state": "ORIGINAL_PROCESS_RETAINED", "pid": proc.pid}) + "\n").encode())
                    out, err = proc.communicate()
                row["terminal"] = stamp(proc)
                row["exit"] = proc.returncode
                row["stdout_eof"] = row["stderr_eof"] = True
                seal(HERE / (role + ".mismatch.stdout.raw"), out)
                seal(HERE / (role + ".mismatch.stderr.raw"), err)
                after = os.fstat(held.fileno())
                row["same_open_handle"] = all(getattr(before, k) == getattr(after, k)
                    for k in ("st_dev", "st_ino", "st_size", "st_mtime_ns"))
                row["original_handle_closed"] = True
                proc._handle.Close()
                if (proc.returncode != 79 or out or err or not row["same_open_handle"] or
                        row["birth"]["created"] != row["terminal"]["created"] or int(row["terminal"]["exited"]) == 0):
                    raise ValueError("ROLE_REJECTION_OR_TERMINAL")
        report["state"] = "PASS_WELL_SHAPED_ROLE_REJECTION"
    except Exception as error:
        report["issue"] = {"type": type(error).__name__, "message": str(error)[:300]}
        if proc is not None and proc.poll() is None:
            seal(HERE / "role_mismatch.pending.json",
                 (json.dumps({"state": "ORIGINAL_PROCESS_RETAINED", "pid": proc.pid}) + "\n").encode())
            print("ORIGINAL_PROCESS_RETAINED", flush=True)
            proc.wait()
    seal(HERE / "role_mismatch.actual.json", (json.dumps(report, indent=2) + "\n").encode())
    print(report["state"])
    return 0 if report["state"] == "PASS_WELL_SHAPED_ROLE_REJECTION" else 2


if __name__ == "__main__":
    raise SystemExit(main())
