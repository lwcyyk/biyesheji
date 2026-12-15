"""Exercise actual V4 read functions using bounded synthetic streams."""
import ast
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

here = Path(__file__).resolve().parent
prior = here.parent / "R56_DIRECT_COMPONENT_SCOPE_V3"
build = json.loads((here / "build_actual.json").read_text(encoding="utf-8"))
old_build = json.loads((prior / "build_actual.json").read_text(encoding="utf-8"))
modules, comparison = {}, {}
for name, ref in build["sources"].items():
    raw = (here / name).read_bytes()
    assert len(raw) == ref["bytes"] and hashlib.sha256(raw).hexdigest() == ref["sha256"]
    old = (prior / name).read_bytes()
    assert hashlib.sha256(old).hexdigest() == ref["input_sha256"]
    before_tree, after_tree = ast.parse(old), ast.parse(raw)
    before = {x.name: ast.dump(x, include_attributes=False) for x in before_tree.body if isinstance(x, (ast.FunctionDef, ast.ClassDef))}
    after = {x.name: ast.dump(x, include_attributes=False) for x in after_tree.body if isinstance(x, (ast.FunctionDef, ast.ClassDef))}
    expected = {"targeted_validator.py": {"read_bytes"}, "trusted_h.py": {"bounded_read"}, "root_provider.py": set()}[name]
    assert set(before) == set(after) and {k for k in before if before[k] != after[k]} == expected
    module = types.ModuleType("_r56_read_v4_" + Path(name).stem)
    module.__file__ = str(here / name)
    sys.modules[module.__name__] = module
    exec(compile(raw, module.__file__, "exec"), module.__dict__)
    try:
        module.main([])
        raise AssertionError("unbound entry accepted")
    except RuntimeError as error:
        assert str(error) == "DIRECT_COMPONENTS_UNQUALIFIED"
    modules[name] = module
    comparison[name] = {"changed_functions": sorted(expected), "unbound_entry": "REFUSED", "sha256": ref["sha256"]}
assert modules["trusted_h.py"].VALIDATOR_SHA == build["sources"]["targeted_validator.py"]["sha256"]
assert not Path(build["sources"]["root_provider.py"]["future_path"]).parent.exists()

class Budget:
    def __init__(self, available):
        self.used = {"read_bytes": 0, "io": 0}
        self.limits = {"read_bytes": available, "io": 10000}
    def take(self, key, amount=1):
        self.used[key] += amount
        assert self.used[key] <= self.limits[key]
    def io_admit(self, operation):
        pass

class Stream:
    def __init__(self, mode, counter, budget):
        self.mode, self.counter, self.budget = mode, counter, budget
        self.requests, self.closed = [], False
    def read(self, requested):
        self.requests.append(requested)
        assert self.counter() >= requested
        if self.budget is not None:
            assert self.budget.used["read_bytes"] >= requested
        if self.mode == "failure":
            raise OSError("SYNTHETIC_READ_FAILURE")
        return (b"123456" if self.mode == "short" else b"1234567")[:requested]
    def close(self):
        self.closed = True

class FakePath:
    def __init__(self, stream):
        self.stream, self.opens = stream, 0
    def stat(self):
        return types.SimpleNamespace(st_mode=stat.S_IFREG, st_size=7, st_dev=1, st_ino=2, st_mtime_ns=3)
    def open(self, *args, **kwargs):
        self.opens += 1
        return self.stream

results = []
for name, module in modules.items():
    if name == "root_provider.py":
        continue
    for case, initial, mode, active, requested, outcome in (
        ("complete", 0, "full", False, 8, "OK"),
        ("failure", 0, "failure", False, 8, "SYNTHETIC_READ_FAILURE"),
        ("short", 0, "short", False, 8, "SHORT"),
        ("boundary", 33554425, "full", False, 7, "OK"),
        ("over_ceiling", 33554426, "full", False, None, "CEILING"),
        ("active_budget", 0, "full", True, 8, "OK"),
        ("active_failure", 0, "failure", True, 8, "SYNTHETIC_READ_FAILURE"),
    ):
        budget = Budget(100) if active and name == "trusted_h.py" else None
        module.stat = stat
        module.io_call = lambda operation, action, *args, **kwargs: action(*args, **kwargs)
        if name == "trusted_h.py":
            module.IO_STATE = {"calls": 0, "read_bytes": initial, "budget": budget}
            counter = lambda: module.IO_STATE["read_bytes"]
        else:
            module.PRE_IO = {"calls": 0, "read_bytes": initial}
            module.ACTIVE_BUDGET = Budget(100) if active else None
            counter = lambda: module.PRE_IO["read_bytes"]
        stream = Stream(mode, counter, budget)
        path = FakePath(stream)
        if name == "trusted_h.py":
            module.safe_path = lambda *args, **kwargs: path
            call = lambda: module.bounded_read("fixture", maximum=7)
        else:
            module.checked_path = lambda *args, **kwargs: path
            call = lambda: module.read_bytes("fixture", maximum=7)
        try:
            raw = call()
            assert outcome == "OK" and raw == b"1234567"
            observed = "OK"
        except Exception as error:
            observed = str(error)
            if outcome == "SHORT":
                assert observed in ("SOURCE_IDENTITY_UNKNOWN", "INPUT_CHANGED_OR_OVERSIZE")
            elif outcome == "CEILING":
                assert observed in ("MAX_READ_BYTES_EXCEEDED", "INPUT_READ_GUARD")
            else:
                assert observed == outcome
        assert stream.requests == ([] if requested is None else [requested])
        assert counter() == initial + (requested or 0)
        assert path.opens == (0 if requested is None else 1)
        assert stream.closed == (requested is not None)
        if budget is not None:
            assert budget.used["read_bytes"] == requested
        results.append({"source": name, "case": case, "request": requested, "initial": initial,
                        "charged": counter() - initial, "result": observed,
                        "opened": path.opens, "closed": stream.closed, "active_host_budget": budget is not None})
record = {"schema": "r56-read-request-accounting-audit/1", "state": "PASS_SCOPED_CONTROLS",
          "source_comparison": comparison, "controls": results, "h_leaf_sha_matches": True,
          "formal_native_starts": 0,
          "scope_limit": "synthetic read streams; no real protected sources, cross-role limit or implicit IO proof"}
with (here / "audit_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(record, fp, ensure_ascii=False, indent=2)
    fp.write("\n")
print(json.dumps({"state": record["state"], "controls": len(results)}))
