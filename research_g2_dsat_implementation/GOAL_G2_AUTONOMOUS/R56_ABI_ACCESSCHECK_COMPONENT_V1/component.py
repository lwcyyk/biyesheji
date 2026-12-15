"""Check the bounded object-descriptor/AccessCheck path against Windows."""
import ctypes
import hashlib
import json
import msvcrt
import os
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


assert len(abi.API_NAMES) == 47 and abi.API_NAMES[46] == "AccessCheckMatchingObjectDescriptor"
for data in (bytes(19), bytes(4097)):
    frame = abi.Frame()
    try:
        abi.invoke(frame, 46, (0, 0, data))
        raise AssertionError("invalid descriptor length accepted")
    except ValueError:
        assert frame.snapshot()["stage"] == 0

advapi = ctypes.WinDLL("advapi32.dll", use_last_error=True)
get_descriptor = advapi.GetKernelObjectSecurity
get_descriptor.argtypes = (ctypes.c_void_p, ctypes.c_uint32, ctypes.c_void_p,
                           ctypes.c_uint32, ctypes.POINTER(ctypes.c_uint32))
get_descriptor.restype = ctypes.c_int32
reference = advapi.AccessCheck


class GenericMapping(ctypes.Structure):
    _fields_ = [(name, ctypes.c_uint32) for name in ("read", "write", "execute", "all")]


reference.argtypes = (ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint32,
                      ctypes.POINTER(GenericMapping), ctypes.c_void_p,
                      ctypes.POINTER(ctypes.c_uint32), ctypes.POINTER(ctypes.c_uint32),
                      ctypes.POINTER(ctypes.c_int32))
reference.restype = ctypes.c_int32
fixture = HERE / "fixed7.raw"
with fixture.open("xb") as fp:
    assert fp.write(b'{"z":0}') == 7
fd = os.open(str(fixture), os.O_RDONLY | os.O_BINARY)
source = duplicate = None
try:
    handle = msvcrt.get_osfhandle(fd)
    desc = ctypes.create_string_buffer(4096)
    used = ctypes.c_uint32()
    assert get_descriptor(handle, 7, desc, 4096, ctypes.byref(used))
    raw = desc.raw[:used.value]
    assert 20 <= len(raw) <= 4096
    source = call(28, (1 << 64) - 1, 0x0A, bytearray(8))
    assert source["raw_return"] == 1 and source["effect"] == 2
    duplicate = call(42, source["handle0"])
    assert duplicate["raw_return"] == 1 and duplicate["effect"] == 2

    actual = call(46, handle, duplicate["handle0"], raw)
    assert actual["stage"] == 2 and actual["access_step"] == 4
    assert actual["descriptor_ok"] == 1 and actual["descriptor_match"] == 1
    assert actual["access_reason"] == 4 and actual["raw_return"] == 1
    mapping = GenericMapping(0x120089, 0x120116, 0x1200A0, 0x1F01FF)
    privileges = ctypes.create_string_buffer(1024)
    privilege_bytes = ctypes.c_uint32(1024)
    granted, status = ctypes.c_uint32(), ctypes.c_int32()
    reference_ok = reference(desc, duplicate["handle0"], 0x02000000, ctypes.byref(mapping),
                             privileges, ctypes.byref(privilege_bytes), ctypes.byref(granted),
                             ctypes.byref(status))
    assert reference_ok == 1
    assert (actual["access_granted"], actual["access_status"], actual["privileges_required"]) == (
        granted.value, status.value, privilege_bytes.value)

    changed = bytearray(raw)
    changed[-1] ^= 1
    mismatch = call(46, handle, duplicate["handle0"], changed)
    assert mismatch["access_step"] == 2 and mismatch["access_reason"] == 2
    assert mismatch["descriptor_match"] == 0 and mismatch["raw_return"] == 0
    invalid_object = call(46, 0, duplicate["handle0"], raw)
    assert invalid_object["access_reason"] == 1 and invalid_object["descriptor_error"] == 6
    invalid_token = call(46, handle, 0, raw)
    assert invalid_token["access_step"] == 4 and invalid_token["access_reason"] == 3
    assert invalid_token["last_error"] == 6 and invalid_token["raw_return"] == 0
finally:
    if duplicate and duplicate["effect"] == 2:
        assert call(19, duplicate["handle0"])["raw_return"] == 1
    if source and source["effect"] == 2:
        assert call(19, source["handle0"])["raw_return"] == 1
    os.close(fd)

fields = ("stage", "access_step", "raw_return", "last_error", "descriptor_ok",
          "descriptor_error", "descriptor_required", "descriptor_match", "access_reason",
          "access_status", "access_granted", "privileges_required")
result = {
    "schema": "r56-matching-object-descriptor-accesscheck-component/1",
    "state": "PASS_SCOPED_COMPONENT", "binary_sha256": SHA,
    "actual": {k: actual[k] for k in fields}, "reference_granted": granted.value,
    "reference_status": status.value, "reference_privileges_required": privilege_bytes.value,
    "mismatch": {k: mismatch[k] for k in fields},
    "invalid_object": {k: invalid_object[k] for k in fields},
    "invalid_token": {k: invalid_token[k] for k in fields},
    "length_controls_rejected_before_dispatch": 2, "source_and_duplicate_closed": True,
    "fixture_closed": True, "formal_native_starts": 0,
    "scope_limit": "one ordinary-token and synthetic-file pair; no elevated source custody or complete SDK integration",
}
with (HERE / "actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps(result))
