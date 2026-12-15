"""Prepare a one-shot protected publication plan from existing V3 publisher."""
import ast
import datetime
import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
goal = here.parent
previous = goal / "R56_ROOT_SOURCE_PUBLICATION_V3"
source = goal / "R56_W_DRIVER_BOUNDED_READ_V13" / "fixture"
stage_raw = (source.parent / "fixture_stage.json").read_bytes()
stage = json.loads(stage_raw)
base_plan_raw = (previous / "plan.json").read_bytes()
base_publisher_raw = (previous / "publish.py").read_bytes()
base_launcher_raw = (previous / "launch_admin.py").read_bytes()
assert hashlib.sha256(base_plan_raw).hexdigest() == "cf15e1445432aa1be4ccfbaf1bc8eb95166554bc7f3652ba71f25acf46dd8a8d"
assert hashlib.sha256(base_publisher_raw).hexdigest() == "cba13efdf29effbca475999694526442097ad87a0bdca7ce2369221d99f48d4d"
assert hashlib.sha256(base_launcher_raw).hexdigest() == "0bd0fe95d229f720e13febebfec65a0fb0faabe8f401671d9e1af42816626ecf"
target = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V13")
assert not target.exists() and len(stage["objects"]) == 16
objects, seen = [], set()
for row in stage["objects"]:
    name = row["leaf"]
    assert name and Path(name).name == name and name.casefold() not in seen
    seen.add(name.casefold())
    data = (source / name).read_bytes()
    assert len(data) == row["bytes"] and hashlib.sha256(data).hexdigest() == row["sha256"]
    objects.append({"relative": name, "source": str(source / name), "target": str(target / name),
                    "bytes": len(data), "sha256": row["sha256"]})
assert sum(row["bytes"] for row in objects) == 306275
loader_tree = ast.parse((source / "direct_loader.py").read_bytes())
gate = next(n.value for n in loader_tree.body if isinstance(n, ast.Assign)
            and any(isinstance(t, ast.Name) and t.id == "_QUALIFIED_LOADER_READY" for t in n.targets))
assert isinstance(gate, ast.Constant) and gate.value is False
plan = json.loads(base_plan_raw)
plan.update(created_at=datetime.datetime.now().astimezone().isoformat(), directories=[str(target)],
            directories_count=1, files=len(objects), payload_bytes=sum(x["bytes"] for x in objects),
            source_files=objects, source_root=str(source), target_root=str(target), state="PENDING_EXECUTION")
plan_raw = (json.dumps(plan, ensure_ascii=True, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
plan_sha = hashlib.sha256(plan_raw).hexdigest()

def once(text, old, new):
    assert text.count(old) == 1, old[:100]
    return text.replace(old, new, 1)

publisher = base_publisher_raw.decode("utf-8").replace("\r\n", "\n")
publisher = once(publisher, "PLAN_BYTES = 2138", "PLAN_BYTES = " + str(len(plan_raw)))
publisher = once(publisher, 'PLAN_SHA = "cf15e1445432aa1be4ccfbaf1bc8eb95166554bc7f3652ba71f25acf46dd8a8d"', 'PLAN_SHA = "' + plan_sha + '"')
publisher = once(publisher, "PUBLISHER_BYTES = 11985", "PUBLISHER_BYTES = __SELF_SIZE__")
publisher = once(publisher, r"D:\G2-CC02-FormalHostCode-V1\G2_R56_ROOT_SOURCE_V3", str(target))
publisher = once(publisher, 'len(rows) != 3 or plan["files"] != 3', 'len(rows) != 16 or plan["files"] != 16')
publisher = once(publisher, 'plan["payload_bytes"] != 197483 or sum(row["bytes"] for row in rows) != 197483',
                 'plan["payload_bytes"] != 306275 or sum(row["bytes"] for row in rows) != 306275')
publisher = once(publisher, 'len(result["files"]) == 3 and len(result["directories"]) == 1',
                 'len(result["files"]) == 16 and len(result["directories"]) == 1')
publisher = once(publisher, '"files": 3, "directories": 1', '"files": 16, "directories": 1')
size = 0
for _ in range(10):
    candidate = publisher.replace("__SELF_SIZE__", str(size))
    new_size = len(candidate.encode("utf-8"))
    if new_size == size:
        break
    size = new_size
else:
    raise RuntimeError("PUBLISHER_LENGTH_FIXED_POINT")
publisher = publisher.replace("__SELF_SIZE__", str(size))
publisher_raw = publisher.encode("utf-8")
assert len(publisher_raw) == size
ast.parse(publisher)
publisher_sha = hashlib.sha256(publisher_raw).hexdigest()

launcher = base_launcher_raw.decode("utf-8").replace("\r\n", "\n")
launcher = once(launcher, r"D:\G2-CC02-FormalHostCode-V1\G2_R56_ROOT_SOURCE_V3", str(target))
assert launcher.count("11985") == 2 and launcher.count("11986") == 1
launcher = launcher.replace("11986", str(size + 1)).replace("11985", str(size))
assert launcher.count("2138") == 2
launcher = launcher.replace("2138", str(len(plan_raw)))
assert launcher.count("cba13efdf29effbca475999694526442097ad87a0bdca7ce2369221d99f48d4d") == 2
launcher = launcher.replace("cba13efdf29effbca475999694526442097ad87a0bdca7ce2369221d99f48d4d", publisher_sha)
assert launcher.count("cf15e1445432aa1be4ccfbaf1bc8eb95166554bc7f3652ba71f25acf46dd8a8d") == 2
launcher = launcher.replace("cf15e1445432aa1be4ccfbaf1bc8eb95166554bc7f3652ba71f25acf46dd8a8d", plan_sha)
launcher = once(launcher, "len(rows) == 3 and len(actual.get", "len(rows) == 16 and len(actual.get")
ast.parse(launcher)

for name, raw in (("plan.json", plan_raw), ("publish.py", publisher_raw), ("launch_admin.py", launcher.encode("utf-8"))):
    with (here / name).open("xb") as fp:
        fp.write(raw)
record = {"schema": "r56-direct-v13-publication-preparation/1", "state": "PREPARED_NOT_LAUNCHED",
          "plan_sha256": plan_sha, "plan_bytes": len(plan_raw), "publisher_sha256": publisher_sha,
          "publisher_bytes": len(publisher_raw), "launcher_sha256": hashlib.sha256(launcher.encode()).hexdigest(),
          "files": len(objects), "payload_bytes": plan["payload_bytes"], "target": str(target),
          "loader_default_closed": True, "formal_native_starts": 0,
          "scope_limit": "preparation plan; actual protected publication, runtime qualification and formal dispatch remain separate"}
with (here / "preparation_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(record, fp, ensure_ascii=False, indent=2)
    fp.write("\n")
print(json.dumps(record, ensure_ascii=True))
