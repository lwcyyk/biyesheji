"""Reconcile a Manager successor draft against the immutable V973 receipt shape."""

import argparse
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
V973 = ROOT / "G2_V973_NATIVE_V971_SEVEN_OBJECT_PUBLICATION_V1"
INPUT_PATH = V973 / "inputs.json"
INPUT_SHA = "8d9dafe9b7ba218b1ba7fa36a5ca0b83c540b2d02be20fa6b714c1368e566482"
PACKAGE_SHA = "5715007f8023e326cc32c3650362f66615a202c9ca75089f951a4ea7807c7968"
V1054_SHA = "373f9bce562c72692cc28dbc8d045973642e21083d7a567009e3864527f7a838"
NEW_TARGET = Path(r"D:\G2-CC02-FormalHostCode-V1\management_host.positive_candidate_v1052.py")
OUT = HERE / "successor_prebind.unapproved.json"
READBACK_SCHEMA = "g2-v973-native-coherent-seven-independent-readback/1"
OBJECT_FIELDS = ("role", "path", "identity", "bytes", "sha256", "descriptor_sha256",
                 "owner", "ordinary_maximum", "directory", "eof")


def require(condition, issue):
    if not condition:
        raise ValueError(issue)


def read(path, cap, expected=None):
    with path.open("rb", buffering=0) as file:
        raw = file.read(cap + 1)
    digest = sha256(raw).hexdigest()
    require(0 < len(raw) <= cap and (expected is None or digest == expected), "SUCCESSOR_SOURCE_PIN")
    return raw, {"path": str(path), "bytes": len(raw), "sha256": digest}


def valid_hex(value, width):
    return type(value) is str and len(value) == width and all(x in "0123456789abcdef" for x in value)


def verify_predecessor(rows, package, pub_bytes, exit_bytes, readback_bytes):
    publication = json.loads(pub_bytes)
    exit_record = json.loads(exit_bytes)
    readback = json.loads(readback_bytes)
    publication_digest = sha256(pub_bytes).hexdigest()
    require(publication.get("state") == "PASS_PUBLICATION_NATIVE_COHERENT_SEVEN_V973"
            and publication.get("formal_native_starts") == 0
            and publication.get("intents") == publication.get("returned_creates") == len(rows),
            "SUCCESSOR_V973_PUBLICATION_NOT_COMPLETE")
    require(readback.get("schema") == READBACK_SCHEMA
            and readback.get("state") == "PASS_INDEPENDENT_READBACK_NATIVE_COHERENT_SEVEN_V973"
            and readback.get("formal_native_starts") == 0
            and readback.get("publication_sha256") == publication_digest
            and readback.get("independent_exit") == exit_record,
            "SUCCESSOR_V973_INDEPENDENT_EXIT_JOIN")

    child = publication["publisher_identity"]
    host = package["host"]
    require(exit_record.get("schema") == "g2-v973-protected-original-exit/1"
            and type(exit_record.get("native_exit")) is int and exit_record["native_exit"] == 0
            and exit_record.get("publication_sha256") == publication_digest
            and exit_record.get("publication_path") == str(V973 / "publication.actual.json")
            and exit_record.get("parent_pid") == host["pid"]
            and str(exit_record.get("parent_created")) == str(host["created"])
            and exit_record.get("child_pid") == child["pid"]
            and str(exit_record.get("child_created")) == str(child["created"])
            and exit_record.get("input_sha256") == package["inputs"]["sha256"]
            and exit_record.get("wrapper_source_sha256") == package["wrapper"]["sha256"]
            and exit_record.get("publisher_source_sha256") == package["publisher"]["sha256"]
            and exit_record.get("original_terminal") is True and exit_record.get("original_close_returned") is True
            and exit_record.get("stdout_eof") is True and exit_record.get("stderr_eof") is True
            and exit_record.get("child_job") is False,
            "SUCCESSOR_V973_ORIGINAL_EXIT_SCOPE")
    copied_objects, verified_objects = publication.get("objects", []), readback.get("objects", [])
    require(len(copied_objects) == len(verified_objects) == len(rows), "SUCCESSOR_V973_OBJECT_COUNT")
    result = {}
    for planned, copied, verified in zip(rows, copied_objects, verified_objects, strict=True):
        role, source = planned["role"], planned["frozen_source"]
        require(all(copied.get(key) == verified.get(key) for key in OBJECT_FIELDS)
                and verified["role"] == role and verified["path"] == planned["protected_target"]
                and verified["bytes"] == source["bytes"] and verified["sha256"] == source["sha256"],
                "SUCCESSOR_V973_CURRENT_ROLE_PIN")
        require(copied.get("same_original_handle") is True and copied.get("original_closed") is True
                and verified["eof"] is True and verified["directory"] is False
                and verified["owner"] == "S-1-5-32-544" and valid_hex(verified["identity"], 48)
                and valid_hex(verified["descriptor_sha256"], 64)
                and type(verified["ordinary_maximum"]) is int and not verified["ordinary_maximum"] & 0xD0156,
                "SUCCESSOR_V973_OBJECT_AUTHORITY")
        result[role] = {key: verified[key] for key in OBJECT_FIELDS}
    require(len({item["identity"] for item in result.values()}) == len(rows), "SUCCESSOR_V973_OBJECT_ALIAS")
    return result


