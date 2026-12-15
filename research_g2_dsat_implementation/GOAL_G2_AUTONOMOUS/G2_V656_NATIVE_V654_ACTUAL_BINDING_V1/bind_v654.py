"""Bind V655's seven actual protected files while keeping the role catalogue closed."""

from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
import types


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
V592 = BASE / "G2_V592_V590_MANAGEMENT_ADMISSION_BINDER_V1"
V618 = BASE / "G2_V618_NATIVE_V610_ACTUAL_BINDER_V1" / "bind_v610.py"
V655 = BASE / "G2_V655_NATIVE_V654_PROTECTED_PUBLICATION_V1"
RESULT = HERE / "catalogue.binding.actual.json"


def references():
    raw = V618.read_bytes()
    if sha256(raw).hexdigest() != "5b5915479764e4abdff196407da9ba5a42e41df18203a77f52dfd720710d26ff":
        raise ValueError("V656_PREDECESSOR_BINDER_CHANGED")
    binder = types.ModuleType("_v656_existing_role_catalogue")
    binder.__file__ = str(V618)
    exec(compile(raw, str(V618), "exec"), binder.__dict__)

    old_path = V592 / "inputs.bound.v1.json"
    old_raw = binder.pinned(old_path, "f4467419dadcb44451f2440f62ec1822d3b3ce3d9c6a1e43685eda1c8a4f784f")
    helper_path = V592 / "bind_published_sources.py"
    helper_raw = binder.pinned(helper_path, "af10e7650284aa5716fd76887b389608f5aa60d77f82a60f41abc0dc47675106")
    package_path = V655 / "package.frozen.json"
    package_raw = binder.pinned(package_path, "0d4f6041893da7cf63d12d12517eb3b5f3e6ca6632962ab281270f14d4f54253")
    package, old = map(json.loads, (package_raw, old_raw))
    build = json.loads(binder.exact(package["current_build"]))
    proof = json.loads(binder.exact(package["compiled_reference_proof"]))
    inputs = json.loads(binder.exact(package["inputs"]))
    entries = inputs["entries"]
    binder.need(
        package["schema"] == "g2-v655-protected-publication-package/1"
        and inputs["schema"] == "g2-v655-current-seven-publication/1"
        and proof["state"] == "FOUR_COMPILED_ROLES_AND_POSITIVE_CLOCK_DIGESTS_JOINED"
        and proof["build"] == package["current_build"]
        and tuple(row["role"] for row in entries) == binder.ROLES + ("PositiveDriver", "PositiveManager")
        and package["protected_code_files"] == 7
        and inputs["formal_native_starts"] == package["formal_native_starts"] == 0
        and package["formal_native_remaining"] == 1
        and not package["formal_dispatch_allowed"] and not build["qualified_for_dispatch"]
        and not old["dispatch_enabled"]
        and all(value is None for value in old["formal_approved_resources"].values()),
        "V656_CLOSED_SOURCE_SCOPE",
    )
    expected = {name: row["binary"] for name, row in build["builds"].items()}
    expected.update(Observer=build["observer"], PositiveDriver=build["positive_driver"],
                    PositiveManager=build["positive_manager"])
    for entry in entries:
        source = expected[entry["role"]]
        binder.need(entry["frozen_source"] == source
                    and Path(entry["protected_target"]) == binder.CODE / Path(source["path"]).name
                    and entry["desired_disposition"] == "CREATE_NEW_ONLY", "V656_CURRENT_BUILD_OBJECT")
    links = {"V592": binder.ref(old_path, old_raw), "V618": binder.ref(V618, raw),
             "authority_helpers": binder.ref(helper_path, helper_raw), "V655": binder.ref(package_path, package_raw),
             "V654": package["current_build"], "V654_compiled_reference_proof": package["compiled_reference_proof"]}
    helpers = binder.module("_v656_existing_physical_authority", helper_path, helper_raw)
    return binder, helpers, old, package, entries, links


