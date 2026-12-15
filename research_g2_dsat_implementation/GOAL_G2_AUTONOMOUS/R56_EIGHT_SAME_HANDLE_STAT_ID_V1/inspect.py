"""One read-only identity comparison on the eight fixed candidate sources."""
import ctypes
import datetime
import hashlib
import json
import msvcrt
import os
from pathlib import Path
from ctypes import wintypes

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
REFERENCE = ROOT / "R56_V19_OBSERVED_EIGHT_REFERENCE_CANDIDATE_V1.json"
raw = REFERENCE.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "181ac39c0dfea6d2f15ef608451b2bc557e2135f8a764e4ba553094f2ee3bd07"
candidate = json.loads(raw)
assert len(candidate["items"]) == 8 and not (HERE / "launch.slot").exists()
kernel = ctypes.WinDLL("kernel32", use_last_error=True)
kernel.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD,
                               ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
kernel.CreateFileW.restype = wintypes.HANDLE
kernel.GetFileInformationByHandleEx.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
kernel.GetFileInformationByHandleEx.restype = wintypes.BOOL
kernel.GetFileInformationByHandle.argtypes = [wintypes.HANDLE, ctypes.c_void_p]
kernel.GetFileInformationByHandle.restype = wintypes.BOOL
kernel.CloseHandle.argtypes = [wintypes.HANDLE]
kernel.CloseHandle.restype = wintypes.BOOL


class FileIdInfo(ctypes.Structure):
    _fields_ = [("volume", ctypes.c_uint64), ("file_id", ctypes.c_ubyte * 16)]


class BasicInfo(ctypes.Structure):
    _fields_ = [("attributes", wintypes.DWORD), ("created", wintypes.FILETIME),
                ("accessed", wintypes.FILETIME), ("written", wintypes.FILETIME),
                ("volume", wintypes.DWORD), ("size_high", wintypes.DWORD),
                ("size_low", wintypes.DWORD), ("links", wintypes.DWORD),
                ("index_high", wintypes.DWORD), ("index_low", wintypes.DWORD)]


def inspect(row):
    handle = kernel.CreateFileW(row["path"], 0x80020080, 1, None, 3, 0x00200000, None)
    if not handle or handle == ctypes.c_void_p(-1).value:
        raise OSError(ctypes.get_last_error(), "OPEN_SOURCE")
    fd = None
    try:
        first = FileIdInfo()
        basic = BasicInfo()
        if not kernel.GetFileInformationByHandleEx(handle, 18, ctypes.byref(first), ctypes.sizeof(first)):
            raise OSError(ctypes.get_last_error(), "FILE_ID_FIRST")
        if not kernel.GetFileInformationByHandle(handle, ctypes.byref(basic)):
            raise OSError(ctypes.get_last_error(), "BASIC_INFO")
        fd = msvcrt.open_osfhandle(handle, os.O_RDONLY | os.O_BINARY)
        handle = None  # fd owns this original Windows handle.
        same_handle = msvcrt.get_osfhandle(fd)
        stat = os.fstat(fd)
        last = FileIdInfo()
        if not kernel.GetFileInformationByHandleEx(same_handle, 18, ctypes.byref(last), ctypes.sizeof(last)):
            raise OSError(ctypes.get_last_error(), "FILE_ID_LAST")
        first_identity = f"{first.volume:016x}" + bytes(first.file_id).hex()
        last_identity = f"{last.volume:016x}" + bytes(last.file_id).hex()
        index = (int(basic.index_high) << 32) | int(basic.index_low)
        return {"path": row["path"], "first_identity": first_identity, "last_identity": last_identity,
                "matches_prior_guard_identity": first_identity == row["observed_guard_identity"],
                "same_handle_identity_stable": first_identity == last_identity,
                "fstat_device": int(stat.st_dev), "fstat_inode": int(stat.st_ino),
                "legacy_volume_serial": int(basic.volume), "legacy_file_index": index,
                "fstat_matches_legacy_tuple": (int(stat.st_dev), int(stat.st_ino)) == (int(basic.volume), index),
                "file_id_low64_little_endian": int.from_bytes(bytes(first.file_id)[:8], "little"),
                "file_id_high64_little_endian": int.from_bytes(bytes(first.file_id)[8:], "little"),
                "observed_size": int(stat.st_size), "expected_size": row["bytes"],
                "content_read": False}
    finally:
        if fd is not None:
            os.close(fd)
        elif handle:
            if not kernel.CloseHandle(handle):
                raise OSError(ctypes.get_last_error(), "CLOSE_UNKNOWN")


with (HERE / "launch.slot").open("xb") as stream:
    stream.write(b"ONE_READ_ONLY_SAME_HANDLE_STAT_ID_CONTROL\n")
    stream.flush()
    os.fsync(stream.fileno())

result = {"schema": "r56-eight-same-handle-stat-id/1", "at": datetime.datetime.now().astimezone().isoformat(),
          "state": "UNKNOWN", "reference_sha256": hashlib.sha256(raw).hexdigest(), "rows": [],
          "source_content_reads": 0, "formal_native_starts": 0, "historical_unknown_retried": False}
try:
    for item in candidate["items"]:
        result["rows"].append(inspect(item))
    result["state"] = "PASS_SCOPED" if all(
        r["matches_prior_guard_identity"] and r["same_handle_identity_stable"]
        and r["observed_size"] == r["expected_size"] for r in result["rows"]
    ) else "MISMATCH"
except BaseException as error:
    result.update(state="UNKNOWN_OR_FAIL", error_type=type(error).__name__, error=str(error)[:512])
finally:
    with (HERE / "actual.json").open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, indent=2, ensure_ascii=True)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
print(json.dumps({"state": result["state"], "rows": len(result["rows"]),
                  "legacy_matches": sum(x["fstat_matches_legacy_tuple"] for x in result["rows"])}))
