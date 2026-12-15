"""Exercise actual V12 final-account output and pre-write refusal paths."""
import hashlib
import io
import json
from pathlib import Path
import sys
import types

here = Path(__file__).resolve().parent
build = json.loads((here / "build_actual.json").read_text(encoding="utf-8"))
raw = (here / "root_provider.py").read_bytes()
assert hashlib.sha256(raw).hexdigest() == build["sources"]["root_provider.py"]["sha256"]
root = types.ModuleType("_r56_v12_final_joint_fixture")
root.__file__ = str(here / "root_provider.py")
sys.modules[root.__name__] = root
exec(compile(raw, root.__file__, "exec"), root.__dict__)
root.json = json

class Budget:
    def __init__(self, read, reject_payload=False):
        self.used = {"io": 10, "win32": 3, "payload": 0, "read_bytes": read}
        self.reject_payload = reject_payload
    def take(self, name, amount=1):
        if name == "payload" and self.reject_payload:
            raise RuntimeError("SYNTHETIC_PAYLOAD_LIMIT")
        self.used[name] += amount

def exercise(role, read, children, source_read=None, exports=None, reject_payload=False):
    budget, output, calls = Budget(read, reject_payload), io.BytesIO(), []
    root.sys = types.SimpleNamespace(stdout=types.SimpleNamespace(buffer=output))
    protection = types.SimpleNamespace(ledger=types.SimpleNamespace(live_handles=0, retained=[]),
        exports=[] if exports is None else exports,
        direct_local_resolution={"local": "RELEASED", "remote": "NONE", "remote_count": 0})
    def io_call(operation, action, *args):
        calls.append(operation)
        budget.take("io")
        return action(*args)
    try:
        snapshot = root.final_account(role, budget, protection, io_call, source_read_requests=source_read,
                                      child_read_snapshots=children)
    except RuntimeError as error:
        assert output.getvalue() == b"" and not calls
        return {"state": "REFUSED_BEFORE_OUTPUT", "issue": str(error), "bytes": 0}
    data = output.getvalue()
    assert len(calls) == 2 and budget.used["payload"] == len(data)
    decoded = json.loads(data)
    if role == "ROOT":
        assert decoded["joint_named_read_snapshot"] == snapshot
    return {"state": "RETURNED", "bytes": len(data), "snapshot": snapshot}

cases = []
for label, read, children, expected in (
    ("exact_cap", 33554429, {"H": 1, "L": 1, "W": 1}, "PARTIAL_WITH_EXTERNAL_UNKNOWN"),
    ("over_cap", 10485760, {"H": 10485760, "L": 10485760, "W": 10485760}, "KNOWN_CHARGE_EXCEEDS_LIMIT"),
    ("missing_child", 100, {"H": 1, "L": 1}, "UNKNOWN"),
    ("invalid_root_boolean", True, {"H": 1, "L": 1, "W": 1}, "UNKNOWN"),
):
    result = exercise("ROOT", read, children)
    assert result["state"] == "RETURNED" and result["snapshot"]["state"] == expected
    assert result["snapshot"]["external_and_implicit"] == "UNKNOWN"
    cases.append({"case": label, **result})
result = exercise("ROOT", 100, {"H": 1, "L": 1, "W": 1}, exports=[{"path": "x" * 5000}])
assert result["issue"] == "FINAL_ACCOUNT_CAP"
cases.append({"case": "oversize_report", **result})
result = exercise("ROOT", 100, {"H": 1, "L": 1, "W": 1}, reject_payload=True)
assert result["issue"] == "SYNTHETIC_PAYLOAD_LIMIT"
cases.append({"case": "payload_budget_failure", **result})
result = exercise("H", 100, {"H": 1, "L": 1, "W": 1})
assert result["issue"] == "JOINT_READ_RECEIPT_ROLE"
cases.append({"case": "joint_field_wrong_role", **result})
record = {"schema": "r56-joint-final-account-audit/1", "state": "PASS_SCOPED_CONTROLS", "cases": cases,
          "formal_native_starts": 0, "failed_w_workload_rerun": False,
          "scope_limit": "actual V12 final_account with in-memory output and fake budgets; no actual ROOT, external charges or full report cap proof"}
with (here / "final_account_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(record, fp, ensure_ascii=False, indent=2)
    fp.write("\n")
print(json.dumps({"state": record["state"], "cases": len(cases)}))
