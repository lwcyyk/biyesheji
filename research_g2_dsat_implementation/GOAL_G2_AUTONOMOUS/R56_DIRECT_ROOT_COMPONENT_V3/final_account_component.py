"""Check final-account field, charging and 4096-byte refusal in memory."""
import hashlib
import io
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "root_provider_direct_candidate.py"
assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == "70e537c315f2b7acbb97b8399f900530ba9c029ce6e5627dba25b1410ecaae5f"
root = types.ModuleType("_r56_direct_final_fixture")
root.__file__ = str(SOURCE)
sys.modules[root.__name__] = root
exec(compile(SOURCE.read_bytes(), str(SOURCE), "exec"), root.__dict__)
root.json = json


class Budget:
    def __init__(self):
        self.used = {"io": 10, "payload": 0, "win32": 3}

    def take(self, name, amount=1):
        self.used[name] += amount


def evaluate(exports, status):
    output = io.BytesIO()
    root.sys = types.SimpleNamespace(stdout=types.SimpleNamespace(buffer=output))
    budget = Budget()
    ledger = types.SimpleNamespace(live_handles=0, retained=[])
    protection = types.SimpleNamespace(ledger=ledger, exports=exports, direct_local_resolution=status)
    calls = []

    def account(operation, action, *args):
        calls.append(operation)
        budget.take("io")
        return action(*args)

    try:
        root.final_account("H", budget, protection, account)
        raw = output.getvalue()
        value = json.loads(raw)
        assert value["io_after_report"] == budget.used["io"] == 12
        assert budget.used["payload"] == len(raw) and len(calls) == 2
        root.validate_direct_final(value)
        return {"state": "PASS", "bytes": len(raw), "calls": calls,
                "local_resolution": value["direct_local_resolution"]}
    except RuntimeError as error:
        assert str(error) == "FINAL_ACCOUNT_CAP"
        assert output.getvalue() == b"" and budget.used["io"] == 10 and budget.used["payload"] == 0
        return {"state": "REFUSED_BEFORE_WRITE", "reason": str(error), "calls": calls}


identity = {"pid": 123, "creation_ticks": 123456789, "image": r"C:\Python\python.exe"}
exports = [{"path": "D:\\fixture\\" + str(i), "identity": "a" * 48,
            "handle": 100 + i, "ROOT_identity": identity} for i in range(2)]
normal = evaluate(exports, {"local": "RELEASED", "remote": "ROOT_CONFIRMATION_PENDING", "remote_count": 2})
assert normal["state"] == "PASS"
oversize = evaluate([dict(exports[0], path="x" * 5000)],
                    {"local": "RELEASED", "remote": "ROOT_CONFIRMATION_PENDING", "remote_count": 1})
result = {"schema": "r56-direct-final-account-component/1", "state": "PASS_SCOPED_COMPONENT",
          "normal": normal, "oversize": oversize, "formal_native_starts": 0,
          "scope_limit": "synthetic JSON only; no worst-case legitimate report or full output budget proof"}
with (HERE / "final_account_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps(result))
