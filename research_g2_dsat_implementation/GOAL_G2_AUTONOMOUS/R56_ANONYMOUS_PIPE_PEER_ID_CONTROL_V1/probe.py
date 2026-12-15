"""One local anonymous-pipe peer-ID capability observation; no payload data."""
import ctypes
import datetime
import json
import os
from pathlib import Path
import time
from ctypes import wintypes

HERE = Path(__file__).resolve().parent
assert not (HERE / "launch.slot").exists() and not (HERE / "actual.json").exists()
kernel = ctypes.WinDLL("kernel32", use_last_error=True)
kernel.CreatePipe.argtypes = [ctypes.POINTER(wintypes.HANDLE), ctypes.POINTER(wintypes.HANDLE), ctypes.c_void_p, wintypes.DWORD]
kernel.CreatePipe.restype = wintypes.BOOL
kernel.GetNamedPipeServerProcessId.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.ULONG)]
kernel.GetNamedPipeServerProcessId.restype = wintypes.BOOL
kernel.GetNamedPipeClientProcessId.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.ULONG)]
kernel.GetNamedPipeClientProcessId.restype = wintypes.BOOL
kernel.CloseHandle.argtypes = [wintypes.HANDLE]
kernel.CloseHandle.restype = wintypes.BOOL


def observe(handle, phase):
    rows = []
    for name in ("GetNamedPipeServerProcessId", "GetNamedPipeClientProcessId"):
        value = wintypes.ULONG()
        ctypes.set_last_error(0)
        ok = bool(getattr(kernel, name)(handle, ctypes.byref(value)))
        rows.append({"phase": phase, "api": name, "returned": ok,
                     "reported_pid": value.value if ok else None,
                     "winerror": 0 if ok else ctypes.get_last_error()})
    return rows


with (HERE / "launch.slot").open("xb") as stream:
    stream.write(b"ONE_ANONYMOUS_PIPE_PEER_ID_CONTROL\n")
    stream.flush()
    os.fsync(stream.fileno())
result = {"schema": "r56-anonymous-pipe-peer-id-control/1", "at": datetime.datetime.now().astimezone().isoformat(),
          "state": "UNKNOWN", "creator_pid": os.getpid(), "observations": [], "closes": [],
          "payload_reads": 0, "payload_writes": 0, "formal_native_starts": 0,
          "scope": "local capability sample; named-pipe API docs require CreateNamedPipe handles; no formal authentication claim"}
reader, writer = wintypes.HANDLE(), wintypes.HANDLE()
if not kernel.CreatePipe(ctypes.byref(reader), ctypes.byref(writer), None, 8192):
    print("UNKNOWN_CREATE_PIPE_OUTPUTS_RETAINED", flush=True)
    while True:
        time.sleep(30)
try:
    result["observations"] += observe(reader, "reader_writer_open")
    result["observations"] += observe(writer, "writer_reader_open")
    writer_to_close, writer = writer, None
    ok = bool(kernel.CloseHandle(writer_to_close))
    result["closes"].append({"handle": "writer", "returned": ok, "winerror": 0 if ok else ctypes.get_last_error()})
    if not ok:
        raise RuntimeError("WRITER_CLOSE_UNKNOWN")
    result["observations"] += observe(reader, "reader_after_writer_close")
    result["state"] = "OBSERVED_LOCAL_CAPABILITY"
except BaseException as error:
    result.update(state="UNKNOWN_OR_FAIL", error_type=type(error).__name__, error=str(error)[:512])
finally:
    for name, handle in (("writer", writer), ("reader", reader)):
        if handle:
            ok = bool(kernel.CloseHandle(handle))
            result["closes"].append({"handle": name, "returned": ok, "winerror": 0 if ok else ctypes.get_last_error()})
            if not ok:
                result["state"] = "UNKNOWN_CLOSE"
    with (HERE / "actual.json").open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
print(json.dumps({"state": result["state"], "creator_pid": result["creator_pid"], "observations": result["observations"]}))
