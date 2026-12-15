"""Price the selected Manager success record and the late guard error together."""

import argparse
import ast
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = HERE / "conditional_result_width.actual.json"


def require(ok, issue):
    if not ok:
        raise ValueError(issue)


def source(path, expected):
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == expected, path.name)
    return {"path": str(path), "bytes": len(raw), "sha256": expected}


def read(row):
    raw = Path(row["path"]).read_bytes()
    require(len(raw) == row["bytes"] and sha256(raw).hexdigest() == row["sha256"], row["path"])
    return raw


def doc(row):
    return json.loads(read(row))


def success_keys(tree):
    main = next(node for node in tree.body if getattr(node, "name", "") == "run_positive_manager")
    first_try = next(node for node in main.body if isinstance(node, ast.Try))
    statements = [node for node in main.body if isinstance(node, ast.Assign)] + first_try.body
    names = set()
    for node in statements:
        if not isinstance(node, ast.Assign):
            continue
        target = node.targets[0]
        if isinstance(target, ast.Name) and target.id == "result":
            names.update(ast.literal_eval(k) for k in node.value.keys)
        if isinstance(target, ast.Subscript) and ast.unparse(target.value) == "result":
            names.add(ast.literal_eval(target.slice))
    # The two dynamically named raw lanes and the peak query are written in nested blocks.
    dynamic = [n for n in ast.walk(first_try) if isinstance(n, ast.Assign) and ast.unparse(n.targets[0]) == "result[name]"]
    require(len(dynamic) == 2, "positive and failure lane sites")
    require(any("result['R5_observer_observation']" in ast.unparse(n)
                for n in first_try.body if isinstance(n, ast.Try)), "peak observation")
    return names | {"stdout", "stderr", "R5_observer_observation"}


def upper_shape(draft):
    # A bound on serialized length only. Deliberately use non-executable field values.
    # One UTF-16 unit expands to at most six ASCII bytes with ensure_ascii=True.
    maximal_path = "\uffff" * 511
    count = 10**20 - 1
    actor = {"pid": count, "created": count, "exited": count, "image": maximal_path, "in_job": False}
    terminal = {**actor, "image_and_job_observed": "x" * 64, "same_original_handle": False}
    token = {"user_sid": "x" * 256, "type": count, "elevated": count, "appcontainer": False,
             "package_sid": "x" * 256, "capability_count": count}
    guard_rows = draft["command_codec_objects"] + draft["protected_role_objects"]
    require(len(guard_rows) == 8, "guard count")
    guards = {"files": count, "directories": count, "body_bytes": count, "private_code_set": False,
              "scope": "x" * 256, "authority_checked_source_objects": guard_rows}
    file_view = {"path": maximal_path, "identity": "x" * 48, "bytes": count, "sha256": "x" * 64}
    meter = dict.fromkeys(("calls", "read_requests", "write_requests", "tail_calls", "tail_read_requests",
                           "tail_write_requests", "live_handles", "peak_handles", "process_starts",
                           "created_files", "created_directories", "clock_reads"), count)
    meter["owner"] = "x" * 32
    shape = {
        "schema": "x" * 128, "state": "x" * 128, "maximum_observer_starts": count,
        "formal_native_starts": None, "automatic_retries": count, "scope": "x" * 128,
        "management_host_pid": count, "source_G4_complete": False,
        "manager": {"process": actor, "token": token}, "manager_console": actor,
        "source_guard_before_observer_create": guards, "authority_observer_registration": "x" * 128,
        "issuer_witness_registration": "x" * 128,
        "R5_observer_observation": {"state": "x" * 32, "peak_working_set": count,
                                    "peak_pagefile_usage": count, "scope": "x" * 256, "winerror": count},
        "observer_result": {**file_view, "directory": False}, "stdout": {**file_view, "EOF": False},
        "stderr": {**file_view, "EOF": False}, "owned_tree_adopted": False,
        "meter_snapshot_before_final_record": meter,
        "manager_R7_before_final_record": dict.fromkeys(("ceiling", "normal_reserved", "unknown_reserved", "unknown_ceiling"), count),
        "remaining_scope": "x" * 256,
    }
    for role in ("issuer", "entry", "observer"):
        shape[role + "_birth"] = actor
        shape[role + "_terminal"] = terminal
        shape[role + "_exit"] = count
    return shape


