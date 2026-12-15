"""Observe one V522 component attempt while retaining its original process."""
import _winapi
import ctypes as c
from ctypes import wintypes as w
import hashlib
import json
import msvcrt
import os
from pathlib import Path
import queue
import subprocess
import threading

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
IMAGE = BASE / "G2_V522_ISSUER_CARRIER_ACCESS_CORRECTION_V1/carrier_control_v2.exe"
EXPECTED_BYTES = 164352
EXPECTED_SHA = "0fc20f846d00003bc6cfdc96d0e80d7c10d23c429d4e5973ff47a6cba08e5429"
LIMIT = 8192
kernel = c.WinDLL("kernel32", use_last_error=True)
times = kernel.GetProcessTimes
times.restype = w.BOOL
times.argtypes = [w.HANDLE, *(c.POINTER(w.FILETIME),) * 4]


def seal(path, data):
    with path.open("xb", buffering=0) as stream:
        if stream.write(data) != len(data):
            raise OSError("SEAL_SHORT")
        os.fsync(stream.fileno())
    return {"path": str(path), "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def json_seal(path, value):
    return seal(path, (json.dumps(value, ensure_ascii=True, indent=2) + "\n").encode("ascii"))


def stamp(proc):
    values = [w.FILETIME() for _ in range(4)]
    if not times(int(proc._handle), *(c.byref(x) for x in values)):
        raise c.WinError(c.get_last_error())
    return {"pid": proc.pid, "created": str((values[0].dwHighDateTime << 32) | values[0].dwLowDateTime),
            "exited": str((values[1].dwHighDateTime << 32) | values[1].dwLowDateTime)}


class Capture:
    def __init__(self, stream, first=None):
        self.raw, self.eof, self.issue = bytearray(), False, None
        self.calls, self.requested = 0, 0
        self.thread = threading.Thread(target=self.read, args=(stream, first), daemon=True)
        self.thread.start()

    def read(self, stream, first):
        try:
            with stream:
                while len(self.raw) <= LIMIT:
                    amount = min(4096, LIMIT + 1 - len(self.raw))
                    self.calls += 1
                    self.requested += amount
                    part = stream.read(amount)
                    if not part:
                        self.eof = True
                        break
                    self.raw.extend(part)
                    if first is not None and b"\n" in self.raw:
                        first.put_nowait(bytes(self.raw).splitlines()[0])
                        first = None
                if not self.eof:
                    self.issue = "STREAM_WIDTH"
        except Exception as error:
            self.issue = type(error).__name__
        finally:
            if first is not None:
                first.put_nowait(b"")

    def finish(self, name):
        self.thread.join(3)
        if self.thread.is_alive():
            raise RuntimeError("STREAM_STILL_OPEN")
        return {**seal(HERE / (name + ".raw"), bytes(self.raw)), "EOF": self.eof,
                "issue": self.issue, "calls": self.calls, "requested": self.requested}


def main():
    raw_handle = _winapi.CreateFile(str(IMAGE), 0x80000000, 1, None, 3, 0x00200000, None)
    fd = msvcrt.open_osfhandle(raw_handle, os.O_RDONLY | os.O_BINARY)
    proc = stdout = stderr = None
    with os.fdopen(fd, "rb", buffering=0) as held:
        before = os.fstat(held.fileno())
        body = held.read(EXPECTED_BYTES + 1)
        if len(body) != EXPECTED_BYTES or hashlib.sha256(body).hexdigest() != EXPECTED_SHA:
            raise ValueError("V522_IMAGE_CHANGED")
        slot = {"schema": "g2-v524-v522-once/1", "image_sha256": EXPECTED_SHA,
                "max_creates": 1, "automatic_retries": 0, "formal_starts": 0,
                "protected_writes": 0, "V521_replayed": False}
        json_seal(HERE / "attempt.slot.json", slot)
        record = {**slot, "state": "UNKNOWN_NO_RETRY", "create_issued": False}
        try:
            record["create_issued"] = True
            proc = subprocess.Popen([str(IMAGE)], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                    stderr=subprocess.PIPE, bufsize=0, creationflags=subprocess.CREATE_NO_WINDOW)
            record["birth"] = stamp(proc)
            first = queue.Queue(maxsize=1)
            stdout, stderr = Capture(proc.stdout, first), Capture(proc.stderr)
            try:
                first_line = first.get(timeout=10)
            except queue.Empty:
                first_line = b""
            if proc.poll() is None:
                pending = {"state": "ORIGINAL_PROCESS_RETAINED", "pid": proc.pid,
                           "created": record["birth"]["created"], "observer_pid": os.getpid(),
                           "first_line": first_line.decode("utf-8", "replace")[:1024]}
                json_seal(HERE / "pending.json", pending)
                print(json.dumps(pending), flush=True)
                proc.wait()
            else:
                proc.wait()
            record["terminal"] = stamp(proc)
            record["exit"] = proc.returncode
            record["streams"] = {"stdout": stdout.finish("stdout"), "stderr": stderr.finish("stderr")}
            observed = json.loads(bytes(stdout.raw))
            record["observed"] = observed
            after = os.fstat(held.fileno())
            record["image_same_open_handle"] = all(getattr(before, k) == getattr(after, k)
                for k in ("st_dev", "st_ino", "st_size", "st_mtime_ns"))
            complete = (record["birth"]["created"] == record["terminal"]["created"] and
                        int(record["terminal"]["exited"]) > 0 and record["image_same_open_handle"] and
                        all(x["EOF"] and x["issue"] is None for x in record["streams"].values()))
            checks = ("prepared", "single_write_closed", "frame_and_eof", "repeat_refused_before_api",
                      "handles_and_descriptor_released")
            if complete and proc.returncode == 0 and all(observed.get(k) is True for k in checks) and \
                    observed.get("formal_issuer_qualified") is False and not stderr.raw:
                record["state"] = "PASS_COMPONENT"
            elif complete and proc.returncode != 0:
                record["state"] = "FAIL_COMPONENT_NO_RETRY"
        except Exception as error:
            record["issue"] = {"type": type(error).__name__, "message": str(error)[:300]}
            if proc is not None and proc.poll() is None:
                pending_path = HERE / "pending.json"
                if not pending_path.exists():
                    json_seal(pending_path, {"state": "ORIGINAL_PROCESS_RETAINED", "pid": proc.pid,
                                             "observer_pid": os.getpid()})
                print("ORIGINAL_PROCESS_RETAINED", flush=True)
                proc.wait()
            if proc is not None and proc.poll() is not None:
                record["terminal_after_error"] = stamp(proc)
                record["exit_after_error"] = proc.returncode
            if stdout is not None and not (HERE / "stdout.raw").exists():
                record["stdout_after_error"] = stdout.finish("stdout")
            if stderr is not None and not (HERE / "stderr.raw").exists():
                record["stderr_after_error"] = stderr.finish("stderr")
        finally:
            if proc is not None:
                proc._handle.Close()
                record["original_handle_closed"] = True
            json_seal(HERE / "attempt.actual.json", record)
    print(record["state"], flush=True)
    return 0 if record["state"] == "PASS_COMPONENT" else 2


if __name__ == "__main__":
    raise SystemExit(main())
