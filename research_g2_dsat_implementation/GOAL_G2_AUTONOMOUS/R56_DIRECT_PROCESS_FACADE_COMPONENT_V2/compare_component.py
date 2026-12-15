"""Compare direct metadata against the frozen SDK on one process handle."""
import hashlib
import json
import os
from pathlib import Path
import sys
import threading
import types

HERE = Path(__file__).resolve().parent
GOAL = HERE.parent
SDK = Path(r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py")
ABI = GOAL / "R56_ABI_CREATEFILE_SDDL_COMPONENT_V1" / "build" / "g2_platform_abi.cp312-win_amd64.pyd"
PARSER = GOAL / "R56_DESCRIPTOR_PARSE_COMPONENT_V1" / "r56_descriptor.py"
expected = {SDK: "1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d",
            ABI: "d104522ffdd262ef27bbeb5fdf5d2374ae1ebe5e836256c80862cf9c23ec8ef0",
            PARSER: "95290cdefe2b8e1c0afb63248829ff27e69fc0767b119f9e7e8d77ce9a375aa9"}
for path, digest in expected.items():
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
sys.path[:0] = [str(HERE), str(ABI.parent), str(PARSER.parent)]
import g2_platform_abi as abi
from process_facade import ProcessFacade, DirectProcessError

sdk = types.ModuleType("_r56_process_compare_sdk")
sdk.__file__ = str(SDK)
sys.modules[sdk.__name__] = sdk
exec(compile(SDK.read_bytes(), str(SDK), "exec"), sdk.__dict__)


class Budget:
    def __init__(self):
        self.events, self.live_handles, self.peak_handles, self.retained = [], 0, 0, []
        self._lock = threading.RLock()

    def charge(self, operation, **kwargs):
        self.events.append({"operation": operation, **kwargs})

    def hold(self):
        self.live_handles += 1
        self.peak_handles = max(self.peak_handles, self.live_handles)

    def released(self):
        self.live_handles -= 1


sdk_budget, direct_budget = Budget(), Budget()
api = sdk.Win32(sdk_budget)
raw = api.OpenProcess(0x1000, False, os.getpid())
assert raw not in (None, 0, (1 << 64) - 1)
process = sdk.OwnedHandle(api, raw, "comparison_process")
direct = ProcessFacade(abi, direct_budget)
try:
    sdk_fingerprint = api.fingerprint(process, expected_pid=os.getpid())
    direct_fingerprint = direct.fingerprint(process.value, expected_pid=os.getpid())
    assert direct_fingerprint == sdk_fingerprint
    sdk_token = api.token(process)
    direct_token = direct.token(process.value)
    assert direct_token == sdk_token
    assert direct_token["type"] == 1
    assert all(row["state"] in ("CLOSED", "ACKNOWLEDGED") for row in direct.pending)
    for raw_sid, used, nullable in ((bytearray(8), 8, False),
                                    (bytearray((1).to_bytes(8, "little") + bytes(16)), 24, False)):
        try:
            direct._sid_at_returned_pointer(raw_sid, used, nullable=nullable)
            raise AssertionError("invalid token SID pointer accepted")
        except DirectProcessError:
            pass
finally:
    process.close()
assert sdk_budget.live_handles == 0 and not sdk_budget.retained
assert direct_budget.live_handles == 0 and direct_budget.peak_handles == 1 and not direct_budget.retained
result = {"schema": "r56-direct-process-facade-comparison/1", "state": "PASS_SCOPED_COMPONENT",
          "source_sha256": hashlib.sha256((HERE / "process_facade.py").read_bytes()).hexdigest(),
          "same_process_handle": True, "fingerprint": direct_fingerprint, "token": direct_token,
          "sdk_and_direct_fingerprint_equal": True, "sdk_and_direct_token_equal": True,
          "invalid_sid_pointer_controls": 2, "sdk_events": sdk_budget.events,
          "direct_events": direct_budget.events,
          "direct_pending_states": [row["state"] for row in direct.pending],
          "source_process_handle_closed": process.closed, "formal_native_starts": 0,
          "scope_limit": "one ordinary process; oracle imports ctypes; elevated and AppContainer cases remain unproved"}
with (HERE / "compare_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, ensure_ascii=True, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "fingerprint_equal": True, "token_equal": True,
                  "direct_pending_states": result["direct_pending_states"]}))