def control_models(rows, package):
    objects = [
        {"role": row["role"], "path": row["protected_target"], "identity": f"{index:048x}",
         "bytes": row["frozen_source"]["bytes"], "sha256": row["frozen_source"]["sha256"],
         "descriptor_sha256": "d" * 64, "owner": "S-1-5-32-544", "ordinary_maximum": 1179817,
         "directory": False, "eof": True}
        for index, row in enumerate(rows, 1)
    ]
    publication = {
        "state": "PASS_PUBLICATION_NATIVE_COHERENT_SEVEN_V973", "formal_native_starts": 0,
        "intents": len(rows), "returned_creates": len(rows), "publisher_identity": {"pid": 2, "created": 3},
        "objects": [dict(item, same_original_handle=True, original_closed=True) for item in objects],
    }
    host = package["host"]

    def build_and_join(copied, verified, *, exit_ok=True):
        pub_bytes = json.dumps(copied).encode("utf-8")
        digest = sha256(pub_bytes).hexdigest()
        exit_row = {
            "schema": "g2-v973-protected-original-exit/1", "native_exit": 0 if exit_ok else 2,
            "publication_sha256": digest, "publication_path": str(V973 / "publication.actual.json"),
            "parent_pid": host["pid"], "parent_created": host["created"], "child_pid": 2, "child_created": 3,
            "input_sha256": package["inputs"]["sha256"], "wrapper_source_sha256": package["wrapper"]["sha256"],
            "publisher_source_sha256": package["publisher"]["sha256"], "original_terminal": True,
            "original_close_returned": True, "stdout_eof": True, "stderr_eof": True, "child_job": False,
        }
        readback = {"schema": READBACK_SCHEMA, "state": "PASS_INDEPENDENT_READBACK_NATIVE_COHERENT_SEVEN_V973",
                    "formal_native_starts": 0, "publication_sha256": digest, "independent_exit": exit_row,
                    "objects": verified}
        return verify_predecessor(rows, package, pub_bytes, json.dumps(exit_row).encode(),
                                  json.dumps(readback).encode())

    result = build_and_join(publication, objects)
    require(len(result) == 7, "SUCCESSOR_CONTROL_CORRECT_SET")
    changed = deepcopy(objects)
    changed[3]["identity"] = "a" * 48
    aliases = deepcopy(objects)
    aliases[1]["identity"] = aliases[0]["identity"]
    alias_publication = deepcopy(publication)
    alias_publication["objects"][1]["identity"] = aliases[0]["identity"]
    probes = (
        ("changed_issuer_identity_same_bytes", publication, changed, True, "SUCCESSOR_V973_CURRENT_ROLE_PIN"),
        ("aliased_physical_roles", alias_publication, aliases, True, "SUCCESSOR_V973_OBJECT_ALIAS"),
        ("nonzero_protected_exit", publication, objects, False, "SUCCESSOR_V973_ORIGINAL_EXIT_SCOPE"),
    )
    rejected = {}
    for label, copied, verified, exit_ok, reason in probes:
        try:
            build_and_join(copied, verified, exit_ok=exit_ok)
        except ValueError as error:
            require(str(error) == reason, "SUCCESSOR_CONTROL_WRONG_REFUSAL")
            rejected[label] = str(error)
        else:
            raise AssertionError(label)
    return {"synthetic_complete_role_set": len(result), "refusals": rejected}


