"""Read-only join of the original Native publication and its authority supplement."""

import argparse
from contextlib import ExitStack
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
V695 = BASE / "G2_V695_NATIVE_ENTRY_BOUND_PROTECTED_PUBLICATION_V1"
V696 = BASE / "G2_V696_NATIVE_JOB_FREE_ENTRY_BOUND_WITNESS_PREFLIGHT_V1"
V708 = BASE / "G2_V708_NATIVE_AUTHORITY_PUBLICATION_SUPPLEMENT_V1"
RESULT = HERE / "catalogue.binding.actual.json"
REPLACEMENTS = ("PositiveDriver", "PositiveManager")
AUTHORITY_AUX = ("AuthorityDocumentRecords", "AuthoritySession", "AuthorityTerminalObservation",
                 "AuthorityTerminalStreamEvidence", "AuthorityListenerDescriptor")
ROLES = REPLACEMENTS + AUTHORITY_AUX


def require(ok, issue):
    if not ok:
        raise ValueError(issue)


def bounded_body(path, cap):
    with path.open("rb", buffering=0) as stream:
        raw = stream.read(cap + 1)
    require(0 < len(raw) <= cap, "V709_CONTROL_RECORD_WIDTH:" + path.name)
    return raw


def scope():
    frozen = V695 / "binder.py"
    raw = frozen.read_bytes()
    require(sha256(raw).hexdigest() == "a2ec72a552f847b8e47a287b0364bdd49d947ab94f91c6d76a7dfbd1c84b667b",
            "V709_BASE_BINDER_SOURCE")
    base = {"__file__": str(frozen), "__name__": "_v709_bound_base"}
    exec(compile(raw, str(frozen), "exec"), base)
    binder, helpers, old, prior, prior_entries, earlier = base["references"]()
    path = V708 / "package.frozen.json"
    raw = base["bound"](path, "b3d8091846fa1ec3bf27bbbb2e415e46b9741d6d82ca20474c7aa191f3d23fca")
    package = json.loads(raw)
    inputs = json.loads(binder.exact(package["inputs"]))
    rows = inputs["entries"]
    require(package["state"] == "FROZEN_PREPARATION_ONLY"
            and package["base_frozen_package"] == earlier["V695"]
            and package["protected_code_files"] == len(ROLES)
            and tuple(row["role"] for row in rows) == ROLES
            and not package["formal_dispatch_allowed"]
            and package["formal_native_starts"] == 0 and package["formal_native_remaining"] == 1
            and not {Path(row["protected_target"]) for row in prior_entries}.intersection(
                Path(row["protected_target"]) for row in rows), "V709_PACKAGE_SCOPE")
    return base, binder, helpers, old, prior, prior_entries, package, rows, binder.ref(path, raw)


def agree_receipts(binder, helpers, source, first, second):
    checked = helpers.classify_authority(source, first)
    require(first["role"] == second["role"] == source["role"]
            and first["same_original_handle"] is True and first["original_closed"] is True
            and second["eof"] is True and all(first[key] == second[key] for key in binder.JOIN_KEYS),
            "V709_SUPPLEMENT_RECEIPT_ID_OR_AUTHORITY_MISMATCH")
    return checked


def fresh_object(binder, helpers, anchors, api, ordinary, held, source, expected):
    path = Path(source["protected_target"])
    require(path.parent == binder.CODE and source["desired_disposition"] == "CREATE_NEW_ONLY",
            "V709_SUPPLEMENT_PATH")
    handle = held.enter_context(api.open(path, 0x80020080, share=1))
    actual = anchors.target_facts(api, handle, path, ordinary)
    require(all(actual[key] == expected[key] for key in binder.JOIN_KEYS if key != "sha256"),
            "V709_CURRENT_ORIGINAL_METADATA_MISMATCH")
    actual.update(sha256=anchors.hash_exact(api, handle, actual["bytes"]), eof=True)
    verified = helpers.classify_authority(source, actual)
    api.source_end_identity(handle, verified)
    return handle, verified


def collect(binder, helpers, package, entries, base):
    source = package["publisher"]
    publisher = binder.module("_v709_frozen_supplement", Path(source["path"]), binder.exact(source))
    publisher.sys = helpers.ReaderArguments(package["wrapper"]["sha256"])
    anchors = publisher.publisher()
    sdk, api = publisher.api_for(anchors)
    first_path = V708 / "publication.actual.json"
    second_path = V708 / "independent_readback.actual.json"
    with ExitStack() as held:
        held.callback(publisher.retain_if_unknown, api)
        actor, ordinary = held.enter_context(anchors.ordinary_actor(sdk, api))
        parents = anchors.parents(api, held, ordinary)
        first_raw = helpers.snapshot_read(api, held, first_path, 16384)
        second_raw = helpers.snapshot_read(api, held, second_path, 32768)
        first, second = map(json.loads, (first_raw, second_raw))
        terminal = publisher.external_exit(anchors, api, held, ordinary)
        require(first["state"] == "PASS_PUBLICATION_CURRENT_SUPPLEMENT_ONLY"
                and first["intents"] == first["returned_creates"] == len(first["objects"]) == len(entries)
                and first["role_starts"] == first["formal_native_starts"] == 0
                and second["state"] == "PASS_INDEPENDENT_READBACK_CURRENT_SUPPLEMENT_ONLY"
                and len(second["objects"]) == len(entries) and second["formal_native_starts"] == 0
                and second["meter_snapshot_before_final_record"]["live_handles"] == 0
                and second["independent_exit"] == terminal
                and second["publication_sha256"] == terminal["publication_sha256"] == sha256(first_raw).hexdigest()
                and terminal["publication_path"] == str(first_path)
                and terminal["child_pid"] == first["publisher_identity"]["pid"]
                and str(terminal["child_created"]) == str(first["publisher_identity"]["created"]),
                "V709_PROTECTED_SUPPLEMENT_TERMINAL_JOIN")
        expected = [agree_receipts(binder, helpers, entry, earlier, later) for entry, earlier, later
                    in zip(entries, first["objects"], second["objects"], strict=True)]
        require_fresh_roles(base, {entry["role"]: row for entry, row in zip(entries, expected, strict=True)})
        objects = [fresh_object(binder, helpers, anchors, api, ordinary, held, entry, row)
                   for entry, row in zip(entries, expected, strict=True)]
        for handle, row in objects:
            api.source_end_identity(handle, row)
        for handle, wanted, before in parents:
            require(anchors.parent_facts(api, wanted[0], handle, wanted, ordinary) == before,
                    "V709_SUPPLEMENT_PARENT_CHANGED")
    require(not api.budget.live_handles and not api.budget.retained, "V709_SUPPLEMENT_CLOSE_UNKNOWN")
    return {entry["role"]: row for entry, (_, row) in zip(entries, objects, strict=True)}, {
        "actor": actor, "publication": binder.ref(first_path, first_raw),
        "independent_readback": binder.ref(second_path, second_raw),
        "terminal": terminal, "meter_after_close": api.budget.snapshot(),
    }


