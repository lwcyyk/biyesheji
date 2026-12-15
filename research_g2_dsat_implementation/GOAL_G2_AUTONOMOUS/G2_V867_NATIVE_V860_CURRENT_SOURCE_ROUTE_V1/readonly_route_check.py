"""Recheck the selected V860 source route without activating any manager."""

import ast
from contextlib import ExitStack
import ctypes
from ctypes import wintypes
from hashlib import sha256
import json
import os
from pathlib import Path
from types import ModuleType


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SDK_ENTRY = ROOT / "G2_V542_NATIVE_FOUR_OBJECT_PUBLICATION_V1/prepare_protected.py"
SDK_ENTRY_SHA = "bb1d944a4eef297f3c5b3410d5457cd712da7ebc5cbc04a7ba4154d8d75166df"
IDENTITY_FIELDS = ("path", "identity", "bytes", "sha256")
SOURCE_FUNCTIONS = {
    "require", "pin_source", "recheck", "codec_authority", "require_codec_descriptor",
    "pin_runtime_sources", "recheck_runtime_sources", "require_bootstrap_source_path",
    "pinned_bootstrap_original",
}
METER_FIELDS = ("calls", "read_requests", "write_requests", "tail_calls",
                "tail_read_requests", "tail_write_requests")


def check(condition, issue):
    if not condition:
        raise ValueError(issue)


def pinned(reference):
    source = Path(reference["path"])
    with source.open("rb", buffering=0) as stream:
        raw = stream.read(reference["bytes"] + 1)
    check(len(raw) == reference["bytes"] and sha256(raw).hexdigest() == reference["sha256"], source.name)
    return raw


def accepted(version):
    ledger = json.loads((ROOT / f"G2_{version}_PARTIAL_LEDGER_V1.json").read_bytes())
    check(ledger["state"] == "COMMITTED" and ledger["revision"] == version, "BASE_LEDGER:" + version)
    return ledger["acceptance"], json.loads(pinned(ledger["acceptance"]))


def same_physical(left, right):
    return all(left[key] == right[key] for key in IDENTITY_FIELDS)


def selection(tree):
    wanted = {"BASE", "CODE", "PYTHON", "SD_OWNERS"}
    constants = [node for node in tree.body if isinstance(node, ast.Assign)
                 and any(isinstance(name, ast.Name) and name.id in wanted for name in node.targets)]
    functions = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in SOURCE_FUNCTIONS]
    check(len(constants) == len(wanted) and {node.name for node in functions} == SOURCE_FUNCTIONS,
          "SOURCE_INTAKE_DEFINITION_SET")
    return constants + functions


def meter_delta(before, after):
    return {key: after[key] - before[key] for key in METER_FIELDS}


def current_manager(api, held, ordinary, reference):
    path = Path(reference["path"])
    original = held.enter_context(api.open(path, 0x80020080, share=1))
    actual = api.identity(original, path, require_unique_link=True)
    descriptor = api.descriptor(original)
    mask = api.allowed_mask(descriptor["raw"], ordinary)
    check(actual["identity"] == reference["identity"] and actual["bytes"] == reference["bytes"]
          and not actual["directory"] and descriptor["owner"] == reference["owner"]
          and descriptor["sha256"] == reference["descriptor_sha256"] and descriptor["protected"]
          and mask == reference["ordinary_maximum"] and not mask & 0xD0156, "CURRENT_V860_ORIGINAL")
    raw = api.read(original, actual["bytes"] + 1)
    check(len(raw) == actual["bytes"] and sha256(raw).hexdigest() == reference["sha256"], "CURRENT_V860_BYTES")
    api.source_end_identity(original, actual)
    return original, actual, raw


