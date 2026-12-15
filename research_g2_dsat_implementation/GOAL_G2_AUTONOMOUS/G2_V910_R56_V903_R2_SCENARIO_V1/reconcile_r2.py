"""Recompute the R56 named read scenario for the published V903 source set."""

import ast
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
ROLES = ("ROOT", "H", "L", "W")
ANCHORS = {
    "V887_role_baseline": ("G2_V887_R56_CURRENT_PREFIX_R2_PARTITION_V1/r56_current_prefix_r2.actual.json",
                           "6defd82c6fd1b8f9891b673a7bb8ed68e54423dabe96adf624f2535e05421a8d"),
    "V889_certificate_floor": ("G2_V889_R56_SINGLE_READ_OUTPUT_INVENTORY_V1/runtime_certificate_read_floor.actual.json",
                               "33ef54dd4601714c55c1479337a7dda7b2503e1b46660ddf15afb9fe18a1b997"),
    "V889_archive": ("G2_V889_R56_SINGLE_READ_OUTPUT_INVENTORY_V1/single_read_archive.actual.json",
                     "6d596a647592f09fd301c15097d77f9a21ad22c9cf737875c9d7f8c320c1ace9"),
    "V848_same_W": ("G2_V848_PARTIAL_ACCEPTANCE_V1.json",
                     "7efb2f8a1327b802d4f12d087e9f7fee8fecbde84933285ab8a586512ebed611"),
    "V903_reuse": ("G2_V903_R56_ROOT_RUNTIME_PIN_REUSE_V1/source_reuse.actual.json",
                   "4f33be938dccc622eaff1f002c7e3babd487665847b72b993612bbb5d8b14be0"),
    "V909_catalogue": ("G2_V909_R56_V903_RUNTIME_CATALOGUE_V1/runtime_catalogue.unapproved.json",
                        "ea266d21bac5040f05a798d923844a8d9da4b8bc4fceb22d88310404dccc641b"),
}


def pin(path, checksum):
    with path.open("rb", buffering=0) as file:
        raw = file.read(262145)
    assert len(raw) <= 262144 and sha256(raw).hexdigest() == checksum, path
    return raw, {"path": str(path), "bytes": len(raw), "sha256": checksum}