def require_fresh_roles(base, supplement):
    require(type(base) is dict and tuple(supplement) == ROLES
            and base["runtime_source_count"] == len(base["runtime_sources"]) == 167
            and len(base["authority_bootstrap_originals"]) == 5
            and set(base["positive_bootstrap_originals"]) == set(REPLACEMENTS)
            and base["dispatch_enabled"] is False
            and base["formal_native_starts"] == 0 and base["formal_native_remaining"] == 1
            and all(value is None for value in base["formal_approved_resources"].values()),
            "V709_BASE_CATALOGUE_SCOPE")
    carry = [*base["runtime_sources"], *base["protected_role_objects"],
             *base["positive_bootstrap_originals"].values(), *base["authority_bootstrap_originals"].values()]
    ids = {row["identity"] for row in carry}
    paths = {str(Path(row["path"])).casefold() for row in carry}
    for role, row in supplement.items():
        path = str(Path(row["path"])).casefold()
        require(row["role"] == role and row["identity"] not in ids and path not in paths,
                "V709_BASE_OR_SUPPLEMENT_OBJECT_ALIAS")
        ids.add(row["identity"])
        paths.add(path)


def overlay(base, supplement):
    require_fresh_roles(base, supplement)
    merged = deepcopy(base)
    superseded = deepcopy(base["positive_bootstrap_originals"])
    for role, row in supplement.items():
        group = "positive_bootstrap_originals" if role in REPLACEMENTS else "authority_bootstrap_originals"
        merged[group][role] = row.copy()
    return merged, superseded


def main():
    cli = argparse.ArgumentParser(add_help=False)
    cli.parse_args()
    impl, binder, helpers, old, prior, prior_entries, package, rows, package_ref = scope()
    base_binding = V695 / "catalogue.binding.actual.json"
    site_report = V696 / "probe.actual.json"
    missing = [path for path in (base_binding, site_report, V708 / "publication.actual.json",
              V708 / "independent_readback.actual.json", Path(package["protected_exit_witness"])) if not path.is_file()]
    if missing:
        print(json.dumps({"state": "WAITING_FOR_BASE_AND_SUPPLEMENT_ACTUAL_RECEIPTS",
                          "missing": [str(path) for path in missing], "dispatch_enabled": False}))
        return 3
    require(not RESULT.exists(), "V709_RESULT_SLOT_ALREADY_USED")
    site_raw = bounded_body(site_report, 65536)
    site = json.loads(site_raw)
    require(site["state"] == "PASS_JOB_FREE_ENTRY_BOUND_WITNESS_PREFLIGHT_ONLY"
            and site["formal_native_starts"] == 0, "V709_SITE_RECORD_REQUIRED")
    recorded_base_raw = bounded_body(base_binding, 262144)
    recorded_base = json.loads(recorded_base_raw)
    published, independent, current, p14, base_custody = impl["collect"](binder, helpers, prior, prior_entries)
    base = impl["catalogue"](binder, helpers, old, prior, prior_entries, published, independent, current, p14)
    require(recorded_base["state"] == "TWELVE_PROTECTED_ORIGINALS_BOUND_ONLY"
            and recorded_base["catalogue"] == base, "V709_RECORDED_BASE_CHANGED")
    supplemental, custody = collect(binder, helpers, package, rows, base)
    combined, lineage = overlay(base, supplemental)
    binder.save(RESULT, binder.as_wire({"schema": "g2-v709-physical-base-and-supplement-binding/1",
                "state": "BASE_AND_SUPPLEMENT_PROTECTED_OBJECTS_BOUND_ONLY",
                "base": binder.ref(base_binding, recorded_base_raw), "base_custody": base_custody,
                "site": binder.ref(site_report, site_raw), "supplement": package_ref, "supplement_custody": custody,
                "catalogue": combined, "superseded_positive_bootstraps": lineage, "qualified_for_dispatch": False}))
    print(json.dumps({"state": "BASE_AND_SUPPLEMENT_PROTECTED_OBJECTS_BOUND_ONLY", "dispatch_enabled": False}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
