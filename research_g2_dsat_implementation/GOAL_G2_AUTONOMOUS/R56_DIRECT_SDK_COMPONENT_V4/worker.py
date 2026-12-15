"""Use candidate direct SDK on synthetic files and the current process."""
import hashlib
import json
import os
from pathlib import Path
import sys
import threading
import types

HERE = Path(__file__).resolve().parent
GOAL = HERE.parent
ABI = GOAL / "R56_ABI_CREATEFILE_SDDL_COMPONENT_V1" / "build" / "g2_platform_abi.cp312-win_amd64.pyd"
PARSER = GOAL / "R56_DESCRIPTOR_PARSE_COMPONENT_V1" / "r56_descriptor.py"
FILE = GOAL / "R56_DIRECT_FILE_FACADE_COMPONENT_V1" / "file_facade.py"
PROCESS = GOAL / "R56_DIRECT_PROCESS_FACADE_COMPONENT_V2" / "process_facade.py"
expected = {ABI: "d104522ffdd262ef27bbeb5fdf5d2374ae1ebe5e836256c80862cf9c23ec8ef0",
            PARSER: "95290cdefe2b8e1c0afb63248829ff27e69fc0767b119f9e7e8d77ce9a375aa9",
            FILE: "2ada15ce05f436157dd93009f0342acbabffa35f28ba166689acb6458d8b132e",
            PROCESS: "56a1993721e5798059665d956266b1686e19e6e3572050a13c9728224519a479"}
for path, digest in expected.items():
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
sys.path[:0] = [str(HERE), str(ABI.parent), str(PARSER.parent), str(FILE.parent), str(PROCESS.parent)]
import g2_platform_abi as abi
from direct_sdk import Win32, OwnedHandle, hash_and_pin


class Budget:
    def __init__(self):
        self.events, self.live_handles, self.peak_handles, self.retained = [], 0, 0, []
        self.calls = self.read = self.write = 0
        self._lock = threading.RLock()

    def charge(self, operation, *, calls=1, read=0, write=0, tail=False):
        self.events.append({"operation": operation, "calls": calls, "read": read, "write": write, "tail": tail})
        self.calls += calls
        self.read += read
        self.write += write

    def hold(self):
        self.live_handles += 1
        self.peak_handles = max(self.peak_handles, self.live_handles)

    def released(self):
        assert self.live_handles > 0
        self.live_handles -= 1


def call(op, *args):
    frame = abi.Frame()
    abi.invoke(frame, op, args)
    result = frame.snapshot()
    frame.ack()
    return result


budget = Budget()
api = Win32(budget, abi)
fixture = GOAL / "R56_ABI_CREATEFILE_SDDL_COMPONENT_V1" / "fixture_写入.raw"
digest = "e313adcae40818c4a48a6f5a32c7ab937365ffb0962282a5bf1a629f8d456b63"
handle, facts = hash_and_pin(api, fixture, digest)
assert not handle.closed and budget.live_handles == 1 and api.owned[handle.value] is handle
try:
    second = call(24, str(fixture), 0x40000000, 3, None, 3, 0x00200000, None)
    if second["effect"] == 2:
        assert call(19, second["handle0"])["raw_return"] == 1
        raise AssertionError("sharing allowed a second writer")
    assert second["last_error"] == 32
    descriptor = api.descriptor(handle)
    primary_raw = call(28, (1 << 64) - 1, 0x0A, bytearray(8))
    assert primary_raw["effect"] == 2
    primary = OwnedHandle(api, primary_raw["handle0"], "fixture_primary")
    try:
        subject_raw = call(42, primary.value)
        assert subject_raw["effect"] == 2
        subject = OwnedHandle(api, subject_raw["handle0"], "fixture_identification")
        try:
            access = api.allowed_mask(handle, descriptor["raw"], subject)
            concurrent_before = budget.live_handles
            concurrent_token = api.token(types.SimpleNamespace(value=(1 << 64) - 1))
            assert concurrent_token["type"] == 1 and budget.live_handles == concurrent_before
            assert budget.peak_handles >= concurrent_before + 1
            assert access & 1
        finally:
            subject.close()
    finally:
        primary.close()
finally:
    handle.close()

facts2, data = api.file_bytes(fixture, 7, expected_id=facts["identity"])
assert facts2["identity"] == facts["identity"] and data == b'{"z":0}'
api.sync_directory(HERE)

process_raw = call(20, 0x1000, False, os.getpid())
assert process_raw["effect"] == 2
process = OwnedHandle(api, process_raw["handle0"], "fixture_process")
try:
    fingerprint = api.fingerprint(process, expected_pid=os.getpid())
    token = api.token(process)
    assert fingerprint["pid"] == os.getpid() and token["type"] == 1
finally:
    process.close()
assert budget.live_handles == 0 and not budget.retained and not api.owned
assert all(row["state"] in ("OWNED", "CLOSED") for row in api.records)
assert all(row["state"] == "ACKNOWLEDGED" for row in api.files.pending)
assert all(row["state"] in ("ACKNOWLEDGED", "CLOSED") for row in api.process.pending)
assert "ctypes" not in sys.modules
result = {"state": "PASS_SCOPED_COMPONENT", "same_file_id": facts["identity"],
          "digest": facts["sha256"], "writer_denied_while_pin_held": True,
          "readback_equal": True, "directory_flush_returned": True,
          "fingerprint": fingerprint, "token": token, "access": access,
          "budget_calls": budget.calls, "budget_read": budget.read, "budget_write": budget.write,
          "peak_handles": budget.peak_handles, "concurrent_before_token": concurrent_before,
          "token_temporary_handle_counted": True, "handles_after": budget.live_handles,
          "records": [{"operation": row["operation"], "state": row["state"]} for row in api.records],
          "file_frames": len(api.files.pending), "process_frames": len(api.process.pending),
          "ctypes_loaded": False, "formal_native_starts": 0}
print(json.dumps(result, ensure_ascii=True), flush=True)
