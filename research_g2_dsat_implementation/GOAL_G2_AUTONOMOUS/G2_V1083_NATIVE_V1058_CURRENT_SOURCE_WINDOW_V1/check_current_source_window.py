"""Read the current Native role and runtime originals in one ordinary custody window."""

from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
from types import ModuleType


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FIELDS = ("path", "bytes", "sha256", "identity")


def need(ok, issue):
    if not ok:
        raise ValueError(issue)


def digest(raw):
    return sha256(raw).hexdigest()


def exact(ref):
    raw = Path(ref["path"]).read_bytes()
    need(len(raw) == ref["bytes"] and digest(raw) == ref["sha256"], "V894_DEPENDENCY_BYTES:" + Path(ref["path"]).name)
    return raw


def accepted(v):
    row = json.loads((ROOT / f"G2_{v}_PARTIAL_LEDGER_V1.json").read_bytes())
    need(row["state"] == "COMMITTED" and row["revision"] == v, "V894_PREDECESSOR")
    return row["acceptance"], json.loads(exact(row["acceptance"]))


def support_module(ref, name):
    module = ModuleType(name)
    module.__file__ = ref["path"]
    exec(compile(exact(ref), module.__file__, "exec", dont_inherit=True), module.__dict__)
    return module


def verify_actual_ref(api, held, ordinary, expected):
    path = Path(expected["path"])
    caller = held.enter_context(api.open(path, 0x80020080, share=1))
    facts = api.identity(caller, path, require_unique_link=True)
    desc = api.descriptor(caller)
    access = api.allowed_mask(desc["raw"], ordinary)
    need(facts["identity"] == expected["identity"] and facts["bytes"] == expected["bytes"] and not facts["directory"],
         "V894_COMPONENT_IDENTITY")
    need(desc["protected"] and desc["owner"] == expected["owner"] and desc["sha256"] == expected["descriptor_sha256"]
         and access == expected["ordinary_maximum"] and not access & 0xD0156, "V894_COMPONENT_ACCESS")
    need(type(facts["bytes"]) is int and 0 < facts["bytes"] <= 262144, "V894_COMPONENT_WIDTH")
    content = api.read(caller, facts["bytes"])
    need(len(content) == facts["bytes"] and api.read(caller, 1) == b"" and digest(content) == expected["sha256"],
         "V894_COMPONENT_EOF_SHA")
    api.source_end_identity(caller, facts)
    if path.suffix == ".py":
        compile(content, str(path), "exec", dont_inherit=True)
    return caller, facts


