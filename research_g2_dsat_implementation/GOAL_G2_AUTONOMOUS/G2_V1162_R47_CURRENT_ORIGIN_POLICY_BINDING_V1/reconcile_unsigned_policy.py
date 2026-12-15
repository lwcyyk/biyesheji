"""Rebind the unsigned R997 policy to its independently read-back origin catalogue."""

import ast
from contextlib import ExitStack
from hashlib import sha256
import json
import os
from pathlib import Path
import stat
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
POLICY_DIR = ROOT.parent / "2026-12-10_r997"
DRAFT = POLICY_DIR / "supervisor.policy.r997.current.unapproved.json"
RECEIPT = HERE / "binding.actual.json"


def need(value, message):
    if not value:
        raise ValueError(message)


def reference(path, data):
    return {"path": str(path), "bytes": len(data), "sha256": sha256(data).hexdigest()}


def pinned(path, sha):
    data = path.read_bytes()
    need(sha256(data).hexdigest() == sha, path.name)
    return reference(path, data)


def read(ref):
    path = Path(ref["path"])
    data = path.read_bytes()
    need(len(data) == ref["bytes"] and sha256(data).hexdigest() == ref["sha256"], str(path))
    return data


def document(ref):
    return json.loads(read(ref))


def encode(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def publish_once(path, body):
    with path.open("xb") as target:
        need(target.write(body) == len(body), "SHORT_WRITE")
        target.flush()
        os.fsync(target.fileno())
    need(path.read_bytes() == body, "READBACK")
    return reference(path, body)


def file_facts(stream):
    before = os.fstat(stream.fileno())
    need(stat.S_ISREG(before.st_mode) and not before.st_file_attributes & 0x400, "FILE_KIND")
    identifier = f"{before.st_dev:016x}" + before.st_ino.to_bytes(16, "little").hex()
    return identifier, before.st_size, before.st_nlink, before.st_mtime_ns


def verify_sources(rows):
    held = []
    read_requests = 0
    need(len({row["identity"] for row in rows.values()}) == len(rows), "FILE_ALIAS")
    with ExitStack() as stack:
        for path, item in rows.items():
            need(path.is_absolute() and not path.lstat().st_file_attributes & 0x400, "LEAF_REPARSE")
            stream = stack.enter_context(path.open("rb", buffering=0))
            stamp = file_facts(stream)
            need(stamp[:3] == (item["identity"], item["bytes"], item.get("links", 1)), str(path))
            held.append((stream, stamp, item))
        for stream, stamp, item in held:
            body = stream.read(item["bytes"] + 1)
            need(len(body) == item["bytes"] and stream.read(1) == b"", "BODY_OR_EOF:" + stream.name)
            need(sha256(body).hexdigest() == item["sha256"], "HASH:" + stream.name)
            read_requests += item["bytes"] + 2
        for stream, stamp, item in held:
            need(file_facts(stream) == stamp, "END_IDENTITY:" + stream.name)
    need(all(stream.closed for stream, _, _ in held), "READ_CLOSE")
    return {"simultaneous_original_files": len(held), "explicit_body_and_EOF_requested_bytes": read_requests,
            "unique_identities": len(rows), "pre_and_post_fstat_matched": True, "all_read_handles_closed": True}


def binding_predicate(protected_source):
    # Read the frozen build-binding expression only. The supervisor entry is never called.
    tree = ast.parse(protected_source)
    matches = [node for node in ast.walk(tree) if isinstance(node, ast.Call) and
               isinstance(node.func, ast.Name) and node.func.id == "require" and len(node.args) == 2
               and isinstance(node.args[1], ast.Constant) and node.args[1].value == "RUNTIME_BUILD_BINDING"]
    need(len(matches) == 1, "AMBIGUOUS_BUILD_CHECK")
    return ast.unparse(matches[0].args[0])


def check_build(policy, runtime):
    paths = {Path(row["path"]): row["sha256"] for row in runtime["files"]}
    executable = Path(policy["python_path"])
    return (paths.get(executable) == policy["python_sha256"]
            and paths.get(executable.with_name("python312._pth")) ==
            "dcaaeb85c6c5e7f2a339aa0d2e82e7d0ea12abae357552aa7b8a223e8ae1ead6"
            and runtime.get("supervisor_sha256") == policy["supervisor_sha256"])


def main():
    anchor = pinned(ROOT / "G2_V1161_PARTIAL_LEDGER_V1.json",
                    "f4e72ad05b6bee6aaecc75e815562248c79a8a5dc02642ba5281beeedbb32f75")
    ledger = document(anchor)
    need(ledger["state"] == "COMMITTED" and ledger["revision"] == "V1161", "LEDGER")
    acceptance = document(ledger["acceptance"])
    prev = acceptance["r47_V1086_protected_R997_same_attempt_ordinary_refusal"]
    frozen = document(prev["evidence"]["fixture.frozen.json"])
    prior_policy = frozen["policy"]
    original = document(prior_policy)
    need(Path(prior_policy["path"]).parent == POLICY_DIR and encode(original) == read(prior_policy), "ORIGINAL_POLICY")
    initial = document(original["runtime_origin_lock"])
    joined_ref = acceptance["V1078_actual_site_receipts"]["r47_runtime_origin_unapproved"]
    need(joined_ref == frozen["runtime_origin_unsigned"], "PHYSICAL_REFERENCE")
    joined = document(joined_ref)
    publication = document(frozen["publisher_readback"])
    supervisor = joined["receipt_selected_supervisor"]
    need(publication["objects"] == [supervisor] and supervisor == frozen["published_supervisor"], "R997_SOURCE")
    need(publication["state"] == "PASS_INDEPENDENT_READBACK_R47_R997_SUPERVISOR_ONLY", "R997_READBACK")
    need(joined["windows_build"] == sys.getwindowsversion().build, "WINDOWS_BUILD")
    need(initial["files"] == joined["files"] and len(joined["files"]) == 152, "ROSTER")
    need(joined["supervisor_sha256"] == joined["published_supervisor_checked_sha256"]
         == supervisor["sha256"] == original["supervisor_sha256"], "R997_DIGEST")
    need(all(joined[key] is False for key in ("approved", "execution_authorized", "closure_verified",
                                                "G4_resolution_approved")), "UNAPPROVED_RUNTIME")
    policy = {**original, "runtime_origin_lock": joined_ref}
    need([key for key in original if original[key] != policy[key]] == ["runtime_origin_lock"], "SCOPE")
    need(original["approved"] is original["execution_authorized"] is False, "UNSIGNED_ONLY")
    need(all(row["approved_maximum"] is None and row["approval_status"] == "PENDING"
             for row in policy["resources"]) and len(policy["resources"]) == 8, "FORMAL_LIMITS")
    child = document(policy["driver_execution_lock"])
    need(Path(policy["driver_execution_lock"]["path"]).parent == POLICY_DIR, "DRIVER_LOCK_PARENT")
    need(child["approved"] is child["execution_authorized"] is False, "DRIVER_SCOPE")
    need(child["test_IDs"] == policy["test_ids"] == [f"R40-PC-T{i:02d}" for i in range(1, 29)], "TEST_ORDER")
    need(child["max_suite_runs"] == policy["max_launches"] == 1
         and child["automatic_reruns"] == policy["automatic_reruns"] == 0, "ONE_SUITE")
    need(policy["child_argv"] == [policy["python_path"], "-I", "-S", "-B", "-X", "utf8",
                                    policy["driver_path"], "--execution-lock", policy["driver_execution_lock"]["path"]], "ARGV")
    need(Path(policy["output_root"]) == POLICY_DIR / "observer_run_001"
         and Path(child["output_root"]) == POLICY_DIR / "verification_runs" / "poison28_001", "OUTPUT_PATH")
    need(not Path(policy["output_root"]).exists() and not Path(child["output_root"]).parent.exists(), "OUTPUT_CLAIM")
    previous = document(prev["evidence"]["source_guard.actual.json"])
    need(len(previous["runtime_sources"]) == 152 and previous["preflight_archive_complete"], "V1086_WINDOW")
    by_path = {Path(row["path"]): row for row in joined["files"]}
    for observed in previous["runtime_sources"]:
        expected = by_path[Path(observed["path"])]
        need(observed["eof"] and observed["same_original_after_archive"] and
             all(observed[k] == expected[k] for k in ("identity", "bytes", "sha256")), "V1086_JOIN")
    fixed_ref = pinned(ROOT / "G2_V1073_R47_R997_REUSABLE_FIXED_INPUT_PHYSICAL_BINDING_V1.actual.json",
                       "4e18a1ac9d15043ee4cc218c905ba87390d236748d7c82650838baff4d0983a5")
    fixed = {Path(row["path"]): row for row in document(fixed_ref)["fixed_inputs"].values()}
    need(len(fixed) == 9 and len(child["input_pins"]) == 8, "FIXED_INPUT_COUNT")
    for name, digest in child["input_pins"].items():
        need(fixed[Path(name)]["sha256"] == digest, "DRIVER_PIN")
    for path, row in fixed.items():
        if path in by_path:
            need(all(by_path[path][k] == row[k] for k in ("identity", "bytes", "sha256")), "RUNTIME_OVERLAP")
        else:
            by_path[path] = row
    need(len(by_path) == 157 and Path(supervisor["path"]) not in by_path, "SEPARATE_SUPERVISOR")
    by_path[Path(supervisor["path"])] = supervisor
    measured = verify_sources(by_path)
    guard = binding_predicate(read(supervisor))
    need("runtime.get('supervisor_sha256') == policy['supervisor_sha256']" in guard, "PREDICATE_REVISION")
    need(not check_build(original, initial) and check_build(policy, joined), "OLD_AND_NEW_BINDINGS")
    body = encode(policy)
    before = read(prior_policy)
    need(json.loads(body) == dict(original, runtime_origin_lock=joined_ref), "DRAFT_REPLACEMENT")
    need(not DRAFT.exists() and not RECEIPT.exists(), "ALREADY_ARCHIVED")
    draft_ref = publish_once(DRAFT, body)
    need(document(draft_ref) == policy and read(prior_policy) == before, "PERSISTED_REFERENCES")
    evidence = {
        "schema": "g2-v1162-r47-current-supervisor-policy-readback/1",
        "state": "CURRENT_R997_UNSIGNED_POLICY_BUILD_REFERENCE_RECONCILED",
        "anchor": anchor, "historical_policy": prior_policy, "new_draft": draft_ref,
        "old_runtime": original["runtime_origin_lock"], "current_runtime": joined_ref,
        "physical_supervisor": supervisor, "publisher_readback": frozen["publisher_readback"],
        "fixed_inputs": fixed_ref, "original_driver_execution_lock": policy["driver_execution_lock"],
        "source_guard_V1086": prev["evidence"]["source_guard.actual.json"],
        "changed_policy_fields": ["runtime_origin_lock"], "runtime_roster_entries": len(joined["files"]),
        "readback": measured, "fixed_inputs_outside_runtime": 5, "supervisor_separately_held": True,
        "frozen_build_expression": guard, "old_reference_matches_build": False, "current_reference_matches_build": True,
        "policy_file_growth": len(body) - len(before),
        "catalogue_file_growth": joined_ref["bytes"] - original["runtime_origin_lock"]["bytes"],
        "first_gate_retained": "RESOURCE_LIMIT_NOT_APPROVED", "actual_validation_of_approved_policy": "NOT_RUN",
        "formal_R47_starts": 0, "formal_native_starts": 0, "formal_native_remaining": 1,
        "protected_writes": 0, "validation_role_starts": 0, "formal_dispatch_allowed": False,
        "scope": "Ordinary simultaneous open-read checks. Build equality evaluated from both pinned catalogue values. Original policy, approvals, historic attempts and output locations preserved. Formal source closure and all-owner resource approval remain open.",
    }
    print(json.dumps({"receipt": publish_once(RECEIPT, encode(evidence)), "draft": draft_ref,
                      "window": measured}, ensure_ascii=False))


if __name__ == "__main__":
    main()
