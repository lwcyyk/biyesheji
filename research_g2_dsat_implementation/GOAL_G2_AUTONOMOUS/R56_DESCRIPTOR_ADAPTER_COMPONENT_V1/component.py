"""Compare the direct-ABI descriptor adapter with independent Win32 queries."""
import ctypes
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PARSER = ROOT / "R56_DESCRIPTOR_PARSE_COMPONENT_V1" / "r56_descriptor.py"
BINARY = ROOT / "R56_ABI_ACCESSCHECK_COMPONENT_V1" / "build" / "g2_platform_abi.cp312-win_amd64.pyd"
assert hashlib.sha256(PARSER.read_bytes()).hexdigest() == "95290cdefe2b8e1c0afb63248829ff27e69fc0767b119f9e7e8d77ce9a375aa9"
assert hashlib.sha256(BINARY.read_bytes()).hexdigest() == "538a55364f8d2a88bef28a39479c1f5651983dfc58314f8774e9aca41bd9ab4e"
sys.path[:0] = [str(HERE), str(PARSER.parent), str(BINARY.parent)]
import g2_platform_abi as abi
from r56_descriptor_adapter import descriptor_from_handle, DescriptorQueryError


class Meter:
    def __init__(self):
        self.entries = []

    def charge(self, operation, **fields):
        self.entries.append((operation, fields))


meter = Meter()
try:
    descriptor_from_handle(abi, 0, meter)
    raise AssertionError("zero handle accepted")
except DescriptorQueryError as error:
    assert error.reason == "DESCRIPTOR_HANDLE" and not meter.entries
try:
    descriptor_from_handle(abi, 0x123456, meter)
    raise AssertionError("invalid handle accepted")
except DescriptorQueryError as error:
    assert error.reason == "DESCRIPTOR_QUERY_FAILED"
    assert error.native_record["stage"] == 2 and error.native_record["last_error"] == 6
assert len(meter.entries) == 1

kernel = ctypes.WinDLL("kernel32.dll", use_last_error=True)
advapi = ctypes.WinDLL("advapi32.dll", use_last_error=True)
create = kernel.CreateFileW
create.argtypes = [ctypes.c_wchar_p, ctypes.c_uint32, ctypes.c_uint32, ctypes.c_void_p,
                   ctypes.c_uint32, ctypes.c_uint32, ctypes.c_void_p]
create.restype = ctypes.c_void_p
close = kernel.CloseHandle
close.argtypes, close.restype = [ctypes.c_void_p], ctypes.c_int32
query = advapi.GetKernelObjectSecurity
query.argtypes = [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_void_p, ctypes.c_uint32,
                  ctypes.POINTER(ctypes.c_uint32)]
query.restype = ctypes.c_int32
rows = []
paths = [ROOT / "R56_ABI_ACCESSCHECK_COMPONENT_V1" / "fixed7.raw",
         Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_ROOT_SOURCE_V3")]
for path in paths:
    handle = create(str(path), 0x20000, 3, None, 3, 0x02200080, None)
    if handle in (None, (1 << 64) - 1):
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        meter = Meter()
        result = descriptor_from_handle(abi, handle, meter)
        assert meter.entries == [("descriptor_kernel_query", {"read": 4096, "calls": 1})]
        raw = ctypes.create_string_buffer(4096)
        length = ctypes.c_uint32()
        assert query(handle, 7, raw, 4096, ctypes.byref(length)), ctypes.get_last_error()
        assert result["raw"] == raw.raw[:length.value]
        assert result["sha256"] == hashlib.sha256(result["raw"]).hexdigest()
        rows.append({"path": str(path), "length": length.value, "owner": result["owner"],
                     "protected": result["protected"], "sha256": result["sha256"],
                     "meter_entries": meter.entries})
    finally:
        assert close(handle)

result = {"schema": "r56-descriptor-adapter-component/1", "state": "PASS_SCOPED_COMPONENT",
          "adapter_sha256": hashlib.sha256((HERE / "r56_descriptor_adapter.py").read_bytes()).hexdigest(),
          "abi_sha256": hashlib.sha256(BINARY.read_bytes()).hexdigest(), "objects": rows,
          "zero_handle_rejected_before_meter": True, "invalid_positive_handle_win32": 6,
          "all_fixture_handles_closed": True, "formal_native_starts": 0,
          "scope_limit": "local adapter component; formal source trust, failure accounting and SDK integration remain open"}
with (HERE / "actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, ensure_ascii=True, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "objects": len(rows),
                  "adapter_sha256": result["adapter_sha256"]}))
