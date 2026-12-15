"""Derive a one-W keeper for the held-source local-surrogate workload."""
import ast
import hashlib
from pathlib import Path

here = Path(__file__).resolve().parent
prior = here.parent / "R56_DIRECT_V9_PREINIT_CUSTODY_V1"
parent_raw, component_raw = (prior / "parent.py").read_bytes(), (prior / "component.py").read_bytes()
assert hashlib.sha256(parent_raw).hexdigest() == "97c75fbd620d4c49d4fa95a4e205de8ea92b1cb956956111aa111e5850300ec9"
assert hashlib.sha256(component_raw).hexdigest() == "d7aed8d0258b672691931588aba5b206af118249139f66769b0cdfba8504239d"
plan_sha = hashlib.sha256((here / "source_plan.json").read_bytes()).hexdigest()
child_sha = hashlib.sha256((here / "child_loader.py").read_bytes()).hexdigest()

def once(text, old, new):
    assert text.count(old) == 1, old[:100]
    return text.replace(old, new, 1)

parent = parent_raw.decode("utf-8")
parent = once(parent, "c14dd636050181f2c05236b56aa5b028bdc5792488710b6102aa31af44aeff83", plan_sha)
parent = once(parent, "e86756396c6891d50611618c6e1897f3cb8e3fe92127065029549189dd9de0ad", child_sha)
parent = once(parent, 'source_plan["source_count"] == 70', 'source_plan["source_count"] == 72')
parent = once(parent, 'len(extra_rows) == len(extra_handles) == 70', 'len(extra_rows) == len(extra_handles) == 72')
parent = once(parent, 'for role in ("ROOT", "H", "L", "W"):', 'for role in ("W",):')
parent = once(parent, 'assert len(children) == 4', 'assert len(children) == 1')
parent = once(parent, 'process.communicate(input=wire, timeout=30)', 'process.communicate(input=wire, timeout=120)')
parent = once(parent, 'ordinary keeper, 17 protected images and 70 source observations including an unprotected fixture; no full closure, preexisting-writer exclusion or formal entry',
              'ordinary keeper and one W local-surrogate workload; three fixture inputs are unprotected; no formal entry or full dynamic closure')
ast.parse(parent)
with (here / "parent.py").open("x", encoding="utf-8", newline="\n") as fp:
    fp.write(parent)

component = component_raw.decode("utf-8")
component = once(component, 'len(parent.get("additional_sources", [])) == 70', 'len(parent.get("additional_sources", [])) == 72')
component = once(component, 'len(parent.get("children", {})) == 4', 'len(parent.get("children", {})) == 1')
component = once(component, 'one ordinary keeper with image and observed-subset source pins; full preinitialization closure remains unproved',
                 'one ordinary keeper and one local-surrogate W workload; full preinitialization closure remains unproved')
ast.parse(component)
with (here / "component.py").open("x", encoding="utf-8", newline="\n") as fp:
    fp.write(component)
print("WORKLOAD_KEEPER_DERIVED_AST_PASS")
