"""Compare natural process images to inherited read-only source sections."""
import ctypes
import hashlib
import importlib.util
import json
import os
import sys
from ctypes import wintypes as w
from pathlib import Path

root = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_ROOT_SOURCE_V3")
sdk = Path(r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py")
targets = [(root / "root_provider.py", "e8de7eb6b18f6123715f3e5a06dd9a04ddbea99794fd79797b9e51f9dc15cff2", True),
           (sdk, "1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d", False),
           (root / "trusted_h.py", "46c5abc1d87bbeb897619d65077b6f4c421bef187c9c72202c465f172811dece", True)]
for index, (path, expected, run_runtime) in enumerate(targets):
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == expected
    name = "_r56_image_component_" + str(index)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    if run_runtime:
        module.runtime()

payload = sys.stdin.buffer.read(32769)
if len(payload) > 32768:
    raise RuntimeError("IMAGE_COMPONENT_INPUT_CAP")
records = json.loads(payload)
if len(records) != 21 or len({row["handle"] for row in records}) != 21:
    raise RuntimeError("IMAGE_COMPONENT_INPUT_SHAPE")
k = ctypes.WinDLL("kernel32", use_last_error=True)
n = ctypes.WinDLL("ntdll", use_last_error=True)
k.GetHandleInformation.argtypes = [w.HANDLE, ctypes.POINTER(w.DWORD)]
k.GetHandleInformation.restype = w.BOOL
k.SetHandleInformation.argtypes = [w.HANDLE, w.DWORD, w.DWORD]
k.SetHandleInformation.restype = w.BOOL
k.GetModuleHandleW.argtypes = [w.LPCWSTR]
k.GetModuleHandleW.restype = w.HANDLE
k.GetModuleFileNameW.argtypes = [w.HANDLE, w.LPWSTR, w.DWORD]
k.GetModuleFileNameW.restype = w.DWORD
k.MapViewOfFile.argtypes = [w.HANDLE, w.DWORD, w.DWORD, w.DWORD, ctypes.c_size_t]
k.MapViewOfFile.restype = ctypes.c_void_p
k.UnmapViewOfFile.argtypes = [ctypes.c_void_p]
k.UnmapViewOfFile.restype = w.BOOL
k.CloseHandle.argtypes = [w.HANDLE]
k.CloseHandle.restype = w.BOOL
n.NtQueryObject.argtypes = [w.HANDLE, ctypes.c_int32, ctypes.c_void_p, w.DWORD, ctypes.POINTER(w.DWORD)]
n.NtQueryObject.restype = ctypes.c_int32
n.NtAreMappedFilesTheSame.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
n.NtAreMappedFilesTheSame.restype = ctypes.c_int32


def status_unsigned(value):
    return int(value) & 0xffffffff


def compare(image, handle):
    view = k.MapViewOfFile(handle, 4, 0, 0, 4096)
    if not view:
        raise ctypes.WinError(ctypes.get_last_error(), "MapViewOfFile")
    try:
        return status_unsigned(n.NtAreMappedFilesTheSame(image, view))
    finally:
        if not k.UnmapViewOfFile(view):
            raise ctypes.WinError(ctypes.get_last_error(), "UnmapViewOfFile")


result = {"schema": "r56-system-image-mapping-child/1", "state": "UNKNOWN", "pid": os.getpid(),
          "rows": [], "explicit_source_body_reads": 0, "formal_native_starts": 0,
          "target_main_called": False}
handles = [int(row["handle"]) for row in records]
images = []
try:
    for row, handle in zip(records, handles):
        flags, returned, basic = w.DWORD(), w.DWORD(), ctypes.create_string_buffer(56)
        if not k.GetHandleInformation(handle, ctypes.byref(flags)) or not flags.value & 1:
            raise RuntimeError("SECTION_INHERIT_FLAG")
        status = n.NtQueryObject(handle, 0, basic, len(basic), ctypes.byref(returned))
        granted = int.from_bytes(basic.raw[4:8], "little")
        if status != 0 or returned.value != 56 or granted != 4:
            raise RuntimeError("SECTION_ACCESS_NOT_READ_ONLY")
        if not k.SetHandleInformation(handle, 1, 0):
            raise ctypes.WinError(ctypes.get_last_error(), "clear inheritance")
        image = k.GetModuleHandleW(Path(row["path"]).name)
        if not image:
            raise RuntimeError("OBSERVED_IMAGE_NOT_NATURALLY_LOADED:" + Path(row["path"]).name)
        image_path = ctypes.create_unicode_buffer(32768)
        length = k.GetModuleFileNameW(image, image_path, len(image_path))
        if not 0 < length < len(image_path) or image_path.value.casefold() != row["path"].casefold():
            raise RuntimeError("IMAGE_PATH_MISMATCH")
        same = compare(image, handle)
        if same != 0:
            raise RuntimeError("IMAGE_BACKING_MISMATCH:" + hex(same))
        images.append(image)
        result["rows"].append({"path": row["path"], "identity": row["identity"],
                               "granted_access": granted, "inheritance_cleared": True,
                               "mapped_file_comparison_status": same})
    negative = compare(images[0], handles[1])
    result["different_file_status"] = negative
    if negative != 0xc00000d4:
        raise RuntimeError("DIFFERENT_FILE_NEGATIVE_UNCONFIRMED")
    result["state"] = "PASS_21_IMAGES_SAME_BACKING" if len(result["rows"]) == 21 else "INCOMPLETE"
except BaseException as error:
    result["issue"] = {"type": type(error).__name__, "message": str(error)[:1024]}
finally:
    result["closed"] = []
    for handle in reversed(handles):
        ok = bool(k.CloseHandle(handle))
        result["closed"].append({"handle": handle, "returned": ok, "error": None if ok else ctypes.get_last_error()})
    if any(not row["returned"] for row in result["closed"]):
        result["state"] = "UNKNOWN_CLOSE"
print(json.dumps(result, separators=(",", ":")))
raise SystemExit(0 if result["state"] == "PASS_21_IMAGES_SAME_BACKING" else 1)
