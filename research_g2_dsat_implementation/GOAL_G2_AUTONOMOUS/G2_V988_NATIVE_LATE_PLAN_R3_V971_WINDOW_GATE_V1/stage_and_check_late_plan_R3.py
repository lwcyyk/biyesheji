"""Bind compiled V971 mandatory named reservations into the offline late-plan candidate."""

import ast
from hashlib import sha256
import json
import os
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def pinned(path, digest):
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == digest, path
    return raw, {"path": str(path), "bytes": len(raw), "sha256": digest}


def store(path, raw):
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    return {"path": str(path), "bytes": len(raw), "sha256": sha256(raw).hexdigest()}


def reject(operation, expected):
    try:
        operation()
    except ValueError as error:
        assert str(error) == expected
        return str(error)
    raise AssertionError("control unexpectedly passed")


floor_path = ROOT / "G2_V987_NATIVE_V971_R3_NATIVE_NAMED_STORAGE_V1" / "compiled_named_storage.actual.json"
raw, compiled_ref = pinned(floor_path, "f4bd2f1d4665e69f9aa82503265a83af5e8ec5bc420bf2390417554ea2f259ec")
measured = json.loads(raw)
assert measured["native_role_starts"] == 0 and measured["formal_R3_approved"] is None
floors = {role: measured["roles"][role]["selected_named_and_stack_reservation_bytes"] for role in ("issuer", "Entry", "ROOT", "S")}
total = sum(floors.values())
assert total == measured["conditional_all_four_native_owners_same_window"]["minimum_selected_reservation_bytes"] == 9023857

candidate_path = ROOT / "G2_V985_NATIVE_LATE_PLAN_JOINT_BH_ADMISSION_V1" / "late_bound_manager_plan_v985.py"
late, late_ref = pinned(candidate_path, "be21a232dca43c09bf26632b74b4f33af0136828f0af8599800cc6f12e2a31bf")
manager_path = Path(r"D:\G2-CC02-FormalHostCode-V1\management_host.positive_candidate_v928.py")
raw_manager, manager_ref = pinned(manager_path, "9754141c5bf7117168e015a109e1e87f61d4b874039ac452855e4ab962d4e6d0")
manager = raw_manager.decode("utf-8")
existing = ast.parse(manager, str(manager_path))
wanted = ("named_capacity_proof", "require_positive_named_capacity")
functions = {node.name: ast.get_source_segment(manager, node) for node in existing.body
             if isinstance(node, ast.FunctionDef) and node.name in wanted}
assert set(functions) == set(wanted)

flow = b'''

def require_current_native_named_reservation(plan):
    proof = require_positive_named_capacity(plan, plan["manager_limits"])
    named = plan["native_named_data"]
    owner_bytes = named["owner_bytes"]
    require(all(type(owner_bytes.get(role)) is int and owner_bytes[role] >= floor
                for role, floor in NATIVE_CURRENT_ROLE_R3_FLOORS.items()),
            "LATE_PLAN_NATIVE_R3_ROLE_FLOOR")
    require(any(NATIVE_CURRENT_ROLE_R3_FLOORS.keys() <= members.keys()
                for members in named["windows"].values()), "LATE_PLAN_NATIVE_R3_RELEASE_WINDOW")
    return proof
'''
binding = b"\n\ndef bind_manager_plan("
assert late.count(binding) == 1
projection = ("\n\n".join(functions[name] for name in wanted)).encode("utf-8")
late = late.replace(binding, b"\n\n" + projection + b"\n\nNATIVE_CURRENT_ROLE_R3_FLOORS = " +
                    repr(floors).encode("ascii") + flow + binding, 1)
insertion = b'    require_native_joint_bh(resources["R7"], plan["manager_limits"], formal["observer_limits"])\n'
assert late.count(insertion) == 1
late = late.replace(insertion, insertion + b"    require_current_native_named_reservation(plan)\n", 1)
output = HERE / "late_bound_manager_plan_v988.py"
compiled = compile(late, str(output), "exec")
ns = {"__name__": "_v988_candidate_controls", "__file__": str(output)}
exec(compiled, ns)
tree = ast.parse(late, str(output))
binder, = (node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "bind_manager_plan")
positions = {}
for call in (node for node in ast.walk(binder) if isinstance(node, ast.Call)):
    target = call.func
    label = target.id if isinstance(target, ast.Name) else target.attr if isinstance(target, ast.Attribute) else ""
    if label in ("require_native_joint_bh", "require_current_native_named_reservation", "verify_original", "bounded_canonical"):
        assert label not in positions
        positions[label] = call.lineno
