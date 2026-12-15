"""Check whether V8 source accepts an out-of-range synthetic handle value."""
import hashlib
import json
from pathlib import Path
import sys
import types

here = Path(__file__).resolve().parent
build = json.loads((here / "build_actual.json").read_text(encoding="utf-8"))
raw = (here / "root_provider.py").read_bytes()
assert hashlib.sha256(raw).hexdigest() == build["sources"]["root_provider.py"]["sha256"]
root = types.ModuleType("_r56_v8_handle_range_counterexample")
root.__file__ = str(here / "root_provider.py")
sys.modules[root.__name__] = root
exec(compile(raw, root.__file__, "exec"), root.__dict__)
p = root.Protection.__new__(root.Protection)
p.pins, p.pending_export_adoptions = [], []
p.ledger = types.SimpleNamespace(pending_remote=1)
p.api = object()
p.sdk = types.SimpleNamespace(OwnedHandle=lambda api, value, name: types.SimpleNamespace(value=value, closed=False))
p.protected = lambda handle, path, directory: {"identity": "a" * 48}
value = 1 << 80
row = {"path": "fixture", "ROOT_identity": {"pid": 1}, "handle": value, "identity": "a" * 48}
p.adopt_exports([row], {"pid": 1}, ("fixture",))
assert p.pending_export_adoptions == [{"state": "ADOPTED", "handle": value}]
record = {"schema": "r56-v8-remote-handle-range-counterexample/1", "state": "SYNTHETIC_COUNTEREXAMPLE_CONFIRMED",
          "handle_value": str(value), "bits": value.bit_length(), "actual_control_flow": "ACCEPTED_WITH_FAKE_OWNED_HANDLE",
          "formal_native_starts": 0,
          "scope_limit": "fake SDK and identity; no actual Windows handle of this value or protected receipt"}
with (here / "handle_range_counterexample_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(record, fp, indent=2)
    fp.write("\n")
print(json.dumps({"state": record["state"], "bits": record["bits"]}))
