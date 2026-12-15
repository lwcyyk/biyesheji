"""Check exact Native startup definitions against current protected originals."""

from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
import types


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
V738 = ROOT / "G2_V738_NATIVE_STARTUP_COMPONENT_PUBLICATION_V1"
V542 = ROOT / "G2_V542_NATIVE_FOUR_OBJECT_PUBLICATION_V1/prepare_protected.py"


def need(ok, issue):
    if not ok:
        raise ValueError(issue)


def exact(path, digest):
    body = path.read_bytes()
    need(sha256(body).hexdigest() == digest, "V755_INPUT_CHANGED:" + path.name)
    return body


def ref(path):
    body = path.read_bytes()
    return {"path": str(path), "bytes": len(body), "sha256": sha256(body).hexdigest()}


def select_sources():
    chosen = ROOT / "G2_V732_NATIVE_LAUNCHER_SOURCE_AND_PREBUDGET_GATES_ACTUAL_V1.json"
    prepared = ROOT / "G2_V738_NATIVE_STARTUP_COMPONENT_PUBLICATION_PREPARATION_ACTUAL_V1.json"
    release = V738 / "independent_readback.actual.json"
    expected = json.loads(exact(chosen, "a376ce3758900e7879758c5aaba382c3df50411713b8ec94aa3dba48a7eb692b"))
    frozen = json.loads(exact(prepared, "5fec50aecaeacb9fb7e6ea5372610df952ad030fa779ff4154c9ee6abce90a59"))
    package = json.loads(exact(Path(frozen["package"]["path"]), frozen["package"]["sha256"]))
    inputs = json.loads(exact(Path(package["inputs"]["path"]), package["inputs"]["sha256"]))
    actual = json.loads(release.read_bytes())
    need(actual["state"] == "PASS_INDEPENDENT_READBACK_CURRENT_STARTUP_COMPONENTS_ONLY"
         and actual["formal_native_starts"] == 0 and not actual["meter_snapshot_before_final_record"]["live_handles"],
         "V755_V738_READBACK")
    selected = expected["source_selection"]["current_protected_definition_records"].copy()
    earlier_manager = selected["PositiveManager"].copy()
    for item, fixed in zip(actual["objects"], inputs["entries"], strict=True):
        need(item["role"] == fixed["role"] and item["path"] == fixed["protected_target"]
             and item["bytes"] == fixed["frozen_source"]["bytes"] and item["sha256"] == fixed["frozen_source"]["sha256"]
             and item["eof"] is True, "V755_EXACT_RELEASE_ROW")
        selected[item["role"]] = {key: item[key] for key in ("path", "identity", "bytes", "sha256")}
    need(len(selected) == 21 and len({row["identity"] for row in selected.values()}) == 21
         and len({row["path"].casefold() for row in selected.values()}) == 21, "V755_SOURCE_CATALOGUE_SHAPE")
    need(Path(selected["PositiveManager"]["path"]).name == "management_host.positive_candidate_v737.py"
         and Path(earlier_manager["path"]).name == "management_host.positive_candidate_v729.py", "V755_MANAGER_SUCCESSOR")
    return selected, earlier_manager, {"V732": ref(chosen), "V738_package": ref(Path(frozen["package"]["path"])),
                                       "V738_ordinary_readback": ref(release)}


def observe(selected):
    foundation = exact(V542, "bb1d944a4eef297f3c5b3410d5457cd712da7ebc5cbc04a7ba4154d8d75166df")
    support = types.ModuleType("_v755_release_anchors")
    support.__file__ = str(V542)
    exec(compile(foundation, str(V542), "exec"), support.__dict__)
    sdk, seed = support.sdk_api()
    limits = {**seed.budget.limits, "R3": {**seed.budget.limits["R3"], "handles": 32}}
    api = sdk.Win32(sdk.new_budget(limits))
    observed = {}
    with support.ordinary_actor(sdk, api) as (actor, token), ExitStack() as window:
        parents = support.parents(api, window, token)
        originals = []
        for role, expected in selected.items():
            path = Path(expected["path"])
            need(path.parent == support.CODE and 0 < expected["bytes"] <= 131072, "V755_SOURCE_PATH_OR_WIDTH")
            handle = window.enter_context(api.open(path, 0x80020080, share=1))
            fact = support.target_facts(api, handle, path, token)
            need(fact["identity"] == expected["identity"] and fact["bytes"] == expected["bytes"], "V755_ORIGINAL_CHANGED")
            body = api.read(handle, expected["bytes"])
            need(len(body) == expected["bytes"] and not api.read(handle, 1)
                 and sha256(body).hexdigest() == expected["sha256"], "V755_BODY_OR_EOF")
            if path.suffix == ".py":
                compile(body, str(path), "exec", dont_inherit=True)
            else:
                need(path.suffix == ".dll" and body.startswith(b"MZ"), "V755_PE_SHAPE")
            api.source_end_identity(handle, fact)
            originals.append((handle, fact))
            observed[role] = {**fact, "sha256": expected["sha256"], "eof": True,
                              "ordinary_read_scope": "COMPILED_ONLY" if path.suffix == ".py" else "PE_PREFIX_ONLY"}
            del body
        for handle, fact in originals:
            api.source_end_identity(handle, fact)
        for handle, expected, initial in parents:
            need(support.parent_facts(api, expected[0], handle, expected, token) == initial, "V755_PARENT_REBIND")
    need(not api.budget.retained and api.budget.live_handles == 0, "V755_CLOSE_CUSTODY")
    return observed, actor, api.budget.snapshot()


def main():
    report = HERE / "native_current_route.actual.json"
    need(not report.exists(), "V755_ROUTE_ALREADY_RECORDED")
    selected, previous_manager, basis = select_sources()
    observed, actor, meter = observe(selected)
    output = {"state": "PASS_PHYSICAL_CURRENT_NATIVE_SOURCE_ROUTE_ONLY", "basis": basis,
              "selected": observed, "superseded_manager": previous_manager, "ordinary_actor": actor,
              "meter_after_close": meter, "python_definitions_compiled": sum(row["path"].endswith(".py") for row in observed.values()),
              "formal_native_starts": 0, "formal_native_remaining": 1, "formal_dispatch_allowed": False,
              "protected_writes": 0}
    with report.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(output, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print(json.dumps({"state": output["state"], "objects": len(observed), "calls": meter["calls"],
                      "read_requests": meter["read_requests"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
