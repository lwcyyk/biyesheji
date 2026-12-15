"""Join real V634 publication evidence and current protected V633 objects."""

import json
from pathlib import Path
import types


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
V592 = BASE / "G2_V592_V590_MANAGEMENT_ADMISSION_BINDER_V1"
V618 = BASE / "G2_V618_NATIVE_V610_ACTUAL_BINDER_V1" / "bind_v610.py"
V634 = BASE / "G2_V634_NATIVE_V633_PROTECTED_PUBLICATION_V1"
RESULT = HERE / "catalogue.binding.actual.json"


def references():
    from hashlib import sha256

    raw = V618.read_bytes()
    if sha256(raw).hexdigest() != "5b5915479764e4abdff196407da9ba5a42e41df18203a77f52dfd720710d26ff":
        raise ValueError("V635_PREDECESSOR_BINDER_CHANGED")
    binder = types.ModuleType("_v635_existing_three_way_binding")
    binder.__file__ = str(V618)
    exec(compile(raw, str(V618), "exec"), binder.__dict__)
    # The pinned collector calls this global its publication directory. The
    # paired ordinary-reader protocol and record shapes are unchanged in V634.
    binder.V617 = V634

    old_path = V592 / "inputs.bound.v1.json"
    old_raw = binder.pinned(old_path, "f4467419dadcb44451f2440f62ec1822d3b3ce3d9c6a1e43685eda1c8a4f784f")
    helper_path = V592 / "bind_published_sources.py"
    helper_raw = binder.pinned(helper_path, "af10e7650284aa5716fd76887b389608f5aa60d77f82a60f41abc0dc47675106")
    packet_path = V634 / "package.frozen.json"
    packet_raw = binder.pinned(packet_path, "7cc8c2ac6f8a7eaa2d6dbe69acf5006434507a6724fd1cc739daacc3d8d45211")
    packet, old = map(json.loads, (packet_raw, old_raw))
    build = json.loads(binder.exact(packet["current_build"]))
    proof = json.loads(binder.exact(packet["compiled_reference_proof"]))
    inputs = json.loads(binder.exact(packet["inputs"]))
    entries = inputs["entries"]
    binder.need(
        packet["schema"] == "g2-v634-protected-publication-package/1"
        and inputs["schema"] == "g2-v634-current-five-publication/1"
        and proof["state"] == "FOUR_COMPILED_ROLE_PINS_CHECKED"
        and proof["build"] == packet["current_build"]
        and tuple(row["role"] for row in entries) == binder.ROLES
        and inputs["formal_native_starts"] == packet["formal_native_starts"] == 0
        and packet["formal_native_remaining"] == 1
        and not packet["formal_dispatch_allowed"]
        and not build["qualified_for_dispatch"]
        and not old["dispatch_enabled"]
        and all(value is None for value in old["formal_approved_resources"].values()),
        "V635_CLOSED_SOURCE_SCOPE",
    )
    for entry in entries:
        role = entry["role"]
        expected = build["observer"] if role == "Observer" else build["builds"][role]["binary"]
        target = Path(entry["protected_target"])
        binder.need(entry["frozen_source"] == expected
                    and target == binder.CODE / Path(expected["path"]).name
                    and entry["desired_disposition"] == "CREATE_NEW_ONLY", "V635_CURRENT_BUILD_ROLE")
    links = {
        "V592_plan": binder.ref(old_path, old_raw),
        "V592_helpers": binder.ref(helper_path, helper_raw),
        "V618_binder": binder.ref(V618, raw),
        "V634_package": binder.ref(packet_path, packet_raw),
        "V633_build": packet["current_build"],
        "V633_compiled_reference_proof": packet["compiled_reference_proof"],
    }
    helpers = binder.module("_v635_existing_physical_authority", helper_path, helper_raw)
    return binder, helpers, old, packet, entries, build, links


def make_catalogue(binder, helpers, old, packet, entries, build, published, independent, current, p):
    joined = binder.apply_binding(old, packet, entries, published, independent, current, p, helpers)
    return {
        "schema": "g2-v635-v633-role-catalogue-only/1",
        "runtime_sources": joined["runtime_sources"],
        "runtime_source_count": joined["runtime_source_count"],
        "runtime_body_bytes": joined["runtime_body_bytes"],
        "observer_source_records": joined["observer_source_records"],
        "command_codec_objects": joined["command_codec_objects"],
        "P_source_guard": joined["P_source_guard"],
        "protected_role_objects": joined["protected_role_objects"],
        "refusal_only_driver_reference": build["refusal_only_driver"],
        "positive_driver_reference": None,
        "protected_catalogue_reference": None,
        "formal_approved_resources": joined["formal_approved_resources"],
        "dispatch_enabled": False,
        "candidate_attempt_remaining": 0,
        "formal_native_starts": 0,
        "formal_native_remaining": 1,
    }


def main():
    binder, helpers, old, packet, entries, build, links = references()
    required = (V634 / "publication.actual.json", V634 / "independent_readback.actual.json",
                Path(packet["protected_exit_witness"]))
    missing = [str(path) for path in required if not path.is_file()]
    if missing:
        print(json.dumps({"state": "WAITING_FOR_V634_ACTUAL_PUBLICATION_AND_READBACK",
                          "missing": missing, "actual_bound_catalogue_created": False,
                          "formal_native_starts": 0, "formal_native_remaining": 1}, ensure_ascii=False))
        return 3
    binder.need(not RESULT.exists(), "V635_CATALOGUE_SLOT_ALREADY_USED")
    published, independent, current, p, custody = binder.collect(packet, entries, helpers)
    catalogue = make_catalogue(binder, helpers, old, packet, entries, build, published, independent, current, p)
    binder.save(RESULT, binder.as_wire({
        "schema": "g2-v635-actual-v633-role-binding/1",
        "state": "ACTUAL_V633_SOURCE_BINDING_ONLY",
        "inputs": links,
        "ordinary_join": custody,
        "catalogue": catalogue,
        "qualified_for_dispatch": False,
    }))
    print(json.dumps({"state": "ACTUAL_V633_SOURCE_BINDING_ONLY", "objects": catalogue["runtime_source_count"],
                      "dispatch_enabled": False}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
