"""Exercise root-budget admission around an actual ordinary file read."""
import ast
import builtins
import copy
import hashlib
import json
import os
import tempfile
import types
from pathlib import Path

here = Path(__file__).resolve().parent
old_dir = here.parent / "R56_BOUNDED_INITIAL_READ_CANDIDATE_V1"
old, new = (old_dir / "root_provider.py").read_bytes(), (here / "root_provider.py").read_bytes()
assert hashlib.sha256(old).hexdigest() == "f65f53027045dad5bc13dd7e60766315dee10b14413573f8c77debe254fbf368"
assert hashlib.sha256(new).hexdigest() == "9844feabb5b36698d974e91101f1ae6f24a0694903575627ecc53b90490f7ea5"
old_tree, new_tree = ast.parse(old), ast.parse(new)
assert all((old_dir / name).read_bytes() == (here / name).read_bytes()
           for name in ("trusted_h.py", "targeted_validator.py"))


def need(value, code):
    if not value:
        raise RuntimeError(code)


def make_reader(tree, budget, counter, sites):
    main = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "main")
    reader = copy.deepcopy(next(n for n in main.body if isinstance(n, ast.FunctionDef) and n.name == "initial_read"))
    class Wrapped:
        def __init__(self, path, mode, buffering):
            sites.append("open")
            self.stream = builtins.open(path, mode, buffering=buffering)
        def __enter__(self):
            return self
        def __exit__(self, kind, value, traceback):
            sites.append("close")
            self.stream.close()
        def fileno(self):
            return self.stream.fileno()
        def read(self, size):
            sites.append("read")
            return self.stream.read(size)
    env = {"need": need, "counter": counter, "bootstrap_events": [], "bootstrap_budget": budget,
           "os": os, "open": Wrapped}
    exec(compile(ast.Module(body=[reader], type_ignores=[]), "<extracted reader>", "exec"), env)
    return env["initial_read"], env


def make_budget(tree, io_limit, read_limit):
    node = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "RootBudget")
    env = {"need": need}
    exec(compile(ast.Module(body=[copy.deepcopy(node)], type_ignores=[]), "<root budget>", "exec"), env)
    limits = {k: 10000 for k in ("io", "read_bytes", "win32", "clocks", "control", "payload", "directories", "pipe_hint")}
    limits.update(io=io_limit, read_bytes=read_limit)
    budget = env["RootBudget"](limits, 0)
    budget.take("io", 11)
    budget.take("read_bytes", 121)
    return budget


fd, path = tempfile.mkstemp(prefix="sdk-budget-fixture-", suffix=".bin", dir=here)
path = Path(path)
assert path.resolve().parent == here
try:
    with os.fdopen(fd, "wb") as f:
        assert f.write(b"x" * 64) == 64
    rows = []
    for label, tree, io_limit, read_limit in (
            ("old_io_exhausted", old_tree, 11, 500),
            ("new_io_exhausted", new_tree, 11, 500),
            ("old_read_exhausted", old_tree, 100, 185),
            ("new_read_exhausted", new_tree, 100, 185),
            ("new_exact_budget", new_tree, 15, 186)):
        budget, counter, sites = make_budget(tree, io_limit, read_limit), {"calls": 11, "read_bytes": 121}, []
        reader, env = make_reader(tree, budget, counter, sites)
        try:
            value = reader(path, 64)
            error = None
        except RuntimeError as e:
            value, error = None, str(e)
        row = {"label": label, "sites": sites, "error": error,
               "read_length": len(value) if value is not None else None,
               "counter": dict(counter), "budget_io": budget.used["io"],
               "budget_read_bytes": budget.used["read_bytes"], "events": env["bootstrap_events"]}
        rows.append(row)
    by = {row["label"]: row for row in rows}
    for label in ("old_io_exhausted", "old_read_exhausted"):
        assert by[label]["read_length"] == 64 and "read" in by[label]["sites"]
    assert by["new_io_exhausted"]["error"] == "ROOT_BUDGET" and by["new_io_exhausted"]["sites"] == []
    assert by["new_read_exhausted"]["error"] == "ROOT_BUDGET" and by["new_read_exhausted"]["sites"] == ["open", "close"]
    exact = by["new_exact_budget"]
    assert exact["error"] is None and exact["read_length"] == 64 and exact["sites"] == ["open", "read", "close"]
    assert exact["counter"] == {"calls": 15, "read_bytes": 186}
    assert exact["budget_io"] == 15 and exact["budget_read_bytes"] == 186
    assert exact["counter"]["calls"] - exact["budget_io"] == 0
    assert exact["counter"]["read_bytes"] - exact["budget_read_bytes"] == 0
finally:
    path.unlink()

# Reuse the previous ten local fixtures with the new reader before RootBudget
# exists; the surrounding main's additional assignments are checked by diff.
legacy = (old_dir / "verify_initial_read.py").read_text(encoding="utf-8")
replacements = [
    ("R56_CREATION_SLOT_CANDIDATE_V4", "R56_BOUNDED_INITIAL_READ_CANDIDATE_V1"),
    ("9aae429be26a788ce8c59fd147ab5721a825846c85b348db1b0882151c836d5c", "f65f53027045dad5bc13dd7e60766315dee10b14413573f8c77debe254fbf368"),
    ("f65f53027045dad5bc13dd7e60766315dee10b14413573f8c77debe254fbf368\"\nold_tree", "9844feabb5b36698d974e91101f1ae6f24a0694903575627ecc53b90490f7ea5\"\nold_tree"),
    ("assert mask_reader(old_tree) == mask_reader(new_tree)", "# Main has the reviewed budget-binding edits."),
    ('"os": types.SimpleNamespace(fstat=queried)}', '"os": types.SimpleNamespace(fstat=queried), "bootstrap_budget": None}'),
]
for old_text, new_text in replacements:
    assert legacy.count(old_text) == 1, old_text
    legacy = legacy.replace(old_text, new_text)
exec(compile(legacy, "<ten inherited ordinary-file cases>", "exec"),
     {"__file__": str(here / "verify_initial_read.py"), "__name__": "__isolated_fixture__"})
print(json.dumps({"state": "PASS_BUDGET_BEFORE_READ", "rows": rows,
                  "inherited_file_cases": 10, "formal_native_starts": 0}, separators=(",", ":")))
