"""Compose the checked B-H reservation into an unreleased V928 derivative."""

import ast
from hashlib import sha256
import json
import os
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def reference(path, raw):
    return {"path": str(path), "bytes": len(raw), "sha256": sha256(raw).hexdigest()}


def pinned(path, digest):
    raw = path.read_bytes()
    record = reference(path, raw)
    assert record["sha256"] == digest, path
    return raw, record


def create(path, raw):
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())


def require_refusal(operation, expected):
    try:
        operation()
    except ValueError as error:
        assert str(error) == expected
        return str(error)
    raise AssertionError("guard did not refuse")


base_path = Path(r"D:\G2-CC02-FormalHostCode-V1\late_bound_manager_plan_v928.py")
base, base_ref = pinned(base_path, "f2840d9fb6345ca258f7f21ac0f4e048bbcfc525105b6354903b4f68e3150356")
control_path = ROOT / "G2_V969_NATIVE_JOINT_BH_OWNER_RESERVATION_V1" / "joint_bh_reservation.py"
control, control_ref = pinned(control_path, "4a7f6b6fdb5f5b35b941c706679877d01909ed879cf36f4f3c2d2ab7825e22d5")
guard_functions = control[control.index(b"def local_retention"):].rstrip()

integration = b'''

BH_NONLOCAL_GROUPS = {
    "native_chain_receipts", "issuer_raw_and_trace", "keeper_raw",
    "precommit_documents", "independent_start_document", "authority_and_outer_records",
}


def require_native_joint_bh(approved_r7, manager_limits, observer_limits):
    """Consume the R7 row in the already authenticated base-plan bytes."""
    require(type(approved_r7) is dict and set(approved_r7) == {"joint_retained_bytes", "nonlocal_retained_bytes"},
            "LATE_PLAN_BH_APPROVED_ROW_REQUIRED")
    nonlocal_groups = approved_r7["nonlocal_retained_bytes"]
    require(type(nonlocal_groups) is dict and set(nonlocal_groups) == BH_NONLOCAL_GROUPS,
            "LATE_PLAN_BH_NONLOCAL_RESERVATION_REQUIRED")
    return require_retention(approved_r7["joint_retained_bytes"], nonlocal_groups, manager_limits, observer_limits)
'''

source = base.decode("utf-8").replace("\r\n", "\n").encode("utf-8")
boundary = b"\n\ndef bind_manager_plan("
assert source.count(boundary) == 1
source = source.replace(boundary, b"\n\n" + guard_functions + integration + boundary, 1)
budget = b'    transport = require_manager_transport_reservation(plan[\'manager_limits\'])\n'
assert source.count(budget) == 1
source = source.replace(budget, budget + b'    require_native_joint_bh(resources["R7"], plan["manager_limits"], formal["observer_limits"])\n', 1)
candidate_path = HERE / "late_bound_manager_plan_v985.py"
compiled = compile(source, str(candidate_path), "exec")
ns = {"__name__": "_v985_internal_validation", "__file__": str(candidate_path)}
exec(compiled, ns)

tree = ast.parse(source, str(candidate_path))
binder, = (node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "bind_manager_plan")
positions = {}
for call in (node for node in ast.walk(binder) if isinstance(node, ast.Call)):
    target = call.func
    label = target.id if isinstance(target, ast.Name) else target.attr if isinstance(target, ast.Attribute) else ""
    if label in ("require_manager_transport_reservation", "require_native_joint_bh", "verify_original", "bounded_canonical"):
        assert label not in positions
        positions[label] = call.lineno
assert positions["require_manager_transport_reservation"] < positions["require_native_joint_bh"] < positions["verify_original"] < positions["bounded_canonical"]

nonlocal_groups = {name: 1 for name in sorted(ns["BH_NONLOCAL_GROUPS"])}
manager = {"R7": {"retained_bytes": 8193}}
observer = {"R7": {"retained_bytes": 73728}}
capacity = 8193 + 73728 + sum(nonlocal_groups.values())
approval = {"joint_retained_bytes": capacity, "nonlocal_retained_bytes": nonlocal_groups}
test = ns["require_native_joint_bh"]
fits = test(approval, manager, observer)
assert fits["remaining_bytes"] == 0
one_extra = {**approval, "nonlocal_retained_bytes": {**nonlocal_groups, "independent_start_document": 2}}
missing_start = {**approval, "nonlocal_retained_bytes": {name: width for name, width in nonlocal_groups.items()
                                                       if name != "independent_start_document"}}
unknown_row = {**approval, "nonlocal_retained_bytes": {**nonlocal_groups, "authority_and_outer_records": None}}
cases = {
    "exact_fit": fits,
    "one_byte_over": require_refusal(lambda: test(one_extra, manager, observer), "NATIVE_BH_JOINT_CAPACITY"),
    "missing_independent_start": require_refusal(lambda: test(missing_start, manager, observer), "LATE_PLAN_BH_NONLOCAL_RESERVATION_REQUIRED"),
    "unknown_authority_width": require_refusal(lambda: test(unknown_row, manager, observer), "NATIVE_BH_FIXED_SLOT_REQUIRED"),
    "legacy_scalar": require_refusal(lambda: test(capacity, manager, observer), "LATE_PLAN_BH_APPROVED_ROW_REQUIRED"),
    "missing_observer_reserved_limit": require_refusal(lambda: test(approval, manager, {"R7": None}), "NATIVE_BH_OWNER_LIMIT_REQUIRED"),
}

prior_route = ROOT / "G2_V939_CURRENT_WINDOWS_SOURCE_PROVENANCE_V1" / "UNAPPROVED_MANAGER_BASE_CURRENT_WINDOWS.json"
draft_bytes, draft_ref = pinned(prior_route, "a9e8bb4e793227c6a9da20406374ca0eddbbb30cdc942e6c242798f079070674")
draft = json.loads(draft_bytes)
assert draft["formal_approved_resources"]["R7"] is None and draft["dispatch_enabled"] is False


class Unavailable:
    def __getattr__(self, name):
        raise AssertionError(f"V985 unexpectedly accessed live input {name}")


blocked = require_refusal(lambda: ns["bind_manager_plan"](
    *([Unavailable()] * 3), draft_bytes, draft_ref["sha256"], *([Unavailable()] * 4)),
    "LATE_PLAN_EXISTING_DISPATCH_SCOPE")
create(candidate_path, source)
result = {
    "schema": "g2-v985-native-late-plan-joint-bh/1", "state": "LATE_PLAN_PREPUBLICATION_JOINT_BH_GATE_CHECKED",
    "protected_base": base_ref, "checked_reservation_component": control_ref, "current_unapproved_base": draft_ref,
    "candidate": reference(candidate_path, source), "candidate_protected_leaf": candidate_path.name,
    "placement": positions, "controls": cases, "existing_unapproved_refusal": blocked,
    "formal_R7_approved": None, "formal_dispatch_allowed": False,
    "formal_native_starts": 0, "formal_native_remaining": 1, "published": False,
    "protected_writes": 0, "role_starts": 0, "automatic_retries": 0,
    "scope": "Only worktree structure and pure arithmetic fixture. Actual complete group limits and issuer approval remain required.",
}
create(HERE / "late_plan_bh_controls.actual.json", (json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
print(json.dumps({"state": result["state"], "cases": len(cases), "existing_unapproved_refusal": blocked,
                  "one_byte_over": cases["one_byte_over"]}))
