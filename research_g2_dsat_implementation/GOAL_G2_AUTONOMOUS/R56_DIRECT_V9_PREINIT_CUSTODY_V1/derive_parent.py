"""Extend the V307 keeper to pin the observed source subset before birth."""
import ast
import hashlib
from pathlib import Path

here = Path(__file__).resolve().parent
prior = here.parent / "R56_DIRECT_V9_FOUR_ROLE_MAPPING_V1"
parent_raw, component_raw = (prior / "parent.py").read_bytes(), (prior / "component.py").read_bytes()
assert hashlib.sha256(parent_raw).hexdigest() == "ead603dc823e99f02a4244dd2a65dfbf3e301f7f2f291fc02ed05bd32f12f72a"
assert hashlib.sha256(component_raw).hexdigest() == "a8ff469f5595bf870b66d55453f175769f349af9271299690c0c4d5a27f57d59"
plan_sha = hashlib.sha256((here / "source_plan.json").read_bytes()).hexdigest()
child_sha = hashlib.sha256((here / "child_loader.py").read_bytes()).hexdigest()

def once(text, old, new):
    assert text.count(old) == 1, old[:100]
    return text.replace(old, new, 1)

parent = parent_raw.decode("utf-8")
parent = once(parent, 'READBACK = GOAL / "R56_DIRECT_V9_INDEPENDENT_READBACK_V1" / "actual.json"\n',
              'READBACK = GOAL / "R56_DIRECT_V9_INDEPENDENT_READBACK_V1" / "actual.json"\nSOURCE_PLAN = HERE / "source_plan.json"\nCHILD = HERE / "child_loader.py"\n')
parent = once(parent, 'expected[READBACK] = "be9ea19eb8609dd353a7a59bff36724776824b2b1359a52d28698880d3672125"\n',
              'expected[READBACK] = "be9ea19eb8609dd353a7a59bff36724776824b2b1359a52d28698880d3672125"\nexpected[SOURCE_PLAN] = "' + plan_sha + '"\nexpected[CHILD] = "' + child_sha + '"\n')
parent = once(parent, 'readback = json.loads(READBACK.read_text(encoding="utf-8"))\n',
              'readback = json.loads(READBACK.read_text(encoding="utf-8"))\nsource_plan = json.loads(SOURCE_PLAN.read_text(encoding="utf-8"))\nassert source_plan["state"] == "OBSERVED_SUBSET_ONLY" and source_plan["source_count"] == 70\n')
parent = once(parent, 'source_handles, sections, rows, children = [], [], [], {}\n',
              'source_handles, sections, rows, children = [], [], [], {}\nextra_handles, extra_rows = [], []\n')
anchor = '    assert len(rows) == len(sections) == len(source_handles) == 17\n'
extra = '''    assert len(rows) == len(sections) == len(source_handles) == 17
    image_paths = {row["path"].casefold() for row in rows}
    for reference in source_plan["sources"]:
        path = Path(reference["path"])
        assert str(path).casefold() not in image_paths
        with ledger._lock:
            handle, facts = hash_and_pin(api, path, reference["sha256"], require_unique_link=False)
            extra_handles.append(handle)
        assert facts["bytes"] == reference["bytes"]
        descriptor = api.descriptor(handle)
        mask = api.allowed_mask(handle, descriptor["raw"], subject)
        if reference["category"] != "UNPROTECTED_FIXTURE":
            assert facts["identity"] == reference["expected_identity"]
            assert descriptor["protected"] and descriptor["owner"] in (
                "S-1-5-18", "S-1-5-32-544", "S-1-5-80-956008885-3418522649-1831038044-1853292631-2271478464")
            assert not (mask & 0xD0156)
        extra_rows.append({"path": str(path), "identity": facts["identity"], "bytes": facts["bytes"],
                           "sha256": facts["sha256"], "owner": descriptor["owner"],
                           "protected": descriptor["protected"], "ordinary_mask": mask,
                           "category": reference["category"]})
    assert len(extra_rows) == len(extra_handles) == 70
'''
parent = once(parent, anchor, extra)
old = '''            wire = json.dumps({"sections": [{"path": row["path"], "identity": row["identity"], "handle": dup.value}
                                            for row, dup in zip(rows, duplicates)]}, separators=(",", ":")).encode("utf-8") + b"\\n"
'''
new = '''            wire = json.dumps({"sections": [{"path": row["path"], "identity": row["identity"], "handle": dup.value}
                                            for row, dup in zip(rows, duplicates)],
                               "source_paths": [row["path"] for row in rows + extra_rows]},
                              separators=(",", ":")).encode("utf-8") + b"\\n"
            assert len(wire) <= 32768
'''
parent = once(parent, old, new)
old = '''    for handle, row in zip(source_handles, rows):
        api.source_end_identity(handle, {"identity": row["identity"], "bytes": row["bytes"]})
    result.update(state="PASS_SCOPED_COMPONENT", sources=rows, children=children,
                  source_handles_held_through_all_children=True, section_handles_held_through_all_children=True)
'''
new = '''    for handle, row in zip(source_handles, rows):
        api.source_end_identity(handle, {"identity": row["identity"], "bytes": row["bytes"]})
    for handle, row in zip(extra_handles, extra_rows):
        api.source_end_identity(handle, {"identity": row["identity"], "bytes": row["bytes"]})
    result.update(state="PASS_SCOPED_COMPONENT", sources=rows, additional_sources=extra_rows, children=children,
                  source_handles_held_through_all_children=True, section_handles_held_through_all_children=True,
                  additional_sources_held_through_all_children=True)
'''
parent = once(parent, old, new)
parent = once(parent, '"source_count": len(rows), "child_roles": list(children)',
              '"source_count": len(rows), "extra_source_count": len(extra_rows), "child_roles": list(children)')
parent = once(parent, 'ordinary keeper, protected V9 ABI and protected system/runtime images; no preexisting-writer exclusion, full source custody or formal entry',
              'ordinary keeper, 17 protected images and 70 source observations including an unprotected fixture; no full closure, preexisting-writer exclusion or formal entry')
ast.parse(parent)
with (here / "parent.py").open("x", encoding="utf-8", newline="\n") as fp:
    fp.write(parent)

component = component_raw.decode("utf-8")
component = once(component, 'len(parent.get("sources", [])) == 17 and len(parent.get("children", {})) == 4 and',
                 'len(parent.get("sources", [])) == 17 and len(parent.get("additional_sources", [])) == 70 and\n          parent.get("additional_sources_held_through_all_children") is True and len(parent.get("children", {})) == 4 and')
component = once(component, 'one ordinary keeper and four non-formal V9 probes; full preinitialization custody remains unproved',
                 'one ordinary keeper with image and observed-subset source pins; full preinitialization closure remains unproved')
ast.parse(component)
with (here / "component.py").open("x", encoding="utf-8", newline="\n") as fp:
    fp.write(component)
print("PARENT_DERIVED_AST_PASS")
