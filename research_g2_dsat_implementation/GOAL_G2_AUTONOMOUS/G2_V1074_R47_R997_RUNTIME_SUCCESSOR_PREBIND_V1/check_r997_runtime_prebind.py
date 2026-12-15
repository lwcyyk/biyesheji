"""Reconcile V998 source receipts without authorizing R47 execution."""

import argparse
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
V998 = ROOT / "G2_V998_R47_R997_ONE_SOURCE_PROTECTED_PUBLICATION_V1"
R997 = ROOT / "G2_V997_R47_R997_FAILURE_FRAME_LIVE_CUTOFF_CONTROL_V1"
OUT = HERE / "runtime_successor_prebind.unapproved.json"
PASS_PUBLICATION = "PASS_PUBLICATION_R47_R997_SUPERVISOR_ONLY"
PASS_READBACK = "PASS_INDEPENDENT_READBACK_R47_R997_SUPERVISOR_ONLY"
PIN_FIELDS = ("role", "path", "bytes", "sha256", "identity", "descriptor_sha256",
              "directory", "owner", "ordinary_maximum", "eof")


def need(test, label):
    if not test:
        raise ValueError(label)


def load(path, limit, expected=None):
    with path.open("rb", buffering=0) as stream:
        raw = stream.read(limit + 1)
    digest = sha256(raw).hexdigest()
    need(0 < len(raw) <= limit and (expected is None or digest == expected), "R997_PREBIND_SOURCE_PIN")
    return raw, {"path": str(path), "bytes": len(raw), "sha256": digest}


def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def validate_publication(package, expected_source, publication_bytes, exit_bytes, readback_bytes):
    publication, original_exit, readback = map(json.loads, (publication_bytes, exit_bytes, readback_bytes))
    digest = sha256(publication_bytes).hexdigest()
    need(publication.get("state") == PASS_PUBLICATION and readback.get("state") == PASS_READBACK
         and readback.get("schema") == "g2-v998-r47-detached-supervisor-independent-readback/1"
         and publication.get("formal_native_starts") == readback.get("formal_native_starts") == 0
         and publication.get("intents") == publication.get("returned_creates") == 1,
         "R997_V998_RECEIPT_SCOPE")
    need(readback.get("publication_sha256") == digest and readback.get("independent_exit") == original_exit
         and original_exit.get("publication_sha256") == digest
         and original_exit.get("publication_path") == str(V998 / "publication.actual.json"),
         "R997_V998_RECEIPT_JOIN")
    child = publication["publisher_identity"]
    host = package["host"]
    need(original_exit.get("schema") == "g2-v998-protected-original-exit/1"
         and type(original_exit.get("native_exit")) is int and original_exit["native_exit"] == 0
         and original_exit.get("child_pid") == child["pid"]
         and str(original_exit.get("child_created")) == str(child["created"])
         and original_exit.get("parent_pid") == host["pid"]
         and str(original_exit.get("parent_created")) == str(host["created"])
         and original_exit.get("publisher_source_sha256") == package["publisher"]["sha256"]
         and original_exit.get("wrapper_source_sha256") == package["wrapper"]["sha256"]
         and original_exit.get("input_sha256") == package["inputs"]["sha256"]
         and original_exit.get("original_terminal") is True and original_exit.get("original_close_returned") is True
         and original_exit.get("stdout_eof") is True and original_exit.get("stderr_eof") is True
         and original_exit.get("child_job") is False, "R997_V998_ORIGINAL_EXIT")
    need(len(publication["objects"]) == len(readback["objects"]) == 1, "R997_V998_OBJECT_COUNT")
    copied, observed = publication["objects"][0], readback["objects"][0]
    need(all(copied.get(key) == observed.get(key) for key in PIN_FIELDS)
         and observed["role"] == "R47Supervisor" and observed["path"] == package["protected_target"]
         and observed["sha256"] == expected_source["sha256"] and observed["bytes"] == expected_source["bytes"]
         and observed["directory"] is False and observed["eof"] is True
         and observed["owner"] == "S-1-5-32-544" and observed["ordinary_maximum"] == 1179817
         and copied.get("same_original_handle") is True and copied.get("original_closed") is True,
         "R997_CURRENT_PROTECTED_ORIGINAL")
    return {key: observed[key] for key in PIN_FIELDS}


