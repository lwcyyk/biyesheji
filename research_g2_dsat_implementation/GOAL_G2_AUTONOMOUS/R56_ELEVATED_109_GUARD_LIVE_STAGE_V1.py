"""Stage one new 109-source nonformal elevated guard diagnostic."""
import ast
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
OLD = ROOT / "R56_ELEVATED_GUARD_LIVE_DIAGNOSTIC_V2"
CANDIDATE = ROOT / "R56_NATIVE_GUARD_V19_ELEVATED_109_CANDIDATE_V1"
NEW = ROOT / "R56_ELEVATED_109_GUARD_LIVE_DIAGNOSTIC_V1"
assert not NEW.exists()
readback = json.loads((ROOT / "R56_ELEVATED_109_GUARD_PROTECTED_READBACK_AUDIT_V1.json").read_bytes())
build = json.loads((CANDIDATE / "build_actual.json").read_bytes())
stage = json.loads((CANDIDATE / "stage_actual.json").read_bytes())
plan = json.loads((ROOT / "R56_ELEVATED_109_SOURCE_SIXTEEN_REFERENCE_PLAN_V1.json").read_bytes())
assert readback["state"] == "PASS_SCOPED_PROTECTED_COPY" and readback["sha256"] == build["binary"]["sha256"]
assert not (ROOT / "R56_W_V19_ELEVATED_109_T02_T12_V1" / "outputs").exists()
locked = json.loads((ROOT / "R56_ELEVATED_GUARD_V2_EXTRA_IMAGE_LEDGER_V1.json").read_bytes())
old_path = OLD / "supervisor.py"
expected = next(row for row in locked["items"] if row["path"].casefold() == str(old_path).casefold())
raw = old_path.read_bytes()
assert len(raw) == expected["bytes"] and hashlib.sha256(raw).hexdigest() == expected["sha256"]
source = raw.decode("utf-8")


def assignment(name, expression):
    global source
    tree = ast.parse(source)
    node = next(n for n in tree.body if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == name for t in n.targets))
    assert node.lineno == node.end_lineno
    lines = source.splitlines(keepends=True)
    lines[node.lineno - 1] = name + " = " + expression + "\n"
    source = "".join(lines)


def once(before, after):
    global source
    assert source.count(before) == 1, (before[:80], source.count(before))
    source = source.replace(before, after, 1)


assignment("EXPECTED_RECEIPT_RECORDS", repr(plan["selected_records"]))
assignment("EXPECTED_PLAN_SHA", repr(stage["source_plan_sha256"]))
assignment("GUARD", "Path(" + repr(readback["protected_path"]) + ")")
source = source.replace("R56_NATIVE_GUARD_V19_ELEVATED_CANDIDATE_V2", "R56_NATIVE_GUARD_V19_ELEVATED_109_CANDIDATE_V1")
once("r56-elevated-guard-live-diagnostic/2", "r56-elevated-109-guard-live-diagnostic/1")
source = re.sub(r"\b108\b", "109", source)
once('len(sections) == 19 and len(set(sections)) == 19', 'len(sections) == 20 and len(set(sections)) == 20')
once('event("GUARDS_HELD", verified=109, sections=19)', 'event("GUARDS_HELD", verified=109, sections=20)')
once('held_rows[:19 if role == "W" else 17]', 'held_rows[:20 if role == "W" else 18]')
once('if len(mapped) != (19 if role == "W" else 17)', 'if len(mapped) != (20 if role == "W" else 18)')
once('held_rows[17:19]', 'held_rows[18:20]')
once('final.get("sections_opened") == final.get("sections_closed") == 19',
     'final.get("sections_opened") == final.get("sections_closed") == 20')
old_receipt_sha = "48562070cd134621cfbcb94357abfe0f19bdfedc415788b02bdcd24a4b3c262f"
assert source.count(old_receipt_sha) == 1
source = source.replace(old_receipt_sha, stage["records_sha256"])
ast.parse(source)
meta = {"protected_binary_path": readback["protected_path"], "protected_binary_identity": readback["identity"],
        "binary_bytes": readback["bytes"], "binary_sha256": readback["sha256"],
        "child_payload_sha256": build["inputs"]["child_payload.py.txt"]["sha256"],
        "held_rows_sha256": build["inputs"]["held_rows.json"]["sha256"],
        "scope": "one protected 109-source guard, nonformal peer marker and diagnostic roles"}
NEW.mkdir()
for name, data in (("supervisor.py", source.encode()), ("build_actual.json", (json.dumps(meta, indent=2) + "\n").encode()),
                   ("launch.py", (OLD / "launch.py").read_bytes())):
    with (NEW / name).open("xb") as stream:
        stream.write(data)
record = {"schema": "r56-elevated-109-guard-live-stage/1", "state": "STAGED_NOT_EXECUTED",
          "supervisor_sha256": hashlib.sha256(source.encode()).hexdigest(),
          "protected_guard_sha256": readback["sha256"], "protected_guard_identity": readback["identity"],
          "receipt_records": 16, "guard_sources": 109, "guard_sections": 20,
          "scope": "one distinct nonformal elevated guard in tool Job; no formal admission",
          "formal_native_starts": 0, "prior_unknown_retried": False}
with (NEW / "stage_actual.json").open("x", encoding="utf-8") as stream:
    json.dump(record, stream, indent=2)
    stream.write("\n")
print(json.dumps({"state": record["state"], "supervisor_sha256": record["supervisor_sha256"]}))
