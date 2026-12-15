"""Prepare a unique protected publication of the diagnostic guard candidate."""
import ast
import datetime
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OLD = ROOT / "R56_NATIVE_GUARD_V17_IDFIX_PUBLICATION_V1"
SOURCE = ROOT / "R56_NATIVE_GUARD_V19_ELEVATED_109_CANDIDATE_V1"
NEW = ROOT / "R56_ELEVATED_109_GUARD_PROTECTED_PUBLICATION_V1"
TARGET = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_NATIVE_GUARD_ELEVATED_109_V1")
assert not NEW.exists() and not TARGET.exists()
old_ledger = json.loads((ROOT / "R56_NATIVE_GUARD_V17_IDFIX_PUBLICATION_LEDGER_V1.json").read_bytes())
for name in ("plan.json", "publish.py", "launch_admin.py"):
    path = OLD / name
    expected = next(row for row in old_ledger["items"] if row["path"].casefold() == str(path).casefold())
    data = path.read_bytes()
    assert len(data) == expected["bytes"] and hashlib.sha256(data).hexdigest() == expected["sha256"]
build = json.loads((SOURCE / "build_actual.json").read_bytes())
controls = json.loads((SOURCE / "controls_actual.json").read_bytes())
assert controls["state"] == "PASS_RECEIVER_CONTROLS_AND_REUSED_HELPERS" and controls["token_helper_byte_identical_to_V2"]
refusal = json.loads(Path(controls["token_helper_ordinary_refusal_referenced"]).read_bytes())
mock = json.loads((ROOT / "R56_ELEVATED_GUARD_TOKEN_MOCK_V2" / "actual.json").read_bytes())
binary = SOURCE / "guard_fixture.exe"
data = binary.read_bytes()
assert build["state"] == "BUILT_NOT_EXECUTED" and len(data) == build["binary"]["bytes"]
assert hashlib.sha256(data).hexdigest() == build["binary"]["sha256"]
assert refusal["state"] == "PASS_EXPECTED_ORDINARY_REFUSAL" and mock["state"] == "PASS_MOCK_CONTROL"

plan = json.loads((OLD / "plan.json").read_bytes())
assert len(plan["source_files"]) == 1 and plan["expected_parent_identity"] == "ea66413a66410931fc8a1b00000002000000000000000000"
plan["created_at"] = datetime.datetime.now().astimezone().isoformat()
plan["target_root"] = str(TARGET)
plan["directories"] = [str(TARGET)]
plan["payload_bytes"] = len(data)
plan["source_root"] = str(SOURCE)
plan["source_files"] = [{"bytes": len(data), "relative": "guard_fixture.exe",
                         "sha256": hashlib.sha256(data).hexdigest(), "source": str(binary),
                         "target": str(TARGET / "guard_fixture.exe")}]
plan_bytes = (json.dumps(plan, ensure_ascii=True, sort_keys=True, separators=(",", ":")) + "\n").encode()
plan_sha = hashlib.sha256(plan_bytes).hexdigest()

publisher = (OLD / "publish.py").read_text(encoding="utf-8")
publisher = publisher.replace("G2_R56_NATIVE_GUARD_V17_IDFIX_V1", TARGET.name)
publisher = publisher.replace("279387", str(len(data)))
publisher = publisher.replace("PLAN_BYTES = 1455", "PLAN_BYTES = " + str(len(plan_bytes)))
publisher = publisher.replace("7923abb5d38770f28b7d3c73805743a003e46416a7e1b2a6c011d913d67a465a", plan_sha)
assert publisher.count("PUBLISHER_BYTES = 11996") == 1
candidate_size = 11996
for _ in range(10):
    candidate_publisher = publisher.replace("PUBLISHER_BYTES = 11996", "PUBLISHER_BYTES = " + str(candidate_size))
    actual_size = len(candidate_publisher.encode("utf-8"))
    if actual_size == candidate_size:
        break
    candidate_size = actual_size
else:
    raise RuntimeError("PUBLISHER_SIZE_FIXED_POINT")
publisher = candidate_publisher
publisher_raw = publisher.encode("utf-8")
publisher_sha = hashlib.sha256(publisher_raw).hexdigest()
assert len(publisher_raw) == candidate_size and str(len(data)) in publisher and plan_sha in publisher
ast.parse(publisher)

launcher = (OLD / "launch_admin.py").read_text(encoding="utf-8")
launcher = launcher.replace("G2_R56_NATIVE_GUARD_V17_IDFIX_V1", TARGET.name)
launcher = launcher.replace("11997", "__PUBLISHER_READ_BOUND__").replace("11996", "__PUBLISHER_LENGTH__")
launcher = launcher.replace("__PUBLISHER_READ_BOUND__", str(candidate_size + 1))
launcher = launcher.replace("__PUBLISHER_LENGTH__", str(candidate_size))
launcher = launcher.replace("1455", str(len(plan_bytes)))
launcher = launcher.replace("7d49abd26d063728673a2a59966159943942f48cc50a1753a8f08286978ca66a", publisher_sha)
launcher = launcher.replace("7923abb5d38770f28b7d3c73805743a003e46416a7e1b2a6c011d913d67a465a", plan_sha)
ast.parse(launcher)
assert "V17_IDFIX" not in publisher and "V17_IDFIX" not in launcher
assert publisher_sha in launcher and plan_sha in launcher and str(candidate_size + 1) in launcher

NEW.mkdir()
for name, content in (("plan.json", plan_bytes), ("publish.py", publisher_raw),
                      ("launch_admin.py", launcher.encode("utf-8"))):
    with (NEW / name).open("xb") as stream:
        stream.write(content)
stage = {"schema": "r56-elevated-guard-protected-publication-stage/1", "state": "PREPARED_NOT_PUBLISHED",
         "target": str(TARGET), "source_sha256": hashlib.sha256(data).hexdigest(), "source_bytes": len(data),
         "publisher_sha256": publisher_sha, "publisher_bytes": len(publisher_raw),
         "plan_sha256": plan_sha, "plan_bytes": len(plan_bytes),
         "launcher_sha256": hashlib.sha256(launcher.encode()).hexdigest(),
         "preparation": "109-source candidate adds the independently read-back apphelp object and sixteen receipt records; token helper and writer controls are reused by exact source equality",
         "scope": "one protected diagnostic guard copy; no formal role or Native launch",
         "formal_native_starts": 0, "prior_unknown_retried": False}
with (NEW / "stage_actual.json").open("x", encoding="utf-8") as stream:
    json.dump(stage, stream, indent=2, ensure_ascii=True)
    stream.write("\n")
print(json.dumps({"state": stage["state"], "source_bytes": len(data), "publisher_bytes": len(publisher_raw),
                  "plan_bytes": len(plan_bytes), "plan_sha256": plan_sha}))
