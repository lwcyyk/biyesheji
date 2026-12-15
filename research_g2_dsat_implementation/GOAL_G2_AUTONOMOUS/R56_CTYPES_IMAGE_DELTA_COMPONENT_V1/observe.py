"""Observe two held Python processes differing only by a ctypes import."""
import ctypes
import hashlib
import json
import os
import subprocess
import threading
from ctypes import wintypes as w
from pathlib import Path

here = Path(__file__).resolve().parent
python = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V1\python.exe")
output, journal_path = here / "outer.json", here / "outer.journal.jsonl"
assert not output.exists() and not journal_path.exists()
assert hashlib.sha256(python.read_bytes()).hexdigest() == "50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869"
journal = journal_path.open("xb", buffering=0)


def log(row):
    raw = (json.dumps(row, separators=(",", ":")) + "\n").encode()
    if journal.write(raw) != len(raw):
        raise RuntimeError("CTYPES_DELTA_JOURNAL_PARTIAL")
    os.fsync(journal.fileno())


kernel = ctypes.WinDLL("kernel32", use_last_error=True)
kernel.GetProcessTimes.argtypes = [w.HANDLE] + [ctypes.POINTER(w.FILETIME)] * 4
kernel.GetProcessTimes.restype = w.BOOL
kernel.K32EnumProcessModulesEx.argtypes = [w.HANDLE, ctypes.c_void_p, w.DWORD, ctypes.POINTER(w.DWORD), w.DWORD]
kernel.K32EnumProcessModulesEx.restype = w.BOOL
kernel.K32GetModuleFileNameExW.argtypes = [w.HANDLE, w.HANDLE, w.LPWSTR, w.DWORD]
kernel.K32GetModuleFileNameExW.restype = w.DWORD


def times(handle):
    values = [w.FILETIME() for _ in range(4)]
    if not kernel.GetProcessTimes(handle, *(ctypes.byref(x) for x in values)):
        raise ctypes.WinError(ctypes.get_last_error())
    return [str(x.dwLowDateTime | x.dwHighDateTime << 32) for x in values[:2]]


child_code = '''import argparse,ast,copy,datetime,dataclasses,hashlib,json,os,queue,re,stat,subprocess,sys,time,traceback,types,typing,weakref
from pathlib import Path
if sys.argv[1] == "ctypes":
 import ctypes
print(json.dumps({"state":"READY","pid":os.getpid(),"profile":sys.argv[1]},separators=(",",":")),flush=True)
if sys.stdin.buffer.read(1) != b"!":
 raise RuntimeError("CONTROL_INPUT")
print(json.dumps({"state":"DONE","pid":os.getpid()},separators=(",",":")),flush=True)
'''
rows = []
for profile in ("baseline", "ctypes"):
    for suffix in ("stdout.raw", "stderr.raw"):
        assert not (here / (profile + "." + suffix)).exists()
    log({"stage": "CREATE_INTENT", "profile": profile, "formal_native_starts": 0})
    process = subprocess.Popen([str(python), "-I", "-S", "-B", "-X", "utf8", "-c", child_code, profile],
                               stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               creationflags=subprocess.CREATE_NO_WINDOW, cwd=str(here))
    born, _ = times(process._handle)
    log({"stage": "ORIGINAL_HELD", "profile": profile, "pid": process.pid, "created": born})
    first = b""
    try:
        first = process.stdout.readline()
        ready = json.loads(first)
        if ready != {"state": "READY", "pid": process.pid, "profile": profile}:
            raise RuntimeError("CTYPES_DELTA_READY")
        modules, needed = (w.HANDLE * 1024)(), w.DWORD()
        if not kernel.K32EnumProcessModulesEx(process._handle, modules, ctypes.sizeof(modules), ctypes.byref(needed), 3):
            raise ctypes.WinError(ctypes.get_last_error(), "K32EnumProcessModulesEx")
        if needed.value > ctypes.sizeof(modules) or needed.value % ctypes.sizeof(w.HANDLE):
            raise RuntimeError("CTYPES_DELTA_IMAGE_CAP")
        images = []
        for image in modules[:needed.value // ctypes.sizeof(w.HANDLE)]:
            buf = ctypes.create_unicode_buffer(32768)
            length = kernel.K32GetModuleFileNameExW(process._handle, image, buf, len(buf))
            if not 0 < length < len(buf):
                raise ctypes.WinError(ctypes.get_last_error(), "K32GetModuleFileNameExW")
            path = Path(buf.value)
            images.append({"path": str(path), "bytes": path.stat().st_size})
        tail, err = process.communicate(input=b"!")
        again, ended = times(process._handle)
        if again != born or int(ended) < int(born) or process.returncode != 0:
            raise RuntimeError("CTYPES_DELTA_TERMINAL")
        out = first + tail
        for suffix, data in (("stdout.raw", out), ("stderr.raw", err)):
            with (here / (profile + "." + suffix)).open("xb", buffering=0) as stream:
                stream.write(data)
                os.fsync(stream.fileno())
        row = {"profile": profile, "state": "PASS" if not err and process.stdout.closed and process.stderr.closed else "FAIL_OR_UNKNOWN",
               "pid": process.pid, "created": born, "exited": ended, "exit_code": process.returncode,
               "stdout_eof": process.stdout.closed, "stderr_eof": process.stderr.closed,
               "stdout_sha256": hashlib.sha256(out).hexdigest(), "stderr_sha256": hashlib.sha256(err).hexdigest(),
               "images": images, "same_original_process_handle": True}
        process._handle.Close()
        row["original_process_handle_close_returned"] = True
        rows.append(row)
        log({"stage": "TERMINAL", "profile": profile, "state": row["state"]})
        if row["state"] != "PASS":
            break
    except BaseException as error:
        if process.poll() is None:
            log({"stage": "UNKNOWN_RETAINING_ORIGINAL_PROCESS", "profile": profile,
                 "pid": process.pid, "issue": type(error).__name__})
            threading.Event().wait()
        tail, err = process.communicate()
        again, ended = times(process._handle)
        if again != born or int(ended) < int(born):
            log({"stage": "TERMINAL_IDENTITY_UNKNOWN_RETAINING_HANDLE", "profile": profile})
            threading.Event().wait()
        out = first + tail
        for suffix, data in (("stdout.raw", out), ("stderr.raw", err)):
            path = here / (profile + "." + suffix)
            if not path.exists():
                with path.open("xb", buffering=0) as file:
                    file.write(data)
                    os.fsync(file.fileno())
        row = {"profile": profile, "state": "FAIL", "pid": process.pid, "created": born,
               "exited": ended, "exit_code": process.returncode, "issue": type(error).__name__,
               "stdout_eof": process.stdout.closed, "stderr_eof": process.stderr.closed,
               "stdout_sha256": hashlib.sha256(out).hexdigest(), "stderr_sha256": hashlib.sha256(err).hexdigest()}
        process._handle.Close()
        row["original_process_handle_close_returned"] = True
        rows.append(row)
        log({"stage": "TERMINAL", "profile": profile, "state": "FAIL"})
        break

result = {"schema": "r56-ctypes-image-delta/1", "state": "PASS" if len(rows) == 2 and
          all(row["state"] == "PASS" for row in rows) else "FAIL_OR_UNKNOWN", "rows": rows,
          "formal_native_starts": 0, "automatic_reruns": 0}
with output.open("xb", buffering=0) as stream:
    stream.write(json.dumps(result, indent=2).encode())
    os.fsync(stream.fileno())
journal.close()
print(json.dumps({"state": result["state"], "profiles": len(rows), "formal_native_starts": 0}, separators=(",", ":")))
