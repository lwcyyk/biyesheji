"""Test V8 adoption ordering and interrupted bookkeeping with in-memory fakes."""
import ast
import hashlib
import json
from pathlib import Path
import sys
import types

here = Path(__file__).resolve().parent
prior = here.parent / "R56_ROOT_ADOPTION_ORDER_V2"
build = json.loads((here / "build_actual.json").read_text(encoding="utf-8"))
for name in ("root_provider.py", "trusted_h.py", "targeted_validator.py", "direct_loader.py"):
    raw = (here / name).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == build["sources"][name]["sha256"]
    before, after = ast.parse((prior / name).read_bytes()), ast.parse(raw)
    def functions(tree):
        return {n.name: ast.dump(n, include_attributes=False) for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    a, b = functions(before), functions(after)
    expected = {"root_provider.py": {"Protection"},
                "trusted_h.py": set(), "targeted_validator.py": set(), "direct_loader.py": set()}[name]
    assert set(a) == set(b) and {k for k in a if a[k] != b[k]} == expected

raw = (here / "root_provider.py").read_bytes()
tree = ast.parse(raw)
main = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "main")
paths = []
for trial in (n for n in main.body if isinstance(n, ast.Try)):
    calls = [(i, x) for i, statement in enumerate(trial.body) for x in ast.walk(statement)
             if isinstance(x, ast.Call)]
    adoptions = [i for i, x in calls if isinstance(x.func, ast.Attribute) and x.func.attr == "adopt_exports"]
    reads = [i for i, x in calls if isinstance(x.func, ast.Name) and x.func.id == "independent_artifacts"]
    if adoptions and reads:
        paths.append((adoptions, reads))
assert len(paths) == 1 and len(paths[0][0]) == len(paths[0][1]) == 1 and paths[0][0][0] < paths[0][1][0]
root = types.ModuleType("_r56_v8_adoption_audit")
root.__file__ = str(here / "root_provider.py")
sys.modules[root.__name__] = root
exec(compile(raw, root.__file__, "exec"), root.__dict__)
root.Path, root.json = Path, json
h = types.SimpleNamespace(INNER_OUTPUT=r"D:\fixture\inner", HOST_OUTPUT=r"D:\fixture\host",
                          EXPECTED_VARIANTS=("fixture",))
identity = {"pid": 1}

def final_record(rows):
    return {"schema": "r56-successor-final-counters/1", "role": "L", "protection_close_confirmed": True,
            "direct_local_resolution": {"local": "RELEASED", "remote": "ROOT_CONFIRMATION_PENDING" if rows else "NONE",
                                        "remote_count": len(rows)}, "exported_directory_pins": rows,
            "source_read_requests_before_final_report": 10}

events = []
class ReadAPI:
    def __init__(self, final):
        self.final = final
    def file_bytes(self, path, maximum):
        name = Path(path).name
        events.append("READ:" + name)
        if name == "H_STDOUT.raw":
            return {}, json.dumps(self.final).encode()
        raise RuntimeError("FIXTURE_AFTER_ADOPTION")

class CheckProtection:
    def __init__(self, final, valid):
        self.api, self.valid = ReadAPI(final), valid
    def adopt_exports(self, rows, target, allowed):
        events.append("ADOPT_SCOPE_CHECK")
        if not self.valid:
            return root.Protection.adopt_exports(self, rows, target, allowed)
        assert len(rows) == len(allowed) == 2
        events.append("ADOPTED_BY_FAKE")

try:
    root.independent_artifacts(h, CheckProtection(final_record([]), False), identity)
    raise AssertionError("invalid scope accepted")
except RuntimeError as error:
    assert str(error) == "ROOT_EXPORTED_PIN_SCOPE"
assert events == ["READ:H_STDOUT.raw", "ADOPT_SCOPE_CHECK"]
invalid_events = list(events)
events.clear()
two = [{"path": "p1"}, {"path": "p2"}]
try:
    root.independent_artifacts(h, CheckProtection(final_record(two), True), identity)
    raise AssertionError("fixture should stop at first post-adoption read")