assert positions["require_native_joint_bh"] < positions["require_current_native_named_reservation"] < positions["verify_original"] < positions["bounded_canonical"]

registration = {role: 1 for role in ("manager", "observer", "authority")}
owners = {**floors, **{role: 100 for role in registration}}
one_native_window = {role: 1 for role in floors}

def plan(limit, budgets, windows):
    return {"manager_limits": {"R3": {"named_bytes": limit}},
            "native_named_data": {"owner_bytes": budgets, "windows": windows}}

fit = plan(total, owners, {"registration": registration, "native_release": one_native_window})
split = plan(total, owners, {"registration": registration, "issuer_only": {"issuer": 1},
                              "downstream_only": {role: 1 for role in floors if role != "issuer"}})
smaller_cap = plan(total - 1, owners, fit["native_named_data"]["windows"])
smaller_role = plan(total, {**owners, "ROOT": owners["ROOT"] - 1}, fit["native_named_data"]["windows"])
test = ns["require_current_native_named_reservation"]
original_gate = ns["require_positive_named_capacity"]
assert original_gate(split, split["manager_limits"])["capacity_satisfied"]

cases = {"exact_fit": test(fit),
    "split_old_gate_arithmetic": original_gate(split, split["manager_limits"]),
    "split_release_window": reject(lambda: test(split), "LATE_PLAN_NATIVE_R3_RELEASE_WINDOW"),
    "one_byte_short": reject(lambda: test(smaller_cap), "POSITIVE_MANAGER_NAMED_JOINT_CAPACITY"),
    "one_byte_role_under_reserved": reject(lambda: test(smaller_role), "LATE_PLAN_NATIVE_R3_ROLE_FLOOR")}
assert cases["exact_fit"]["remaining_named_bytes"] == 0

draft_path = ROOT / "G2_V939_CURRENT_WINDOWS_SOURCE_PROVENANCE_V1" / "UNAPPROVED_MANAGER_BASE_CURRENT_WINDOWS.json"
draft, draft_ref = pinned(draft_path, "a9e8bb4e793227c6a9da20406374ca0eddbbb30cdc942e6c242798f079070674")
assert json.loads(draft)["dispatch_enabled"] is False

class Unavailable:
    def __getattr__(self, name):
        raise AssertionError(f"V988 unexpectedly accessed {name}")

unchanged = reject(lambda: ns["bind_manager_plan"](*([Unavailable()] * 3), draft, draft_ref["sha256"],
                                                   *([Unavailable()] * 4)), "LATE_PLAN_EXISTING_DISPATCH_SCOPE")
candidate = store(output, late)
result = {
    "schema": "g2-v988-native-late-plan-current-role-R3/1",
    "state": "CURRENT_NATIVE_ROLE_R3_WINDOW_CANDIDATE_BEFORE_PLAN_PUBLICATION",
    "prior_late_plan": late_ref, "current_manager_arithmetic": manager_ref, "compiled_native_role_floors": compiled_ref,
    "candidate": candidate, "positions": positions, "cases": cases, "native_only_required_bytes_for_control": total,
    "existing_draft": draft_ref, "existing_draft_refusal": unchanged,
    "formal_window_observed": False, "formal_R3_approved": None, "formal_dispatch_allowed": False,
    "formal_native_starts": 0, "formal_native_remaining": 1, "roles_started": 0, "protected_writes": 0,
    "current_context": "Preserve the registration requirement separately. This adds four Native process reservation floors and a common release window; complete owner overlaps still need live evidence.",
}
store(HERE / "late_plan_R3_controls.actual.json", (json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
print(json.dumps({"state": result["state"], "native_same_window_selected_bytes": total,
                  "split_window": cases["split_release_window"], "unapproved": unchanged}))
