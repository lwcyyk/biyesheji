"""Compare a denied read-data right on one newly created local fixture."""
import ctypes
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
BINARY = HERE / "build" / "g2_platform_abi.cp312-win_amd64.pyd"
SHA = "538a55364f8d2a88bef28a39479c1f5651983dfc58314f8774e9aca41bd9ab4e"
assert hashlib.sha256(BINARY.read_bytes()).hexdigest() == SHA
sys.path.insert(0, str(BINARY.parent))
import g2_platform_abi as abi


def call(op, *args):
    frame = abi.Frame()
    abi.invoke(frame, op, args)
    snap = frame.snapshot()
    frame.ack()
    return snap


kernel = ctypes.WinDLL("kernel32.dll", use_last_error=True)
advapi = ctypes.WinDLL("advapi32.dll", use_last_error=True)
create = kernel.CreateFileW
create.argtypes = [ctypes.c_wchar_p, ctypes.c_uint32, ctypes.c_uint32, ctypes.c_void_p,
                   ctypes.c_uint32, ctypes.c_uint32, ctypes.c_void_p]
create.restype = ctypes.c_void_p
close = kernel.CloseHandle
close.argtypes = [ctypes.c_void_p]
close.restype = ctypes.c_int32
convert = advapi.ConvertStringSecurityDescriptorToSecurityDescriptorW
convert.argtypes = [ctypes.c_wchar_p, ctypes.c_uint32, ctypes.POINTER(ctypes.c_void_p), ctypes.c_void_p]
convert.restype = ctypes.c_int32
free = kernel.LocalFree
free.argtypes = [ctypes.c_void_p]
free.restype = ctypes.c_void_p
set_security = advapi.SetKernelObjectSecurity
set_security.argtypes = [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_void_p]
set_security.restype = ctypes.c_int32
get_security = advapi.GetKernelObjectSecurity
get_security.argtypes = [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_void_p, ctypes.c_uint32,
                         ctypes.POINTER(ctypes.c_uint32)]
get_security.restype = ctypes.c_int32
reference = advapi.AccessCheck


class Mapping(ctypes.Structure):
    _fields_ = [(n, ctypes.c_uint32) for n in ("read", "write", "execute", "all")]


reference.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint32, ctypes.POINTER(Mapping),
                      ctypes.c_void_p, ctypes.POINTER(ctypes.c_uint32), ctypes.POINTER(ctypes.c_uint32),
                      ctypes.POINTER(ctypes.c_int32)]
reference.restype = ctypes.c_int32
fixture = HERE / "deny_fixture.raw"
handle = create(str(fixture), 0x00060001, 0, None, 1, 0x80, None)
assert handle not in (None, (1 << 64) - 1), ctypes.get_last_error()
descriptor = ctypes.c_void_p()
source = duplicate = None
try:
    sddl = "D:P(D;;0x00000001;;;WD)(A;;0x00020000;;;WD)"
    assert convert(sddl, 1, ctypes.byref(descriptor), None), ctypes.get_last_error()
    assert set_security(handle, 0x80000004, descriptor), ctypes.get_last_error()
    body = ctypes.create_string_buffer(4096)
    used = ctypes.c_uint32()
    assert get_security(handle, 7, body, 4096, ctypes.byref(used)), ctypes.get_last_error()
    raw = body.raw[:used.value]
    source = call(28, (1 << 64) - 1, 0x0A, bytearray(8))
    assert source["raw_return"] == 1 and source["effect"] == 2
    duplicate = call(42, source["handle0"])
    assert duplicate["raw_return"] == 1 and duplicate["effect"] == 2
    actual = call(46, handle, duplicate["handle0"], raw)
    assert actual["raw_return"] == 1 and actual["access_reason"] == 4
    mapping = Mapping(0x120089, 0x120116, 0x1200A0, 0x1F01FF)
    privileges = ctypes.create_string_buffer(1024)
    size = ctypes.c_uint32(1024)
    granted, status = ctypes.c_uint32(), ctypes.c_int32()
    assert reference(body, duplicate["handle0"], 0x02000000, ctypes.byref(mapping),
                     privileges, ctypes.byref(size), ctypes.byref(granted), ctypes.byref(status))
    assert actual["access_status"] == status.value
    assert actual["access_granted"] == granted.value and granted.value & 1 == 0
finally:
    if duplicate and duplicate["effect"] == 2:
        assert call(19, duplicate["handle0"])["raw_return"] == 1
    if source and source["effect"] == 2:
        assert call(19, source["handle0"])["raw_return"] == 1
    if descriptor.value:
        assert free(descriptor.value) is None
    assert close(handle)

result = {
    "schema": "r56-accesscheck-denied-right-component/1", "state": "PASS_SCOPED_COMPONENT",
    "binary_sha256": SHA, "fixture": str(fixture),
    "fixture_dacl_changed": True, "other_acl_changes": 0,
    "descriptor_bytes": len(raw), "descriptor_match": actual["descriptor_match"],
    "granted_access": actual["access_granted"], "reference_granted": granted.value,
    "access_status": status.value, "file_read_data_granted": bool(granted.value & 1),
    "owned_handles_closed": True, "formal_native_starts": 0,
    "scope_limit": "one owned synthetic file and ordinary identification token",
}
with (HERE / "denied_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps(result, ensure_ascii=True))