def compact(doc):
    return json.dumps(doc, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def name_list_bytes(table, profiles):
    lengths = {}
    for role in ROLES:
        rows = [{field: table[path.casefold()][field] for field in ("path", "bytes", "sha256")}
                for path in profiles[role]]
        lengths[role] = len(compact({"runtime_files" if role == "ROOT" else "files": rows}))
    return lengths


def loader_requests(raw):
    bindings = {target.id: node.value for node in ast.parse(raw).body if isinstance(node, ast.Assign)
                for target in node.targets if isinstance(target, ast.Name)}
    specs = ast.literal_eval(bindings["_SPECS"])
    roles = ast.literal_eval(bindings["_ROLE_SOURCE"])
    assert roles == {"ROOT": "ROOT", "H": "H", "L": "L", "W": "L"}
    shared = set(specs) - set(roles.values())
    assert len(shared) == 18
    common = len(raw) + 1 + sum(specs[name][1] + 1 for name in shared)
    return {role: common + specs[name][1] + 1 for role, name in roles.items()}


def main():
    data, refs = {}, {}
    for name, (relative, checksum) in ANCHORS.items():
        raw, refs[name] = pin(BASE / relative, checksum)
        data[name] = json.loads(raw)
    updated = data["V909_catalogue"]
    earlier, refs["V885_catalogue"] = pin(Path(updated["basis"]["V885"]["path"]), updated["basis"]["V885"]["sha256"])
    old_table = {row["path"].casefold(): row for row in json.loads(earlier)["rows"]}
    new_table = {row["path"].casefold(): row for row in updated["source_rows"]}
    changes = updated["source_changes"]
    old_role_body = data["V887_role_baseline"]["role_breakdown"]
    old_roles = {role: row["actual_files"] for role, row in old_role_body.items()}
    new_roles = updated["proposed_role_source_lists"]
    previous_widths = name_list_bytes(old_table, old_roles)
    current_widths = name_list_bytes(new_table, new_roles)
    assert previous_widths == current_widths == {"ROOT": 15162, "H": 15478, "L": 16467, "W": 16467}
    assert set(new_roles) == set(ROLES)
    shared_new = {path.casefold() for path in updated["proposed_shared_image_rows"]}
    rebound = {row["current"]["path"].casefold(): row["old"]["path"].casefold() for row in changes.values()}
    shared_old = {rebound.get(path, path) for path in shared_new}
    assert len(shared_new) == len(shared_old) == 17

    role_deltas = {}
    for role in ROLES:
        old_total = sum(old_table[path]["bytes"] + 1 for path in old_roles[role] if path not in shared_old)
        next_total = sum(new_table[path.casefold()]["bytes"] + 1 for path in new_roles[role] if path.casefold() not in shared_new)
        assert old_total == old_role_body[role]["local_read_with_17_images_shared_bytes"]
        role_deltas[role] = next_total - old_total
    assert role_deltas == {"ROOT": 1425, "H": 0, "L": 0, "W": 0}

    frozen = changes["direct_loader.py"]
    old_raw, refs["V776_loader"] = pin(BASE / "G2_V776_R56_NATIVE_ABI_SAME_W_ISSUER_JOIN_V1/STAGED/direct_loader.py",
                                      frozen["old"]["sha256"])
    new_raw, refs["V903_loader"] = pin(BASE / "G2_V903_R56_ROOT_RUNTIME_PIN_REUSE_V1/STAGED/direct_loader.py",
                                      frozen["current"]["sha256"])
    old_loads, new_loads = loader_requests(old_raw), loader_requests(new_raw)
    assert all(old_loads[role] == old_role_body[role]["actual_loader_prefix_body_requests"] for role in ROLES)
    loader_delta = sum(new_loads[role] - old_loads[role] for role in ROLES)
    assert loader_delta == 1425 and updated["body_delta_from_V885"] == 1425

    floor = data["V889_certificate_floor"]
    active_w = data["V848_same_W"]["R56_joined_V825"]
    assert active_w["active_chain_witness_read_requested"] == data["V889_archive"]["earlier_active_W_read_remains"] == 128148
    assert not any(Path(path).name.casefold() == "local_control_flow_witness.jsonl" for paths in new_roles.values() for path in paths)
    previous_total = floor["named_request_floor_with_certificate_rows"]
    rebased = previous_total + updated["body_delta_from_V885"] + sum(role_deltas.values()) + loader_delta
    reusable_body = changes["root_provider.py"]["current"]["bytes"] + 1
    reuse = data["V903_reuse"]["runtime_recheck"]
    assert reuse["body_and_eof_requested"] == 0 and reuse["read_requests"] == 9472
    selected_with_reuse = rebased - reusable_body + reuse["read_requests"]
    selected_with_active_w = selected_with_reuse + active_w["active_chain_witness_read_requested"]
    reference = floor["historical_32MiB_reference"]
    assert (rebased, selected_with_reuse, selected_with_active_w, selected_with_active_w - reference) == (
        33590550, 33530940, 33659088, 104656)
    report = {"schema": "g2-v910-r56-conditional-v903-r2-reconciliation/1",
              "state": "SELECTED_SAME_W_SCENARIO_EXCEEDS_HISTORICAL_REFERENCE_WITH_REUSE",
              "sources": refs, "prior_named_baseline": previous_total,
              "deltas": {"holder_body": updated["body_delta_from_V885"], "direct_loader_total": loader_delta,
                         "role_runtime_bodies": role_deltas, "compact_certificate_body": 0},
              "reusable_ROOT_body_and_EOF": reusable_body, "observed_reuse_metadata_requests": reuse["read_requests"],
              "V825_live_W_witness_requests": active_w["active_chain_witness_read_requested"],
              "scenario_selected_rebased_without_reuse": rebased,
              "scenario_selected_with_reuse": selected_with_reuse,
              "scenario_selected_with_reuse_and_live_W": selected_with_active_w,
              "historical_32_MiB_reference": reference, "scenario_gap": selected_with_active_w - reference,
              "formal_R56_read_cap": None, "formal_R56_budget_credit": 0, "actual_formal_overrun": "UNKNOWN",
              "formal_starts": 0, "new_role_starts": 0,
              "scope": "Reuse of the V887/V889 selected topology, current source sizes, a V903 component metadata sample and the separate V825 live W witness read. This is a conditional scenario; actual formal I/O, overlaps and omitted costs remain open."}
    with (HERE / "r2_scenario.unapproved.json").open("x", encoding="utf-8", newline="\n") as file:
        json.dump(report, file, ensure_ascii=False, indent=2)
        file.write("\n")
    print(json.dumps({k: report[k] for k in ("state", "scenario_selected_rebased_without_reuse",
                                             "scenario_selected_with_reuse_and_live_W", "scenario_gap")}))


if __name__ == "__main__":
    main()
