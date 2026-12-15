"""Force a contender to reach the lock while the first call is inside it."""
import ast
import hashlib
import json
import threading
import types
from pathlib import Path

source = Path(__file__).resolve().parent / "root_provider.py"
raw = source.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "9aae429be26a788ce8c59fd147ab5721a825846c85b348db1b0882151c836d5c"
tree = ast.parse(raw)
fn = next(node for node in tree.body if isinstance(node, ast.FunctionDef)
          and node.name == "create_guarded_child")


def need(value, code):
    if not value:
        raise RuntimeError(code)


env = {"need": need}
exec(compile(ast.Module(body=[fn], type_ignores=[]), "<V4 helper>", "exec"), env)


def run_case(role):
    entered = threading.Event()
    contender_at_lock = threading.Event()
    actual_lock = threading.RLock()

    class TrackingLock:
        def __enter__(self):
            if threading.current_thread().name == "contender":
                contender_at_lock.set()
            actual_lock.acquire()
            return self

        def __exit__(self, kind, value, traceback):
            actual_lock.release()

    class Native:
        def __init__(self):
            self.calls = 0
            self.ownership_unknown = False

        def call(self, name, *args):
            assert name == "CreateProcessW"
            self.calls += 1
            entered.set()
            assert contender_at_lock.wait(5), "CONTENDER_DID_NOT_REACH_LOCK"
            return 1, 0

        def own(self, value):
            return value

    native = Native()
    protection = types.SimpleNamespace(ledger=types.SimpleNamespace(
        _lock=TrackingLock(), admit_native=lambda count: None))
    errors = []

    def invoke(i):
        try:
            if i:
                assert entered.wait(5), "FIRST_DID_NOT_ENTER_CREATE"
            info = types.SimpleNamespace(process=10+i, thread=20+i, pid=30+i)
            env["create_guarded_child"](native, protection, {}, info, (), role)
        except BaseException as error:
            errors.append(str(error))

    threads = [threading.Thread(target=invoke, args=(0,), name="first"),
               threading.Thread(target=invoke, args=(1,), name="contender")]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(7)
    assert all(not thread.is_alive() for thread in threads)
    assert contender_at_lock.is_set()
    assert native.calls == 1 and errors == ["R56_CHILD_CREATE_RETRY_REFUSED"]
    return {"role": role, "contender_reached_lock_during_first_create": True,
            "simulated_create_calls": native.calls, "rejected": errors[0]}


print(json.dumps({"state": "PASS_FORCED_LOCK_CONTENTION", "rows": [run_case(r) for r in ("H", "L", "W")],
                  "native_process_calls": 0, "formal_starts": 0}, separators=(",", ":")))
