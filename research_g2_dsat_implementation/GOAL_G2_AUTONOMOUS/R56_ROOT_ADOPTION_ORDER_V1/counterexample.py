"""Exercise V7 read order and interrupted remote-handle adoption in memory."""
import hashlib
import json
from pathlib import Path
import sys
import types

here = Path(__file__).resolve().parent
source = here.parent / "R56_LW_READ_EVIDENCE_V3"
build = json.loads((source / "build_actual.json").read_text(encoding="utf-8"))
raw = (source / "root_provider.py").read_bytes()
assert hashlib.sha256(raw).hexdigest() == build["sources"]["root_provider.py"]["sha256"]
root = types.ModuleType("_r56_adoption_counterexample")
root.__file__ = str(source / "root_provider.py")
sys.modules[root.__name__] = root
exec(compile(raw, root.__file__, "exec"), root.__dict__)
root.Path, root.json = Path, json
events = []

fixtures = {
    "CONTROL_FLOW_WITNESS.json": {"infrastructure_failure": None, "variants": [{"variant_id": "fixture"}]},
    "LOCAL_RESULTS.json": {"passed": True, "variants": [{"variant_id": "fixture"}]},
    "H_RECEIPT.json": {"state": {"execution": "LOCAL_EXPECTATIONS_OBSERVED", "CLEANUP_CONFIRMED": True,
                                  "streams_complete": True, "launcher_source_read_requests_before_final_report": 10,
                                  "worker_source_read_requests_before_summary": 20},
                       "cleanup_errors": [], "stream_eof": {"a": True, "b": True}},
    "CLEANUP_STATUS.json": {"confirmed": True, "streams_complete": True, "stream_eof": {"a": True, "b": True},
                            "worker_source_read_requests_before_summary": 20},
    "H_STDOUT.raw": {"schema": "r56-successor-final-counters/1", "role": "L", "protection_close_confirmed": True,
                     "direct_local_resolution": {"local": "RELEASED", "remote": "NONE", "remote_count": 0},
                     "exported_directory_pins": [], "source_read_requests_before_final_report": 10},
    "stdout.raw": {"scope": "R52-14x20", "completed": 20, "passed": True,
                   "source_read_requests_before_summary": 20},
}

class API:
    def file_bytes(self, path, maximum):
        name = Path(path).name
        events.append("READ:" + name)
        return {}, json.dumps(fixtures[name]).encode()

class FakeProtection:
    api = API()
    def adopt_exports(self, rows, identity, allowed):
        events.append("ADOPT_SCOPE_CHECK")
        return root.Protection.adopt_exports(self, rows, identity, allowed)

h = types.SimpleNamespace(INNER_OUTPUT=r"D:\fixture\inner", HOST_OUTPUT=r"D:\fixture\host",
                          EXPECTED_VARIANTS=("fixture",))
try:
    root.independent_artifacts(h, FakeProtection(), {"pid": 1})
    raise AssertionError("invalid export scope accepted")
except RuntimeError as error:
    assert str(error) == "ROOT_EXPORTED_PIN_SCOPE"
assert events[-1] == "ADOPT_SCOPE_CHECK"
assert events[:2] == ["READ:CONTROL_FLOW_WITNESS.json", "READ:LOCAL_RESULTS.json"]
assert "READ:CLEANUP_STATUS.json" in events and "READ:stdout.raw" in events

protection = root.Protection.__new__(root.Protection)
protection.pins = []
protection.ordinary = types.SimpleNamespace(closed=True)
protection.ledger = types.SimpleNamespace(pending_remote=1, live_handles=0, retained=[], cleanup=False)
protection.pending_creations = []
protection.exports = []
protection._direct_files = types.SimpleNamespace(check_file_states=lambda _: None)
protection.api = types.SimpleNamespace(local_resolution=lambda _: {"local": "RELEASED", "remote": "NONE", "remote_count": 0})
def interrupted(*args, **kwargs):
    raise MemoryError("SYNTHETIC_BEFORE_REGISTRATION")
protection.sdk = types.SimpleNamespace(OwnedHandle=interrupted)
row = {"path": "fixture", "ROOT_identity": {"pid": 1}, "handle": 101, "identity": "a" * 48}
try:
    protection.adopt_exports([row], {"pid": 1}, ("fixture",))
    raise AssertionError("fault was not raised")
except MemoryError as error:
    assert str(error) == "SYNTHETIC_BEFORE_REGISTRATION"
assert protection.ledger.pending_remote == 0 and not protection.pins
protection.close()
assert protection.direct_local_resolution["local"] == "RELEASED"
record = {"schema": "r56-root-adoption-counterexample/1", "state": "SYNTHETIC_CONTROL_FLOW_COUNTEREXAMPLES",
          "read_order_events": events, "read_order_error": "ROOT_EXPORTED_PIN_SCOPE",
          "interrupted_adoption": {"exception": "SYNTHETIC_BEFORE_REGISTRATION", "pending_remote_after": 0,
                                   "registered_pins": 0, "close_returned": True,
                                   "underlying_remote_handle": "SYMBOLIC_UNCONFIRMED"},
          "formal_native_starts": 0,
          "scope_limit": "actual V7 Python functions with in-memory fakes; no protected files, real remote handle or formal role"}
with (here / "counterexample_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(record, fp, indent=2)
    fp.write("\n")
print(json.dumps({"state": record["state"], "read_events": len(events), "close_returned": True}))
