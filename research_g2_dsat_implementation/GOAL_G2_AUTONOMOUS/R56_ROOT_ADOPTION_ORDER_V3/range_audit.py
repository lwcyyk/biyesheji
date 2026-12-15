"""Test V9 handle bounds and receipt-size conditions with synthetic handles."""
import hashlib
import json
from pathlib import Path
import sys
import types

here = Path(__file__).resolve().parent
build = json.loads((here / "build_actual.json").read_text(encoding="utf-8"))
raw = (here / "root_provider.py").read_bytes()
assert hashlib.sha256(raw).hexdigest() == build["sources"]["root_provider.py"]["sha256"]
root = types.ModuleType("_r56_v9_handle_range")
root.__file__ = str(here / "root_provider.py")
sys.modules[root.__name__] = root
exec(compile(raw, root.__file__, "exec"), root.__dict__)

rows = []
for value, valid in ((1, True), ((1 << 64) - 2, True), (0, False), (-1, False),
                     ((1 << 64) - 1, False), (1 << 64, False), (1 << 80, False),
                     (True, False), (1.0, False), ("1", False)):
    p = root.Protection.__new__(root.Protection)
    p.pins, p.pending_export_adoptions = [], []
    p.ledger = types.SimpleNamespace(pending_remote=1)
    p.api = object()
    p.sdk = types.SimpleNamespace(OwnedHandle=lambda api, number, name: types.SimpleNamespace(value=number, closed=False))
    p.protected = lambda handle, path, directory: {"identity": "a" * 48}
    record = {"path": "fixture", "ROOT_identity": {"pid": 1}, "handle": value, "identity": "a" * 48}
    try:
        p.adopt_exports([record], {"pid": 1}, ("fixture",))
    except RuntimeError as error:
        assert not valid and str(error) == "ROOT_EXPORTED_PIN_IDENTITY"
        assert p.ledger.pending_remote == 1 and not p.pending_export_adoptions and not p.pins
        result = "REFUSED_BEFORE_ADOPTION"
    else:
        assert valid and p.ledger.pending_remote == 0 and p.pending_export_adoptions == [{"state": "ADOPTED", "handle": value}]
        result = "ADOPTED_BY_FAKE"
    rows.append({"value": str(value), "type": type(value).__name__, "state": result})

record = {"handle": (1 << 64) - 2, "state": "ADOPTION_DISPATCHING"}
sample = json.dumps({"remote_adoption_states": [record] * 4}, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
assert len(sample.encode()) - 1 == 279
result = {"schema": "r56-v9-remote-handle-range-audit/1", "state": "PASS_SCOPED_CONTROLS", "rows": rows,
          "conditional_four_row_added_json_bytes": 279,
          "size_conditions": "existing object nonempty, at most four recorded states, each handle within allowed unsigned 64-bit domain",
          "formal_native_starts": 0, "scope_limit": "fake SDK/identity; actual Windows handles and full receipt capacity require separate evidence"}
with (here / "range_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, ensure_ascii=False, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "cases": len(rows), "conditional_json": 279}))
