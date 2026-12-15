"""Source-bound preparation of the default-closed V20 direct source package."""
import ast
import datetime
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
OLD = ROOT / "R56_DIRECT_V19_PROTECTED_PUBLICATION_V1"
SOURCE = ROOT / "R56_DIRECT_SOURCE_V20_STAGING_V1" / "fixture"
NEW = ROOT / "R56_DIRECT_V20_PROTECTED_PUBLICATION_V1"
TARGET = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V20")
assert not NEW.exists() and not TARGET.exists()
locked = json.loads((ROOT / "R56_DIRECT_V19_PROTECTED_PUBLICATION_AND_BINDING_LEDGER_V1.json").read_bytes())
for name in ("plan.json", "publish.py", "launch_admin.py"):
    file = OLD / name
    expected = next(row for row in locked["items"] if row["path"].casefold() == str(file).casefold())
    raw = file.read_bytes()
    assert len(raw) == expected["bytes"] and hashlib.sha256(raw).hexdigest() == expected["sha256"]
staged = json.loads((SOURCE.parent / "stage_actual.json").read_bytes())
static = json.loads((SOURCE.parent / "static_actual.json").read_bytes())
assert staged["state"] == "STAGED_STATIC_DEFAULT_CLOSED" and static["state"] == "PASS_STATIC_REBINDING_ONLY"
rows = []
for item in staged["files"]:
    file = SOURCE / item["name"]
    raw = file.read_bytes()
    assert len(raw) == item["bytes"] and hashlib.sha256(raw).hexdigest() == item["sha256"]
    rows.append({"bytes": len(raw), "relative": item["name"], "sha256": item["sha256"],
                 "source": str(file), "target": str(TARGET / item["name"])})
assert len(rows) == 16 and sum(row["bytes"] for row in rows) == 309355
old_plan = json.loads((OLD / "plan.json").read_bytes())
plan = dict(old_plan)
plan.update(created_at=datetime.datetime.now().astimezone().isoformat(), directories=[str(TARGET)],
            source_root=str(SOURCE), target_root=str(TARGET), source_files=rows, payload_bytes=309355)
plan_raw = (json.dumps(plan, ensure_ascii=True, sort_keys=True, separators=(",", ":")) + "\n").encode()
plan_sha = hashlib.sha256(plan_raw).hexdigest()
old_pub_raw = (OLD / "publish.py").read_bytes()
old_pub = old_pub_raw.decode()
constants = {node.targets[0].id: ast.literal_eval(node.value) for node in ast.parse(old_pub).body
             if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)
             and isinstance(node.value, ast.Constant)}
old_plan_size, old_plan_sha, old_pub_size = constants["PLAN_BYTES"], constants["PLAN_SHA"], constants["PUBLISHER_BYTES"]
pub = old_pub.replace("G2_R56_DIRECT_SOURCE_V19", TARGET.name)
pub = pub.replace("PLAN_BYTES = " + str(old_plan_size), "PLAN_BYTES = " + str(len(plan_raw)))
pub = pub.replace(old_plan_sha, plan_sha)
size = old_pub_size
for _ in range(10):
    current = pub.replace("PUBLISHER_BYTES = " + str(old_pub_size), "PUBLISHER_BYTES = " + str(size))
    actual = len(current.encode())
    if actual == size:
        break
    size = actual
else:
    raise RuntimeError("PUBLISHER_SIZE_FIXED_POINT")
pub_raw = current.encode()
pub_sha = hashlib.sha256(pub_raw).hexdigest()
launcher = (OLD / "launch_admin.py").read_text(encoding="utf-8").replace("G2_R56_DIRECT_SOURCE_V19", TARGET.name)
launcher = re.sub(r"\b" + str(old_pub_size + 1) + r"\b", "__READ_BOUND__", launcher)
launcher = re.sub(r"\b" + str(old_pub_size) + r"\b", "__PUB_LENGTH__", launcher)
launcher = re.sub(r"\b" + str(old_plan_size) + r"\b", "__PLAN_LENGTH__", launcher)
launcher = launcher.replace("__READ_BOUND__", str(size + 1)).replace("__PUB_LENGTH__", str(size))
launcher = launcher.replace("__PLAN_LENGTH__", str(len(plan_raw)))
launcher = launcher.replace(hashlib.sha256(old_pub_raw).hexdigest(), pub_sha).replace(old_plan_sha, plan_sha)
assert pub_sha in launcher and plan_sha in launcher
ast.parse(pub_raw)
ast.parse(launcher)
NEW.mkdir()
for name, raw in (("plan.json", plan_raw), ("publish.py", pub_raw), ("launch_admin.py", launcher.encode())):
    with (NEW / name).open("xb") as stream:
        stream.write(raw)
record = {"schema": "r56-direct-v20-publication-stage/1", "state": "PREPARED_NOT_PUBLISHED",
          "target": str(TARGET), "files": 16, "directories": 1, "payload_bytes": 309355,
          "plan_bytes": len(plan_raw), "plan_sha256": plan_sha, "publisher_bytes": len(pub_raw),
          "publisher_sha256": pub_sha, "launcher_sha256": hashlib.sha256(launcher.encode()).hexdigest(),
          "loader_default_closed": True, "formal_native_starts": 0, "formal_authority": False}
with (NEW / "stage_actual.json").open("x", encoding="utf-8") as stream:
    json.dump(record, stream, indent=2)
    stream.write("\n")
print(json.dumps(record))