def reconstruct():
    anchor = source(ROOT / "G2_V1167_PARTIAL_LEDGER_V1.json",
                    "753464932edd6101c7b1554b092de465b92a3a12344382a9e64b179a2f715dc1")
    accepted = doc(doc(anchor)["acceptance"])
    basis = accepted["native_V1150_current_console_draft_and_ordinary_source_window"]
    route = doc(basis["source_route"])
    draft = doc(basis["unapproved_base"])
    require(draft["dispatch_enabled"] is False and not accepted["formal_dispatch_allowed"], "scope")
    selected = route["selected_components"]
    manager, sdk = selected["PositiveManager"], selected["WindowsHostSDK"]
    require(manager["sha256"] == "2fd57eb9daad900beb01853f53e9ca61d712fde8043d3b2f67f2a114a3ad95ef", "manager")
    require(sdk["sha256"] == "1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d", "SDK")
    read(sdk)
    manager_tree = ast.parse(read(manager))
    shape = upper_shape(draft)
    require(set(shape) == success_keys(manager_tree), "positive record keys")
    serializer = next(n for n in manager_tree.body if getattr(n, "name", "") == "record")
    # Evaluate only the pinned formatting expression. Never call the Manager writer.
    expression = ast.Expression(serializer.body[0].value)
    formatted = eval(compile(expression, "<format-only>", "eval"), {"__builtins__": {}, "json": json}, {"value": shape})
    require(formatted == (json.dumps(shape, ensure_ascii=True, indent=2) + "\n").encode("ascii"), "serializer")
    suffix_ref = source(ROOT / "G2_V1169_NATIVE_TERMINAL_SUFFIX_RECONCILIATION_V1/terminal_suffix.actual.json",
                        "86b3bf9f59014f35e884deb1f2e815c797f91d748a0d388f72d8be49aa3dc2b1")
    suffix = doc(suffix_ref)
    prior_ref = accepted["native_V1160_selected_manager_registration_and_activation_clock"]["receipt"]
    prior = doc(prior_ref)
    require(suffix["evidence"]["clock"] == prior_ref and suffix["evidence"]["manager"] == manager, "same build")
    chunks = (len(formatted) + 8191) // 8192
    require(0 < chunks < 64, "narrower positive route")
    fixed = sum(prior["source_derived_and_measured_clock_rows"].values())
    require(fixed == 38400, "clock base")
    rows = {}
    for name, recovery in (("positive", 0), ("positive_then_guard_close_failure", suffix["selected_suffix_clock_charges"])):
        base = fixed + chunks + 8 + recovery
        at_256 = base + 6 * 256
        rows[name] = {"fixed_before_registration_polls": base, "at_256_each": at_256, "remaining_at_256_each": 40000 - at_256,
                      "equal_poll_arithmetic_boundary": (40000 - base) // 6}
    return {
        "schema": "g2-v1170-manager-positive-conditional-width/1", "state": "CONDITIONAL_POSITIVE_RECORD_AND_GUARD_CLOSE_RECONCILED",
        "evidence": {"ledger": anchor, "draft": basis["unapproved_base"], "SDK": sdk, "manager": manager,
                     "terminal_suffix": suffix_ref, "clock": prior_ref},
        "scope": "Current success-shaped result with the exact eight selected source entries and a possible subsequent guard-close error. Width and clock arithmetic only. No role or decision executed.",
        "assumptions": ["Selected code and eight embedded rows as pinned", "Paths and process images at most 511 UTF-16 units",
                        "Numeric fields at most 20 printed characters including sign, string SIDs at most 256 safe ASCII bytes",
                        "Same observed capture schedule as V1157 with the other selected V1160 terms and eight possible package charges",
                        "Initial activation reads fit the minimum two positive polls; later waits and outer work are separately due"],
        "positive_fields": sorted(shape), "positive_upper_bytes": len(formatted), "positive_upper_write_chunks": chunks,
        "compact_guard_error_upper_bytes": suffix["max_terminal_error_body_bytes"],
        "clock_scenarios": rows, "approved_gate_reservation_changed": False,
        "open_terms": ["Earlier failure and uncertain-operation paths", "Real activation and review timing, same-build limits, original custody and independent issuance"],
        "formal_dispatch_allowed": False, "formal_native_starts": 0, "formal_native_remaining": 1, "actual_formal_overrun": "UNKNOWN",
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--archive", action="store_true")
    args = ap.parse_args()
    record = reconstruct()
    raw = (json.dumps(record, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    if args.archive:
        with OUT.open("xb") as f:
            require(f.write(raw) == len(raw), "short record")
    require(OUT.read_bytes() == raw, "archive mismatch")
    print(json.dumps({"sha256": sha256(raw).hexdigest(), "bytes": record["positive_upper_bytes"],
                      "chunks": record["positive_upper_write_chunks"], "conditional": record["clock_scenarios"]}))


if __name__ == "__main__":
    main()