def draft():
    input_bytes, input_ref = read(INPUT_PATH, 8192, INPUT_SHA)
    package_bytes, package_ref = read(V973 / "package.frozen.json", 8192, PACKAGE_SHA)
    old_bytes, old_ref = read(ROOT / "G2_V1054_PARTIAL_ACCEPTANCE_V1.json", 96 << 10, V1054_SHA)
    package, frozen, acceptance = map(json.loads, (package_bytes, input_bytes, old_bytes))
    rows = frozen["entries"]
    roles = [row["role"] for row in rows]
    require(len(roles) == len(set(roles)) == 7 and "PositiveManager" in roles, "SUCCESSOR_V973_FROZEN_ROLES")
    new = acceptance["native_V1045_to_V1053_same_build_manager_clock_and_custody"]["candidate_manager_worktree"]
    manager_bytes, manager_ref = read(Path(new["path"]), 96 << 10, new["sha256"])
    old = next(row for row in rows if row["role"] == "PositiveManager")
    require(manager_ref == new and new["sha256"] != old["frozen_source"]["sha256"]
            and str(NEW_TARGET) != old["protected_target"], "SUCCESSOR_IMMUTABLE_PREDECESSOR")
    for role in ("issuer", "Entry"):
        planned = next(row for row in rows if row["role"] == role)
        require(Path(planned["protected_target"]).name.encode("ascii") in manager_bytes, "SUCCESSOR_MANAGER_IMAGE_PIN")
    for role in ("Observer", "PositiveDriver"):
        planned = next(row for row in rows if row["role"] == role)
        require(planned["frozen_source"]["sha256"].encode("ascii") in manager_bytes, "SUCCESSOR_MANAGER_CONSUMER_PIN")
    controls = control_models(rows, package)
    dependencies = [V973 / "publication.actual.json", Path(package["protected_exit"]),
                    V973 / "independent_readback.actual.json"]
    checks = {str(path): path.is_file() for path in dependencies}
    result = {
        "schema": "g2-v1055-native-manager-successor-publication-prebind/1",
        "state": "SOURCE_PINNED_AWAITING_V973_ORIGINAL_PUBLICATION_AND_READBACK",
        "sources": [input_ref, package_ref, old_ref, manager_ref],
        "V973_preserved_manager_row": old,
        "proposed_new_manager": {"role": "PositiveManager", "source": manager_ref, "target": str(NEW_TARGET),
                                 "new_physical_identity": None, "desired_disposition": "CREATE_NEW_ONLY"},
        "roles_to_keep_from_V973": [role for role in roles if role != "PositiveManager"],
        "predecessor_receipt_presence": checks,
        "synthetic_structure_controls": controls,
        "preparation_authority": None,
        "site_launch_ready": False,
        "formal_dispatch_allowed": False,
        "formal_native_starts": 0,
        "formal_native_remaining": 1,
    }
    if all(checks.values()):
        publication, out_ref = read(dependencies[0], 32 << 10)
        protected_exit, exit_ref = read(dependencies[1], 8192)
        readback, readback_ref = read(dependencies[2], 48 << 10)
        current = verify_predecessor(rows, package, publication, protected_exit, readback)
        result["state"] = "V973_RECORDS_RECONCILED_PENDING_SUCCESSOR_PHYSICAL_CHECK"
        result["sources"].extend((out_ref, exit_ref, readback_ref))
        result["proposed_formal_role_predecessors"] = [current[role] for role in roles if role != "PositiveManager"]
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--snapshot", action="store_true", help="Create one ordinary draft record.")
    arguments = cli.parse_args()
    record = draft()
    if arguments.snapshot:
        with OUT.open("x", encoding="utf-8", newline="\n") as stream:
            json.dump(record, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
    print(json.dumps({"state": record["state"], "structural_controls": record["synthetic_structure_controls"],
                      "site_launch_ready": record["site_launch_ready"], "formal_native_starts": 0}))
