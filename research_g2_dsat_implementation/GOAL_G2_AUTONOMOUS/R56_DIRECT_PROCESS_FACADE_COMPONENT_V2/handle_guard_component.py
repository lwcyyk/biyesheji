"""Check token-handle admission and retained accounting with real R56 Bridge."""
import hashlib
import json
from pathlib import Path
import sys
import threading
import types

HERE = Path(__file__).resolve().parent
GOAL = HERE.parent
ABI = GOAL / "R56_ABI_CREATEFILE_SDDL_COMPONENT_V1" / "build" / "g2_platform_abi.cp312-win_amd64.pyd"
PARSER = GOAL / "R56_DESCRIPTOR_PARSE_COMPONENT_V1" / "r56_descriptor.py"
ROOT = GOAL / "R56_DIRECT_ROOT_COMPONENT_V2" / "root_provider_direct_candidate.py"
expected = {ABI: "d104522ffdd262ef27bbeb5fdf5d2374ae1ebe5e836256c80862cf9c23ec8ef0",
            PARSER: "95290cdefe2b8e1c0afb63248829ff27e69fc0767b119f9e7e8d77ce9a375aa9",
            ROOT: "4c7fdc7634ea95c2f9b95f4ab61ab6ce6953ad2237ea0e63748e7eb445662067"}
for path, digest in expected.items():
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
sys.path[:0] = [str(HERE), str(ABI.parent), str(PARSER.parent)]
import g2_platform_abi as abi
from process_facade import ProcessFacade

root = types.ModuleType("_r56_token_guard_bridge")
root.__file__ = str(ROOT)
sys.modules[root.__name__] = root
exec(compile(ROOT.read_bytes(), str(ROOT), "exec"), root.__dict__)
root.threading = threading


class Budget:
    def __init__(self):
        self.used = {"io": 0, "win32": 0, "read_bytes": 0}

    def io_admit(self, _):
        pass

    def take(self, name, amount=1):
        self.used[name] = self.used.get(name, 0) + amount


class Native:
    handles = ()


ledger = root.Bridge(Budget(), {"calls": 0, "read_bytes": 0}, Native(), {"handles": 1})
ledger.hold()  # Synthetic existing slot; no Windows object is opened here.
try:
    with ledger._lock:
        ledger.admit_native(1)
    raise AssertionError("full handle budget admitted")
except RuntimeError as error:
    assert str(error) == "ROOT_JOINT_NATIVE_SLOTS"
assert ledger.live_handles == 1

# The normal guard is intentionally bypassed only inside this fixture to test
# how a returned token is retained if handle-accounting admission fails.
facade = ProcessFacade(abi, ledger)
try:
    facade.token((1 << 64) - 1)
    raise AssertionError("token hold unexpectedly admitted")
except RuntimeError as error:
    assert str(error) == "JOINT_OWNED_HANDLES"
record = next(row for row in facade.pending if row["opcode"] == 28)
holder = record["holder"]
assert record["state"] == "HOLD_UNKNOWN" and ledger.live_handles == 2
assert len(ledger.retained) == 1 and ledger.retained[0] is holder
saved = record["frame"].snapshot()
assert saved["stage"] == 2 and saved["effect"] == 2 and saved["handle0"] == holder.value
# One fixture-only disposition using the retained original handle.
frame = abi.Frame()
abi.invoke(frame, 19, (holder.value,))
closed = frame.snapshot()
assert closed["stage"] == 2 and closed["raw_return"] == 1
frame.ack()
holder.closed = True
ledger.released()
record["frame"].ack()
ledger.released()  # Release the synthetic pre-existing slot.
assert ledger.live_handles == 0 and ledger.retained[0].closed
result = {"schema": "r56-token-handle-guard-component/1", "state": "PASS_SCOPED_COMPONENT",
          "preadmission_rejected_before_dispatch": True, "bypass_only_for_test": True,
          "returned_handle_record": record["state"], "peak_handles": ledger.peak_handles,
          "retained_count": len(ledger.retained), "retained_holder_closed": holder.closed,
          "fixture_live_after_disposition": ledger.live_handles,
          "original_outcome": "UNKNOWN", "close_retried": False,
          "formal_native_starts": 0,
          "scope_limit": "same-process ordinary token; real root Bridge with synthetic limit and manual fixture disposition"}
with (HERE / "handle_guard_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps(result))