def collect(binder, helpers, package, entries):
    item = package["publisher"]
    publisher = binder.module("_v656_frozen_publisher", Path(item["path"]), binder.exact(item))
    publisher.sys = helpers.ReaderArguments(package["wrapper"]["sha256"])
    anchors = publisher.publisher()
    sdk, api = publisher.api_for(anchors)
    publication_path = V655 / "publication.actual.json"
    independent_path = V655 / "independent_readback.actual.json"
    with ExitStack() as held:
        held.callback(publisher.retain_if_unknown, api)
        actor, ordinary = held.enter_context(anchors.ordinary_actor(sdk, api))
        parents = anchors.parents(api, held, ordinary)
        publication_raw = helpers.snapshot_read(api, held, publication_path, 16384)
        independent_raw = helpers.snapshot_read(api, held, independent_path, 32768)
        publication, independent = map(json.loads, (publication_raw, independent_raw))
        terminal = publisher.external_exit(anchors, api, held, ordinary)
        digest = sha256(publication_raw).hexdigest()
        binder.need(
            publication["state"] == "PASS_PUBLICATION_CURRENT_SEVEN_ONLY"
            and publication["intents"] == publication["returned_creates"] == len(entries) == 7
            and publication["role_starts"] == publication["formal_native_starts"] == 0
            and independent["state"] == "PASS_INDEPENDENT_READBACK_CURRENT_SEVEN_ONLY"
            and independent["formal_native_starts"] == 0
            and independent["meter_snapshot_before_final_record"]["live_handles"] == 0
            and independent["independent_exit"] == terminal
            and independent["publication_sha256"] == terminal["publication_sha256"] == digest
            and terminal["publication_path"] == str(publication_path)
            and terminal["child_pid"] == publication["publisher_identity"]["pid"]
            and str(terminal["child_created"]) == str(publication["publisher_identity"]["created"]),
            "V656_SEVEN_ACTUAL_ORIGINAL_AND_READBACK_JOIN",
        )
        current = []
        targets = [(Path(row["protected_target"]), row["frozen_source"]["bytes"]) for row in entries]
        p14 = package["reuse_existing_P14"]["actual_object"]
        for path, size in (*targets, (Path(p14["path"]), p14["bytes"])):
            handle = held.enter_context(api.open(path, 0x80020080, share=1))
            facts = anchors.target_facts(api, handle, path, ordinary)
            binder.need(facts["bytes"] == size, "V656_CURRENT_OBJECT_WIDTH")
            facts.update(sha256=anchors.hash_exact(api, handle, size), eof=True)
            current.append((handle, facts))
        for handle, facts in current:
            api.source_end_identity(handle, facts)
        for handle, expected, before in parents:
            binder.need(anchors.parent_facts(api, expected[0], handle, expected, ordinary) == before,
                        "V656_PARENT_CHANGED")
    binder.need(api.budget.live_handles == 0 and not api.budget.retained, "V656_ORIGINALS_UNCONFIRMED")
    custody = {"ordinary_actor": actor, "terminal": terminal, "meter_after_close": api.budget.snapshot(),
               "publication": binder.ref(publication_path, publication_raw),
               "independent": binder.ref(independent_path, independent_raw)}
    return publication["objects"], independent["objects"], [row for _, row in current[:-1]], current[-1][1], custody


def catalogue(binder, helpers, old, package, entries, original, independent, current, p14):
    binder.need(len(original) == len(independent) == len(current) == len(entries) == 7, "V656_ALL_SEVEN_REQUIRED")
    role_count = len(binder.ROLES)
    joined = binder.apply_binding(old, package, entries[:role_count], original[:role_count],
                                  independent[:role_count], current[:role_count], p14, helpers)
    forbidden = {row["identity"] for row in (*old["runtime_sources"], *joined["runtime_sources"])}
    auxiliary = {}
    for entry, initial, reread, actual in zip(entries[role_count:], original[role_count:],
                                          independent[role_count:], current[role_count:], strict=True):
        role = entry["role"]
        checked = helpers.classify_authority(entry, actual)
        binder.need(initial["role"] == reread["role"] == role and initial["same_original_handle"] is True
                    and initial["original_closed"] is True and initial["eof"] is True and reread["eof"] is True
                    and all(initial[key] == reread[key] == checked[key] for key in binder.JOIN_KEYS),
                    "V656_AUXILIARY_ORIGINAL_AND_READBACK_JOIN")
        binder.need(checked["identity"] not in forbidden, "V656_AUXILIARY_FILE_ID_ALIAS")
        forbidden.add(checked["identity"])
        auxiliary[role] = checked
    return {"runtime_sources": joined["runtime_sources"], "runtime_source_count": joined["runtime_source_count"],
            "runtime_body_bytes": joined["runtime_body_bytes"], "observer_source_records": joined["observer_source_records"],
            "command_codec_objects": joined["command_codec_objects"], "P_source_guard": joined["P_source_guard"],
            "protected_role_objects": joined["protected_role_objects"], "positive_bootstrap_originals": auxiliary,
            "protected_catalogue_reference": None, "formal_approved_resources": joined["formal_approved_resources"],
            "dispatch_enabled": False, "formal_native_starts": 0, "formal_native_remaining": 1}


def main():
    binder, helpers, old, package, entries, links = references()
    required = (V655 / "publication.actual.json", V655 / "independent_readback.actual.json",
                Path(package["protected_exit_witness"]))
    missing = [str(path) for path in required if not path.is_file()]
    if missing:
        print(json.dumps({"state": "WAITING_FOR_V655_ACTUAL_PUBLICATION_AND_READBACK",
                          "missing": missing, "actual_bound_catalogue_created": False,
                          "formal_native_starts": 0, "formal_native_remaining": 1}, ensure_ascii=False))
        return 3
    binder.need(not RESULT.exists(), "V656_CATALOGUE_SLOT_ALREADY_USED")
    original, independent, current, p14, custody = collect(binder, helpers, package, entries)
    data = catalogue(binder, helpers, old, package, entries, original, independent, current, p14)
    binder.save(RESULT, binder.as_wire({"schema": "g2-v656-positive-actual-catalogue/1",
        "state": "V654_SEVEN_PHYSICAL_OBJECTS_BOUND_ONLY", "links": links, "ordinary_custody": custody,
        "catalogue": data, "qualified_for_dispatch": False}))
    print(json.dumps({"state": "V654_SEVEN_PHYSICAL_OBJECTS_BOUND_ONLY", "dispatch_enabled": False}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
