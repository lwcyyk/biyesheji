"""Compare bounded parsing to Windows security-descriptor functions."""
import ctypes
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from r56_descriptor import descriptor_owner_control, owner_sid_text

kernel = ctypes.WinDLL("kernel32.dll", use_last_error=True)
advapi = ctypes.WinDLL("advapi32.dll", use_last_error=True)
create = kernel.CreateFileW
create.argtypes = [ctypes.c_wchar_p, ctypes.c_uint32, ctypes.c_uint32, ctypes.c_void_p,
                   ctypes.c_uint32, ctypes.c_uint32, ctypes.c_void_p]
create.restype = ctypes.c_void_p
close = kernel.CloseHandle
close.argtypes, close.restype = [ctypes.c_void_p], ctypes.c_int32
free = kernel.LocalFree
free.argtypes, free.restype = [ctypes.c_void_p], ctypes.c_void_p
security = advapi.GetKernelObjectSecurity
security.argtypes = [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_void_p, ctypes.c_uint32,
                     ctypes.POINTER(ctypes.c_uint32)]
security.restype = ctypes.c_int32
get_owner = advapi.GetSecurityDescriptorOwner
get_owner.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p), ctypes.POINTER(ctypes.c_int32)]
get_owner.restype = ctypes.c_int32
get_control = advapi.GetSecurityDescriptorControl
get_control.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_uint16), ctypes.POINTER(ctypes.c_uint32)]
get_control.restype = ctypes.c_int32
sid_to_string = advapi.ConvertSidToStringSidW
sid_to_string.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p)]
sid_to_string.restype = ctypes.c_int32


def sid_reference(address):
    text = ctypes.c_void_p()
    if not sid_to_string(address, ctypes.byref(text)):
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        return ctypes.wstring_at(text)
    finally:
        if free(text) is not None:
            raise ctypes.WinError(ctypes.get_last_error())


rows = []
fixture_root = HERE.parent / "R56_ABI_ACCESSCHECK_COMPONENT_V1"
for path in (fixture_root / "fixed7.raw", Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_ROOT_SOURCE_V3")):
    handle = create(str(path), 0x00020000, 3, None, 3, 0x02200080, None)
    if handle in (None, (1 << 64) - 1):
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        body = ctypes.create_string_buffer(4096)
        used = ctypes.c_uint32()
        assert security(handle, 7, body, 4096, ctypes.byref(used)), ctypes.get_last_error()
        raw = body.raw[:used.value]
        owner, defaulted = ctypes.c_void_p(), ctypes.c_int32()
        control, revision = ctypes.c_uint16(), ctypes.c_uint32()
        assert get_owner(body, ctypes.byref(owner), ctypes.byref(defaulted)), ctypes.get_last_error()
        assert get_control(body, ctypes.byref(control), ctypes.byref(revision)), ctypes.get_last_error()
        expected_owner = sid_reference(owner)
        actual = descriptor_owner_control(raw)
        assert actual["owner"] == expected_owner and actual["protected"] == bool(control.value & 0x1000)
        assert actual["sha256"] == hashlib.sha256(raw).hexdigest() and actual["raw"] == raw
        rows.append({"fixture": str(path), "descriptor_bytes": len(raw), "owner": expected_owner,
                     "control": control.value, "revision": revision.value,
                     "protected": actual["protected"], "sha256": actual["sha256"]})
    finally:
        assert close(handle)

sid_rows = []
for authority in (0, 5, 0xFFFFFFFF, 0x100000000, 0xFFFFFFFFFFFF):
    for subs in ((), (1,), (32, 544), tuple(range(15))):
        sid = bytes((1, len(subs))) + authority.to_bytes(6, "big") + b"".join(
            n.to_bytes(4, "little") for n in subs)
        buffer = ctypes.create_string_buffer(sid)
        observed = sid_reference(buffer)
        assert owner_sid_text(sid) == observed
        sid_rows.append({"authority": authority, "subauthority_count": len(subs), "text": observed})

# Construct a small in-memory descriptor for negative controls.
valid = bytes((1, 0, 0, 0x80)) + (20).to_bytes(4, "little") + bytes(12) + bytes((1, 1)) + bytes(5) + bytes((5,)) + (32).to_bytes(4, "little")
assert descriptor_owner_control(valid)["owner"] == "S-1-5-32"
bad = [b"", bytearray(valid), bytes((2,)) + valid[1:], valid[:2] + b"\0\0" + valid[4:],
       valid[:4] + (0).to_bytes(4, "little") + valid[8:],
       valid[:4] + (21).to_bytes(4, "little") + valid[8:],
       valid[:4] + (4000).to_bytes(4, "little") + valid[8:],
       valid[:20] + bytes((2,)) + valid[21:],
       valid[:21] + bytes((16,)) + valid[22:], valid[:-1]]
for value in bad:
    try:
        descriptor_owner_control(value)
    except ValueError:
        pass
    else:
        raise AssertionError("malformed descriptor accepted")

result = {"schema": "r56-descriptor-owner-control-component/1", "state": "PASS_SCOPED_COMPONENT",
          "source_sha256": hashlib.sha256((HERE / "r56_descriptor.py").read_bytes()).hexdigest(),
          "object_descriptors": rows, "sid_comparisons": sid_rows,
          "malformed_descriptor_controls_rejected": len(bad), "all_fixture_handles_closed": True,
          "formal_native_starts": 0,
          "scope_limit": "bounded owner/control extraction; input provenance and ACL validity remain external"}
with (HERE / "actual_v2.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, ensure_ascii=True, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "object_descriptors": len(rows),
                  "sid_comparisons": len(sid_rows), "malformed_rejections": len(bad),
                  "source_sha256": result["source_sha256"]}))
