"""Exercise direct same-handle file operations without ctypes."""
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
GOAL = HERE.parent
ABI = GOAL / "R56_ABI_CREATEFILE_SDDL_COMPONENT_V1" / "build" / "g2_platform_abi.cp312-win_amd64.pyd"
PARSER = GOAL / "R56_DESCRIPTOR_PARSE_COMPONENT_V1" / "r56_descriptor.py"
assert hashlib.sha256(ABI.read_bytes()).hexdigest() == "d104522ffdd262ef27bbeb5fdf5d2374ae1ebe5e836256c80862cf9c23ec8ef0"
assert hashlib.sha256(PARSER.read_bytes()).hexdigest() == "95290cdefe2b8e1c0afb63248829ff27e69fc0767b119f9e7e8d77ce9a375aa9"
sys.path[:0] = [str(HERE), str(ABI.parent), str(PARSER.parent)]
import g2_platform_abi as abi
from file_facade import FileFacade


class Budget:
    def __init__(self):
        self.calls, self.read, self.write = 0, 0, 0

    def charge(self, _, *, read=0, write=0, calls=1, **unused):
        self.calls += calls
        self.read += read
        self.write += write


def call(op, *args):
    frame = abi.Frame()
    abi.invoke(frame, op, args)
    saved = frame.snapshot()
    frame.ack()
    return saved


path = HERE / "no_ctypes_fixture.raw"
handle = primary = subject = None
budget = Budget()
direct = FileFacade(abi, budget)
try:
    created = call(48, str(path), "D:P(A;;FA;;;OW)")
    assert created["effect"] == 2 and created["local_memory"] == 0
    handle = created["handle0"]
    opened = call(28, (1 << 64) - 1, 0x0A, bytearray(8))
    assert opened["effect"] == 2
    primary = opened["handle0"]
    duplicated = call(42, primary)
    assert duplicated["effect"] == 2
    subject = duplicated["handle0"]
    direct.write(handle, b"fixed7!")
    direct.flush(handle)
    facts = direct.identity(handle, path)
    descriptor = direct.descriptor(handle)
    access = direct.allowed_mask(handle, descriptor["raw"], subject)
    assert access & 1 and call(44, handle)["raw_return"] == 1
    assert direct.read(handle, 7) == b"fixed7!" and direct.read(handle, 1) == b""
    direct.source_end_identity(handle, facts)
finally:
    for value in (subject, primary, handle):
        if value is not None:
            assert call(19, value)["raw_return"] == 1
assert not direct.pending and sum(direct.completed.values()) > 0
result = {"state": "PASS_SCOPED_COMPONENT", "identity": facts, "owner": descriptor["owner"],
          "access": access, "roundtrip_equal": True, "eof": True, "handles_closed": True,
          "facade_calls_charged": budget.calls, "facade_read_requested": budget.read,
          "facade_write_requested": budget.write, "completed_frames": sum(direct.completed.values()),
          "pending_frames": len(direct.pending), "ctypes_loaded": "ctypes" in sys.modules,
          "formal_native_starts": 0}
assert not result["ctypes_loaded"]
print(json.dumps(result, ensure_ascii=True), flush=True)
