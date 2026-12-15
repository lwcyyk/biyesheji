"""Derive a distinct import-only mapping fixture for two compression modules."""
import ast
import hashlib
from pathlib import Path

here = Path(__file__).resolve().parent
prior = here.parent / "R56_DIRECT_V9_FOUR_ROLE_MAPPING_V1"
child_raw = (prior / "child_loader.py").read_bytes()
parent_raw = (prior / "parent.py").read_bytes()
component_raw = (prior / "component.py").read_bytes()
assert hashlib.sha256(child_raw).hexdigest() == "d1b236e62d845fba3eab79811f37121b5d63a5043cc3f0ab03814b07774f3a48"
assert hashlib.sha256(parent_raw).hexdigest() == "ead603dc823e99f02a4244dd2a65dfbf3e301f7f2f291fc02ed05bd32f12f72a"
assert hashlib.sha256(component_raw).hexdigest() == "a8ff469f5595bf870b66d55453f175769f349af9271299690c0c4d5a27f57d59"

def once(text, old, new):
    assert text.count(old) == 1, old[:100]
    return text.replace(old, new, 1)

child = child_raw.decode("utf-8")
child = once(child, 'sys.argv[1] in ("ROOT", "H", "L", "W")', 'sys.argv[1] == "W"')
child = once(child, 'assert "ctypes" not in sys.modules\n\ndef call(op, *args):',
             'import shutil\nimport bz2\nimport lzma\nassert "ctypes" not in sys.modules\n\ndef call(op, *args):')
child = once(child, 'wire = sys.stdin.buffer.readline(32769)\n',
             'print(json.dumps({"phase": "IMAGE_CENSUS", "images": images}, ensure_ascii=True), flush=True)\nwire = sys.stdin.buffer.readline(32769)\n')
child = once(child, 'len(sections) == 17 and len({row["path"].casefold() for row in sections}) == 17',
             'len(sections) == 19 and len({row["path"].casefold() for row in sections}) == 19')
child = once(child, 'ordinary child; code initialization occurs before image comparison; full custody and work remain unproved',
             'ordinary import-only compression fixture; no W workload or formal admission')
ast.parse(child)
with (here / "child_loader.py").open("x", encoding="utf-8", newline="\n") as fp:
    fp.write(child)

parent = parent_raw.decode("utf-8")
parent = once(parent, 'READBACK = GOAL / "R56_DIRECT_V9_INDEPENDENT_READBACK_V1" / "actual.json"\n',
              'READBACK = GOAL / "R56_DIRECT_V9_INDEPENDENT_READBACK_V1" / "actual.json"\nSIX = GOAL / "R56_DIRECT_V9_WORKLOAD_GAP_V1" / "six_source_actual.json"\n')
parent = once(parent, 'expected[READBACK] = "be9ea19eb8609dd353a7a59bff36724776824b2b1359a52d28698880d3672125"\n',
              'expected[READBACK] = "be9ea19eb8609dd353a7a59bff36724776824b2b1359a52d28698880d3672125"\nexpected[SIX] = "3934fb222900c8a11e3a8b482f6bfbf0964ef31a2488387eced53870956ee4ea"\n')
parent = once(parent, 'source_images = loader["rows"]["ROOT"]["worker"]["image_observation"]["images"]\nassert len(source_images) == 17\n',
              '''source_images = list(loader["rows"]["ROOT"]["worker"]["image_observation"]["images"])
six = json.loads(SIX.read_text(encoding="utf-8"))
assert six["state"] == "PASS_SCOPED_READBACK"
extensions = [row for row in six["source_rows"] if row["module"] in ("_bz2", "_lzma")]
assert len(extensions) == 2
source_images.extend({"path": row["path"]} for row in extensions)
assert len(source_images) == 19
''')
parent = once(parent, 'assert len(rows) == len(sections) == len(source_handles) == 17',
              'assert len(rows) == len(sections) == len(source_handles) == 19')
parent = once(parent, 'for role in ("ROOT", "H", "L", "W"):', 'for role in ("W",):')
parent = once(parent, 'len(mapped) == 17 and len(finals) == 1', 'len(mapped) == 19 and len(finals) == 1')
parent = once(parent, 'assert len(children) == 4', 'assert len(children) == 1')
parent = once(parent, 'ordinary keeper, protected V9 ABI and protected system/runtime images; no preexisting-writer exclusion, full source custody or formal entry',
              'ordinary keeper and one compression import-only child; no W workload, full source closure or formal entry')
ast.parse(parent)
with (here / "parent.py").open("x", encoding="utf-8", newline="\n") as fp:
    fp.write(parent)

component = component_raw.decode("utf-8")
component = once(component, 'len(parent.get("sources", [])) == 17 and len(parent.get("children", {})) == 4',
                 'len(parent.get("sources", [])) == 19 and len(parent.get("children", {})) == 1')
component = once(component, 'one ordinary keeper and four non-formal V9 probes; full preinitialization custody remains unproved',
                 'one ordinary keeper and one compression import-only child; no W workload or formal work')
ast.parse(component)
with (here / "component.py").open("x", encoding="utf-8", newline="\n") as fp:
    fp.write(component)
print("COMPRESSION_MAPPING_DERIVED_AST_PASS")
