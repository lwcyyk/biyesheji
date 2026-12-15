"""Cross-check fixed ObjectBasicInformation on an owned synthetic file."""
import ctypes
import hashlib
import json
import msvcrt
import os
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
BINARY = HERE / "build" / "g2_platform_abi.cp312-win_amd64.pyd"
SHA = "f3ec38eb4b49aed650c8c7930ce23e9c317b26d7ce2e3b30a2688802847570e1"
assert hashlib.sha256(BINARY.read_bytes()).hexdigest() == SHA
sys.path.insert(0, str(BINARY.parent))
import g2_platform_abi as abi


def call(handle, buffer):
    frame = abi.Frame()
    abi.invoke(frame, 45, (handle, buffer))
    snap, signed = frame.snapshot(), frame.result
    frame.ack()
    return snap, signed


assert len(abi.API_NAMES) == 46 and abi.API_NAMES[45] == "NtQueryObjectBasic56"
for data in (bytearray(55), bytes(56)):
    frame = abi.Frame()
    try:
        abi.invoke(frame, 45, (0, data))
        raise AssertionError("unsafe output buffer accepted")
    except (ValueError, BufferError):
        assert frame.snapshot()["stage"] == 0

bad, bad_signed = call(0, bytearray(56))
assert bad["stage"] == 2 and bad["return_kind"] == 4
assert bad["raw_return"] == 0xC0000008 and bad_signed == -1073741816

fixture = HERE / "digest_fixture.raw"
with fixture.open("xb") as fp:
    assert fp.write(b"0" * 64) == 64
fd = os.open(str(fixture), os.O_RDONLY | os.O_BINARY)
try:
    handle = msvcrt.get_osfhandle(fd)
    before = os.fstat(fd)
    buffer = bytearray(56)
    saved, signed = call(handle, buffer)
    assert signed == 0 and saved["return_kind"] == 4 and saved["raw_transferred"] == 56
    dll = ctypes.WinDLL("ntdll.dll", use_last_error=True)
    query = dll.NtQueryObject
    query.argtypes = [ctypes.c_void_p, ctypes.c_int32, ctypes.c_void_p, ctypes.c_uint32, ctypes.POINTER(ctypes.c_uint32)]
    query.restype = ctypes.c_int32
    reference = ctypes.create_string_buffer(56)
    returned = ctypes.c_uint32()
    reference_status = query(handle, 0, reference, 56, ctypes.byref(returned))
    assert reference_status == 0 and returned.value == 56
    attributes, granted = struct.unpack_from("<II", buffer)
    reference_attributes, reference_granted = struct.unpack_from("<II", reference.raw)
    assert (attributes, granted) == (reference_attributes, reference_granted)
    assert granted & 1 and not (granted & 0xD0156)
    assert os.read(fd, 65) == b"0" * 64 and os.read(fd, 1) == b""
    after = os.fstat(fd)
    assert (before.st_dev, before.st_ino, before.st_size) == (after.st_dev, after.st_ino, after.st_size)
finally:
    os.close(fd)

result = {
    "schema": "r56-ntqueryobject-basic-abi-component/1", "state": "PASS_SCOPED_COMPONENT",
    "binary_sha256": SHA, "buffer_controls_rejected_before_dispatch": 2,
    "invalid_handle_ntstatus_unsigned": bad["raw_return"], "invalid_handle_ntstatus_signed": bad_signed,
    "normal_ntstatus": signed, "returned_bytes": saved["raw_transferred"],
    "reference_ctypes_ntstatus": reference_status, "reference_returned_bytes": returned.value,
    "attributes": attributes, "granted_access": granted, "reference_matched": True,
    "same_handle_identity_and_content_verified": True, "fixture_closed": True,
    "formal_native_starts": 0,
    "scope_limit": "read-only synthetic file and invalid handle; no full startup or source continuity proof",
}
with (HERE / "actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps(result))
