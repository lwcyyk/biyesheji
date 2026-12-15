"""Partition the fixed named R56 requests using the current V776 prefix receipts."""

from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
REFERENCE_LIMIT = 32 * 1024 * 1024
ROLES = ("ROOT", "H", "L", "W")


def pin(row):
    raw = Path(row["path"]).read_bytes()
    assert len(raw) == row["bytes"] and sha256(raw).hexdigest() == row["sha256"]
    return raw


def ref(path):
    raw = path.read_bytes()
    return {"path": str(path), "bytes": len(raw), "sha256": sha256(raw).hexdigest()}


def recorded(version):
    ledger = json.loads((ROOT / f"G2_{version}_PARTIAL_LEDGER_V1.json").read_bytes())
    assert ledger["revision"] == version and ledger["state"] == "COMMITTED"
    return ledger["acceptance"], json.loads(pin(ledger["acceptance"]))


def main():
    base_refs = {}
    base_refs["V885"], v885 = recorded("V885")
    base_refs["V886"], v886 = recorded("V886")
    base_refs["V848"], v848 = recorded("V848")
    evidence = json.loads(pin(v886["r56"]["verified"]))
    latest = json.loads(pin(v886["r56"]["raw"]))
    v885_full = json.loads(pin(v885["R56"]["actual"]))
    v825 = json.loads(pin(v848["R56_joined_V825"]["inputs"]["raw_chain"]))
    manifest = {x["path"].casefold(): x for x in v885_full["rows"]}
    assert len(manifest) == 106
    full = sum(row["bytes"] + 1 for row in manifest.values())
    assert full == v885_full["actual_selected_body_and_EOF_requests"] == 24262091
    shared = {x["path"].casefold(): x for x in latest["holders"]}
    assert len(shared) == 17
    fields = ("identity", "bytes", "sha256")
    for key, value in shared.items():
        assert all(manifest[key][item] == value[item] for item in fields)
    t01 = {x["path"].casefold(): x for x in v825["W_component"]["T01_holder"]}
    assert len(t01) == 6 and not (shared.keys() & t01.keys())
    for key, value in t01.items():
        assert all(manifest[key][item] == value[item] for item in fields)
    loader = json.loads(pin(v886["r56"]["intent"]))["loader"]
    assert loader["bytes"] == 9449

    def body_plus_eof(keys):
        return sum(manifest[key]["bytes"] + 1 for key in keys)

    role_rows = {}
    for role in ROLES:
        receipt = evidence["role_results"][role]
        assert receipt["mapped"] == len(shared)
        raw = pin(evidence["raw_streams"][role]["stdout"])
        first = json.loads(raw.splitlines()[0])
        assert first["phase"] == "PREFIX_READY" and first["role"] == role and first["formal_loader_enabled"] is False
        chosen = {row["path"].casefold() for row in first["origins"]}
        caches = {row["existing_cache"].casefold() for row in first["origins"] if row["existing_cache"]}
        keys = chosen | caches | shared.keys()
        if role != "ROOT":
            keys.remove(first["role_path"].casefold())
        if role in ("ROOT", "L", "W"):
            keys |= t01.keys()
        assert keys <= manifest.keys(), keys - manifest.keys()
        isolated = keys - shared.keys()
        requests = first["named_loader_charge"]
        assert requests["io"] == requests["win32"] == 95
        audit_only = {path.casefold() for path in first["explicit_or_audit_opens"]} - manifest.keys()
        role_rows[role] = {"source_rows": len(keys), "local_rows_with_current_shared_images": len(isolated),
                           "role_source_after_V739_convention": first["role_path"], "actual_files": sorted(keys),
                           "local_read_if_not_shared_bytes": body_plus_eof(keys),
                           "local_read_with_17_images_shared_bytes": body_plus_eof(isolated),
                           "actual_loader_prefix_body_requests": requests["read_bytes"] + loader["bytes"] + 1,
                           "actual_mapping_metadata_requests": receipt["selected_native_metadata_requests"],
                           "audit_open_names_outside_named_catalogue": sorted(audit_only)}

    shared_once = body_plus_eof(shared)
    assert shared_once == evidence["one_holder_original_body_and_EOF_requests"] == 21391961
    all_roles_local = sum(r["local_read_if_not_shared_bytes"] for r in role_rows.values())
    remaining_role_reads = sum(r["local_read_with_17_images_shared_bytes"] for r in role_rows.values())
    assert all_roles_local == remaining_role_reads + 4 * shared_once
    prefix = sum(r["actual_loader_prefix_body_requests"] for r in role_rows.values())
    assert prefix == 886414
    image_meta = sum(r["actual_mapping_metadata_requests"] for r in role_rows.values())
    assert image_meta == 162192
    scenarios = {}
    for name, subtotal in (("independent_role_path_floor_without_loader_or_mapping_extras", all_roles_local),
                           ("one_named_shared_holder_and_role_local_reads", shared_once + remaining_role_reads + prefix + image_meta),
                           ("same_shape_if_full_106_object_outer_intake_also_required", full + remaining_role_reads + prefix + image_meta)):
        scenarios[name] = {"selected_read_requests": subtotal, "difference_to_historical_32_MiB": REFERENCE_LIMIT - subtotal}
    report = {"schema": "g2-v887-r56-current-prefix-r2-partition/1", "state": "PASS_CURRENT_SELECTED_R56_READ_PARTITION",
              "basis": base_refs, "targeted_objects": len(manifest), "holder_images": len(shared), "t01_rows": len(t01),
              "role_breakdown": role_rows, "actual_shared_holder_reads": shared_once, "actual_loader_prefix_requests": prefix,
              "actual_mapping_metadata_requests": image_meta, "remaining_role_read_projection": remaining_role_reads,
              "actual_full_outer_named_source_window": full, "scenarios": scenarios,
              "scope_limit": "Conditional V739 role-catalogue convention applied to current observed V776 prefixes with same-W V825 T01 sources. Counts whole bodies plus one EOF per specified named reread. Phase measurements come from separate ordinary evidence; no current formal end-to-end run is inferred. Extra pre-QPC/implicit I/O, issuer control, actual work, retention and cleanup are open.",
              "formal_limit_approved": False, "formal_R56_starts": 0, "formal_native_starts": 0}
    with (HERE / "r56_current_prefix_r2.actual.json").open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print(json.dumps({"state": report["state"], "scenarios": scenarios}, ensure_ascii=False))


if __name__ == "__main__":
    main()
