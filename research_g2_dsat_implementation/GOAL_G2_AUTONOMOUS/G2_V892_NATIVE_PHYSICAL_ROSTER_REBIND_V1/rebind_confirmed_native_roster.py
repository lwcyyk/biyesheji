"""Derive an unapproved runtime roster from the V891 independent physical readback."""

from hashlib import sha256
import json
from pathlib import Path
import re


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SITE = ROOT / "G2_V891_NATIVE_V890_SEVEN_OBJECT_PUBLICATION_V1"
IDENTITY_FIELDS = ("path", "identity", "bytes", "sha256")
ROLE_SET = {"S", "ROOT", "Entry", "issuer", "Observer", "PositiveDriver", "PositiveManager"}
RUNTIME_ROLES = {"S", "ROOT", "Entry", "issuer", "Observer"}
DESCRIPTOR = "226a6add4c98313094c94a82945235a9c4a03bf7ba46659b746d5d199ef812b2"


def require(state, issue):
    if not state:
        raise ValueError(issue)


def sha(raw):
    return sha256(raw).hexdigest()


def ref(path, raw):
    return {"path": str(path), "bytes": len(raw), "sha256": sha(raw)}


def pinned(row):
    path = Path(row["path"])
    raw = path.read_bytes()
    require(ref(path, raw) == row, "V892_INPUT_PIN:" + path.name)
    return raw


def same_ref(left, right):
    return all(left[key] == right[key] for key in IDENTITY_FIELDS)


def validated_readback(binding, source):
    require(type(source) is list and len(source) == len(ROLE_SET), "V892_READBACK_COUNT")
    out = {}
    expected = binding["native_and_python_deltas"]
    known_ids = {row["old"]["identity"] for row in expected.values()}
    for row in source:
        role = row.get("role")
        require(role in ROLE_SET and role not in out, "V892_READBACK_ROLE")
        candidate = expected[role]["candidate"]
        require(all(row.get(k) == candidate[k] for k in ("path", "bytes", "sha256"))
                and type(row.get("bytes")) is int and row["bytes"] > 0
                and type(row.get("identity")) is str and re.fullmatch(r"[0-9a-f]{48}", row["identity"])
                and row["identity"] not in known_ids, "V892_READBACK_LOCATOR_OR_DIGEST")
        require(row.get("eof") is True and row.get("directory") is False and row.get("owner") == "S-1-5-32-544"
                and row.get("descriptor_sha256") == DESCRIPTOR and row.get("ordinary_maximum") == 1179817,
                "V892_READBACK_PROTECTION")
        out[role] = row | {"readback_state": "PASS", "descriptor_protected": True}
        known_ids.add(row["identity"])
    return out


def rebind_plan(old, binding, protected):
    require(old["dispatch_enabled"] is False and old["formal_native_starts"] == 0
            and old["formal_native_remaining"] == 1 and all(value is None for value in old["formal_approved_resources"].values()),
            "V892_UNAPPROVED_BASE_REQUIRED")
    require(protected.keys() == ROLE_SET and len(old["runtime_sources"]) == old["runtime_source_count"] == 167,
            "V892_INPUT_ROSTER")
    delta = binding["native_and_python_deltas"]
    positions = binding["rebind_after_confirmed_readback"]
    new = old.copy()
    used = {row["identity"] for row in protected.values()}
    for table in ("runtime_sources", "observer_source_records", "protected_role_objects"):
        records = list(old[table])
        require(set(positions[table]) == RUNTIME_ROLES, "V892_POSITION_ROLES")
        seen = set()
        for role, offsets in positions[table].items():
            require(len(offsets) == 1 and type(offsets[0]) is int and 0 <= offsets[0] < len(records)
                    and offsets[0] not in seen, "V892_POSITION_ALIAS")
            index = offsets[0]
            seen.add(index)
            previous = records[index]
            require(same_ref(previous, delta[role]["old"]) and (table == "runtime_sources" or previous["role"] == role),
                    "V892_PREDECESSOR_ROW")
            records[index] = ({k: protected[role][k] for k in IDENTITY_FIELDS} if table == "runtime_sources"
                              else protected[role].copy())
        require(not any(record["identity"] in used for i, record in enumerate(records) if i not in seen),
                "V892_RETAINED_OBJECT_ALIAS")
        require(len({r["path"].casefold() for r in records}) == len(records), "V892_RESULT_PATH_ALIAS")
        new[table] = records
    require(same_ref(old["driver"], delta["PositiveDriver"]["old"]), "V892_PRIOR_DRIVER")
    new["driver"] = protected["PositiveDriver"].copy()
    require({k for k in old if old[k] != new[k]} == {"driver", "runtime_sources", "observer_source_records", "protected_role_objects"},
            "V892_IMMUTABLE_APPROVAL_SCOPE")
    return new


