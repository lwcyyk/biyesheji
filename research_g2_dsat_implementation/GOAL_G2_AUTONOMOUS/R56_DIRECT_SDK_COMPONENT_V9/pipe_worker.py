"""Test direct SDK pipe custody, EOF and post-return fault retention."""
import hashlib
import json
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
        self.live_handles, self.peak_handles, self.retained = 0, 0, []
        self.calls, self.read, self.write = 0, 0, 0
        self._lock = threading.RLock()

    def charge(self, _, *, calls=1, read=0, write=0, **unused):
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
    saved = frame.snapshot()
    frame.ack()
    return saved


class FailAfterPipe:
    Frame, address = abi.Frame, staticmethod(abi.address)

    @staticmethod
    def invoke(frame, op, args):
        abi.invoke(frame, op, args)
        if op == 3:
            raise MemoryError("SYNTHETIC_PIPE_RETURN")


class FailAfterFlag:
    Frame, address = abi.Frame, staticmethod(abi.address)

    @staticmethod
    def invoke(frame, op, args):
        abi.invoke(frame, op, args)
        if op == 4:
            raise MemoryError("SYNTHETIC_FLAG_RETURN")


budget = Budget()
api = Win32(budget, abi)
reader, writer = api.pipe(child_reads=False)
flags_reader, flags_writer = bytearray(4), bytearray(4)
assert call(38, reader.value, flags_reader)["raw_return"] == 1
assert call(38, writer.value, flags_writer)["raw_return"] == 1
assert not (int.from_bytes(flags_reader, "little") & 1)
assert int.from_bytes(flags_writer, "little") & 1
api.write(writer, b"pipe7!!")
assert api.read(reader, 7) == b"pipe7!!"
writer.close()
assert api.read(reader, 1) == b""
reader.close()
normal_resolution = api.local_resolution([])
assert normal_resolution == {"local": "RELEASED", "remote": "NONE", "remote_count": 0}
assert budget.live_handles == 0 and not api.owned

pipe_fault = Win32(Budget(), FailAfterPipe)
try:
    pipe_fault.pipe(child_reads=False)
    raise AssertionError("missing pipe fault")
except MemoryError as error:
    assert str(error) == "SYNTHETIC_PIPE_RETURN"
record = pipe_fault.records[0]
saved = record["frame"].snapshot()
assert record["state"] == "CALL_DISPATCHING" and saved["stage"] == 2 and saved["effect"] == 2
try:
    pipe_fault.local_resolution([])
    raise AssertionError("unknown pipe return accepted")
except DirectSDKError as error:
    assert error.reason == "DIRECT_LOCAL_RETURN_UNKNOWN"
for index in range(saved["handle_count"]):
    assert call(19, saved["handle" + str(index)])["raw_return"] == 1
record["frame"].ack()

flag_fault = Win32(Budget(), FailAfterFlag)
try:
    flag_fault.pipe(child_reads=False)
    raise AssertionError("missing flag fault")
except MemoryError as error:
    assert str(error) == "SYNTHETIC_FLAG_RETURN"
flag_record = next(row for row in flag_fault.records if row["operation"] == "SetHandleInformation")
assert flag_record["state"] == "CALL_DISPATCHING" and flag_record["frame"].snapshot()["stage"] == 2
assert not flag_fault.owned and flag_fault.budget.live_handles == 0
try:
    flag_fault.local_resolution([])
    raise AssertionError("unknown flag return accepted")
except DirectSDKError as error:
    assert error.reason == "DIRECT_LOCAL_RETURN_UNKNOWN"
flag_record["frame"].ack()

assert "ctypes" not in sys.modules
result = {"state": "PASS_SCOPED_COMPONENT", "roundtrip": True, "eof": True,
          "reader_inheritable": False, "writer_inheritable": True,
          "normal_resolution": normal_resolution, "normal_handles_after": budget.live_handles,
          "normal_calls": budget.calls, "normal_read": budget.read, "normal_write": budget.write,
          "pipe_fault_original": "UNKNOWN", "pipe_fault_handles_explicitly_closed": saved["handle_count"],
          "flag_fault_original": "UNKNOWN", "flag_fault_known_handles_closed": True,
          "both_unknown_local_gates_refused": True, "ctypes_loaded": False, "formal_native_starts": 0}
print(json.dumps(result), flush=True)
