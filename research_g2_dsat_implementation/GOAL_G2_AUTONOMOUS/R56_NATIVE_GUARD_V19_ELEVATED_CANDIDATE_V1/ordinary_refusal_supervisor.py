"""Single nonformal check that the elevated guard refuses an ordinary token."""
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
PROGRAM = HERE / "guard_fixture.exe"
build = json.loads((HERE / "build_actual.json").read_bytes())
assert build["state"] == "BUILT_NOT_EXECUTED"
for name in ("ordinary_refusal.slot", "ordinary_refusal.actual.json", "ordinary_refusal.stdout.raw", "ordinary_refusal.stderr.raw"):
    assert not (HERE / name).exists()
kernel = ctypes.WinDLL("kernel32", use_last_error=True)
kernel.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p,
                               wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
kernel.CreateFileW.restype = wintypes.HANDLE
kernel.GetFileInformationByHandleEx.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
kernel.GetFileInformationByHandleEx.restype = wintypes.BOOL
kernel.GetFileSizeEx.argtypes = [wintypes.HANDLE, ctypes.POINTER(ctypes.c_int64)]
kernel.GetFileSizeEx.restype = wintypes.BOOL
kernel.ReadFile.argtypes = [wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD,
                            ctypes.POINTER(wintypes.DWORD), ctypes.c_void_p]
kernel.ReadFile.restype = wintypes.BOOL
kernel.CreateFileMappingW.argtypes = [wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD,
                                      wintypes.DWORD, wintypes.DWORD, wintypes.LPCWSTR]
