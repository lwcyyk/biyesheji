"""Synthetic recipient of one non-inheritable directory duplicate."""
import hashlib
import json
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ABI = HERE.parent / "R56_ABI_CREATEFILE_SDDL_COMPONENT_V1" / "build" / "g2_platform_abi.cp312-win_amd64.pyd"
assert hashlib.sha256(ABI.read_bytes()).hexdigest() == "d104522ffdd262ef27bbeb5fdf5d2374ae1ebe5e836256c80862cf9c23ec8ef0"
sys.path.insert(0, str(ABI.parent))
import g2_platform_abi as abi


def call(op, *args):
    frame = abi.Frame()
    abi.invoke(frame, op, args)
    saved = frame.snapshot()
    frame.ack()
    return saved


print(json.dumps({"phase": "READY", "pid": os.getpid()}), flush=True)
message = sys.stdin.buffer.readline(4097)
assert 0 < len(message) <= 4096 and message.endswith(b"\n")
request = json.loads(message)
handle = request["handle"]
assert type(handle) is int and 0 < handle < (1 << 64) - 1
closed = False
try:
    serial = bytearray(24)
    assert call(25, handle, 18, serial, 24)["raw_return"] == 1
    identity = f"{int.from_bytes(serial[:8], 'little'):016x}" + serial[8:].hex()
    assert identity == request["identity"]
    flags = bytearray(4)
    assert call(38, handle, flags)["raw_return"] == 1
    assert not (int.from_bytes(flags, "little") & 1)
finally:
    saved = call(19, handle)
    closed = bool(saved["raw_return"])
assert closed
print(json.dumps({"phase": "VERIFIED_AND_CLOSED", "pid": os.getpid(), "handle": handle,
                  "identity": identity, "inheritable": False, "closed": True,
                  "ctypes_loaded": "ctypes" in sys.modules}), flush=True)
