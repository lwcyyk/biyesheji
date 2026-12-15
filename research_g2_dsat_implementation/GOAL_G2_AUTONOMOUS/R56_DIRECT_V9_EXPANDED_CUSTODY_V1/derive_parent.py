"""Build a four-role import-only keeper from the failure-record successor."""
import ast
import hashlib
from pathlib import Path

here = Path(__file__).resolve().parent
goal = here.parent
source = goal / "R56_DIRECT_V9_WORKLOAD_GAP_V1" / "supervisor_candidate.py.txt"
raw = source.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "ff348117f3d481a52988a05ea1f4ac9e67a567c28ae1f1921232158ea9542707"
component_raw = (goal / "R56_DIRECT_V9_PREINIT_CUSTODY_V1" / "component.py").read_bytes()
assert hashlib.sha256(component_raw).hexdigest() == "d7aed8d0258b672691931588aba5b206af118249139f66769b0cdfba8504239d"
plan_sha = hashlib.sha256((here / "source_plan.json").read_bytes()).hexdigest()
child_sha = hashlib.sha256((here / "child_loader.py").read_bytes()).hexdigest()

def once(text, old, new):
    assert text.count(old) == 1, old[:100]
    return text.replace(old, new, 1)

parent = raw.decode("utf-8")
parent = once(parent, "edb6246a556c0791c8527adf9f59b1ac5b6c86f90d8ff43d14f4f0b33e787f7c", plan_sha)
parent = once(parent, "89a104e3dccdd4a97d0553465c4ca855c0c66ebf32ce9feef103fd3e38fd62f2", child_sha)
parent = once(parent, 'source_plan["source_count"] == 72', 'source_plan["source_count"] == 74')
parent = once(parent, 'source_images = loader["rows"]["ROOT"]["worker"]["image_observation"]["images"]\nassert len(source_images) == 17\n',
              '''source_images = list(loader["rows"]["ROOT"]["worker"]["image_observation"]["images"])
assert len(source_images) == 17 and len(source_plan["additional_images"]) == 2
source_images.extend({"path": row["path"]} for row in source_plan["additional_images"])
assert len(source_images) == 19
''')
parent = once(parent, 'len(rows) == len(sections) == len(source_handles) == 17',
              'len(rows) == len(sections) == len(source_handles) == 19')
parent = once(parent, 'len(extra_rows) == len(extra_handles) == 72', 'len(extra_rows) == len(extra_handles) == 74')
parent = once(parent, 'for role in ("W",):', 'for role in ("ROOT", "H", "L", "W"):')
parent = once(parent, 'process.communicate(input=wire, timeout=120)', 'process.communicate(input=wire, timeout=30)')
parent = once(parent, 'len(mapped) == 17 and len(finals) == 1', 'len(mapped) == 19 and len(finals) == 1')
parent = once(parent, 'assert len(children) == 1', 'assert len(children) == 4')
parent = once(parent, 'ordinary keeper and one W local-surrogate workload; three fixture inputs are unprotected; no formal entry or full dynamic closure',
              'ordinary keeper and four import-only children; one fixture source is unprotected; no failed W retry or formal entry')
ast.parse(parent)
with (here / "parent.py").open("x", encoding="utf-8", newline="\n") as fp:
    fp.write(parent)

component = component_raw.decode("utf-8")
component = once(component, 'len(parent.get("sources", [])) == 17 and len(parent.get("additional_sources", [])) == 70',
                 'len(parent.get("sources", [])) == 19 and len(parent.get("additional_sources", [])) == 74')
component = once(component, 'one ordinary keeper with image and observed-subset source pins; full preinitialization closure remains unproved',
                 'one ordinary keeper and four import-only children; no failed W retry or complete closure')
ast.parse(component)
with (here / "component.py").open("x", encoding="utf-8", newline="\n") as fp:
    fp.write(component)
print("EXPANDED_KEEPER_DERIVED_AST_PASS")
