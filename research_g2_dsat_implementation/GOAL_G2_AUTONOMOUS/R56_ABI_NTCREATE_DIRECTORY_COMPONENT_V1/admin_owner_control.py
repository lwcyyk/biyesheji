"""One ordinary-role control using the frozen R56 administrator-owner SDDL."""
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
BINARY = HERE / "build" / "g2_platform_abi.cp312-win_amd64.pyd"
SHA = "21508237cf667664e8857e182bfb573f1a170273d76b05c02264a99525a34448"
assert hashlib.sha256(BINARY.read_bytes()).hexdigest() == SHA
sys.path.insert(0, str(BINARY.parent))
import g2_platform_abi as abi


def call(op, *args):
    frame = abi.Frame()
    abi.invoke(frame, op, args)
    snap, value = frame.snapshot(), frame.result
    frame.ack()
    return snap, value


parent, _ = call(24, str(HERE), 0x120081, 3, None, 3, 0x02200000, None)
assert parent["effect"] == 2
record = None
try:
    sddl = "O:BAG:BAD:P(A;OICI;FA;;;SY)(A;OICI;FA;;;BA)(A;OICI;RC;;;OW)"
    record, status = call(47, parent["handle0"], "admin_owner_fixture", sddl)
    if record["effect"] == 2:
        assert call(19, record["handle0"])[0]["raw_return"] == 1
    elif record["handle0"]:
        raise RuntimeError("UNKNOWN_RETURNED_HANDLE")
finally:
    assert call(19, parent["handle0"])[0]["raw_return"] == 1

result = {
    "schema": "r56-relative-directory-admin-sddl-ordinary-control/1",
    "state": "OBSERVED", "binary_sha256": SHA, "ntstatus_signed": status,
    "ntstatus_unsigned": record["raw_return"], "conversion_ok": record["conversion_ok"],
    "create_reason": record["create_reason"], "effect": record["effect"],
    "output_handle_nonzero": bool(record["handle0"]), "local_memory": record["local_memory"],
    "local_free_result": record["local_free_result"], "parent_closed": True,
    "formal_native_starts": 0,
    "scope_limit": "one ordinary process and one new synthetic path; no elevation or formal directory",
}
with (HERE / "admin_owner_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps(result))
