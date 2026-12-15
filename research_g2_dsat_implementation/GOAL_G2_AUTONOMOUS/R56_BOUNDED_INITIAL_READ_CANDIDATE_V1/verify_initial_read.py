"""Exercise the extracted bounded reader against ordinary temporary files."""
import ast
import copy
import hashlib
import json
import os
import tempfile
import types
from pathlib import Path

here = Path(__file__).resolve().parent
old_dir = here.parent / "R56_CREATION_SLOT_CANDIDATE_V4"
old, new = (old_dir / "root_provider.py").read_bytes(), (here / "root_provider.py").read_bytes()
assert hashlib.sha256(old).hexdigest() == "9aae429be26a788ce8c59fd147ab5721a825846c85b348db1b0882151c836d5c"
assert hashlib.sha256(new).hexdigest() == "f65f53027045dad5bc13dd7e60766315dee10b14413573f8c77debe254fbf368"
old_tree, new_tree = ast.parse(old), ast.parse(new)


def mask_reader(tree):
    tree = copy.deepcopy(tree)
    main = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "main")
    reader = next(node for node in main.body if isinstance(node, ast.FunctionDef) and node.name == "initial_read")
    reader.body = [ast.Pass()]
    return ast.dump(tree, include_attributes=False)


assert mask_reader(old_tree) == mask_reader(new_tree)
assert all((old_dir / name).read_bytes() == (here / name).read_bytes()
           for name in ("trusted_h.py", "targeted_validator.py"))
main = next(node for node in new_tree.body if isinstance(node, ast.FunctionDef) and node.name == "main")
reader = copy.deepcopy(next(node for node in main.body
                            if isinstance(node, ast.FunctionDef) and node.name == "initial_read"))
compiled = compile(ast.Module(body=[reader], type_ignores=[]), "<extracted initial_read>", "exec")


def need(value, code):
    if not value:
        raise RuntimeError(code)


def test(label, length, maximum, *, size_offset=0, initial_read_bytes=0, fail_fstat=False):
    fd, path = tempfile.mkstemp(prefix="initial-read-fixture-", suffix=".bin", dir=here)
    path = Path(path)
    assert path.resolve().parent == here
    expected = b"x" * length
    try:
        with os.fdopen(fd, "wb") as stream:
            assert stream.write(expected) == length
        def queried(fd):
            if fail_fstat:
                raise OSError("INJECTED_FSTAT_FAILURE")
            return types.SimpleNamespace(st_size=os.fstat(fd).st_size + size_offset)
        counter = {"calls": 0, "read_bytes": initial_read_bytes}
        events = []
        env = {"need": need, "counter": counter, "bootstrap_events": events,
               "os": types.SimpleNamespace(fstat=queried)}
        exec(compiled, env)
        try:
            value = env["initial_read"](path, maximum)
            error = None
        except (RuntimeError, OSError) as exc:
            value, error = None, str(exc)
        return {"label": label, "length": length, "maximum": maximum, "error": error,
                "returned_sha256": hashlib.sha256(value).hexdigest() if value is not None else None,
                "content_matches": value == expected if value is not None else None,
                "counter": counter, "events": events}
    finally:
        path.unlink()


rows = [test("empty", 0, 2097152), test("small", 64, 2097152),
        test("medium", 4096, 2097152), test("sdk_length", 187148, 187148),
        test("exact_cap", 2097152, 2097152), test("over_cap", 2097153, 2097152),
        test("growing_since_fstat", 64, 2097152, size_offset=-1),
        test("shrinking_since_fstat", 64, 2097152, size_offset=1),
        test("pre_read_budget_refusal", 64, 2097152, initial_read_bytes=4194304-64),
        test("fstat_failure", 64, 2097152, fail_fstat=True)]
by = {r["label"]: r for r in rows}
for name in ("empty", "small", "medium", "sdk_length", "exact_cap"):
    r = by[name]
    assert r["error"] is None and r["content_matches"] and r["counter"]["calls"] == 4
    assert r["counter"]["read_bytes"] == r["length"] + 1
    assert r["events"][0]["state"] == "READ_RETURNED"
assert by["over_cap"]["error"] == "ROOT_INITIAL_OVERSIZE" and by["over_cap"]["counter"]["read_bytes"] == 0
for name in ("growing_since_fstat", "shrinking_since_fstat"):
    assert by[name]["error"] == "ROOT_INITIAL_SIZE_CHANGED" and by[name]["events"][0]["state"] == "READ_ISSUED"
assert by["pre_read_budget_refusal"]["error"] == "ROOT_BOOTSTRAP_CEILING"
assert by["pre_read_budget_refusal"]["events"][0]["read"] == 0
assert by["fstat_failure"]["error"] == "INJECTED_FSTAT_FAILURE"
assert by["fstat_failure"]["events"][0]["state"] == "OPEN_OR_FSTAT_PENDING"
print(json.dumps({"state": "PASS_BOUNDED_INITIAL_READ_LOCAL_FIXTURES", "rows": rows,
                  "source_old_bytes": len(old), "source_new_bytes": len(new),
                  "formal_native_starts": 0}, separators=(",", ":")))