def main():
    predecessor = {'path': 'D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_V940_NATIVE_CURRENT_WINDOWS_JOINED_SOURCE_WINDOW_V1\\joined_native_sources.actual.json', 'bytes': 3287, 'sha256': '2f63df2bad39ac2a425f9e5ba42e3ac457b18c83ff1d8d15f34883230a3e054f'}
    route_ref = {'path': 'D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_V1081_NATIVE_V1058_PROTECTED_SOURCE_ROUTE_V1\\protected_source_route.unapproved.json', 'bytes': 11078, 'sha256': '3d31cf8d2c8bc64151847f4ffe9e46343d77445ebafe94623c8f3aa5d5d7df78'}
    bootstrap_ref = {'path': 'D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_V940_NATIVE_CURRENT_WINDOWS_JOINED_SOURCE_WINDOW_V1\\native_current_protected_source_route.unapproved.json', 'bytes': 22752, 'sha256': '2d537308f39625de9d32a3945ddd218c84ac9bd085414b07d110605fc4f3e895'}
    comparison_checker = {'path': 'D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_V940_NATIVE_CURRENT_WINDOWS_JOINED_SOURCE_WINDOW_V1\\check_joined_current_sources.py', 'bytes': 8915, 'sha256': 'f063ab04313c085af8c4cf0c970fd0ea66d5b4e717f614665ce65730b1d11d4b'}
    _, v869 = accepted("V869")
    _, v867 = accepted("V867")
    route = json.loads(exact(route_ref))
    bootstrap = json.loads(exact(bootstrap_ref))
    draft_ref = route["rebound_unapproved_plan"]
    draft = json.loads(exact(draft_ref))
    need(draft["dispatch_enabled"] is False and route["formal_dispatch_allowed"] is False
         and draft["formal_native_starts"] == 0 and draft["formal_native_remaining"] == 1,
         "V1083_READONLY_BASE")
    need(all(value is None for value in draft["formal_approved_resources"].values()), "V1083_RESOURCE_SCOPE")
    current = route["selected_role_originals"]
    need(set(current) == {"Entry", "ROOT", "S", "issuer", "Observer", "PositiveDriver", "PositiveManager"},
         "V1083_CURRENT_ROLE_SET")
    prior_components = bootstrap["selected_components"]
    need(prior_components["PositiveManager"]["identity"] != current["PositiveManager"]["identity"],
         "V1083_DISTINCT_WITNESS")
    roles = prior_components | current
    observer = roles["Observer"]
    need(roles["PositiveDriver"]["identity"] == draft["driver"]["identity"], "V894_EXACT_DRIVER")
    catalogue = {row["path"].casefold(): row for row in draft["runtime_sources"]}
    need(len(catalogue) == len(draft["runtime_sources"]) == draft["runtime_source_count"] == 167, "V894_RUNTIME_COUNT")
    for row in roles.values():
        selected = catalogue.get(row["path"].casefold())
        need(selected is None or all(selected[k] == row[k] for k in FIELDS), "V894_OVERLAP_SOURCE_IDENTITY")
    ordinary_helper = support_module(v867["test_source"], "_v894_ordinary_support")
    candidate_helper = support_module(v869["test_source"], "_v894_same_observer_intake_support")
    publication = ordinary_helper.SDK_ENTRY
    support = support_module({"path": str(publication), "bytes": 15435, "sha256": ordinary_helper.SDK_ENTRY_SHA},
                             "_v894_pinned_source_sdk")
    sdk, _ = support.sdk_api()
    limits = sdk.default_limits()
    limits["R2"].update(work_calls=15000, work_read_bytes=64 * 1024 * 1024, tail_calls=1024, tail_read_bytes=1024 * 1024)
    limits["R3"]["handles"] = 384
    limits["R1"]["process_starts"] = 0
    api = sdk.Win32(sdk.new_budget(limits))
    result = {"schema": "g2-v1083-native-v1058-current-readonly-source-window/1", "state": "UNKNOWN_NO_RETRY",
              "predecessor": predecessor, "current_route": route_ref, "draft": draft_ref,
              "historical_support_route": bootstrap_ref, "comparison_checker": comparison_checker,
              "supported_scope": "Same-window readback of current roles and 167 runtime originals. Historical startup helpers checked as support only. No role loaded or dispatched.",
              "current_manager": current["PositiveManager"],
              "historical_manager_identity": prior_components["PositiveManager"]["identity"],
              "late_binder_role_checked_as_historical_support": roles["LateManagerPlan"],
              "formal_native_starts": 0, "credential_reads": 0, "protected_writes": 0}
    stage = "actor"
    pending = None
    with support.ordinary_actor(sdk, api) as (actor, ordinary), ExitStack() as held:
        result["actor"] = actor
        explicit = []
        try:
            stage = "manager"
            begin = api.budget.snapshot()
            pin = roles["PositiveManager"]
            manager, first, body = ordinary_helper.current_manager(api, held, ordinary, pin)
            explicit.append((manager, first))
            result["manager_original_meter"] = ordinary_helper.meter_delta(begin, api.budget.snapshot())
            namespace = candidate_helper.source_namespace(body, Path(pin["path"]), ordinary_helper, api)
            failed_source = {"path": None}
            pin_source = namespace["pin_source"]

            def record_source_on_failure(stack, reference, **options):
                failed_source["path"] = reference["path"]
                data = pin_source(stack, reference, **options)
                failed_source["path"] = None
                return data

            namespace["pin_source"] = record_source_on_failure
            need(namespace["DIRECTORY"].exists() is False, "V894_SENTINEL_ALREADY_PRESENT")
            stage = "current_runtime"
            before = api.budget.snapshot()
            files, parents, guards, observer_body = namespace["pin_runtime_sources"](held, ordinary, draft, observer)
            need(len(files) == 167 and len(guards) == 8 and digest(observer_body) == observer["sha256"], "V894_RUNTIME_OBSERVER_JOIN")
            result["runtime_original_meter"] = ordinary_helper.meter_delta(before, api.budget.snapshot())
            compile(observer_body, observer["path"], "exec", dont_inherit=True)
            del observer_body
            stage = "outside_runtime_bootstrap_sources"
            before = api.budget.snapshot()
            added = []
            for name, source in roles.items():
                if name == "PositiveManager" or source["path"].casefold() in catalogue:
                    continue
                pending = source["path"]
                explicit.append(verify_actual_ref(api, held, ordinary, source))
                added.append(name)
            result["additional_startup_meter"] = ordinary_helper.meter_delta(before, api.budget.snapshot())
            result["additional_roles"] = added
            pending = None
            stage = "same_window_recheck"
            all_handles = files + explicit
            need(len({row["identity"] for _, row in all_handles}) == len(all_handles), "V894_ORIGINAL_HANDLE_ALIAS")
            need(all(not handle.closed for handle, _ in all_handles), "V894_ORIGINAL_CLOSED_BEFORE_END")
            result["distinct_original_files"] = len(all_handles)
            result["simultaneous_named_handles"] = api.budget.live_handles
            result["runtime_ancestors"] = len(parents)
            before = api.budget.snapshot()
            namespace["recheck_runtime_sources"](files, parents, guards, ordinary)
            for handle, facts in explicit:
                api.source_end_identity(handle, facts)
            result["close_preceding_recheck_meter"] = ordinary_helper.meter_delta(before, api.budget.snapshot())
            result["state"] = "PASS_V1058_CURRENT_READONLY_SOURCE_WINDOW"
        except (ValueError, OSError, SyntaxError) as error:
            result.update(stage=stage, pending=failed_source["path"] if stage == "current_runtime" else pending,
                          issue=str(error)[:230])
    if api.budget.live_handles or api.budget.retained:
        result["state"] = "UNKNOWN_ORIGINALS_RETAINED_NO_RETRY"
    result["terminal_meter"] = api.budget.snapshot()
    with (HERE / "joined_native_sources.actual.json").open("x", encoding="utf-8", newline="\n") as out:
        json.dump(result, out, ensure_ascii=False, indent=2)
        out.write("\n")
    print(json.dumps({k: v for k, v in result.items() if k in ("state", "issue", "pending", "distinct_original_files",
                     "simultaneous_named_handles", "runtime_original_meter", "additional_startup_meter", "terminal_meter")}))
    return 0 if result["state"].startswith("PASS_") else 2


if __name__ == "__main__":
    raise SystemExit(main())
