"""Check that unresolved direct return slots cannot pass H/L cleanup."""
import hashlib
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
expected = {"h_direct_candidate.py": "deb384c4a9bb87c8dd275eb334c46074cd014a01d98376a26e599ca9eb32204a",
            "l_direct_candidate.py": "4f93f0e999a9eb6137a81a9a38f3f24435a5df4ca51baa0a89f8df78a3c58d5f"}


def load(name):
    path = HERE / name
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == expected[name]
    module = types.ModuleType("_cleanup_" + name[:-3])
    module.__file__ = str(path)
    sys.modules[module.__name__] = module
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module


class Native:
    def __init__(self, pending):
        self.handles, self.close_attempted, self.pending_api = set(), set(), {}
        self.native_return_slots = {1: "SYNTHETIC_UNRESOLVED"} if pending else {}
        self.ownership_unknown = False
        self.policy = {"_successor_helper": types.SimpleNamespace(final_tail=lambda *_: None)}


rows = {}
for name, function, key in (("h_direct_candidate.py", "reap_and_close", "NATIVE_CLEANUP_CONFIRMED"),
                            ("l_direct_candidate.py", "launcher_cleanup", "cleanup_confirmed")):
    module = load(name)
    results = []
    for pending in (False, True):
        state = {}
        errors = getattr(module, function)(Native(pending), state, {})
        assert not errors and state[key] is (not pending)
        results.append({"pending_slot": pending, "cleanup_confirmed": state[key]})
    rows[name] = results
result = {"schema": "r56-direct-hl-cleanup-gates/1", "state": "PASS_SCOPED_COMPONENT",
          "roles": rows, "formal_native_starts": 0,
          "scope_limit": "in-memory zero-handle controls; full native error cleanup remains separate"}
with (HERE / "cleanup_gate_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps(result))
