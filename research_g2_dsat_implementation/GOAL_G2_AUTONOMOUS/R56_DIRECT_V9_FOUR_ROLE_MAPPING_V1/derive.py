"""Derive a four-role keeper from the recorded image mapping component."""
import ast
import hashlib
from pathlib import Path

here = Path(__file__).resolve().parent
goal = here.parent
prior = goal / "R56_DIRECT_LOADER_MAPPING_COMPONENT_V1"
parent_raw = (prior / "parent.py").read_bytes()
component_raw = (prior / "component.py").read_bytes()
assert hashlib.sha256(parent_raw).hexdigest() == "c2f1ed491ac686fef67f17f1a4268480353f81d83a41f5d227e5d90d214573d2"
assert hashlib.sha256(component_raw).hexdigest() == "9ea5aeb96c56249b8988612601c985716f40eab3bf9792698b10baf0bf78f7a1"

def once(text, old, new):
    assert text.count(old) == 1, old[:100]
    return text.replace(old, new, 1)

parent = parent_raw.decode("utf-8")
parent = once(parent, 'ABI = GOAL / "R56_ABI_IMAGE_BACKING_COMPONENT_V1" / "build" / "g2_platform_abi.cp312-win_amd64.pyd"',
              'ABI = Path(r"D:\\G2-CC02-FormalHostCode-V1\\G2_R56_DIRECT_SOURCE_V9\\g2_platform_abi.cp312-win_amd64.pyd")')
parent = once(parent, 'PYTHON = Path(r"D:\\G2-CC02-FormalHostCode-V1\\G2_R56_PY312_V1\\python.exe")\n',
              'PYTHON = Path(r"D:\\G2-CC02-FormalHostCode-V1\\G2_R56_PY312_V1\\python.exe")\nPUBLICATION = GOAL / "R56_DIRECT_V9_PROTECTED_PUBLICATION_V1" / "publication.actual.json"\nREADBACK = GOAL / "R56_DIRECT_V9_INDEPENDENT_READBACK_V1" / "actual.json"\n')
parent = once(parent, '}\nfor path, digest in expected.items():',
              '}\nexpected[PUBLICATION] = "80ded054e436200c6bfc13e2d33f8a0b6d6e20c09b85fee0f97bbaf8f803322e"\nexpected[READBACK] = "be9ea19eb8609dd353a7a59bff36724776824b2b1359a52d28698880d3672125"\nfor path, digest in expected.items():')
parent = once(parent, 'runtime = json.loads(RUNTIME.read_text(encoding="utf-8"))\n',
              '''runtime = json.loads(RUNTIME.read_text(encoding="utf-8"))
published = json.loads(PUBLICATION.read_text(encoding="utf-8"))
readback = json.loads(READBACK.read_text(encoding="utf-8"))
assert published["state"] == "PREPARED_READONLY_RUNTIME_TREE" and readback["state"] == "PASS"
abi_row = next(row for row in published["files"] if Path(row["path"]) == ABI)
abi_observation = next(row for row in readback["objects"] if Path(row["path"]) == ABI)
assert abi_row["sha256"] == expected[ABI] == abi_observation["sha256"]
assert abi_row["identity"] == abi_observation["facts"]["identity"]
ABI_ID = abi_row["identity"]
''')
parent = once(parent, 'path, wanted, expected_identity, category = ABI, expected[ABI], None, "UNPROTECTED_CANDIDATE_ABI"',
              'path, wanted, expected_identity, category = ABI, expected[ABI], ABI_ID, "PROTECTED_V9_ABI"')
parent = once(parent, 'for role in ("ROOT", "H", "L"):', 'for role in ("ROOT", "H", "L", "W"):')
parent = once(parent, 'assert len(children) == 3', 'assert len(children) == 4')
parent = once(parent, 'ordinary parent, protected system/runtime files and unprotected ABI candidate; no preexisting-writer exclusion or formal entry',
              'ordinary keeper, protected V9 ABI and protected system/runtime images; no preexisting-writer exclusion, full source custody or formal entry')
ast.parse(parent)
with (here / "parent.py").open("x", encoding="utf-8", newline="\n") as fp:
    fp.write(parent)

component = component_raw.decode("utf-8")
component = once(component, 'len(parent.get("children", {})) == 3', 'len(parent.get("children", {})) == 4')
component = once(component, 'one ordinary keeper and three non-formal probes; loader ABI candidate is not protected',
                 'one ordinary keeper and four non-formal V9 probes; full preinitialization custody remains unproved')
ast.parse(component)
with (here / "component.py").open("x", encoding="utf-8", newline="\n") as fp:
    fp.write(component)
print("DERIVED_KEEPER_AST_PASS")
