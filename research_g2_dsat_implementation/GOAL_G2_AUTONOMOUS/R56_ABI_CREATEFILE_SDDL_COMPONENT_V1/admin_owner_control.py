"""One ordinary-role control using the R56 administrator-owner SDDL."""
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
BINARY = HERE / "build" / "g2_platform_abi.cp312-win_amd64.pyd"
SHA = "d104522ffdd262ef27bbeb5fdf5d2374ae1ebe5e836256c80862cf9c23ec8ef0"
assert hashlib.sha256(BINARY.read_bytes()).hexdigest() == SHA
sys.path.insert(0, str(BINARY.parent))
import g2_platform_abi as abi

frame = abi.Frame()
path = str(HERE / "admin_owner_fixture.raw")
sddl = "O:BAG:BAD:P(A;OICI;FA;;;SY)(A;OICI;FA;;;BA)(A;OICI;RC;;;OW)"
abi.invoke(frame, 48, (path, sddl))
record = frame.snapshot()
frame.ack()
if record["effect"] == 2:
    close = abi.Frame()
    abi.invoke(close, 19, (record["handle0"],))
    assert close.result == 1
    close.ack()
elif record["handle0"] not in (0, (1 << 64) - 1):
    raise RuntimeError("UNKNOWN_RETURNED_HANDLE")

result = {"schema": "r56-exclusive-file-admin-sddl-ordinary-control/1", "state": "OBSERVED",
          "binary_sha256": SHA, "raw_return": record["raw_return"], "last_error": record["last_error"],
          "conversion_ok": record["conversion_ok"], "create_reason": record["create_reason"],
          "effect": record["effect"], "local_memory": record["local_memory"],
          "local_free_result": record["local_free_result"], "formal_native_starts": 0,
          "scope_limit": "one ordinary process and a new synthetic path; no elevation or formal file"}
with (HERE / "admin_owner_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps(result))