except RuntimeError as error:
    assert str(error) == "FIXTURE_AFTER_ADOPTION"
assert events == ["READ:H_STDOUT.raw", "ADOPT_SCOPE_CHECK", "ADOPTED_BY_FAKE", "READ:CONTROL_FLOW_WITNESS.json"]
valid_events = list(events)

class Handle:
    def __init__(self, ledger, value):
        self.ledger, self.value, self.closed = ledger, value, False
        ledger.live_handles += 1
    def close(self, tail=False):
        assert not self.closed
        self.closed = True
        self.ledger.live_handles -= 1

class AppendFailure(list):
    def append(self, value):
        raise MemoryError("SYNTHETIC_PIN_LIST_FAILURE")

def make(mode):
    p = root.Protection.__new__(root.Protection)
    p.pins = AppendFailure() if mode == "pin_append_fault" else []
    p.ordinary = types.SimpleNamespace(closed=True)
    p.ledger = types.SimpleNamespace(pending_remote=1, live_handles=0, retained=[], cleanup=False)
    p.pending_creations, p.pending_export_adoptions, p.exports = [], [], []
    p._direct_files = types.SimpleNamespace(check_file_states=lambda _: None)
    p.api = types.SimpleNamespace(local_resolution=lambda _: {"local": "RELEASED", "remote": "NONE", "remote_count": 0})
    def adopt(api, value, name):
        if mode == "before_registration_fault":
            raise MemoryError("SYNTHETIC_BEFORE_REGISTRATION")
        return Handle(p.ledger, value)
    p.sdk = types.SimpleNamespace(OwnedHandle=adopt)
    p.protected = lambda handle, path, directory: {"identity": ("b" if mode == "identity_fault" else "a") * 48}
    return p

row = {"path": "fixture", "ROOT_identity": identity, "handle": 101, "identity": "a" * 48}
cases = []
for mode in ("success", "before_registration_fault", "pin_append_fault", "identity_fault", "invalid_scope"):
    p = make(mode)
    try:
        p.adopt_exports([] if mode == "invalid_scope" else [row], identity, ("fixture",))
        assert mode == "success"
        adoption = "RETURNED"
    except (MemoryError, RuntimeError) as error:
        if mode == "success":
            raise
        adoption = type(error).__name__ + ":" + str(error)
    before_close = {"pending_remote": p.ledger.pending_remote, "live_handles": p.ledger.live_handles,
                    "states": [r["state"] for r in p.pending_export_adoptions]}
    try:
        p.close()
    except RuntimeError as error:
        assert mode != "success" and str(error) == "R56_PROTECTION_CLOSE_UNKNOWN"
        close = "UNKNOWN_REFUSED"
    else:
        assert mode == "success" and p.ledger.live_handles == 0
        close = "CLOSED"
    if mode == "success":
        assert before_close == {"pending_remote": 0, "live_handles": 1, "states": ["ADOPTED"]}
    elif mode == "invalid_scope":
        assert before_close["pending_remote"] == 1 and not before_close["states"]
    else:
        assert before_close["states"] == ["ADOPTION_DISPATCHING"]
    cases.append({"case": mode, "adoption": adoption, "before_close": before_close, "close": close})

loader = ast.parse((here / "direct_loader.py").read_bytes())
gate = next(n.value for n in loader.body if isinstance(n, ast.Assign)
            and any(isinstance(t, ast.Name) and t.id == "_QUALIFIED_LOADER_READY" for t in n.targets))
assert isinstance(gate, ast.Constant) and gate.value is False
record = {"schema": "r56-root-adoption-order-audit/1", "state": "PASS_SCOPED_CONTROLS",
          "invalid_order": invalid_events, "fake_success_order": valid_events, "adoption_cases": cases,
          "main_host_adoption_precedes_independent_read": True,
          "loader_default_closed": True, "formal_native_starts": 0,
          "scope_limit": "actual candidate Python control flow with fake objects; no real directory adoption, external authority or complete budgets"}
with (here / "audit_v2_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(record, fp, ensure_ascii=False, indent=2)
    fp.write("\n")
print(json.dumps({"state": record["state"], "adoption_cases": len(cases)}))
