"""Test local duplication and ordinary-role rejection without ctypes."""
import hashlib
import json
import os
from pathlib import Path
import sys
import threading

HERE = Path(__file__).resolve().parent
GOAL = HERE.parent
ABI = GOAL / "R56_ABI_CREATEFILE_SDDL_COMPONENT_V1" / "build" / "g2_platform_abi.cp312-win_amd64.pyd"
PARSER = GOAL / "R56_DESCRIPTOR_PARSE_COMPONENT_V1" / "r56_descriptor.py"
FILE = GOAL / "R56_DIRECT_FILE_FACADE_COMPONENT_V2" / "file_facade.py"
PROCESS = GOAL / "R56_DIRECT_PROCESS_FACADE_COMPONENT_V2" / "process_facade.py"
expected = {ABI: "d104522ffdd262ef27bbeb5fdf5d2374ae1ebe5e836256c80862cf9c23ec8ef0",
            PARSER: "95290cdefe2b8e1c0afb63248829ff27e69fc0767b119f9e7e8d77ce9a375aa9",
            FILE: "fcd8dda5b930d0112ccda586e148003020c8e859a11197372d1bd00f91e3c6f1",
            PROCESS: "56a1993721e5798059665d956266b1686e19e6e3572050a13c9728224519a479"}
for path, digest in expected.items():
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
sys.path[:0] = [str(HERE), str(ABI.parent), str(PARSER.parent), str(FILE.parent), str(PROCESS.parent)]
import g2_platform_abi as abi
from direct_sdk import Win32, DirectSDKError


class Budget:
    def __init__(self):
        self.calls, self.read, self.live_handles, self.peak_handles = 0, 0, 0, 0
        self.retained, self._lock = [], threading.RLock()

    def charge(self, _, *, calls=1, read=0, **unused):
        self.calls += calls
        self.read += read

    def hold(self):
        self.live_handles += 1
        self.peak_handles = max(self.peak_handles, self.live_handles)

    def released(self):
        assert self.live_handles > 0
        self.live_handles -= 1


def call(op, *args):
    frame = abi.Frame()
    abi.invoke(frame, op, args)
    saved = frame.snapshot()
    frame.ack()
    return saved


budget, api = Budget(), None
api = Win32(budget, abi)
process = api.open_process(0x1000, os.getpid(), operation="fixture_open_process")
try:
    facts = api.fingerprint(process, expected_pid=os.getpid())
    token = api.token(process)
    assert facts["pid"] == os.getpid() and token["type"] == 1 and token["elevated"] == 0
    before = budget.calls
    try:
        api.linked_ordinary_token({"token": token})
        raise AssertionError("ordinary actor admitted")
    except DirectSDKError as error:
        assert error.reason == "ELEVATED_ACTOR_REQUIRED"
    assert budget.calls == before

    fake = dict(token, elevated=1)
    try:
        api.linked_ordinary_token({"token": fake})
        raise AssertionError("mismatched linked token accepted")
    except DirectSDKError as error:
        assert error.reason == "LINKED_ORDINARY_TOKEN_MISMATCH"
finally:
    process.close()

path = GOAL / "R56_ABI_CREATEFILE_SDDL_COMPONENT_V1" / "fixture_写入.raw"
source = api.open(path, 0x80020080, share=1)
try:
    original = api.identity(source, path)
    duplicate = api.duplicate_local(source, 0x120089, inherit=True)
    try:
        duplicated = api.identity(duplicate, path)
        assert duplicated == original
        flags = bytearray(4)
        assert call(38, duplicate.value, flags)["raw_return"] == 1
        assert int.from_bytes(flags, "little") & 1
    finally:
        duplicate.close()
finally:
    source.close()
assert budget.live_handles == 0 and not budget.retained and not api.owned
assert "ctypes" not in sys.modules
result = {"state": "PASS_SCOPED_COMPONENT", "process_fingerprint": facts, "ordinary_token": token,
          "ordinary_actor_refused_before_charge": True, "forged_elevation_linked_token_refused": True,
          "local_duplicate_same_identity": True, "local_duplicate_inheritable": True,
          "calls_charged": budget.calls, "read_requested": budget.read,
          "peak_handles": budget.peak_handles, "handles_after": budget.live_handles,
          "all_sdk_records": [{"operation": r["operation"], "state": r["state"]} for r in api.records],
          "ctypes_loaded": False, "formal_native_starts": 0}
print(json.dumps(result, ensure_ascii=True), flush=True)
