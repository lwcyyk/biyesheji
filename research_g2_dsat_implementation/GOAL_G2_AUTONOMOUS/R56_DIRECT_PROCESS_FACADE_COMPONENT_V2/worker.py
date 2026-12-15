"""Direct process-token queries and returned-handle controls without ctypes."""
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
assert hashlib.sha256(ABI.read_bytes()).hexdigest() == "d104522ffdd262ef27bbeb5fdf5d2374ae1ebe5e836256c80862cf9c23ec8ef0"
assert hashlib.sha256(PARSER.read_bytes()).hexdigest() == "95290cdefe2b8e1c0afb63248829ff27e69fc0767b119f9e7e8d77ce9a375aa9"
sys.path[:0] = [str(HERE), str(ABI.parent), str(PARSER.parent)]
import g2_platform_abi as abi
from process_facade import ProcessFacade


class Budget:
    def __init__(self):
        self.calls, self.read = 0, 0
        self.live_handles, self.peak_handles, self.retained = 0, 0, []
        self._lock = threading.RLock()

    def hold(self):
        self.live_handles += 1
        self.peak_handles = max(self.peak_handles, self.live_handles)

    def released(self):
        assert self.live_handles > 0
        self.live_handles -= 1

    def charge(self, _, *, read=0, calls=1, **unused):
        self.calls += calls
        self.read += read


class FailAfterOpen:
    Frame, address = abi.Frame, staticmethod(abi.address)

    @staticmethod
    def invoke(frame, op, args):
        abi.invoke(frame, op, args)
        if op == 28:
            raise MemoryError("SYNTHETIC_TOKEN_OPEN_RETURN")


class FailAfterClose:
    Frame, address = abi.Frame, staticmethod(abi.address)

    @staticmethod
    def invoke(frame, op, args):
        abi.invoke(frame, op, args)
        if op == 19:
            raise MemoryError("SYNTHETIC_TOKEN_CLOSE_RETURN")


def direct_call(op, args):
    frame = abi.Frame()
    abi.invoke(frame, op, args)
    snapshot = frame.snapshot()
    frame.ack()
    return snapshot


pseudo = direct_call(11, ())["raw_return"]
normal_budget = Budget()
normal = ProcessFacade(abi, normal_budget)
fingerprint = normal.fingerprint(pseudo, expected_pid=os.getpid())
token = normal.token(pseudo)
assert fingerprint["pid"] == os.getpid() and token["type"] == 1
assert all(row["state"] in ("ACKNOWLEDGED", "CLOSED") for row in normal.pending)
assert normal_budget.live_handles == 0 and normal_budget.peak_handles == 1

opening = ProcessFacade(FailAfterOpen, Budget())
try:
    opening.token(pseudo)
    raise AssertionError("missing open fault")
except MemoryError as error:
    assert str(error) == "SYNTHETIC_TOKEN_OPEN_RETURN"
open_pending = opening.pending[0]
open_saved = open_pending["frame"].snapshot()
assert open_pending["state"] == "CALL_DISPATCHING" and open_saved["stage"] == 2 and open_saved["effect"] == 2
assert direct_call(19, (open_saved["handle0"],))["raw_return"] == 1
open_pending["frame"].ack()

closing = ProcessFacade(FailAfterClose, Budget())
try:
    closing.token(pseudo)
    raise AssertionError("missing close fault")
except MemoryError as error:
    assert str(error) == "SYNTHETIC_TOKEN_CLOSE_RETURN"
open_record = next(row for row in closing.pending if row["opcode"] == 28)
close_record = next(row for row in closing.pending if row["opcode"] == 19)
close_saved = close_record["frame"].snapshot()
assert open_record["state"] == "CLOSE_DISPATCHING" and close_record["state"] == "CALL_DISPATCHING"
assert close_saved["stage"] == 2 and close_saved["raw_return"] == 1
# A completed close is observed once; no second CloseHandle is issued.
close_record["frame"].ack()
open_record["frame"].ack()
open_record["holder"].closed = True
closing.budget.released()
assert closing.budget.live_handles == 0

result = {"state": "PASS_SCOPED_COMPONENT", "fingerprint": fingerprint, "token": token,
          "normal_calls_charged": normal_budget.calls, "normal_read_requested": normal_budget.read,
          "normal_peak_handles": normal_budget.peak_handles, "normal_live_handles": normal_budget.live_handles,
          "normal_pending_states": [row["state"] for row in normal.pending],
          "open_fault_original": "UNKNOWN", "open_fault_saved_stage": open_saved["stage"],
          "open_fault_saved_effect": open_saved["effect"], "open_fault_handle_closed_once": True,
          "close_fault_original": "UNKNOWN", "close_fault_saved_stage": close_saved["stage"],
          "close_fault_saved_return": close_saved["raw_return"], "close_fault_retried": False,
          "ctypes_loaded": "ctypes" in sys.modules, "formal_native_starts": 0}
assert not result["ctypes_loaded"]
print(json.dumps(result), flush=True)
