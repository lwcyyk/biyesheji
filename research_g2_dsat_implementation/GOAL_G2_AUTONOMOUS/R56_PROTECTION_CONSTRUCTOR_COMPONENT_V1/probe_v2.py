"""Exercise the actual constructor in an ordinary non-formal process."""
import ast
import hashlib
import importlib.util
import json
import os
import sys
import time
import types
from pathlib import Path

base = Path(__file__).resolve().parent.parent
source = base / "R56_BOUNDED_INITIAL_READ_CANDIDATE_V2" / "root_provider.py"
raw = source.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "9844feabb5b36698d974e91101f1ae6f24a0694903575627ecc53b90490f7ea5"
spec = importlib.util.spec_from_file_location("_r56_constructor_fixture", source)
module = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = module
spec.loader.exec_module(module)
module.runtime()
assert sys.executable == module.PYTHON and os.name == "nt"
condition_facts = {}
original_need = module.need
def capture_need(value, code):
    if code == "R56_ACTUAL_ADMIN_HOST_REQUIRED":
        local = sys._getframe(1).f_locals
        token, facts, owner = local["token"], local["facts"], local["self"].sdk.OWNER_SID
        condition_facts.update(user_matches=token["user_sid"] == owner, token_type=token["type"],
            elevated=token["elevated"], appcontainer=token["appcontainer"],
            image_matches=Path(facts["image"]) == Path(sys.executable), predicate=bool(value))
    return original_need(value, code)
module.need = capture_need

limits = {key: 10000 for key in ("io", "win32", "clocks", "control", "directories", "pipe_hint")}
limits.update(read_bytes=33554432, payload=2097152, handles=16)
budget = module.RootBudget(limits, time.monotonic())
counter = {"calls": 0, "read_bytes": 0}
events = []
tree = ast.parse(raw)
main = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "main")
reader = next(n for n in main.body if isinstance(n, ast.FunctionDef) and n.name == "initial_read")
env = {"need": module.need, "counter": counter, "bootstrap_events": events,
       "bootstrap_budget": budget, "os": os}
exec(compile(ast.Module(body=[reader], type_ignores=[]), "<candidate reader>", "exec"), env)
candidate = module.Protection.__new__(module.Protection)
native = types.SimpleNamespace(handles=set(), calls={})
admission = {"authority_mode": "ELEVATED_ADMIN_TCB",
             "trusted_principals": ["S-1-5-18", "S-1-5-32-544"], "parent_objects": {}}
issue = None
try:
    module.Protection.__init__(candidate, env["initial_read"], budget, counter, native, admission)
except BaseException as error:
    issue = {"type": type(error).__name__, "message": str(error)}

ledger = getattr(candidate, "ledger", None)
state = {"schema": "r56-protection-constructor-local-fixture/1", "pid": os.getpid(),
         "constructor_issue": issue, "identity_facts": condition_facts, "budget": dict(budget.used), "counter": dict(counter),
         "bootstrap_events": events, "sdk_loaded": hasattr(candidate, "sdk"),
         "actor_assigned": hasattr(candidate, "actor"), "ordinary_assigned": hasattr(candidate, "ordinary"),
         "live_handles": getattr(ledger, "live_handles", None),
         "retained_handles": len(getattr(ledger, "retained", [])) if ledger else None,
         "sdk_events": list(getattr(ledger, "events", [])) if ledger else None,
         "formal_native_starts": 0, "child_creations": 0, "job_creations": 0}
state["status"] = ("PASS_EXPECTED_NON_ELEVATED_REFUSAL_AND_KNOWN_HANDLE_CLOSE"
                   if issue and issue["message"] == "R56_ACTUAL_ADMIN_HOST_REQUIRED"
                   and ledger is not None and ledger.live_handles == 0 and not ledger.retained
                   and not hasattr(candidate, "actor") and condition_facts.get("user_matches") is True
                   and condition_facts.get("token_type") == 1 and not condition_facts.get("elevated")
                   and not condition_facts.get("appcontainer") and condition_facts.get("image_matches") is True
                   and condition_facts.get("predicate") is False else "INCOMPLETE_OR_UNEXPECTED")
print(json.dumps(state, separators=(",", ":")), flush=True)
raise SystemExit(0 if state["status"].startswith("PASS_") else 1)
