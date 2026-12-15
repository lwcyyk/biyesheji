"""Observe that a tracked source close waits for a local duplicate call."""
import hashlib
import json
from pathlib import Path
import sys
import threading
import time

HERE = Path(__file__).resolve().parent
GOAL = HERE.parent
ABI = GOAL / "R56_ABI_CREATEFILE_SDDL_COMPONENT_V1" / "build" / "g2_platform_abi.cp312-win_amd64.pyd"
PARSER = GOAL / "R56_DESCRIPTOR_PARSE_COMPONENT_V1" / "r56_descriptor.py"
FILE = GOAL / "R56_DIRECT_FILE_FACADE_COMPONENT_V2" / "file_facade.py"
PROCESS = GOAL / "R56_DIRECT_PROCESS_FACADE_COMPONENT_V2" / "process_facade.py"
SDK = HERE / "direct_sdk.py"
expected = {ABI: "d104522ffdd262ef27bbeb5fdf5d2374ae1ebe5e836256c80862cf9c23ec8ef0",
            PARSER: "95290cdefe2b8e1c0afb63248829ff27e69fc0767b119f9e7e8d77ce9a375aa9",
            FILE: "fcd8dda5b930d0112ccda586e148003020c8e859a11197372d1bd00f91e3c6f1",
            PROCESS: "56a1993721e5798059665d956266b1686e19e6e3572050a13c9728224519a479",
            SDK: "e83bc17e94b2877bce73872be1bce4c8702ba7966c4452c8119f2efa195a0fe9"}
for path, digest in expected.items():
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
sys.path[:0] = [str(HERE), str(ABI.parent), str(PARSER.parent), str(FILE.parent), str(PROCESS.parent)]
import g2_platform_abi as abi
from direct_sdk import Win32, OwnedHandle

entered, release, close_started, close_finished = (threading.Event() for _ in range(4))


class GateBackend:
    Frame, address = abi.Frame, staticmethod(abi.address)
    duplicate_calls = 0

    @staticmethod
    def invoke(frame, op, args):
        if op == 21:
            GateBackend.duplicate_calls += 1
            entered.set()
            if not release.wait(10):
                raise RuntimeError("DUPLICATE_GATE_TIMEOUT")
        abi.invoke(frame, op, args)


class Budget:
    def __init__(self):
        self.live_handles, self.peak_handles, self.retained = 0, 0, []
        self._lock = threading.RLock()
        self.calls, self.read = 0, 0

    def charge(self, _, *, calls=1, read=0, **unused):
        self.calls += calls
        self.read += read

    def hold(self):
        self.live_handles += 1
        self.peak_handles = max(self.peak_handles, self.live_handles)

    def released(self):
        assert self.live_handles > 0
        self.live_handles -= 1


budget = Budget()
api = Win32(budget, GateBackend)
path = GOAL / "R56_ABI_CREATEFILE_SDDL_COMPONENT_V1" / "fixture_写入.raw"
source = api.open(path, 0x80020080, share=1)
before = api.identity(source, path)
values, issues = {}, []


def duplicate():
    try:
        values["duplicate"] = api.duplicate_local(source, 0x120089, inherit=True)
    except BaseException as error:
        issues.append("duplicate:" + type(error).__name__ + ":" + str(error))


def close_source():
    close_started.set()
    try:
        source.close()
    except BaseException as error:
        issues.append("close:" + type(error).__name__ + ":" + str(error))
    finally:
        close_finished.set()


duplicate_thread = threading.Thread(target=duplicate)
close_thread = threading.Thread(target=close_source)
duplicate_thread.start()
assert entered.wait(5)
close_thread.start()
assert close_started.wait(5)
blocked_at_lock = False
deadline = time.monotonic() + 3
while time.monotonic() < deadline:
    frame = sys._current_frames().get(close_thread.ident)
    while frame is not None:
        if (frame.f_code is OwnedHandle.close.__code__ and
                frame.f_lineno == OwnedHandle.close.__code__.co_firstlineno + 1):
            blocked_at_lock = True
            break
        frame = frame.f_back
    if blocked_at_lock:
        break
    time.sleep(0.005)
assert blocked_at_lock and not close_finished.is_set() and not source.closed
release.set()
duplicate_thread.join(timeout=10)
close_thread.join(timeout=10)
assert not duplicate_thread.is_alive() and not close_thread.is_alive() and not issues
assert source.closed and GateBackend.duplicate_calls == 1
duplicate_handle = values["duplicate"]
after = api.identity(duplicate_handle, path)
assert before == after
duplicate_handle.close()
assert budget.live_handles == 0 and not api.owned and not budget.retained
assert "ctypes" not in sys.modules
result = {"state": "PASS_SCOPED_COMPONENT", "close_observed_waiting_at_budget_lock": blocked_at_lock,
          "source_open_until_duplicate_released": True, "duplicate_native_calls": GateBackend.duplicate_calls,
          "same_file_identity": before["identity"], "duplicate_closed": duplicate_handle.closed,
          "handles_after": budget.live_handles, "peak_handles": budget.peak_handles,
          "calls_charged": budget.calls, "read_requested": budget.read,
          "ctypes_loaded": False, "formal_native_starts": 0,
          "scope_limit": "one local duplicate and SDK-managed close; external raw closes and other operations remain outside this check"}
print(json.dumps(result), flush=True)