def published_rows(package):
    publisher_path = SITE / "publication.actual.json"
    pub_body = publisher_path.read_bytes()
    pub = json.loads(pub_body)
    read = json.loads((SITE / "independent_readback.actual.json").read_bytes())
    witness_body = Path(package["protected_exit"]).read_bytes()
    witness = json.loads(witness_body)
    require(pub["state"] == "PASS_PUBLICATION_NATIVE_COHERENT_SEVEN_V891"
            and read["state"] == "PASS_INDEPENDENT_READBACK_NATIVE_COHERENT_SEVEN_V891"
            and pub["intents"] == pub["returned_creates"] == len(read["objects"]) == len(ROLE_SET)
            and pub["formal_native_starts"] == read["formal_native_starts"] == 0,
            "V892_COMPLETE_V891_PUBLISH_REQUIRED")
    require(witness == read["independent_exit"] and witness["parent_pid"] == package["host"]["pid"]
            and str(witness["parent_created"]) == package["host"]["created"] and witness["native_exit"] == 0
            and witness["child_pid"] == pub["publisher_identity"]["pid"]
            and str(witness["child_created"]) == str(pub["publisher_identity"]["created"])
            and witness["original_terminal"] is True and witness["original_close_returned"] is True
            and witness["stdout_eof"] is True and witness["stderr_eof"] is True and witness["child_job"] is False,
            "V892_INDEPENDENT_ORIGINAL_EXIT")
    require(witness["publisher_source_sha256"] == package["publisher"]["sha256"]
            and witness["wrapper_source_sha256"] == package["wrapper"]["sha256"]
            and witness["input_sha256"] == package["inputs"]["sha256"]
            and witness["publication_sha256"] == read["publication_sha256"] == sha(pub_body),
            "V892_INDEPENDENT_PUBLICATION_PIN")
    for lane in ("stdout", "stderr"):
        raw_path = SITE / f"publisher.{lane}.raw"
        raw = raw_path.read_bytes()
        require(witness[f"{lane}_path"] == str(raw_path) and witness[f"{lane}_bytes"] == len(raw)
                and witness[f"{lane}_sha256"] == sha(raw), "V892_RAW_EOF_WITNESS")
    return read["objects"]


def save_unapproved(path, value):
    body = (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode()
    try:
        with path.open("xb") as f:
            require(f.write(body) == len(body), "V892_OUTPUT_WRITE")
    except FileExistsError:
        require(path.read_bytes() == body, "V892_OUTPUT_ALREADY_DIFFERS")
    return ref(path, body)


def main():
    ledger = json.loads((ROOT / "G2_V891_PARTIAL_LEDGER_V1.json").read_bytes())
    require(ledger["state"] == "COMMITTED", "V892_V891_LEDGER")
    accepted = json.loads(pinned(ledger["acceptance"]))
    package = json.loads(pinned(accepted["package"]))
    binding = json.loads(pinned(accepted["same_build_candidate"]))
    original = json.loads(pinned(binding["physical_prior_draft"]))
    protected = validated_readback(binding, published_rows(package))
    rebound = rebind_plan(original, binding, protected)
    previous = json.loads(pinned(accepted["native_current_protected_route"]))
    require(previous["formal_dispatch_allowed"] is False and previous["formal_native_remaining"] == 1,
            "V892_PREVIOUS_UNAPPROVED_ROUTE")
    plan = save_unapproved(HERE / "UNAPPROVED_MANAGER_BASE_V891.json", rebound)
    readback = SITE / "independent_readback.actual.json"
    save_unapproved(HERE / "protected_source_route.unapproved.json", {
        "schema": "g2-v892-seven-object-physical-route/1", "state": "V891_CONFIRMED_PHYSICAL_SOURCE_CANDIDATE",
        "predecessor": accepted["native_current_protected_route"],
        "selected_components": previous["selected_components"] | protected, "rebound_unapproved_plan": plan,
        "independent_readback": ref(readback, readback.read_bytes()), "formal_dispatch_allowed": False,
        "formal_native_starts": 0, "formal_native_remaining": 1,
    })
    print("V892_PHYSICAL_ROSTER_REBOUND_UNAPPROVED")


if __name__ == "__main__":
    main()
