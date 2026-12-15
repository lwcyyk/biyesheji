"""Recheck R56 compact source lists against the two existing T01 predicates."""

import argparse
import ast
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def check(value, label):
    if not value:
        raise ValueError(label)


def exact(path, expected):
    raw = path.read_bytes()
    check(sha256(raw).hexdigest() == expected, path.name)
    return {"path": str(path), "bytes": len(raw), "sha256": expected}


def read(row):
    raw = Path(row["path"]).read_bytes()
    check(len(raw) == row["bytes"] and sha256(raw).hexdigest() == row["sha256"], row["path"])
    return raw


def document(row):
    return json.loads(read(row))


def size(role, rows):
    key = "runtime_files" if role == "ROOT" else "files"
    return len(json.dumps({key: rows}, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))


def predicate(record, name):
    tree = ast.parse(read(record), filename=record["path"])
    names = {"need", "t01_original_pins"} if name == "t01_original_pins" else {
        "AdmissionError", "require", "verify_t01_runtime_catalogue"
    }
    selected = [node for node in tree.body if isinstance(node, (ast.ClassDef, ast.FunctionDef)) and node.name in names]
    check({node.name for node in selected} == names, name)
    assignment, = [node for node in tree.body if isinstance(node, ast.Assign)
                   and any(isinstance(t, ast.Name) and t.id == "T01_FIXED_SOURCES" for t in node.targets)]
    fixed = ast.literal_eval(assignment.value)
    ns = {"T01_FIXED_SOURCES": fixed}
    exec(compile(ast.Module(body=selected, type_ignores=[]), record["path"], "exec"), ns)
    return ns[name], fixed


def refuse(fn, rows, expected):
    try:
        fn(rows)
    except Exception as error:
        check(str(error) == expected, str(error))
        return str(error)
    raise ValueError("negative control unexpectedly accepted")


def check_samples(fn, original, completed, names, error):
    first = refuse(fn, original, error)
    fn(completed)
    changes = []
    for row in completed:
        if row["path"] not in names:
            continue
        changed = [item.copy() for item in completed]
        item = next(item for item in changed if item["path"] == row["path"])
        value = item["identity"]
        item["identity"] = ("1" if value[0] == "0" else "0") + value[1:]
        check(item["sha256"] == row["sha256"] and item["bytes"] == row["bytes"], "negative scope")
        changes.append({"leaf": Path(item["path"]).name, "refusal": refuse(fn, changed, error)})
    check(len(changes) == 6, "T01 controls")
    return {"missing_ID": first, "all_six_match": True, "one_ID_changed": changes}


