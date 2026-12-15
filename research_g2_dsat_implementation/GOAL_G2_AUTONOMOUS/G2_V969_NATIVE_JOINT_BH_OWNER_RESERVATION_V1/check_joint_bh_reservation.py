"""Use the published local guards and actual ordinary files for the joint R7 counterexample."""

import ast
import json
import os
import threading
from hashlib import sha256
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CODE = Path(r"D:\G2-CC02-FormalHostCode-V1")


def pinned(path, digest):
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == digest, path
    return raw, {"path": str(path), "bytes": len(raw), "sha256": digest}


def require(value, issue):
    if not value:
        raise ValueError(issue)


def selected(path, digest, names):
    raw, reference = pinned(path, digest)
    tree = ast.parse(raw, str(path))
    module = ast.Module(body=[node for node in tree.body if getattr(node, "name", None) in names], type_ignores=[])
    assert len(module.body) == len(names)
    ns = {"require": require, "threading": threading}
    exec(compile(module, str(path), "exec"), ns)
    return ns, tree, reference


def encode_write(path, raw):
    with path.open("xb", buffering=0) as stream:
        assert stream.write(raw) == len(raw)
        os.fsync(stream.fileno())


def refused(operation, issue):
    try:
        operation()
    except ValueError as error:
        assert str(error) == issue
        return str(error)
    raise AssertionError("guard unexpectedly accepted")


def limit(width):
    return {"R7": {"retained_bytes": width}}


candidate_path = HERE / "joint_bh_reservation.py"
candidate_raw, candidate_ref = pinned(candidate_path, "4a7f6b6fdb5f5b35b941c706679877d01909ed879cf36f4f3c2d2ab7825e22d5")
candidate = {}
exec(compile(candidate_raw, str(candidate_path), "exec"), candidate)

manager, _, manager_ref = selected(CODE / "management_host.positive_candidate_v928.py",
    "9754141c5bf7117168e015a109e1e87f61d4b874039ac452855e4ab962d4e6d0", {"ManagerRetention"})
observer, observer_tree, observer_ref = selected(CODE / "g2_native_live_observer_v891.py",
    "c6f5b2d2826eabbe072d891ec25cb6025180fcc3a9dbc5271cb7fed2f3fe641b", {"R7ObserverReservation"})
late, _, late_ref = selected(CODE / "late_bound_manager_plan_v928.py",
    "f2840d9fb6345ca258f7f21ac0f4e048bbcfc525105b6354903b4f68e3150356", {"require_manager_transport_reservation"})
late["OWNER_FIELDS"] = ("instances", "work_calls", "tail_calls", "work_read_bytes", "tail_read_bytes", "write_bytes", "starts")
late["MANAGER_TRANSPORT_OWNER"] = "manager_transport"

manager_cap = 8193
observer_cap = 73728
body_cap = 16383
row = {"instances": 1, "starts": 0, "work_calls": 6, "tail_calls": 0,
       "work_read_bytes": 318222, "tail_read_bytes": 0, "write_bytes": 0}
shape = {"R2": {**row, "owners": {"manager_transport": row}}, "R6": {"write_bytes": 0}, **limit(body_cap)}
assert late["require_manager_transport_reservation"](shape) == row

local_dir = HERE / "local_only"
joint_dir = HERE / "joined_guard"
local_dir.mkdir()
joint_dir.mkdir()
manager_local = manager["ManagerRetention"](manager_cap, 1)
observer_local = observer["R7ObserverReservation"](observer_cap)
for name, reservation in (("management.observer.stderr.raw", manager_local), ("observer.issuer.stderr.raw", observer_local)):
    path = local_dir / name
    reservation.charge(path, 8192)
    encode_write(path, b"E" * 8192)

local_widths = {path.name: path.stat().st_size for path in local_dir.iterdir()}
assert sum(local_widths.values()) == 16384
assert manager_local.snapshot()["normal_reserved"] == observer_local.snapshot()["normal_reserved"] == 8192
combined = manager_cap + observer_cap
proof = candidate["retention_proof"](body_cap, {}, limit(manager_cap), limit(observer_cap))
before_create_issue = refused(lambda: candidate["require_retention"](body_cap, {}, limit(manager_cap), limit(observer_cap)),
                              "NATIVE_BH_JOINT_CAPACITY")
assert not any(joint_dir.iterdir())
edge = candidate["require_retention"](combined, {}, limit(manager_cap), limit(observer_cap))
assert edge["remaining_bytes"] == 0
short = refused(lambda: candidate["require_retention"](combined - 1, {}, limit(manager_cap), limit(observer_cap)),
                "NATIVE_BH_JOINT_CAPACITY")
missing = refused(lambda: candidate["require_retention"](combined, {}, limit(manager_cap), limit(None)),
                  "NATIVE_BH_OWNER_LIMIT_REQUIRED")

