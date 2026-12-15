"""Materialize the inactive Native documents and the exact code publication plan."""

import copy
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "G2_NATIVE_INPUT_V414_REBOUND_DRAFT_V1"
PROTECTED = Path(r"D:\G2-CC02-FormalHostCode-V1")
ATTEMPT = ROOT / "G2_NATIVE_FORMAL_ATTEMPT_415"
CONTROL = ROOT / "G2_NATIVE_FORMAL_ATTEMPT_415_ROOT"
OLD_ATTEMPT = ROOT / "G2_NATIVE_FORMAL_ATTEMPT_13"
OLD_CONTROL = ROOT / "G2_NATIVE_FORMAL_ATTEMPT_13_ROOT"
ACCEPT = ROOT / "G2_S36_ROOT_ENTRY_REBIND_ACCEPTANCE_V1.json"
PRIOR = ROOT / "G2_CURRENT_INPUT_DRAFT_REBIND_ACTUAL_V13.json"
PARENT_FILE_ID = "ea66413a66410931fc8a1b00000002000000000000000000"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def verified(path, digest):
    raw = path.read_bytes()
    assert sha(raw) == digest, path
    return raw


def encode(doc):
    return (json.dumps(doc, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + "\n").encode()


def ref(path, raw):
    return {"path": str(path), "bytes": len(raw), "sha256": sha(raw)}


def main():
    assert not any(path.exists() for path in (OUT, ATTEMPT, CONTROL))
    binding = json.loads(verified(ACCEPT, "8b554f555a06b0970216918e27889b30668f7bf038db63c07c9bc0f1b81470ed"))
    old = json.loads(verified(PRIOR, "4250e438b0a5f118b382826ae04e24fb9334fc7bfc3b8ce00fb1cb5e9bc6a7d9"))
    roles = {"S": "supervisor", "Root": "Root", "Entry": "Entry_release"}
    names = {"S": "g2_native_supervisor_v36.exe", "Root": "g2_native_outer_entry_v31.exe",
             "Entry": "g2_native_entry_authority_v4.exe"}
    rows, images = [], {}
    for role, key in roles.items():
        row = binding["versions"][key]
        source = Path(row["path"])
        target = Path(row["proposed_path"])
        assert target == PROTECTED / names[role] and not target.exists()
        raw = verified(source, row["sha256"])
        assert len(raw) == row["bytes"]
        rows.append({"role": role, "source": str(source), "target": str(target),
                     "bytes": len(raw), "sha256": row["sha256"]})
        images[role] = {**ref(target, raw), "identity": None}

    historical = {}
    for item in old["files"]:
        original = Path(item["path"])
        raw = verified(original, item["sha256"])
        assert len(raw) == item["bytes"]
        historical[item["name"]] = json.loads(raw)
    p = copy.deepcopy(historical["manifest.json"]["program"])
    assert Path(p["path"]).parent == PROTECTED
    assert len(verified(Path(p["path"]), p["sha256"])) == p["bytes"] == 99552
    documents, index = {}, {}

    def make(name, data, *, future=False):
        assert name not in documents
        raw = documents[name] = encode(data)
        index[name] = {**ref(OUT / name, raw), "future_path": str(ATTEMPT / name) if future else None}
        return ref((ATTEMPT if future else OUT) / name, raw)

    previous_candidates = historical["capacity_certificate.json"]["approved_limits"]
    assert len(previous_candidates) == 8
    assert all(row["approval_status"] == "PENDING" for row in historical["policy_template.json"]["resources"])
    scope = {
        "schema": "g2-v414-native-inactive-scope/1", "source_binding": ref(ACCEPT, ACCEPT.read_bytes()),
        "image_references": images, "frozen_P13": p,
        "policy_resource_draft": {"historical_candidate_only": previous_candidates,
                                  "current_approved_limits": [None] * 8, "applied": False},
        "envelope": {"source_bytes": 33554432, "evidence_and_payload_bytes": 2097152},
        "external_live_identity": None, "qualified_source_issuer": None, "formal_code_file_ids": None,
        "all_technical_qualification": False, "scope_effective": False,
        "formal_quota_consumed": 0, "formal_native_remaining": 1,
        "status": "UNQUALIFIED_NOT_FOR_DISPATCH",
    }
    scope_ref = make("draft_scope.json", scope)

    def draft(name):
        value = copy.deepcopy(historical[name])
        if "document_state" in value:
            value["document_state"] = "V414_INACTIVE_NOT_FOR_DISPATCH"
        if "approved" in value:
            value["approved"] = False
        return value

    runtime = draft("runtime_certificate.json")
    runtime_ref = make("runtime_certificate.json", runtime, future=True)
    capacity = draft("capacity_certificate.json")
    capacity.update(runtime_certificate_ref=runtime_ref, approved_limits=[None] * 8)
    capacity_ref = make("capacity_certificate.json", capacity, future=True)
    policy = draft("policy_template.json")
    policy.update(runtime_certificate=runtime_ref, capacity_certificate=capacity_ref,
                  execution_authorized=False, native_probe_authorized=False, external_start_monotonic=None)
    policy["supervision"]["supervisor_source_sha256"] = images["S"]["sha256"]
    policy["supervision"]["supervisor_pid"] = None
    for row in policy["resources"]:
        row["approved_limit"] = None
    policy_ref = make("policy_template.json", policy, future=True)

    authority = draft("authorization_record.json")
    authority.update(scope_ref=scope_ref, approved_scope_sha256=scope_ref["sha256"])
    authority_ref = make("authorization_record.json", authority, future=True)
    joint = draft("joint_proof.json")
    joint.update(approved_scope_sha256=scope_ref["sha256"], approved_limits=[None] * 8,
                 supervisor_sha256=images["S"]["sha256"], policy_template_sha256=policy_ref["sha256"],
                 actual_outer_entry=None)
    replaced = {}
    for current in (runtime_ref, capacity_ref):
        replaced[str(OLD_ATTEMPT / Path(current["path"]).name)] = current
    old_refs = joint["physical_source_refs"]
    assert sum(item["path"] in replaced for item in old_refs) == len(replaced)
    joint["physical_source_refs"] = [replaced.get(item["path"], item) for item in old_refs]
    joint_ref = make("joint_proof.json", joint, future=True)

    root = draft("root_proof.json")
    root.update(root_source_sha256=images["Root"]["sha256"],
                authority_source_only_reference=None, birth_creator_source_sha256=None,
                existing_authority_created=None, existing_authority_pid=None,
                root_provider_ref_source="V13 historical provider snapshots; V414 formal closure UNKNOWN")
    root_ref = make("root_proof.json", root, future=True)
    manifest = draft("manifest.json")
    manifest.update(control_root=str(ATTEMPT), root_control_root=str(CONTROL),
                    root_entry=images["Root"], supervisor=images["S"], native_entry=images["Entry"],
                    source_issuer=None, source_issuer_instance={"pid": None, "created": None},
                    entry_authority={"pid": None, "created": None},
                    root_immutable_file_id=None, supervisor_immutable_file_id=None,
                    authorization_record=authority_ref, joint_proof=joint_ref,
                    root_runtime_and_resource_proof=root_ref, policy_template=policy_ref)
    manifest_ref = make("manifest.json", manifest, future=True)
    approval = draft("approval_shape.json")
    approval["policy_sha256"] = policy_ref["sha256"]
    make("approval_shape.json", approval)
    plan = {
        "schema": "g2-qualified-formal-execution-plan/1",
        "document_state": "V414_INACTIVE_NOT_FOR_DISPATCH",
        "approved": False, "genuine_Grant_issued": False, "runs": 1, "automatic_reruns": 0,
        "qualification": {key: False for key in (
            "full_G4", "full_B_H", "all_R1_R8", "remaining_one_attempt", "all_owners_priced")},
        "Entry": images["Entry"], "Root": images["Root"], "S": images["S"], "P": p,
        "entry_authority": {"pid": None, "created": None},
        "control_directory": {"path": str(CONTROL), "identity": None},
        "input_directory": {"path": str(ATTEMPT), "identity": None},
        "manifest": {**manifest_ref, "identity": None},
        "final_document_bindings": [{**item, "identity": None} for item in (joint_ref, runtime_ref, capacity_ref)],
        "external_issuer": None,
    }
    make("execution_plan.draft.json", plan)

    for value in documents.values():
        text = value.decode()
        assert str(OLD_ATTEMPT).replace("\\", "\\\\") not in text
        assert str(OLD_CONTROL).replace("\\", "\\\\") not in text
        assert '134401493420937842' not in text
    assert not plan["approved"] and not manifest["approved"] and not policy["execution_authorized"]
    # Qualifying File IDs and live tokens can only come from observed publication and custody.
    assert all(images[role]["identity"] is None for role in roles)
    assert all(row["approved_limit"] is None for row in policy["resources"])

    total = sum(row["bytes"] for row in rows)
    publication = {
        "schema": "g2-v414-exact-code-publication/1", "state": "READY_FOR_TRUSTED_ADMIN_PREPARATION",
        "source": ref(ACCEPT, ACCEPT.read_bytes()), "protected_root": str(PROTECTED),
        "root_file_id": PARENT_FILE_ID, "targets": rows,
        "source_body_bytes": total, "target_body_write_max": total,
        "target_body_readback_max": total, "new_files_max": 3,
        "source_and_target_full_body_plus_probe_requests": 2 * total + 6,
        "publish_tries_per_target_max": 1, "formal_native_starts": 0,
        "protected_code_execution": False,
        "separate_scope": "authenticated administrator publishes exact new read/execute copies; physical terminal evidence follows",
    }
    pub_ref = make("protected_publication.plan.json", publication)
    OUT.mkdir()
    for name, data in documents.items():
        with (OUT / name).open("xb", buffering=0) as output:
            assert output.write(data) == len(data)
    result = {"state": "V414_INACTIVE_DRAFT_AND_EXACT_PUBLICATION_PLAN",
              "V13_record": ref(PRIOR, PRIOR.read_bytes()), "documents": index,
              "publication_plan": pub_ref, "source_and_evidence_limits_preserved": True,
              "candidate_execution": 0, "actual_protected_publications": 0,
              "formal_Native_starts": 0, "formal_Native_remaining": 1,
              "actual_file_ids_or_live_issuer": "UNKNOWN"}
    with (OUT / "stage_actual.json").open("xb", buffering=0) as output:
        output.write(encode(result))
    print(json.dumps({"state": result["state"], "documents": len(documents),
                      "all_code_body_bytes": total, "publication_plan_sha": pub_ref["sha256"]}))


if __name__ == "__main__":
    main()
