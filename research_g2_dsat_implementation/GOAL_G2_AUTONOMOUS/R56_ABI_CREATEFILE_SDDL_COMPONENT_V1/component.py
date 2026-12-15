"""Exercise the fixed R56 exclusive-file shape on an owned fixture."""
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


def call(op, *args):
    frame = abi.Frame()
    abi.invoke(frame, op, args)
    snapshot, value = frame.snapshot(), frame.result
    frame.ack()
    return snapshot, value


assert len(abi.API_NAMES) == 49 and abi.API_NAMES[48] == "CreateFileExclusiveR56Sddl"
for path in ("", "a\0b", "a" * 32767):
    frame = abi.Frame()
    try:
        abi.invoke(frame, 48, (path, "D:P(A;;FA;;;OW)"))
        raise AssertionError("invalid path accepted")
    except ValueError:
        assert frame.snapshot()["stage"] == 0

bad_path = str(HERE / "invalid-sddl.raw")
bad, _ = call(48, bad_path, "THIS_IS_NOT_SDDL")
assert bad["conversion_ok"] == 0 and bad["create_step"] == 2 and bad["create_reason"] == 1
assert bad["last_error"] == 87 and bad["local_memory"] == 0 and not Path(bad_path).exists()

path = str(HERE / "fixture_写入.raw")
created, _ = call(48, path, "D:P(A;;FA;;;OW)")
assert created["effect"] == 2 and created["create_step"] == 6
assert created["conversion_ok"] == 1 and created["create_reason"] == 2
assert created["local_memory"] == 0 and created["local_free_result"] == 0
try:
    identity = bytearray(24)
    assert call(25, created["handle0"], 18, identity, 24)[0]["raw_return"] == 1
    written = bytearray(4)
    write, _ = call(23, created["handle0"], b'{"z":0}', 7, written, None)
    assert write["raw_return"] == 1 and write["raw_transferred"] == 7
    assert call(43, created["handle0"])[0]["raw_return"] == 1
    assert call(44, created["handle0"])[0]["raw_return"] == 1
    content, got = bytearray(7), bytearray(4)
    read, _ = call(22, created["handle0"], content, 7, got, None)
    assert read["raw_return"] == 1 and read["raw_transferred"] == 7
    tail, tail_got = bytearray(1), bytearray(4)
    eof, _ = call(22, created["handle0"], tail, 1, tail_got, None)
    assert eof["raw_return"] == 1 and eof["raw_transferred"] == 0
    assert bytes(content) == b'{"z":0}'
finally:
    assert call(19, created["handle0"])[0]["raw_return"] == 1

reopened, _ = call(24, path, 0x80020080, 1, None, 3, 0x00200000, None)
assert reopened["effect"] == 2
try:
    again = bytearray(24)
    assert call(25, reopened["handle0"], 18, again, 24)[0]["raw_return"] == 1
    assert identity == again
finally:
    assert call(19, reopened["handle0"])[0]["raw_return"] == 1

collision, _ = call(48, path, "D:P(A;;FA;;;OW)")
if collision["effect"] == 2:
    assert call(19, collision["handle0"])[0]["raw_return"] == 1
    raise AssertionError("exclusive creation unexpectedly succeeded")
assert collision["raw_return"] == (1 << 64) - 1 and collision["last_error"] == 80
assert collision["create_step"] == 6 and collision["local_memory"] == 0

fields = ("stage", "return_kind", "raw_return", "last_error", "effect", "handle_count",
          "create_step", "conversion_ok", "conversion_error", "create_reason",
          "local_free_error", "local_memory", "local_free_result")
result = {
    "schema": "r56-exclusive-file-sddl-component/1", "state": "PASS_SCOPED_COMPONENT",
    "binary_sha256": SHA, "path_controls_rejected_before_dispatch": 3,
    "invalid_sddl": {k: bad[k] for k in fields}, "created": {k: created[k] for k in fields},
    "collision": {k: collision[k] for k in fields}, "same_file_id_after_reopen": True,
    "file_id_info_hex": identity.hex(), "write_bytes": 7, "read_bytes": 7,
    "roundtrip_equal": True, "eof": True, "handles_closed": True, "formal_native_starts": 0,
    "scope_limit": "ordinary fixture and fixed SDK flags; elevated protected SDDL and interruption recovery remain open",
}
with (HERE / "actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps(result, ensure_ascii=True))