previous_raw, previous_ref = pinned(ROOT / "G2_V933_CC01_NATIVE_CURRENT_BH_RESERVATION_V1" / "selected_BH_reservation.unapproved.json",
                                     "a977fcb55565b36b4b2a8bce9997ac5e6ab0a5d891db8383e7f6f11cfd922d3d")
doc_raw, doc_ref = pinned(ROOT / "G2_V950_NATIVE_DOCUMENT_WIDTH_EVIDENCE_V1" / "document_width_evidence.unapproved.json",
                          "3cc011b0cdaaa9c4172bec681c705bc5156051da949b346de9c212f0200fcccf")
frontier_raw, frontier_ref = pinned(ROOT / "G2_V960_NATIVE_OBSERVER_RAW_BH_FRONTIER_V1" / "observer_raw_BH_frontier.actual.json",
                                    "b417b6193a2ca20e268e477fcfe02be702627fc98d1e18e03736f3bd3554b7e6")
previous, documents, frontier = map(json.loads, (previous_raw, doc_raw, frontier_raw))
fixed = {leaf: width for group in ("selected_receipt_caps", "issuer_distinct_retention_caps", "keeper_conditional_caps")
         for leaf, width in previous[group].items()}
assert sum(fixed.values()) == previous["selected_native_reservation_bytes"] == 1331771
receivers = documents["documents"]
fixture_documents = {leaf: row["old_physical_synthetic_fixture_bytes"]
                     if row["old_physical_synthetic_fixture_bytes"] is not None else row["receiver_cap_bytes"]
                     for leaf, row in receivers.items()}
assert sum(fixture_documents.values()) == 32509
assert not fixed.keys() & fixture_documents.keys()

capture_caps = {node.args[1].id: ast.literal_eval(node.args[2]) for node in ast.walk(observer_tree)
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "EventCapture"}
assert capture_caps == {"pout": 16384, "perr": frontier["published_local_capture_cap_bytes"]}
observer_normal = sum(previous["observer_result_cap"].values()) + 995 + sum(capture_caps.values())
observer_failure = sum(observer["R7ObserverReservation"].FAILURE_CAPS.values())
manager_normal = sum(previous["manager_observer_raw_caps"].values())
fixture_bound = candidate["retention_proof"](previous["B_H_reference"], {**fixed, **fixture_documents},
                         limit(manager_normal + 1), limit(observer_normal + observer_failure))
full_doc_bound = candidate["retention_proof"](previous["B_H_reference"],
                         {**fixed, **{leaf: row["receiver_cap_bytes"] for leaf, row in receivers.items()}},
                         limit(manager_normal + 1), limit(observer_normal + observer_failure))
assert fixture_bound["remaining_bytes"] == -87324 and full_doc_bound["remaining_bytes"] == -136735

receipt = {
    "schema": "g2-v969-native-joint-BH-owner-reservation/1",
    "state": "CURRENT_LOCAL_GUARDS_CAN_OVERCOMMIT_TESTED_JOINT_GATE_REFUSES",
    "sources": [manager_ref, observer_ref, late_ref, candidate_ref, previous_ref, doc_ref, frontier_ref],
    "ordinary_control": {"prior_R2_R6_gate_returned": True, "combined_body_capacity": body_cap,
        "local_reservations": {"manager": manager_local.snapshot(), "observer": observer_local.snapshot()},
        "old_physical_files": local_widths, "old_physical_bytes": sum(local_widths.values()),
        "joined_gate_issue": before_create_issue, "join_files_created": 0, "proof": proof,
        "exact_limit": edge, "one_byte_short": short, "null_owner": missing},
    "conditional_current_build_account": {
        "existing_native_fixed_slots": fixed, "historical_fixture_documents_with_start_reserve": fixture_documents,
        "manager_stream_caps": previous["manager_observer_raw_caps"], "manager_unknown_comparison_reserve": 1,
        "observer_stream_caps": capture_caps, "observer_fixed_birth_upper": 995,
        "observer_result_slot": previous["observer_result_cap"], "observer_reserved_failure_bytes": observer_failure,
        "fixture_document_widths": fixture_bound, "maximum_receiver_document_widths": full_doc_bound,
        "still_outside_selected_reservation": ["manager control documents", "other observer checkpoints", "other unpriced failure producers"],
        "scope": "Conditional simultaneous reservation comparison. Manager one-byte failure slot is the earlier comparison value and is not a proposed formal failure limit.",
    },
    "formal_R7_approved": None, "actual_formal_overrun": "UNKNOWN",
    "formal_dispatch_allowed": False, "formal_native_starts": 0, "formal_native_remaining": 1,
    "protected_writes": 0, "new_role_starts": 0, "automatic_retries": 0,
}
encode_write(HERE / "owner_retention_controls.actual.json", (json.dumps(receipt, ensure_ascii=False, indent=2) + "\n").encode())
print(json.dumps({"state": receipt["state"], "old_physical_bytes": 16384, "new_creations": 0,
                  "conditional_fixture_document_gap": -fixture_bound["remaining_bytes"],
                  "conditional_full_document_gap": -full_doc_bound["remaining_bytes"]}))
