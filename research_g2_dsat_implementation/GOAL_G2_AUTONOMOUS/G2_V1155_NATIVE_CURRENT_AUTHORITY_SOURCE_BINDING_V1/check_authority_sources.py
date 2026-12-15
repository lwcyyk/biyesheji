"""Use the original authority loader for a single ordinary source-only preflight."""
from contextlib import ExitStack
from hashlib import sha256
import json
import os
from pathlib import Path
from types import ModuleType


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def require(ok, code):
    if not ok:
        raise ValueError(code)


def reference(path, body):
    return {"path": str(path), "bytes": len(body), "sha256": sha256(body).hexdigest()}


def read(ref):
    path = Path(ref["path"])
    data = path.read_bytes()
    require(len(data) == ref["bytes"] and sha256(data).hexdigest() == ref["sha256"], path.name)
    return data


def frozen(path, expected):
    data = path.read_bytes()
    require(sha256(data).hexdigest() == expected, path.name)
    return reference(path, data)


def persist(name, obj):
    body = (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    path = HERE / name
    with path.open("xb") as target:
        require(target.write(body) == len(body), "SHORT_WRITE")
        target.flush()
        os.fsync(target.fileno())
    require(path.read_bytes() == body, "RECEIPT_READBACK")
    return reference(path, body)


def module(ref, name):
    result = ModuleType(name)
    result.__file__ = ref["path"]
    exec(compile(read(ref), ref["path"], "exec", dont_inherit=True), result.__dict__)
    return result


def main():
    anchor = frozen(ROOT / "G2_V1153_PARTIAL_LEDGER_V1.json",
                    "4647482f3337661e0fc7485022be7dc76dbff162307a5ecc4ad15db18257fc4b")
    acceptance = json.loads(read(json.loads(read(anchor))["acceptance"]))
    selection = acceptance["native_V1150_current_console_draft_and_ordinary_source_window"]
    route = json.loads(read(selection["source_route"]))
    selected = route["selected_components"]
    require(route["formal_dispatch_allowed"] is False and acceptance["formal_native_remaining"] == 1, "DRAFT_ONLY")
    prior = frozen(ROOT / "G2_V786_NATIVE_V784_CURRENT_BINDING_V1/native_current_sources.actual.json",
                   "ccfcd068124880bc9a8c53cbd34a1583f73f782492726cd684028ef93d409eca")
    original = json.loads(read(prior))["native_route"]["authority_code"]
    release = acceptance["native_V1103_terminal_binder_protected_release_preparation"]["actual_release"]
    parent = json.loads(read(release["publication"]))["parents"][-1]
    require(parent == original["parent_ref"], "AUTHORITY_PARENT_CHANGED")
    site = acceptance["native_V1109_actual_independent_start_diagnostic_preparation"]["package"]
    inputs = json.loads(read(json.loads(read(site))["artifacts"]["inputs.json"]))
    projected = ("path", "identity", "bytes", "sha256", "descriptor_sha256", "owner", "ordinary_maximum")
    for role, row in inputs["protected_inputs"].items():
        require(all(row[k] == selected[role][k] for k in projected), "V1109_ROLE_CHANGED:" + role)
    roles = original["selected"]
    require(len(roles) == 9 and set(roles) == set(original["frozen"]), "AUTHORITY_SET")
    for role, row in roles.items():
        require(row["readback_state"] == "PASS" and all(row.get(k) == v for k, v in selected[role].items()),
                "PHYSICAL_RECORD_MISMATCH:" + role)
        require("readback_state" not in selected[role], "COMPACT_CATALOGUE_CHANGED")
    helper_ref = frozen(ROOT / "G2_V542_NATIVE_FOUR_OBJECT_PUBLICATION_V1/prepare_protected.py",
                        "bb1d944a4eef297f3c5b3410d5457cd712da7ebc5cbc04a7ba4154d8d75166df")
    helper = module(helper_ref, "_v1155_readonly_support")
    startup = module(inputs["V873_helpers"], "_v1155_original_intake")
    sdk, _ = helper.sdk_api()
    limits = sdk.default_limits()
    limits["R1"]["process_starts"] = 0
    limits["R2"].update(work_calls=2048, work_read_bytes=4 * 1024 * 1024, tail_calls=256, tail_read_bytes=524288)
    limits["R3"]["handles"] = 64
    limits["R4"].update(files=0, directories=0)
    limits["R6"]["write_bytes"] = 0
    api = sdk.Win32(sdk.new_budget(limits))
    intent = persist("preflight.intent.json", {
        "state": "ORDINARY_READ_ONLY_SOURCE_ADMISSION_ONCE", "previous_ledger": anchor,
        "source": reference(Path(__file__), Path(__file__).read_bytes()), "source_route": selection["source_route"],
        "V786": prior, "V1109_package": site, "helper": helper_ref, "V873": inputs["V873_helpers"],
        "formal_native_starts": 0, "automatic_retries": 0,
    })
    result = {"schema": "g2-v1155-authority-catalogue-physical-loader/1", "state": "UNKNOWN_NO_RETRY",
              "intent": intent, "formal_dispatch_allowed": False, "formal_native_starts": 0, "formal_native_remaining": 1,
              "automatic_retries": 0, "formal_issuer_qualified": False, "role_starts": 0, "protected_writes": 0,
              "scope": "Ordinary original-handle verification and module loading. No authority session or decision was issued."}
    stage = "ordinary_actor"
    try:
        with helper.ordinary_actor(sdk, api) as (actor, ordinary), ExitStack() as held:
            result["actor"] = actor
            stage = "read_pinned_intake"
            loader = startup.startup_source(sdk, api, held, ordinary, "AuthorityModulePins", selected["AuthorityModulePins"])
            require(set(loader.ROLE_ORDER) == set(roles), "FROZEN_LOADER_ROLES")
            stage = "compact_record_control"
            before = api.budget.snapshot()
            try:
                loader.AuthorityModulePins(sdk, api, held, ordinary, parent, selected, original["frozen"])
            except ValueError as error:
                require(str(error) == "AUTHORITY_CODE_FROZEN_BINDING:" + loader.ROLE_ORDER[0], "UNEXPECTED_CONTROL_FAILURE")
                result["compact_record_refusal"] = str(error)
            else:
                raise ValueError("COMPACT_RECORD_UNEXPECTEDLY_ADMITTED")
            require(api.budget.snapshot() == before, "CONTROL_SIDE_EFFECT")
            stage = "load_complete_verified_records"
            pins = loader.AuthorityModulePins(sdk, api, held, ordinary, parent, roles, original["frozen"])
            modules = pins.load_once()
            require(tuple(modules) == tuple(loader.ROLE_ORDER), "INCOMPLETE_MODULES")
            result["ordinary_module_intake"] = api.budget.snapshot()
            stage = "same_window_supplements"
            extra = ("AuthorityCycle", "IndependentStartProtocol", "ObserverAuthorityEndpoint", "AuthorityReceiptSeal")
            for role in extra:
                startup.startup_source(sdk, api, held, ordinary, role, selected[role], compile_only=True)
            result["supporting_sources"] = list(extra)
            result["simultaneous_named_handles"] = api.budget.live_handles
            stage = "final_original_identity"
            pins.recheck_originals()
            result["modules"] = {name: {**facts, "path": roles[name]["path"], "sha256": roles[name]["sha256"]}
                                 for name, (_, facts) in pins.originals.items()}
            result["parent"] = parent
            result["explicit_nine_body_and_eof_read_requests"] = sum(row["bytes"] + 1 for row in roles.values())
            stage = "close"
        require(api.budget.live_handles == 0 and not api.budget.retained, "CLOSE_UNKNOWN")
        require(api.budget.process_starts == 0 and api.budget.write_requests == api.budget.tail_write_requests == 0,
                "SOURCE_ONLY")
        stage = "record_verified_source_binding"
        result["source_binding"] = persist("authority_sources.unapproved.json", {
            "schema": "g2-v1155-existing-authority-original-binding/1",
            "source_route": selection["source_route"], "unapproved_base": selection["unapproved_base"],
            "authority_code": original, "provenance": prior, "formal_dispatch_allowed": False,
            "formal_approved_resources": acceptance["formal_approved_resources"], "formal_issuer_qualified": False,
            "formal_native_starts": 0, "formal_native_remaining": 1,
        })
        result["state"] = "PASS_CURRENT_NINE_AUTHORITY_ORIGINALS_WITH_EXISTING_COMPLETE_RECORDS"
    except Exception as error:
        result["issue"] = {"stage": stage, "type": type(error).__name__, "message": str(error)[:260]}
    result["selected_meter_after_scope"] = api.budget.snapshot()
    result["preflight_attempts_remaining"] = 0
    report = persist("preflight.actual.json", result)
    print(json.dumps({"state": result["state"], "ref": report, "issue": result.get("issue"),
                      "handles": result.get("simultaneous_named_handles"), "meter": result["selected_meter_after_scope"]},
                     ensure_ascii=False))
    return 0 if result["state"].startswith("PASS") else 2


if __name__ == "__main__":
    raise SystemExit(main())
