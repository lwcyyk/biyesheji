"""One nonformal, read-only same-handle comparison using protected Python 3.12."""
import ctypes
import datetime
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time
from ctypes import wintypes

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
REF = ROOT / "R56_V19_OBSERVED_EIGHT_REFERENCE_CANDIDATE_V1.json"
PYTHON = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V2\python.exe")
reference = REF.read_bytes()
assert hashlib.sha256(reference).hexdigest() == "181ac39c0dfea6d2f15ef608451b2bc557e2135f8a764e4ba553094f2ee3bd07"
rows = json.loads(reference)["items"]
assert len(rows) == 8 and hashlib.sha256(PYTHON.read_bytes()).hexdigest() == "50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869"
for name in ("launch.slot", "actual.json", "stdout.raw", "stderr.raw"):
    assert not (HERE / name).exists()

CHILD = r'''import json, msvcrt, os, sys
if sys.stdin.buffer.read(1) != b"G": raise RuntimeError("NO_RELEASE")
result = {"schema":"r56-py312-inherited-stat/1", "executable":sys.executable,
          "version":sys.version, "rows":[], "content_reads":0}
for value in sys.argv[1:]:
    fd = msvcrt.open_osfhandle(int(value), os.O_RDONLY | os.O_BINARY)
    try:
        first = os.fstat(fd)
        last = os.fstat(fd)
        row = {"device":int(first.st_dev), "inode":int(first.st_ino), "size":int(first.st_size),
               "same_stat":(first.st_dev,first.st_ino,first.st_size,first.st_mtime_ns)==
                           (last.st_dev,last.st_ino,last.st_size,last.st_mtime_ns)}
    finally:
        os.close(fd)
    row["close_returned"] = True
    result["rows"].append(row)
print(json.dumps(result, ensure_ascii=True, separators=(",", ":")), flush=True)
'''

kernel = ctypes.WinDLL("kernel32", use_last_error=True)
kernel.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p,
                               wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
