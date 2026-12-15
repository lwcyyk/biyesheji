"""Isolated, non-formal checks of the added Win32 return slot."""
import hashlib
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
BINARY = HERE / "build" / "g2_platform_abi.cp312-win_amd64.pyd"
EXPECTED = "d65e10210af441bdc392cb0411413a67f0ca1af48722410da79517b2675e02bb"
assert hashlib.sha256(BINARY.read_bytes()).hexdigest() == EXPECTED
sys.path.insert(0, str(BINARY.parent))
import g2_platform_abi as abi


def call(op, *args):
    frame = abi.Frame()
    abi.invoke(frame, op, args)
    snap = frame.snapshot()
    frame.ack()
    return snap


assert len(abi.API_NAMES) == 42
assert abi.API_NAMES[41] == "GetTokenLinkedTokenOwned"
bad = call(41, 0)
assert bad["stage"] == 2 and bad["raw_return"] == 0
assert bad["last_error"] == 6 and bad["handle0"] == 0
assert bad["effect"] == 3

# Raw metadata class 19 must remain outside the old generic entry point.
frame = abi.Frame()
try:
    abi.invoke(frame, 29, (0, 19, bytearray(8), 8, bytearray(4)))
    raise AssertionError("old metadata entry accepted linked-token class")
except ValueError:
    assert frame.snapshot()["stage"] == 0

slot = bytearray(8)
opened = call(28, -1 & ((1 << 64) - 1), 8, slot)
assert opened["raw_return"] == 1 and opened["effect"] == 2
own = opened["handle0"]
linked = None
linked_closed = None
try:
    linked = call(41, own)
    if linked["raw_return"]:
        assert linked["effect"] == 2 and linked["raw_transferred"] == 8
        try:
            # This component observes ownership only; it never uses the token.
            assert linked["handle0"] not in (0, (1 << 64) - 1)
        finally:
            linked_closed = call(19, linked["handle0"])
            assert linked_closed["raw_return"] == 1
    else:
        assert linked["effect"] == 3 and linked["handle0"] == 0
finally:
    own_closed = call(19, own)
    assert own_closed["raw_return"] == 1

result = {
    "schema": "r56-linked-token-abi-component/1",
    "state": "PASS_SCOPED_COMPONENT",
    "binary_sha256": EXPECTED,
    "invalid_handle": {k: bad[k] for k in ("stage", "raw_return", "last_error", "effect", "handle_count")},
    "old_raw_class_rejected_before_dispatch": True,
    "own_token_opened_and_closed": True,
    "linked_query": {k: linked[k] for k in ("stage", "raw_return", "last_error", "effect", "handle_count", "raw_transferred")},
    "returned_linked_handle_closed": None if linked_closed is None else bool(linked_closed["raw_return"]),
    "linked_token_used": False,
    "formal_native_starts": 0,
    "scope_limit": "single ordinary process; no elevated-path or integration qualification",
}
with (HERE / "actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps(result, ensure_ascii=False))