kernel.CreateFileMappingW.restype = wintypes.HANDLE
kernel.DuplicateHandle.argtypes = [wintypes.HANDLE, wintypes.HANDLE, wintypes.HANDLE,
                                   ctypes.POINTER(wintypes.HANDLE), wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
kernel.DuplicateHandle.restype = wintypes.BOOL
kernel.GetCurrentProcess.restype = wintypes.HANDLE
kernel.CloseHandle.argtypes = [wintypes.HANDLE]
kernel.CloseHandle.restype = wintypes.BOOL
kernel.GetProcessTimes.argtypes = [wintypes.HANDLE] + [ctypes.POINTER(wintypes.FILETIME)] * 4
kernel.GetProcessTimes.restype = wintypes.BOOL


class FileIdInfo(ctypes.Structure):
    _fields_ = [("volume", ctypes.c_uint64), ("file_id", ctypes.c_ubyte * 16)]


def identity(handle):
    value, size = FileIdInfo(), ctypes.c_int64()
    if not kernel.GetFileInformationByHandleEx(handle, 18, ctypes.byref(value), ctypes.sizeof(value)):
        raise OSError(ctypes.get_last_error(), "FILE_ID")
    if not kernel.GetFileSizeEx(handle, ctypes.byref(size)):
        raise OSError(ctypes.get_last_error(), "FILE_SIZE")
    return {"identity": f"{value.volume:016x}" + bytes(value.file_id).hex(), "bytes": size.value}


def snapshot(handle):
    values = [wintypes.FILETIME() for _ in range(4)]
    if not kernel.GetProcessTimes(handle, *map(ctypes.byref, values)):
        return {"ok": False, "error": ctypes.get_last_error()}
    number = lambda x: str((x.dwHighDateTime << 32) | x.dwLowDateTime)
    return {"ok": True, "created": number(values[0]), "exited": number(values[1])}


def checked_close(value):
    if not kernel.CloseHandle(value):
        raise OSError(ctypes.get_last_error(), "CLOSE_UNKNOWN")


with (HERE / "ordinary_refusal.slot").open("xb") as stream:
    stream.write(b"ONE_ORDINARY_TOKEN_REFUSAL_CONTROL\n")
    stream.flush()
    os.fsync(stream.fileno())
result = {"schema": "r56-elevated-guard-ordinary-refusal/1", "at": datetime.datetime.now().astimezone().isoformat(),
          "state": "UNKNOWN", "formal_native_starts": 0, "prior_unknown_retried": False}
file_handle = section = duplicate = None
process = None
creation_pending = duplicate_unknown = False
try:
    file_handle = kernel.CreateFileW(str(PROGRAM), 0x80020080, 1, None, 3, 0x00200000, None)
    if not file_handle or file_handle == ctypes.c_void_p(-1).value:
        file_handle = None
        raise OSError(ctypes.get_last_error(), "OPEN_GUARD")
    first = identity(file_handle)
    if first["bytes"] != build["binary"]["bytes"]:
        raise RuntimeError("GUARD_LENGTH")
    digest, remaining = hashlib.sha256(), first["bytes"]
    while remaining:
        request = min(65536, remaining)
        buffer, got = ctypes.create_string_buffer(request), wintypes.DWORD()
        if not kernel.ReadFile(file_handle, buffer, request, ctypes.byref(got), None) or got.value != request:
            raise OSError(ctypes.get_last_error(), "GUARD_READ")
        digest.update(buffer.raw[:got.value])
        remaining -= got.value
    eof, got = ctypes.create_string_buffer(1), wintypes.DWORD()
    if not kernel.ReadFile(file_handle, eof, 1, ctypes.byref(got), None) or got.value != 0:
        raise RuntimeError("GUARD_EOF")
    if digest.hexdigest() != build["binary"]["sha256"] or identity(file_handle) != first:
        raise RuntimeError("GUARD_PIN_MISMATCH")
    result["source_initial"] = {**first, "sha256": digest.hexdigest(), "eof": True}
    section = kernel.CreateFileMappingW(file_handle, None, 2, 0, 0, None)
    if not section:
        raise OSError(ctypes.get_last_error(), "SECTION")
    slot = wintypes.HANDLE()
    if not kernel.DuplicateHandle(kernel.GetCurrentProcess(), section, kernel.GetCurrentProcess(),
                                  ctypes.byref(slot), 4, True, 0) or not slot.value:
        duplicate_unknown = True
        raise OSError(ctypes.get_last_error(), "DUPLICATE_UNKNOWN")
    duplicate = slot.value
    startup = subprocess.STARTUPINFO()
    startup.lpAttributeList = {"handle_list": [duplicate]}
    creation_pending = True
    process = subprocess.Popen([str(PROGRAM), "--fixture-only", "--self-section", str(duplicate)],
                               stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               close_fds=True, startupinfo=startup, creationflags=subprocess.CREATE_NO_WINDOW)
    creation_pending = False
    result["pid"] = process.pid
    result["original_handle_value"] = str(int(process._handle))
    result["initial"] = snapshot(process._handle)
    checked_close(duplicate)
    duplicate = None
    result["parent_duplicate_closed"] = True
    try:
        stdout, stderr = process.communicate(timeout=15)
    except subprocess.TimeoutExpired:
        result["timeout_observed"] = True
        print("UNKNOWN_GUARD_RETAINED", flush=True)
        stdout, stderr = process.communicate()
    result["terminal"] = snapshot(process._handle)
    result["exit"] = process.returncode
    result["both_streams_eof_via_communicate"] = True
    for name, data in (("ordinary_refusal.stdout.raw", stdout), ("ordinary_refusal.stderr.raw", stderr)):
        with (HERE / name).open("xb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        result[name] = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
    messages = [json.loads(line) for line in stdout.splitlines()]
    final = next(x for x in messages if x.get("schema") == "r56-native-source-guard-fixture/1")
    result["guard_final"] = final
    result["source_final"] = identity(file_handle)
    same = (result["initial"].get("ok") and result["terminal"].get("ok")
            and result["initial"]["created"] == result["terminal"]["created"]
            and result["terminal"]["exited"] not in ("0", None))
    result["same_original_process"] = bool(same)
    if (not result.get("timeout_observed") and same and process.returncode == 1 and not stderr
            and final["state"] == "UNKNOWN_OR_FAIL" and final["stage"] == "ORDINARY_TOKEN"
            and final["error"] == 5 and final["opened"] == final["role_process_starts"] == 0
            and final["linked_validated"] == final["linked_closed"] == 0
            and final["self_same"] == 0 and final["self_section_closed"] == 1
            and result["source_final"] == first):
        result["state"] = "PASS_EXPECTED_ORDINARY_REFUSAL"
    else:
        result["state"] = "UNKNOWN_OR_FAIL"
    process._handle.Close()
    result["original_process_handle_closed"] = True
    process = None
except BaseException as error:
    result.update(state="UNKNOWN_OR_FAIL", error_type=type(error).__name__, error=str(error)[:512])
    if creation_pending or duplicate_unknown:
        print("UNKNOWN_CREATION_OR_DUPLICATE_RETAINED", flush=True)
        while True:
            time.sleep(30)
    if process is not None:
        print("UNKNOWN_GUARD_RETAINED", flush=True)
        process.communicate()
        process._handle.Close()
        result["original_process_handle_closed"] = True
finally:
    if duplicate:
        checked_close(duplicate)
        result["duplicate_closed_finally"] = True
    if section:
        checked_close(section)
        result["source_section_closed"] = True
    if file_handle:
        checked_close(file_handle)
        result["source_file_closed"] = True
    with (HERE / "ordinary_refusal.actual.json").open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, ensure_ascii=True, indent=2)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
print(json.dumps({"state": result["state"], "pid": result.get("pid"), "exit": result.get("exit")}))
