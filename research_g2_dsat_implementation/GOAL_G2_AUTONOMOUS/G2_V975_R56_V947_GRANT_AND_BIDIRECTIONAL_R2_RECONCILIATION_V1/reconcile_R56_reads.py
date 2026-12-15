"""Recover omitted named read requests from the successful V947 original records."""

import ast
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def read_exact(path, digest):
    body = path.read_bytes()
    assert sha256(body).hexdigest() == digest, path
    return body, {"path": str(path), "bytes": len(body), "sha256": digest}


def load_json(path, digest):
    raw, ref = read_exact(path, digest)
    return json.loads(raw), ref


chain_dir = ROOT / "G2_V947_R56_V941_CURRENT_SERIAL_LEASE_CHAIN_V1"
chain, chain_ref = load_json(chain_dir / "nested_chain.actual.json",
                            "61634cce7f5f4f7e5c3e4c9c2fcbb3f9d56a60cee629ed9da8b7ea8238a7b722")
acceptance, acceptance_ref = load_json(chain_dir / "independent_acceptance.actual.json",
                        "46025c05add62713e3ccdb83cdc6147cbe6bebee681528f342d1a3712f89f020")
prior, prior_ref = load_json(ROOT / "G2_V949_R56_V947_READ_ATTRIBUTION_UNAPPROVED_V1" / "read_attribution.unapproved.json",
                            "a79155c4d4ab315474e9d506dc3e1411aa0bf92336f2d02295d48858abdb671f")
controller, controller_ref = read_exact(chain_dir / "check_full_chain.py",
                           "c2b3d620a8449da21a0c92605406899a31321d2b1235489001ca6470ed2394ae")
w_entry, w_entry_ref = read_exact(chain_dir / "W_entry.py",
                           "2909a5a78c837b3bbe1d0deb9fdf9a7db03165c8e0f56cd2d6ea068e9ee4a4ff")
grant_path = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V941\dual_origin_grant.py")
grant, grant_ref = read_exact(grant_path, "1e62b64b2c6f9cfbabbc6bf1fcefce73f7e426d8f2c6521e51cd3203eb8daf38")
assert b'body_reads.append((operation,width))' in controller
assert b'"grant_native_calls":len(body_reads)' in controller
assert b'"transport_requested_reads": self.read_requests' in controller and b'"transport_requested_reads": self.read_requests' in w_entry
assert chain["formal_starts"] == acceptance["formal_R56_starts"] == acceptance["formal_native_starts"] == 0
assert acceptance["formal_acceptance"] is False

parsed = ast.parse(grant, str(grant_path))
reader = next(node for node in parsed.body if isinstance(node, ast.ClassDef) and node.name == "GrantReader")
methods = {node.name: node for node in reader.body if isinstance(node, ast.FunctionDef)}


def self_calls(name):
    return [node for node in ast.walk(methods[name])
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
            and isinstance(node.func.value, ast.Name) and node.func.value.id == "self"]


def classify_success(name):
    native = Counter()
    exact_intervals = 0
    for node in self_calls(name):
        operation = node.func.attr
        if operation == "call":
            label = ast.literal_eval(node.args[0])
            width = next((ast.literal_eval(item.value) for item in node.keywords if item.arg == "read"), 0)
            native[(label, width)] += 1
        elif operation == "exact":
            exact_intervals += 1
        else:
            assert operation in {"access", "birth", "verify_direct_parent", "verify_endpoint", "frame"}
            child, intervals = classify_success(operation)
            native.update(child)
            exact_intervals += intervals
    return native, exact_intervals


def table(native):
    return [{"api": label, "read_width": width, "calls": count} for (label, width), count in sorted(native.items())]


startup, startup_intervals = classify_success("resolve")
final, final_intervals = classify_success("receive_final_release")
peek, = (item for item in self_calls("exact") if item.func.attr == "call")
assert ast.literal_eval(peek.args[0]) == "PeekNamedPipe"
peek_width, = (ast.literal_eval(keyword.value) for keyword in peek.keywords if keyword.arg == "read")
read_charge, = (item for item in self_calls("exact") if item.func.attr == "charge")
assert ast.literal_eval(read_charge.args[0]) == "grant.ReadFile"
startup_count = sum(startup.values())
startup_width = sum(width * count for (_, width), count in startup.items())
final_count = sum(final.values())
final_width = sum(width * count for (_, width), count in final.items())
assert (startup_count, startup_width, startup_intervals) == (36, 732, 4)
assert (final_count, final_width, final_intervals, peek_width) == (14, 304, 1, 4)

originals = {}
for role, expected in acceptance["original_roles"].items():
    assert expected["exit_code"] == 0 and expected["stdout_EOF"] and expected["stderr_EOF"] and expected["original_closed"]
    terminal = chain["roles"][role]["original_end"]["terminal"]
    assert expected["pid"] == terminal["pid"] and expected["created"] == terminal["created"]
    stdout = expected["stream_artifacts"]["stdout"]
    raw, original_ref = read_exact(Path(stdout["path"]), stdout["sha256"])
    assert original_ref == stdout and json.loads(raw) == chain["roles"][role]["role_receipt"]
    stderr = expected["stream_artifacts"]["stderr"]
    raw_stderr, stderr_ref = read_exact(Path(stderr["path"]), stderr["sha256"])
    assert stderr_ref == stderr and raw_stderr == b""
    originals[role] = {"stdout": original_ref, "stderr": stderr_ref, "receipt": json.loads(raw)}

