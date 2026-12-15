"""One synthetic Windows mapping/share test; it never touches project sources."""
import ctypes
import hashlib
import json
import os
from pathlib import Path
from ctypes import wintypes as w

HERE = Path(__file__).resolve().parent
SAMPLE = HERE / "mapped-fence-synthetic.bin"
for name in ("launch.slot", "actual.json", SAMPLE.name):
    assert not (HERE / name).exists()
with (HERE / "launch.slot").open("xb") as stream:
    stream.write(b"ONE_SYNTHETIC_MAPPING_ATTEMPT\n")
    stream.flush()
    os.fsync(stream.fileno())

k = ctypes.WinDLL("kernel32", use_last_error=True)
def bind(name, result, *args):
    fn = getattr(k, name)
    fn.restype, fn.argtypes = result, list(args)
    return fn

create = bind("CreateFileW", w.HANDLE, w.LPCWSTR, w.DWORD, w.DWORD, ctypes.c_void_p, w.DWORD, w.DWORD, w.HANDLE)
write = bind("WriteFile", w.BOOL, w.HANDLE, ctypes.c_void_p, w.DWORD, ctypes.POINTER(w.DWORD), ctypes.c_void_p)
read = bind("ReadFile", w.BOOL, w.HANDLE, ctypes.c_void_p, w.DWORD, ctypes.POINTER(w.DWORD), ctypes.c_void_p)
flush = bind("FlushFileBuffers", w.BOOL, w.HANDLE)
mapping = bind("CreateFileMappingW", w.HANDLE, w.HANDLE, ctypes.c_void_p, w.DWORD, w.DWORD, w.DWORD, w.LPCWSTR)
mapview = bind("MapViewOfFile", ctypes.c_void_p, w.HANDLE, w.DWORD, w.DWORD, w.DWORD, ctypes.c_size_t)
flushview = bind("FlushViewOfFile", w.BOOL, ctypes.c_void_p, ctypes.c_size_t)
unmap = bind("UnmapViewOfFile", w.BOOL, ctypes.c_void_p)
close = bind("CloseHandle", w.BOOL, w.HANDLE)
seek = bind("SetFilePointerEx", w.BOOL, w.HANDLE, ctypes.c_int64, ctypes.c_void_p, w.DWORD)
info = bind("GetFileInformationByHandleEx", w.BOOL, w.HANDLE, ctypes.c_int, ctypes.c_void_p, w.DWORD)

class FileID(ctypes.Structure):
    _fields_ = [("volume", ctypes.c_uint64), ("file_id", ctypes.c_ubyte * 16)]

def ident(handle):
    value = FileID()
    if not info(handle, 18, ctypes.byref(value), ctypes.sizeof(value)):
        raise OSError(ctypes.get_last_error(), "GetFileInformationByHandleEx")
    return f"{value.volume:016x}" + bytes(value.file_id).hex()

def checked(value, label):
    if not value:
        raise OSError(ctypes.get_last_error(), label)
    return value

def read8(handle):
    data, count = ctypes.create_string_buffer(8), w.DWORD()
    checked(read(handle, data, 8, ctypes.byref(count), None), "ReadFile")
    if count.value != 8:
        raise RuntimeError("SHORT_READ")
    return data.raw

invalid = ctypes.c_void_p(-1).value
writer = section = view = guard = None
result = {"schema": "r56-synthetic-mapped-writer-share-fence/1", "state": "UNKNOWN",
          "sample": str(SAMPLE), "formal_native_starts": 0, "historical_unknown_retried": False,
          "project_source_writes": 0, "credential_reads": 0, "cleanup": []}
try:
    writer = create(str(SAMPLE), 0xC0000000, 7, None, 1, 0x80, None)
    if not writer or writer == invalid:
        writer = None
        raise OSError(ctypes.get_last_error(), "CREATE_NEW")
    data = ctypes.create_string_buffer(b"A1B2C3D4", 8)
    count = w.DWORD()
    checked(write(writer, data, 8, ctypes.byref(count), None) and count.value == 8, "WriteFile")
    checked(flush(writer), "FlushFileBuffers")
    result["initial_file_id"] = ident(writer)
    section = checked(mapping(writer, None, 4, 0, 0, None), "CreateFileMappingW")
    view = checked(mapview(section, 2, 0, 0, 0), "MapViewOfFile")
    value, writer = writer, None
    checked(close(value), "CloseHandle_writer")
    result["writer_handle_closed_before_guard"] = True
    ctypes.set_last_error(0)
    guard = create(str(SAMPLE), 0x80000000, 1, None, 3, 0x80, None)
    guard_error = ctypes.get_last_error()
    if not guard or guard == invalid:
        guard = None
        result["guard_open_error"] = guard_error
        if guard_error == 32:
            result["state"] = "EXISTING_MAPPING_BLOCKED_GUARD"
        else:
            raise OSError(guard_error, "GUARD_OPEN")
    else:
        result["guard_file_id"] = ident(guard)
        if result["guard_file_id"] != result["initial_file_id"]:
            raise RuntimeError("FILE_ID_MISMATCH")
        before = read8(guard)
        result["guard_before_hex"] = before.hex()
        ctypes.set_last_error(0)
        extra = create(str(SAMPLE), 0x40000000, 7, None, 3, 0x80, None)
        extra_error = ctypes.get_last_error()
        if extra and extra != invalid:
            result["new_writer_opened"] = True
            checked(close(extra), "CloseHandle_extra")
        else:
            result.update(new_writer_opened=False, new_writer_error=extra_error)
        ctypes.memmove(view, b"Z", 1)
        result["mapped_byte_write_issued"] = True
        checked(flushview(view, 8), "FlushViewOfFile")
        checked(seek(guard, 0, None, 0), "SetFilePointerEx")
        after = read8(guard)
        result["guard_after_hex"] = after.hex()
        result["final_file_id"] = ident(guard)
        if (before == b"A1B2C3D4" and after == b"Z1B2C3D4" and result["final_file_id"] == result["initial_file_id"]
                and result.get("new_writer_opened") is False and result.get("new_writer_error") == 32):
            result["state"] = "MAPPED_WRITER_CHANGED_GUARDED_FILE"
        else:
            result["state"] = "UNKNOWN_OR_UNEXPECTED"
except BaseException as error:
    result.update(state="UNKNOWN_OR_FAIL", issue={"type": type(error).__name__, "message": str(error)})
finally:
    for label, value, operation in (("view", view, unmap), ("guard", guard, close), ("section", section, close), ("writer", writer, close)):
        if value:
            ok = bool(operation(value))
            result["cleanup"].append({"object": label, "returned": ok, "error": None if ok else ctypes.get_last_error()})
    if any(not row["returned"] for row in result["cleanup"]):
        result["state"] = "UNKNOWN_CLEANUP"
    if SAMPLE.is_file():
        final = SAMPLE.read_bytes()
        result["sample_after_cleanup"] = {"bytes": len(final), "sha256": hashlib.sha256(final).hexdigest()}
    with (HERE / "actual.json").open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, ensure_ascii=True, indent=2)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
print(json.dumps({key: result.get(key) for key in ("state", "guard_open_error", "new_writer_error", "guard_before_hex", "guard_after_hex", "issue")}), flush=True)