def controls(package, expected):
    object_row = {
        "role": "R47Supervisor", "path": package["protected_target"], "bytes": expected["bytes"],
        "sha256": expected["sha256"], "identity": "1" * 48, "descriptor_sha256": "2" * 64,
        "directory": False, "owner": "S-1-5-32-544", "ordinary_maximum": 1179817, "eof": True,
    }
    copied = {
        "state": PASS_PUBLICATION, "formal_native_starts": 0, "intents": 1, "returned_creates": 1,
        "publisher_identity": {"pid": 10, "created": 20},
        "objects": [dict(object_row, same_original_handle=True, original_closed=True)],
    }
    pub_raw = encode(copied)
    pub_hash = sha256(pub_raw).hexdigest()
    exit_row = {
        "schema": "g2-v998-protected-original-exit/1", "native_exit": 0,
        "publication_sha256": pub_hash, "publication_path": str(V998 / "publication.actual.json"),
        "child_pid": 10, "child_created": 20, "parent_pid": package["host"]["pid"],
        "parent_created": package["host"]["created"], "publisher_source_sha256": package["publisher"]["sha256"],
        "wrapper_source_sha256": package["wrapper"]["sha256"], "input_sha256": package["inputs"]["sha256"],
        "original_terminal": True, "original_close_returned": True, "stdout_eof": True,
        "stderr_eof": True, "child_job": False,
    }
    observed = {"schema": "g2-v998-r47-detached-supervisor-independent-readback/1",
                "state": PASS_READBACK, "publication_sha256": pub_hash,
                "objects": [object_row], "independent_exit": exit_row, "formal_native_starts": 0}
    need(validate_publication(package, expected, pub_raw, encode(exit_row), encode(observed)) == object_row,
         "R997_CONTROL_VALID_OBJECT")
    historical = deepcopy(observed)
    historical["state"] = "PASS_INDEPENDENT_READBACK_R47_R957_SUPERVISOR_ONLY"
    alias = deepcopy(observed)
    alias["objects"][0]["identity"] = "a" * 48
    bad_launch = dict(exit_row, child_created=21)
    drift = dict(observed, independent_exit=bad_launch)
    cases = [
        ("historical_supervisor_receipt", exit_row, historical, "R997_V998_RECEIPT_SCOPE"),
        ("same_digest_changed_physical_identity", exit_row, alias, "R997_CURRENT_PROTECTED_ORIGINAL"),
        ("different_publish_process_birth", bad_launch, drift, "R997_V998_ORIGINAL_EXIT"),
    ]
    results = {}
    for label, outer_exit, readback, expected_issue in cases:
        try:
            validate_publication(package, expected, pub_raw, encode(outer_exit), encode(readback))
        except ValueError as error:
            need(str(error) == expected_issue, "R997_CONTROL_WRONG_REFUSAL")
            results[label] = str(error)
        else:
            raise AssertionError(label)
    return {"synthetic_valid_record_reconciled": True, "refusals": results}


def draft():
    raw, package_ref = load(V998 / "package.frozen.json", 8192,
                            "050643df96c16f93e17d1b81646b3c36e585117a44dd1f6365f50be9de21a9da")
    package = json.loads(raw)
    raw, roster_ref = load(R997 / "runtime_origin_catalogue.r997.staged.json", 65536,
                           "9c0d3c5b0dfc9787b5be8c51b066710ebcf9ba342ca5337992c28a940a386810")
    roster = json.loads(raw)
    raw, fixed_ref = load(ROOT / "G2_V1073_R47_R997_REUSABLE_FIXED_INPUT_PHYSICAL_BINDING_V1.actual.json", 32768,
                           "4e18a1ac9d15043ee4cc218c905ba87390d236748d7c82650838baff4d0983a5")
    fixed = json.loads(raw)
    expected = roster["staged_supervisor"]
    _, expected_ref = load(Path(expected["path"]), 131072, expected["sha256"])
    need(expected_ref == expected and roster["future_protected_target"] == package["protected_target"]
         and fixed["new_supervisor_protected_target"] == package["protected_target"]
         and len(fixed["fixed_inputs"]) == 9 and fixed["original_source_handles_closed"],
         "R997_PREFLIGHT_SCOPE")
    need(len(roster["files"]) == 152 and roster["supervisor_sha256"] is None
         and not any(roster[key] for key in ("approved", "closure_verified", "G4_resolution_approved",
                                            "execution_authorized")), "R997_UNSIGNED_ROSTER_SCOPE")
    expected_receipts = (V998 / "publication.actual.json", Path(package["protected_exit"]),
                         V998 / "independent_readback.actual.json")
    presence = {str(path): path.is_file() for path in expected_receipts}
    result = {
        "schema": "g2-v1074-r47-r997-runtime-successor-prebind/1",
        "state": "FIXED_INPUTS_REUSABLE_AWAITING_V998_PROTECTED_ORIGINAL",
        "sources": [package_ref, roster_ref, fixed_ref, expected_ref],
        "V998_receipt_presence": presence, "synthetic_scope_controls": controls(package, expected),
        "next_runtime_binding": {"protected_target": package["protected_target"], "physical_identity": None,
                                 "expected_sha256": expected["sha256"], "preserved_runtime_rows": len(roster["files"])},
        "formal_resource_values": {f"R{i}": None for i in range(1, 9)},
        "formal_dispatch_allowed": False, "formal_R47_starts": 0,
        "formal_native_starts": 0, "formal_native_remaining": 1,
        "protected_writes": 0, "role_starts": 0,
    }
    if all(presence.values()):
        observed_blobs = [load(path, width) for path, width in zip(expected_receipts, (32768, 8192, 32768), strict=True)]
        current = validate_publication(package, expected, *(raw for raw, _ in observed_blobs))
        result["sources"].extend(record for _, record in observed_blobs)
        result["state"] = "V998_RECORDS_RECONCILED_PENDING_FORMAL_CURRENT_PHYSICAL_RECHECK"
        result["next_runtime_binding"]["physical_identity"] = current["identity"]
        result["draft_runtime_origin"] = {
            **roster, "supervisor_sha256": current["sha256"],
            "published_supervisor_checked_sha256": current["sha256"],
            "receipt_selected_supervisor": current, "state": "RECEIPT_JOINED_UNAPPROVED",
        }
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--snapshot", action="store_true")
    args = parser.parse_args()
    result = draft()
    if args.snapshot:
        with OUT.open("x", encoding="utf-8", newline="\n") as stream:
            json.dump(result, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
    print(json.dumps({"state": result["state"], "controls": result["synthetic_scope_controls"],
                      "formal_dispatch_allowed": False}))