prefixes = {}
for role in ("H", "L"):
    edge = originals[role]["receipt"]["prefix"]["authenticated_edge"]
    assert edge["catalogue_prefix_only"] and edge["borrowed_closed"]
    assert edge["issuer"] == chain["issuer"]
    assert edge["grant_native_calls"] == startup_count + 2 * startup_intervals
    prefixes[role] = {"observed_named_calls": edge["grant_native_calls"], "observed_frame_requests": edge["frame_read_bytes"],
        "inferred_peeks": startup_intervals, "inferred_body_read_calls": startup_intervals,
        "same_attempt_inferred_metadata_read_requests": startup_width + startup_intervals * peek_width,
        "derived_grant_read_requests": edge["frame_read_bytes"] + startup_width + startup_intervals * peek_width,
        "reason": "Each of the four exact intervals requires at least one peek and one ReadFile. Eight observed calls remain after fixed checks."}

w = originals["W"]["receipt"]["W_transport"]
w_total_peeks, residue = divmod(w["grant_metadata_requests"] - startup_width - final_width, peek_width)
assert residue == 0
w_total_reads = w["grant_native_calls"] - startup_count - final_count - w_total_peeks
assert (w_total_peeks, w_total_reads) == (6, startup_intervals + final_intervals)
min_final_peeks, max_final_peeks = final_intervals, w_total_peeks - startup_intervals
w_range = {"observed_combined_peeks": w_total_peeks, "observed_combined_body_reads": w_total_reads,
    "unassigned_empty_peeks": w_total_peeks - w_total_reads,
    "derived_final_release_peeks_range": [min_final_peeks, max_final_peeks],
    "derived_final_release_calls_range": [final_count + final_intervals + p for p in (min_final_peeks, max_final_peeks)],
    "derived_final_release_read_requests_range": [12 + final_width + p * peek_width for p in (min_final_peeks, max_final_peeks)],
    "combined_read_already_counted_in_V949": w["grant_body_requests"] + w["grant_metadata_requests"]}
assert w_range["derived_final_release_read_requests_range"] == [320, 324]

control = {}
for role, document in originals.items():
    role_meter = document["receipt"]["control"]
    issuer_meter = chain["issuer_side_control_counters"][role]
    assert role_meter["transport_requested_reads"] == issuer_meter["transport_writes"]
    assert issuer_meter["transport_requested_reads"] == role_meter["transport_writes"]
    control[role] = {"role_reads": role_meter["transport_requested_reads"], "issuer_reads": issuer_meter["transport_requested_reads"],
                     "same_attempt_both_directions_reconciled": True}
changes = {
    "H_L_grant_named_metadata": sum(item["same_attempt_inferred_metadata_read_requests"] for item in prefixes.values()),
    "role_side_control_pipe_requests": sum(item["role_reads"] for item in control.values()),
}
issued_rows = prior["selected_named_read_requests"]
assert sum(item["issuer_reads"] for item in control.values()) == issued_rows["issuer_separate_per_role_control_frame_bodies"]
assert sum(item["observed_frame_requests"] for item in prefixes.values()) == issued_rows["H_L_actual_grant_frame_bodies"]
assert w_range["combined_read_already_counted_in_V949"] == issued_rows["W_grant_body_and_metadata_including_final_release"]
previous = prior["same_attempt_selected_ordinary_subtotal_bytes"]
assert sum(issued_rows.values()) == previous
total = previous + sum(changes.values())
assert changes == {"H_L_grant_named_metadata": 1496, "role_side_control_pipe_requests": 11554} and total == 27060286

result = {
    "schema": "g2-v975-r56-v947-grant-two-way-control-read-account/1",
    "state": "CURRENT_ORDINARY_R2_METADATA_AND_TWO_WAY_CONTROL_RECONCILED",
    "sources": [chain_ref, acceptance_ref, prior_ref, controller_ref, w_entry_ref, grant_ref],
    "original_role_streams": {role: {key: item[key] for key in ("stdout", "stderr")} for role, item in originals.items()},
    "fixed_success_charge_from_published_reader": {"startup": table(startup), "final_release": table(final), "peek_bytes": peek_width},
    "H_L_grants": prefixes, "W_final_release": w_range, "control_pipe_reconciliation": control,
    "additions_to_V949": changes, "previous_selected_subtotal": previous, "new_selected_subtotal": total,
    "known_remaining_scope": ["formal outer/issuer and ROOT grants", "formal H/L completion and final release",
        "implicit loader and Windows I/O", "first-failure shared tail"],
    "R56_formal_approved_read_bytes": None, "actual_formal_overrun": "UNKNOWN",
    "formal_R56_starts": 0, "formal_native_starts": 0, "formal_native_remaining": 1,
    "role_starts": 0, "protected_writes": 0, "automatic_retries": 0,
}
with (HERE / "grant_and_control_R2.actual.json").open("xb") as stream:
    stream.write((json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    stream.flush()
    os.fsync(stream.fileno())
print(json.dumps({"state": result["state"], "new_selected_reads": total, "W_final_release_range": [320,324]}))
