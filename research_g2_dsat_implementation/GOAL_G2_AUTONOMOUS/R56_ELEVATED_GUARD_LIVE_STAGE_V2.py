"""Stage one nonformal elevated-guard diagnostic with an ordinary access peer."""
import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OLD = ROOT / "R56_NATIVE_GUARD_V19_GUARDED_BOUNDED_WRITE_V1"
CANDIDATE = ROOT / "R56_NATIVE_GUARD_V19_ELEVATED_CANDIDATE_V2"
AUDIT = ROOT / "R56_ELEVATED_GUARD_PROTECTED_READBACK_AUDIT_V2.json"
NEW = ROOT / "R56_ELEVATED_GUARD_LIVE_DIAGNOSTIC_V2"
assert not NEW.exists()
readback = json.loads(AUDIT.read_bytes())
build = json.loads((CANDIDATE / "build_actual.json").read_bytes())
assert readback["state"] == "PASS_SCOPED_PROTECTED_COPY"
assert readback["sha256"] == build["binary"]["sha256"] and readback["bytes"] == build["binary"]["bytes"]
assert not (ROOT / "R56_W_V19_ELEVATED_CANDIDATE_T02_T12_V2" / "outputs").exists()


def once(text, before, after):
    assert text.count(before) == 1, (before[:100], text.count(before))
    return text.replace(before, after, 1)


source = (OLD / "supervisor.py").read_text(encoding="utf-8")
source = once(source, 'GUARD = HERE / "guard_fixture.exe"', 'GUARD = Path(' + repr(readback["protected_path"]) + ')')
source = once(source, 'PAYLOAD = HERE / "child_payload.py.txt"', 'PAYLOAD = GOAL / "R56_NATIVE_GUARD_V19_ELEVATED_CANDIDATE_V2" / "child_payload.py.txt"')
source = once(source, 'HELD_ROWS = HERE / "held_rows.json"', 'HELD_ROWS = GOAL / "R56_NATIVE_GUARD_V19_ELEVATED_CANDIDATE_V2" / "held_rows.json"')
source = once(source, 'r56-native-guard-v19-bounded-writer/1', 'r56-elevated-guard-live-diagnostic/2')
source = once(source, 'ready = False\n', 'ready = False\nrelease_authorized = False\n')
source = once(source, '    event("NATIVE_ROLE_CONTROL_READY")', '''    event("ORDINARY_PEER_REQUIRED", pid=guard.pid, created=guard_initial.get("created"))
    marker_path = HERE / "ordinary_peer.actual.json"
    deadline = time.monotonic() + 20
    while not marker_path.exists():
        if guard.poll() is not None: raise RuntimeError("GUARD_EXITED_BEFORE_PEER")
        if time.monotonic() >= deadline: raise RuntimeError("ORDINARY_PEER_TIMEOUT")
        time.sleep(0.05)
    marker_raw = marker_path.read_bytes()
    if len(marker_raw) > 8192: raise RuntimeError("ORDINARY_PEER_RECORD_TOO_LARGE")
    marker = json.loads(marker_raw)
    if not (marker.get("state") == "PASS_SCOPED_ACCESS" and marker.get("pid") == guard.pid
            and marker.get("created") == guard_initial.get("created")):
        raise RuntimeError("ORDINARY_PEER_BINDING_UNCONFIRMED")
    result["ordinary_peer_sha256"] = hashlib.sha256(marker_raw).hexdigest()
    release_authorized = True
    event("NATIVE_ROLE_CONTROL_READY")''')
source = once(source, 'remaining, err = guard.communicate(b"G", timeout=35)',
              'remaining, err = guard.communicate(b"G" if release_authorized else b"X", timeout=35)')
source = once(source, 'and final.get("self_section_closed") == 1 and result.get("self_duplicate_close_returned")',
              'and final.get("self_section_closed") == 1 and final.get("token_stage") == "READY" and final.get("linked_validated") == final.get("linked_closed") == 1 and result.get("self_duplicate_close_returned")')
source = once(source, '            native_roles = [m for m in messages if m.get("phase") == "ROLE_RESULT"]',
              '            if result.get("guard_ready", {}).get("schema") == "r56-native-source-guard-fixture/1": messages.insert(0, result["guard_ready"])\n            native_roles = [m for m in messages if m.get("phase") == "ROLE_RESULT"]')
source = once(source, '            if len(ordered_receipts) != 8: raise RuntimeError("WRITER_TERMINAL_RECORD_COUNT")',
              '            if len(ordered_receipts) not in (0, 8): raise RuntimeError("WRITER_TERMINAL_RECORD_COUNT")\n            if not native_roles and ordered_receipts: raise RuntimeError("UNEXPECTED_RECEIPTS_WITHOUT_ROLES")')
source = once(source, '            for i in range(0, 8, 2):', '            for i in range(0, len(ordered_receipts), 2):')
source = once(source, '            if set(receipt_sent) != {"ROOT", "H", "L", "W"}: raise RuntimeError("GUARD_RECEIPT_COUNT_UNKNOWN")',
              '            if native_roles and set(receipt_sent) != {"ROOT", "H", "L", "W"}: raise RuntimeError("GUARD_RECEIPT_COUNT_UNKNOWN")')
ast.parse(source)
meta = {"protected_binary_path": readback["protected_path"], "protected_binary_identity": readback["identity"],
        "binary_bytes": readback["bytes"], "binary_sha256": readback["sha256"],
        "child_payload_sha256": build["inputs"]["child_payload.py.txt"]["sha256"],
        "held_rows_sha256": build["inputs"]["held_rows.json"]["sha256"],
        "scope": "protected guard; ordinary peer handshake remains nonformal and untrusted"}
NEW.mkdir()
for name, data in (("supervisor.py", source.encode()), ("build_actual.json", (json.dumps(meta, indent=2) + "\n").encode())):
    with (NEW / name).open("xb") as stream:
        stream.write(data)
stage = {"schema": "r56-elevated-guard-live-stage/2", "state": "STAGED_NOT_EXECUTED",
         "supervisor_sha256": hashlib.sha256(source.encode()).hexdigest(),
         "protected_guard_sha256": readback["sha256"], "protected_guard_identity": readback["identity"],
         "scope": "one elevated guard in tool Job; ordinary peer only opens and closes access handles; no formal admission",
         "formal_native_starts": 0, "prior_unknown_retried": False}
with (NEW / "stage_actual.json").open("x", encoding="utf-8") as stream:
    json.dump(stage, stream, indent=2)
    stream.write("\n")
print(json.dumps({"state": stage["state"], "supervisor_sha256": stage["supervisor_sha256"]}))