kernel.CreateFileW.restype = wintypes.HANDLE
kernel.GetFileInformationByHandleEx.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
kernel.GetFileInformationByHandleEx.restype = wintypes.BOOL
kernel.DuplicateHandle.argtypes = [wintypes.HANDLE, wintypes.HANDLE, wintypes.HANDLE,
                                   ctypes.POINTER(wintypes.HANDLE), wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
kernel.DuplicateHandle.restype = wintypes.BOOL
kernel.GetCurrentProcess.restype = wintypes.HANDLE
kernel.CloseHandle.argtypes = [wintypes.HANDLE]
kernel.CloseHandle.restype = wintypes.BOOL
kernel.GetProcessTimes.argtypes = [wintypes.HANDLE] + [ctypes.POINTER(wintypes.FILETIME)] * 4
kernel.GetProcessTimes.restype = wintypes.BOOL
kernel.QueryFullProcessImageNameW.argtypes = [wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR,
                                              ctypes.POINTER(wintypes.DWORD)]
kernel.QueryFullProcessImageNameW.restype = wintypes.BOOL


class FileIdInfo(ctypes.Structure):
    _fields_ = [("volume", ctypes.c_uint64), ("file_id", ctypes.c_ubyte * 16)]


def identity(handle):
    value = FileIdInfo()
    if not kernel.GetFileInformationByHandleEx(handle, 18, ctypes.byref(value), ctypes.sizeof(value)):
        raise OSError(ctypes.get_last_error(), "FILE_ID")
    return {"identity": f"{value.volume:016x}" + bytes(value.file_id).hex(),
            "volume": value.volume, "low64": int.from_bytes(bytes(value.file_id)[:8], "little"),
            "high64": int.from_bytes(bytes(value.file_id)[8:], "little")}


def snapshot(handle):
    values = [wintypes.FILETIME() for _ in range(4)]
    if not kernel.GetProcessTimes(handle, *map(ctypes.byref, values)):
        return {"ok": False, "error": ctypes.get_last_error()}
    number = lambda x: str((x.dwHighDateTime << 32) | x.dwLowDateTime)
    return {"ok": True, "created": number(values[0]), "exited": number(values[1])}


def process_image(handle):
    buffer = ctypes.create_unicode_buffer(512)
    length = wintypes.DWORD(512)
    if not kernel.QueryFullProcessImageNameW(handle, 0, buffer, ctypes.byref(length)):
        return None
    return buffer.value


def close_one(handle):
    if not kernel.CloseHandle(handle):
        raise OSError(ctypes.get_last_error(), "CLOSE_UNKNOWN")


with (HERE / "launch.slot").open("xb") as stream:
    stream.write(b"ONE_NONFORMAL_PY312_INHERITED_EIGHT_HANDLE_CONTROL\n")
    stream.flush()
    os.fsync(stream.fileno())

result = {"schema": "r56-py312-inherited-stat-supervision/1", "at": datetime.datetime.now().astimezone().isoformat(),
          "state": "UNKNOWN", "reference_sha256": hashlib.sha256(reference).hexdigest(),
          "parent_opened": [], "duplicates_closed": [], "source_close_returned": [],
          "source_content_reads": 0, "formal_native_starts": 0, "historical_unknown_retried": False}
held, duplicates = [], []
process = None
creation_pending = False
unknown_duplicate = False
try:
    for row in rows:
        h = kernel.CreateFileW(row["path"], 0x80020080, 1, None, 3, 0x00200000, None)
        if not h or h == ctypes.c_void_p(-1).value:
            raise OSError(ctypes.get_last_error(), "OPEN_SOURCE")
        held.append(h)
        found = identity(h)
        if found["identity"] != row["observed_guard_identity"]:
            raise RuntimeError("SOURCE_IDENTITY_CHANGED")
        result["parent_opened"].append({"path": row["path"], **found})
        duplicate = wintypes.HANDLE()
        if not kernel.DuplicateHandle(kernel.GetCurrentProcess(), h, kernel.GetCurrentProcess(),
                                      ctypes.byref(duplicate), 0, True, 2) or not duplicate.value:
            unknown_duplicate = True
            raise OSError(ctypes.get_last_error(), "DUPLICATE_UNKNOWN")
        duplicates.append(duplicate.value)
    startup = subprocess.STARTUPINFO()
    startup.lpAttributeList = {"handle_list": duplicates}
    creation_pending = True
    process = subprocess.Popen([str(PYTHON), "-I", "-S", "-B", "-X", "utf8", "-c", CHILD] +
                               [str(value) for value in duplicates], stdin=subprocess.PIPE,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, close_fds=True,
                               startupinfo=startup, creationflags=subprocess.CREATE_NO_WINDOW)
    creation_pending = False
    result["pid"] = process.pid
    result["original_handle_value"] = str(int(process._handle))
    result["initial"] = snapshot(process._handle)
    result["image"] = process_image(process._handle)
    while duplicates:
        value = duplicates[-1]
        close_one(value)
        duplicates.pop()
        result["duplicates_closed"].append(True)
    try:
        stdout, stderr = process.communicate(b"G", timeout=15)
    except subprocess.TimeoutExpired:
        result["timeout_observed"] = True
        print("UNKNOWN_CHILD_RETAINED", flush=True)
        stdout, stderr = process.communicate()
    result["terminal"] = snapshot(process._handle)
    result["exit"] = process.returncode
    result["both_streams_eof_via_communicate"] = True
    for name, data in (("stdout.raw", stdout), ("stderr.raw", stderr)):
        with (HERE / name).open("xb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        result[name] = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
    child = json.loads(stdout)
    result["child"] = child
    same_process = (result["initial"].get("ok") and result["terminal"].get("ok")
                    and result["initial"]["created"] == result["terminal"]["created"]
                    and result["initial"]["exited"] == "0" and result["terminal"]["exited"] != "0")
    result["same_original_process"] = bool(same_process)
    for i, h in enumerate(held):
        final = identity(h)
        result["parent_opened"][i]["final"] = final
        result["parent_opened"][i]["matches_child_device_and_low64"] = (
            child["rows"][i]["device"] == final["volume"]
            and child["rows"][i]["inode"] == final["low64"] and final["high64"] == 0)
    if (not result.get("timeout_observed") and same_process and result["exit"] == 0 and not stderr
            and result["image"] and result["image"].casefold() == str(PYTHON).casefold()
            and child["executable"].casefold() == str(PYTHON).casefold() and child["version"].startswith("3.12.")
            and len(child["rows"]) == 8 and all(x["same_stat"] and x["close_returned"] for x in child["rows"])
            and all(result["parent_opened"][i]["identity"] == result["parent_opened"][i]["final"]["identity"]
                    and child["rows"][i]["size"] == rows[i]["bytes"] for i in range(8))):
        result["state"] = "PASS_SCOPED_SAME_HANDLE_OBSERVATION"
    else:
        result["state"] = "UNKNOWN_OR_FAIL"
    process._handle.Close()
    result["original_handle_close_returned"] = True
    process = None
except BaseException as error:
    result.update(state="UNKNOWN_OR_FAIL", error_type=type(error).__name__, error=str(error)[:512])
    if creation_pending or unknown_duplicate:
        print("UNKNOWN_CREATION_OR_DUPLICATE_RETAINED", flush=True)
        while True:
            time.sleep(30)
    if process is not None:
        print("UNKNOWN_CHILD_RETAINED", flush=True)
        if process.stdin is not None:
            process.stdin.close()
            process.stdin = None
        process.communicate()
        result["terminal"] = snapshot(process._handle)
        process._handle.Close()
        result["original_handle_close_returned"] = True
        process = None
finally:
    while duplicates:
        value = duplicates[-1]
        close_one(value)
        duplicates.pop()
        result["duplicates_closed"].append(True)
    while held:
        h = held[-1]
        close_one(h)
        held.pop()
        result["source_close_returned"].append(True)
    with (HERE / "actual.json").open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, ensure_ascii=True, indent=2)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
print(json.dumps({"state": result["state"], "pid": result.get("pid"),
                  "exact_full_volume_and_low64_matches": sum(x.get("matches_child_device_and_low64", False)
                                                              for x in result["parent_opened"])}))