def main():
    v801_ref, v801 = accepted("V801")
    v863_ref, v863 = accepted("V863")
    physical = json.loads(pinned(v801["current_physical_binding"]))
    chosen = v863["Native_current_selection"]
    catalogue = physical["catalogue"]
    bootstrap = catalogue["positive_bootstrap_originals"]
    roles = physical["native_route"]["source_roles"]
    prior_manager, manager, driver = bootstrap["PositiveManager"], chosen["manager"], chosen["driver"]
    check(same_physical(roles["PositiveManager"], prior_manager) and not same_physical(prior_manager, manager),
          "OLD_AND_CURRENT_MANAGER_SELECTION")
    check(same_physical(roles["PositiveDriver"], driver) and same_physical(bootstrap["PositiveDriver"], driver),
          "CURRENT_DRIVER_SELECTION")
    readback = json.loads(pinned(chosen["independent_readback"]))
    check(readback["state"] == "PASS_INDEPENDENT_READBACK_NATIVE_V860_MANAGER_ONLY"
          and readback["objects"] == [manager] and manager["eof"] is True, "V863_INDEPENDENT_MANAGER_READBACK")
    draft = json.loads(pinned(chosen["unapproved_base"]))
    runtime = catalogue["runtime_sources"]
    check(draft["dispatch_enabled"] is False and catalogue["dispatch_enabled"] is False
          and len(runtime) == draft["runtime_source_count"] == catalogue["runtime_source_count"] == 167
          and all(draft[field] == catalogue[field] for field in (
              "runtime_sources", "observer_source_records", "command_codec_objects", "protected_role_objects"))
          and all(item is None for item in draft["formal_approved_resources"].values()), "V861_SOURCE_ROSTER")
    for rows in (catalogue["observer_source_records"], runtime, catalogue["protected_role_objects"]):
        check(sum(same_physical(row, chosen["observer"]) for row in rows) == 1, "V762_SOURCE_ROW_BINDING")
    check(all(str(Path(row["path"])).casefold() != manager["path"].casefold() for row in runtime),
          "MANAGER_READ_SEPARATE_FROM_RUNTIME_ROSTER")

    source = SDK_ENTRY.read_bytes()
    check(len(source) == 15435 and sha256(source).hexdigest() == SDK_ENTRY_SHA, "PINNED_SDK_LOADER")
    sdk_module = ModuleType("_g2_v867_readonly_sdk")
    sdk_module.__file__ = str(SDK_ENTRY)
    exec(compile(source, str(SDK_ENTRY), "exec", dont_inherit=True), sdk_module.__dict__)
    sdk, _ = sdk_module.sdk_api()
    limits = sdk.default_limits()
    limits["R2"].update(work_calls=12000, work_read_bytes=64 * 1024 * 1024,
                        tail_calls=1024, tail_read_bytes=1024 * 1024)
    limits["R3"]["handles"] = 320
    api = sdk.Win32(sdk.new_budget(limits))
    directory = ROOT / "G2_NATIVE_FORMAL_ATTEMPT_000000"
    check(not directory.exists(), "READONLY_SENTINEL_PRESENT")

    result = {"schema": "g2-v867-native-v860-source-route-readonly/1", "V801": v801_ref, "V863": v863_ref,
              "combined_route_predecessor": v801["current_physical_binding"], "published_manager": manager,
              "driver": driver, "observer": chosen["observer"], "formal_native_starts": 0,
              "protected_writes": 0, "credential_reads": 0, "new_G2_role_starts": 0}
    stage = "ordinary_actor"
    try:
        with sdk_module.ordinary_actor(sdk, api) as (actor, ordinary), ExitStack() as held:
            result["actor"] = actor
            stage = "manager_original"
            before = api.budget.snapshot()
            original, manager_facts, raw = current_manager(api, held, ordinary, manager)
            result["manager_original_intake"] = meter_delta(before, api.budget.snapshot())
            stage = "selected_code_structure"
            tree = ast.parse(raw)
            nodes = selection(tree)
            prior = ast.parse(pinned(prior_manager))
            check([ast.dump(node) for node in nodes] == [ast.dump(node) for node in selection(prior)],
                  "V860_SOURCE_FUNCTIONS_DIFFER")
            check(driver["sha256"].encode() in raw
                  and chosen["observer"]["sha256"].encode() in raw, "V860_DRIVER_OBSERVER_PINS")
            result["source_functions_unchanged_from_V801"] = True
            namespace = {"Path": Path, "os": os, "sha256": sha256, "ctypes": ctypes,
                         "wintypes": wintypes, "DIRECTORY": directory, "api": api}
            exec(compile(ast.Module(body=nodes, type_ignores=[]), manager["path"], "exec", dont_inherit=True),
                 namespace)
            del raw
            stage = "runtime_originals"
            pin_source = namespace["pin_source"]
            def track(stack, reference, **kwargs):
                result["pending_source"] = reference["path"]
                bound = pin_source(stack, reference, **kwargs)
                result["verified_sources"] += 1
                result.pop("pending_source")
                return bound
            namespace["pin_source"] = track
            result["verified_sources"] = 0
            before = api.budget.snapshot()
            files, parents, guards = namespace["pin_runtime_sources"](held, ordinary, draft)
            after = api.budget.snapshot()
            check(len(files) == 167 and len(guards) == 8, "CURRENT_RUNTIME_CUSTODY_SCOPE")
            result["runtime_intake"] = meter_delta(before, after)
            result["runtime_parents"] = len(parents)
            result["runtime_descriptor_guards"] = len(guards)
            stage = "driver_original"
            before = api.budget.snapshot()
            driver_original, facts, body = namespace["pinned_bootstrap_original"](
                held, ordinary, Path(driver["path"]), driver["bytes"], driver["sha256"])
            check(facts["identity"] == driver["identity"] and not driver_original.closed, "V784_CURRENT_DRIVER_ID")
            check(len(body) == driver["bytes"], "V784_CURRENT_DRIVER_BYTES")
            result["driver_original_intake"] = meter_delta(before, api.budget.snapshot())
            stage = "simultaneous_recheck"
            check(not original.closed, "V860_ORIGINAL_NO_LONGER_HELD")
            before = api.budget.snapshot()
            result["live_handles_at_joint_recheck"] = before["live_handles"]
            namespace["recheck_runtime_sources"](files, parents, guards, ordinary)
            api.source_end_identity(driver_original, facts)
            api.source_end_identity(original, manager_facts)
            result["recheck"] = meter_delta(before, api.budget.snapshot())
        stage = "closed"
        meter = api.budget.snapshot()
        check(meter["live_handles"] == 0 and not api.budget.retained and meter["process_starts"] == 0
              and meter["write_requests"] == 0 and not directory.exists(), "READONLY_ROUTE_TERMINAL")
        result["state"] = "PASS_V860_MANAGER_AND_CURRENT_RUNTIME_SAME_READONLY_WINDOW"
    except (ValueError, OSError, AssertionError) as error:
        result.update(state="READONLY_ROUTE_UNKNOWN", stage=stage, issue=str(error)[:240])
    result["final_meter"] = api.budget.snapshot()
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result["state"].startswith("PASS_") else 2


if __name__ == "__main__":
    raise SystemExit(main())
