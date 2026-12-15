"""One ordinary-process check of the fixed identification-token call."""
import hashlib
import json
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
BINARY = HERE / "build" / "g2_platform_abi.cp312-win_amd64.pyd"
SHA = "858b93d03c01dd045ab1ae40b5cdf506b3d20c3f15d0d6bc2c483b035cbbccb6"
assert hashlib.sha256(BINARY.read_bytes()).hexdigest() == SHA
sys.path.insert(0, str(BINARY.parent))
import g2_platform_abi as abi


def call(op, *args):
    frame = abi.Frame()
    abi.invoke(frame, op, args)
    data = frame.snapshot()
    frame.ack()
    return data


assert len(abi.API_NAMES) == 43
assert abi.API_NAMES[42] == "DuplicateTokenExIdentification"
bad = call(42, 0)
assert bad["stage"] == 2 and bad["raw_return"] == 0
assert bad["last_error"] == 6 and bad["effect"] == 3 and bad["handle0"] == 0
source_slot = bytearray(8)
source = call(28, (1 << 64) - 1, 0x0A, source_slot)
assert source["raw_return"] == 1 and source["effect"] == 2
duplicate = None
try:
    duplicate = call(42, source["handle0"])
    assert duplicate["raw_return"] == 1 and duplicate["effect"] == 2
    try:
        statistics = bytearray(56)
        needed = bytearray(4)
        query = call(29, duplicate["handle0"], 10, statistics, 56, needed)
        assert query["raw_return"] == 1 and query["raw_transferred"] == 56
        token_type, impersonation_level = struct.unpack_from("<II", statistics, 24)
        assert token_type == 2 and impersonation_level == 1
    finally:
        duplicate_close = call(19, duplicate["handle0"])
        assert duplicate_close["raw_return"] == 1
finally:
    source_close = call(19, source["handle0"])
    assert source_close["raw_return"] == 1

result = {
    "schema": "r56-duplicate-identification-token-abi-component/1",
    "state": "PASS_SCOPED_COMPONENT", "binary_sha256": SHA,
    "invalid_handle": {k: bad[k] for k in ("stage", "raw_return", "last_error", "effect")},
    "token_type": token_type, "impersonation_level": impersonation_level,
    "source_and_duplicate_closed": True,
    "token_used_for_impersonation_or_process_creation": False,
    "formal_native_starts": 0,
    "scope_limit": "current ordinary process token; no linked-token chain or AccessCheck integration",
}
with (HERE / "actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps(result))