def reconstruct():
    ledger = exact(ROOT / "G2_V1161_PARTIAL_LEDGER_V1.json",
                   "f4e72ad05b6bee6aaecc75e815562248c79a8a5dc02642ba5281beeedbb32f75")
    current = document(ledger)
    check(current["state"] == "COMMITTED", "archive state")
    accepted = document(current["acceptance"])
    refs = {
        "anchor": ledger,
        "V889": exact(ROOT / "G2_V889_R56_SINGLE_READ_OUTPUT_INVENTORY_V1/runtime_certificate_read_floor.actual.json",
                      "33ef54dd4601714c55c1479337a7dda7b2503e1b46660ddf15afb9fe18a1b997"),
        "V942": exact(ROOT / "G2_V942_R56_V941_CURRENT_RUNTIME_SOURCE_WINDOW_V1/runtime_catalogue.actual.json",
                      "45be4d407f1f352160b261eda6bb7d27a21628631e7b7ef6ab7ed02d05047f87"),
        "V1002": accepted["r56_V1002_current_conditional_R2_rebase"]["evidence"],
        "V1124": accepted["r56_V1123_V1124_actual_H_L_release_R2"]["receipt"],
        "V1136": accepted["r56_V1136_V1137_same_issuer_postbirth_manifest_full_W"]["actual_fixture"],
    }
    base, catalogue, old, prior, ordinary = (document(refs[name]) for name in ("V889", "V942", "V1002", "V1124", "V1136"))
    table = {f["path"]: f for f in catalogue["source_rows"]}
    check(len(table) == 106 and not catalogue["formal_loader_enabled"], "catalogue scope")
    code_rows = {Path(path).name: row for path, row in table.items()
                 if Path(path).parent.name == "G2_R56_DIRECT_SOURCE_V941"}
    root_check, root_sources = predicate(code_rows["root_provider.py"], "t01_original_pins")
    worker_check, worker_sources = predicate(code_rows["targeted_validator.py"], "verify_t01_runtime_catalogue")
    check(root_sources == worker_sources and len(root_sources) == 6, "fixed source sets")
    host = read(code_rows["trusted_h.py"]).decode("utf-8")
    check('inner_runtime = document(inner["runtime_certificate"])' in host, "H inner certificate site")
    leaf = read(code_rows["targeted_validator.py"]).decode("utf-8")
    check('verify_t01_runtime_catalogue(runtime_lock["files"])' in leaf, "L/W T01 gate")
    check('shared.read_catalogue("W" if mode == "worker" else "L"' in leaf, "role selection")
    holder = {row["module"]: row for row in ordinary["full_source_window"]["T01_holder"]}
    actual_w = ordinary["W_workload"]["t01"]
    mapped = {row["path"]: row for row in actual_w["extension_images"]["rows"]}
    check(set(holder) == set(root_sources) == set(actual_w["loaded"]), "T01 same-window set")
    for module, item in root_sources.items():
        path = item["path"]
        check(all(holder[module][key] == table[path][key] == value for key, value in item.items()), module)
        check(actual_w["loaded"][module] == path, module)
        if path in mapped:
            match = mapped[path]
            check(match["same_ntstatus"] == 0 and match["identity"] == item["identity"]
                  and match["bytes"] == item["bytes"] and match["unmap_returned"] and match["source_closed"], module)
        else:
            check(all(actual_w["consumed"][module][k] == v for k, v in item.items()), module)
    check(len(mapped) == 2 and len(actual_w["consumed"]) == 4, "T01 image proof")
    t01_paths = {row["path"] for row in root_sources.values()}
    profiles = catalogue["proposed_role_source_lists"]
    check(profiles["L"] == profiles["W"], "shared inner rows")
    check(t01_paths.isdisjoint(catalogue["proposed_shared_image_rows"]), "local T01 custody")
    original, completed, widths = {}, {}, {}
    for role, paths in profiles.items():
        original[role] = [{key: table[p][key] for key in ("path", "bytes", "sha256")} for p in paths]
        completed[role] = [dict(item, identity=table[item["path"]]["identity"])
                           if item["path"] in t01_paths else item.copy() for item in original[role]]
        before, after = size(role, original[role]), size(role, completed[role])
        check(before == old["role_compact_certificate_current"][role], role + " baseline")
        widths[role] = {"before": before, "with_required_IDs": after, "delta": after - before}
    controls = {
        "ROOT": check_samples(root_check, original["ROOT"], completed["ROOT"], t01_paths, "T01_ROOT_CUSTODY_REFERENCE"),
        "L_W_shared": check_samples(worker_check, original["W"], completed["W"], t01_paths, "T01_WORKER_CATALOGUE_REFERENCE"),
    }
    check(base["read_count_for_inner_list"] == {"H": 1, "L": 1, "W": 1}, "inner read sites")
    repeats = {"ROOT": 1, "H": 1, "L_W_shared": sum(base["read_count_for_inner_list"].values())}
    def sum_bodies(key):
        return widths["ROOT"][key] + widths["H"][key] + repeats["L_W_shared"] * widths["W"][key]
    old_cost = sum_bodies("before")
    new_cost = sum_bodies("with_required_IDs")
    check(old_cost == base["additional_named_document_body_floor"] == 80041, "V889 same tariff")
    check(new_cost - old_cost == 1488, "ID tariff")
    check(prior["prior_conditional_selected_R2"] == old["conditional_selected_range_requests"], "V1124 baseline")
    adjusted = [amount - old_cost + new_cost for amount in prior["current_conditional_selected_R2"]]
    reference = old["historical_32MiB_reference"]
    rows = {
        "schema": "g2-v1164-projected-runtime-row-sets/1",
        "scope": "T01 identity-complete rows. Role membership remains projected.",
        "ROOT": {"runtime_files": completed["ROOT"]}, "H": {"files": completed["H"]},
        "L_W_shared": {"files": completed["W"]},
        "approved": False, "execution_authorized": False, "formal_loader_enabled": False,
    }
    result = {
        "schema": "g2-v1164-r56-t01-required-identity-cost/1", "sources": refs,
        "state": "T01_REQUIRED_IDENTITIES_MATCH_EXISTING_ROOT_AND_WORKER_PREDICATES",
        "current_role_checks": controls, "same_W": ordinary["roles"]["W"]["connected"]["birth"],
        "widths": widths, "explicit_document_read_multiplicity": repeats,
        "old_named_body_bytes": old_cost, "revised_named_body_bytes": new_cost,
        "additional_named_R2_body_bytes": new_cost - old_cost,
        "previous_conditional_range": prior["current_conditional_selected_R2"],
        "updated_conditional_range": adjusted, "historical_reference_bytes": reference,
        "conditional_proof_gap_bytes": [n - reference for n in adjusted],
        "scope": "Only the two existing T01 predicates and V889/V1002 compact list accounting were exercised. A selected body width excludes all other certificate fields and extra I/O. The formal issuer, role closure and actual approved limits are open.",
        "formal_R56_starts": 0, "formal_28_54": "NOT_RUN", "formal_native_starts": 0,
        "formal_native_remaining": 1, "formal_dispatch_allowed": False, "formal_R56_read_cap": None,
        "actual_formal_overrun": "UNKNOWN", "protected_writes": 0, "role_starts": 0,
    }
    return rows, result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", action="store_true")
    args = parser.parse_args()
    rows, result = reconstruct()
    for path, obj in ((HERE / "source_rows.unapproved.json", rows), (HERE / "identity_cost.actual.json", result)):
        raw = (json.dumps(obj, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
        if args.archive:
            with path.open("xb") as f:
                check(f.write(raw) == len(raw), "short record")
        check(path.read_bytes() == raw, "replay mismatch")
        if obj is rows:
            result["row_sets"] = {"path": str(path), "bytes": len(raw), "sha256": sha256(raw).hexdigest()}
    print(json.dumps({"state": result["state"], "delta": result["additional_named_R2_body_bytes"],
                      "projection": result["updated_conditional_range"], "gap": result["conditional_proof_gap_bytes"],
                      "receipt_sha256": sha256(raw).hexdigest()}))


if __name__ == "__main__":
    main()
