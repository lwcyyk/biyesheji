"""Exercise one bounded relative directory creation in an owned fixture."""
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


assert len(abi.API_NAMES) == 48 and abi.API_NAMES[47] == "NtCreateDirectoryRelativeSddl"
for leaf in ("", ".", "..", "a/b", "a\\b", "a\0b", "a" * 32767):
    frame = abi.Frame()
    try:
        abi.invoke(frame, 47, (0, leaf, "D:P(A;OICI;FA;;;OW)"))
        raise AssertionError("invalid directory leaf accepted")
    except ValueError:
        assert frame.snapshot()["stage"] == 0

parent, _ = call(24, str(HERE), 0x120081, 3, None, 3, 0x02200000, None)
assert parent["effect"] == 2
tracked = []
try:
    invalid, _ = call(47, parent["handle0"], "invalid-sddl", "THIS_IS_NOT_SDDL")
    assert invalid["stage"] == 2 and invalid["create_step"] == 2
    assert invalid["conversion_ok"] == 0 and invalid["create_reason"] == 1
    assert invalid["handle_count"] == 0 and invalid["local_memory"] == 0
    assert not (HERE / "invalid-sddl").exists()

    created, status = call(47, parent["handle0"], "fixture_目录", "D:P(A;OICI;FA;;;OW)")
    if created["effect"] == 2:
        tracked.append(created["handle0"])
    assert status == 0 and created["create_step"] == 6
    assert created["create_reason"] == 2 and created["create_information"] == 2
    assert created["local_memory"] == 0 and created["local_free_result"] == 0
    assert created["effect"] == 2 and created["handle0"]
    identity = bytearray(24)
    info, _ = call(25, created["handle0"], 18, identity, 24)
    assert info["raw_return"] == 1
    standard = bytearray(24)
    info2, _ = call(25, created["handle0"], 1, standard, 24)
    assert info2["raw_return"] == 1 and standard[21] == 1

    reopened, _ = call(24, str(HERE / "fixture_目录"), 0x120081, 3, None, 3, 0x02200000, None)
    if reopened["effect"] == 2:
        tracked.append(reopened["handle0"])
    assert reopened["effect"] == 2
    second_id = bytearray(24)
    info3, _ = call(25, reopened["handle0"], 18, second_id, 24)
    assert info3["raw_return"] == 1 and second_id == identity

    collision, collision_status = call(47, parent["handle0"], "fixture_目录", "D:P(A;OICI;FA;;;OW)")
    if collision["effect"] == 2:
        tracked.append(collision["handle0"])
    assert collision_status == -1073741771 and collision["raw_return"] == 0xC0000035
    assert collision["handle0"] == 0 and collision["create_step"] == 6
    assert collision["local_memory"] == 0 and collision["local_free_result"] == 0
    final_id = bytearray(24)
    check, _ = call(25, created["handle0"], 18, final_id, 24)
    assert check["raw_return"] == 1 and final_id == identity
finally:
    for handle in reversed(tracked):
        assert call(19, handle)[0]["raw_return"] == 1
    assert call(19, parent["handle0"])[0]["raw_return"] == 1

fields = ("stage", "return_kind", "raw_return", "last_error", "effect", "handle_count",
          "create_step", "conversion_ok", "conversion_error", "create_reason",
          "local_free_error", "local_memory", "local_free_result", "create_information", "create_io_status")
result = {
    "schema": "r56-relative-directory-ntcreate-component/1", "state": "PASS_SCOPED_COMPONENT",
    "binary_sha256": SHA, "leaf_controls_rejected_before_dispatch": 7,
    "invalid_sddl": {key: invalid[key] for key in fields},
    "created": {key: created[key] for key in fields},
    "collision": {key: collision[key] for key in fields},
    "file_id_info_hex": identity.hex(), "same_file_id_after_reopen_and_collision": True,
    "original_and_reopened_handles_closed": True, "parent_closed": True,
    "formal_native_starts": 0,
    "scope_limit": "ordinary local fixture; elevated administrator-owned SDDL and interruption recovery remain open",
}
with (HERE / "actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, indent=2)
    fp.write("\n")
print(json.dumps(result, ensure_ascii=True))
