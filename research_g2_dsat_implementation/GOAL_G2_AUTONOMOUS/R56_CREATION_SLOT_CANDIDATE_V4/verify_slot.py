"""Isolated in-memory comparison; never creates a Windows process."""
import ast
import ctypes
import hashlib
import json
import threading
import types
from pathlib import Path

here = Path(__file__).resolve().parent
old_path = here.parent / "R56_CREATION_SLOT_CANDIDATE_V3" / "root_provider.py"
new_path = here / "root_provider.py"
old = old_path.read_bytes()
new = new_path.read_bytes()
assert hashlib.sha256(old).hexdigest() == "6aea341779401b7c61e25897cc2f3eca2d8928d332a4fe2b650ebd9bbe09aa53"
assert hashlib.sha256(new).hexdigest() == "9aae429be26a788ce8c59fd147ab5721a825846c85b348db1b0882151c836d5c"
old_tree, new_tree = ast.parse(old), ast.parse(new)


def definitions(tree):
    return {n.name: ast.dump(n, include_attributes=False) for n in tree.body
            if isinstance(n, (ast.FunctionDef, ast.ClassDef))}


before, after = definitions(old_tree), definitions(new_tree)
assert before.keys() == after.keys()
assert [k for k in before if before[k] != after[k]] == ["create_guarded_child"]
for name in ("trusted_h.py", "targeted_validator.py"):
    assert (here / name).read_bytes() == (old_path.parent / name).read_bytes()


def load(tree, custom_need):
    nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef)
             and n.name == "create_guarded_child"]
    env = {"need": custom_need}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), "<isolated helper>", "exec"), env)
    return env["create_guarded_child"]


class FakeNative:
    def __init__(self, entered=None, contender=None):
        self.calls = 0
        self.ownership_unknown = False
        self.entered = entered
        self.contender = contender

    def call(self, name, *args):
        assert name == "CreateProcessW"
        self.calls += 1
        if self.entered is not None:
            self.entered.set()
            assert self.contender.wait(5)
        return 1, 0

    def own(self, value):
        return value


def ledger():
    return types.SimpleNamespace(_lock=threading.RLock(), admit_native=lambda count: None)


def normal_need(value, code):
    if not value:
        raise RuntimeError(code)


def v3_race(role):
    barrier = threading.Barrier(2)
    def forced_need(value, code):
        if code == "R56_CHILD_CREATE_RETRY_REFUSED":
            barrier.wait(5)
        normal_need(value, code)
    helper, native = load(old_tree, forced_need), FakeNative()
    protection = types.SimpleNamespace(ledger=ledger())
    errors = []
    def run(i):
        try:
            helper(native, protection, {}, types.SimpleNamespace(process=10+i, thread=20+i, pid=30+i), (), role)
        except BaseException as e:
            errors.append(type(e).__name__ + ":" + str(e))
    threads = [threading.Thread(target=run, args=(i,)) for i in range(2)]
    for thread in threads: thread.start()
    for thread in threads: thread.join(7)
    assert all(not thread.is_alive() for thread in threads)
    assert native.calls == 2 and errors == []
    return {"role": role, "simulated_dispatches": native.calls, "errors": errors}


def v4_race(role):
    entered, contender = threading.Event(), threading.Event()
    helper, native = load(new_tree, normal_need), FakeNative(entered, contender)
    protection = types.SimpleNamespace(ledger=ledger())
    errors = []
    def run(i):
        if i:
            assert entered.wait(5)
            contender.set()
        try:
            helper(native, protection, {}, types.SimpleNamespace(process=10+i, thread=20+i, pid=30+i), (), role)
        except BaseException as e:
            errors.append(str(e))
    threads = [threading.Thread(target=run, args=(i,)) for i in range(2)]
    for thread in threads: thread.start()
    for thread in threads: thread.join(7)
    assert all(not thread.is_alive() for thread in threads)
    assert native.calls == 1 and errors == ["R56_CHILD_CREATE_RETRY_REFUSED"]
    assert native.creation_slot["phase"] == "OWNED"
    return {"role": role, "simulated_dispatches": native.calls, "errors": errors}


rows = [{"v3": v3_race(role), "v4": v4_race(role)} for role in ("H", "L", "W")]
fixture = (here.parent / "R56_CREATION_SLOT_COMPONENT_V1" / "projection_v3.py").read_text(encoding="utf-8")
assert fixture.count("R56_CREATION_SLOT_CANDIDATE_V3") == 1
fixture = fixture.replace("R56_CREATION_SLOT_CANDIDATE_V3", "R56_CREATION_SLOT_CANDIDATE_V4")
exec(compile(fixture, "<existing 18-case projection, V4 source>", "exec"), {})
summary = {"state": "PASS_STATIC_AND_SIMULATED_RACES", "rows": rows,
           "projected_legacy_cases": 18, "os_process_creations": 0,
           "formal_native_starts": 0, "root_growth_bytes": len(new) - len(old),
           "unchanged_definitions_except": ["create_guarded_child"]}
print(json.dumps(summary, ensure_ascii=True, separators=(",", ":")))
