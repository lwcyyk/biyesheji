"""Read-only ordinary preparation for the two V928 candidate sources."""

from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
import sys
from types import ModuleType


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
CODE = Path(r"D:\G2-CC02-FormalHostCode-V1")
ARCHIVE = HERE / "ordinary_preflight.actual.json"
STAGED = HERE / "pair_publication.staged.json"
EXIT_LEAF = CODE / "g2_native_publication_v929.exit.json"
SUPPORT = BASE / "G2_V542_NATIVE_FOUR_OBJECT_PUBLICATION_V1/prepare_protected.py"
V928 = BASE / "G2_V928_PARTIAL_ACCEPTANCE_V1.json"
ROUTE = BASE / "G2_V892_NATIVE_PHYSICAL_ROSTER_REBIND_V1/protected_source_route.unapproved.json"
DRAFT = BASE / "G2_V892_NATIVE_PHYSICAL_ROSTER_REBIND_V1/UNAPPROVED_MANAGER_BASE_V891.json"
ROLES = ("PositiveManager", "LateManagerPlan")
PLAN_TABLES = ("runtime_sources", "observer_source_records", "protected_role_objects")


def reference(path, raw):
    return {"path":str(path),"bytes":len(raw),"sha256":sha256(raw).hexdigest()}


def pinned(path, size, expected):
    with path.open("rb",buffering=0) as stream:
        body = stream.read(size + 1)
    assert len(body) == size and sha256(body).hexdigest() == expected, path
    return body, reference(path, body)


def save(path, result):
    data = (json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode()
    with path.open("xb") as stream:
        assert stream.write(data) == len(data)
    return reference(path, data)


def candidate_rows(acceptance, roster, draft):
    pair = acceptance["native_manager_transport_reservation"]
    new = pair["manager_candidate"], pair["late_plan_candidate"]
    targets = CODE / "management_host.positive_candidate_v928.py", CODE / "late_bound_manager_plan_v928.py"
    entries = []
    for role, spec, path in zip(ROLES,new,targets,strict=True):
        prior = roster["selected_components"][role]
        expected = {Path(prior["path"]), path}
        assert all(Path(item["path"]) not in expected for table in PLAN_TABLES for item in draft[table])
        entries.append({"role": role, "frozen_source":spec, "previous_protected_original":prior,
                        "protected_target":str(path),"desired_disposition":"CREATE_NEW_ONLY",
                        "selected_target_identity":None})
    assert len({row["protected_target"].casefold() for row in entries}) == 2
    assert not acceptance["formal_dispatch_allowed"] and not roster["formal_dispatch_allowed"]
    assert not draft["dispatch_enabled"] and draft["manager_limits"] is None
    assert all(value is None for value in draft["formal_approved_resources"].values())
    assert len(draft["runtime_sources"]) == draft["runtime_source_count"] == 167
    return entries


def open_snapshot(pub, sdk, api, entries):
    targets = [Path(row["protected_target"]) for row in entries] + [EXIT_LEAF]
    with pub.ordinary_actor(sdk,api) as (actor,ordinary), ExitStack() as held:
        parents = pub.parents(api,held,ordinary)
        opened = []
        files = []
        for row in entries:
            old = row["previous_protected_original"]
            current, old_core = pub.pin_source(api,held,old)
            old_attributes = pub.target_facts(api,current,Path(old["path"]),ordinary)
            assert all(old_attributes[key] == old[key] for key in
                       ("identity","bytes","directory","descriptor_sha256","owner","ordinary_maximum"))
            assert old_core["identity"] == old_attributes["identity"]
            source, source_core = pub.pin_source(api, held,row["frozen_source"])
            opened.extend(((current,old_core),(source,source_core)))
            files.append({"role":row["role"],"old_original":old_attributes,
                          "candidate_source":{**source_core,**row["frozen_source"]},"body_and_EOF_verified":True})
        ids = {item["identity"] for _,item in opened}
        assert len(ids) == len(opened) == 4
        for target in targets:
            pub.strict_absence(api,target)
        for handle, facts in opened:
            api.source_end_identity(handle,facts)
        assert all(not handle.closed for handle,_ in opened)
        for handle, expected, facts in parents:
            assert pub.parent_facts(api,expected[0],handle,expected,ordinary) == facts
        return {"actor":actor,"objects":files,"parents":[facts for _,_,facts in parents],
                "observed_absent_targets":[str(path) for path in targets],
                "distinct_pinned_source_files":len(ids)}


def main():
    assert not ARCHIVE.exists() and not STAGED.exists()
    support_raw, support_ref = pinned(SUPPORT,15435,"bb1d944a4eef297f3c5b3410d5457cd712da7ebc5cbc04a7ba4154d8d75166df")
    prior, prior_ref = pinned(V928,39358,"82b03d4d45b05886815750ca3f4e381f8c4b5f4a0c65c4a22babe4df0001b743")
    roster_raw, roster_ref = pinned(ROUTE,20809,"127c2f73b3a744f76bd0dcfce7cd403256eb518322ef86b8e526a1e86aaa7071")
    draft_raw, draft_ref = pinned(DRAFT,55563,"0a6881f480091b83c10dbc46b0528ddc75f5e8a6f3c8dd1862e7447fd2022b51")
    entries = candidate_rows(json.loads(prior),json.loads(roster_raw),json.loads(draft_raw))
    compiled = []
    for entry in entries:
        spec = entry["frozen_source"]
        raw, check = pinned(Path(spec["path"]), spec["bytes"],spec["sha256"])
        compile(raw,spec["path"],"exec",dont_inherit=True)
        compiled.append(check)

    pub = ModuleType("_v929_ordinary_file_checks")
    pub.__file__ = str(SUPPORT)
    sys.modules[pub.__name__] = pub
    exec(compile(support_raw,str(SUPPORT),"exec",dont_inherit=True),pub.__dict__)
    sdk, api = pub.sdk_api()
    sources = {"support":support_ref,"V928":prior_ref,"current_route":roster_ref,"manager_draft":draft_ref}
    result = {"schema":"g2-v929-native-pair-publication-preflight/1","sources":sources,
              "candidate_parser_inputs":compiled,"formal_native_starts":0,"formal_native_remaining":1,
              "protected_writes":0,"role_starts":0,"credential_reads":0,"publication_issued":False}
    try:
        result["same_window"] = open_snapshot(pub,sdk,api,entries)
        result["state"] = "PASS_ORDINARY_PAIR_PUBLICATION_PRECONDITIONS_ONLY"
    except (OSError, ValueError, AssertionError, sdk.HostRefusal) as error:
        result.update(state="UNKNOWN_PREPUBLICATION_NO_AUTOMATIC_RETRY",issue={"type":type(error).__name__,"message":str(error)[:200]})
    result["meter_after_original_close"] = api.budget.snapshot()
    if api.budget.live_handles or api.budget.retained:
        result.update(state="UNKNOWN_PREPUBLICATION_CUSTODY_NO_RETRY",originals_released=False)
    else:
        result["originals_released"] = True
    assert api.budget.created_files == api.budget.created_directories == api.budget.process_starts == 0
    archive = save(ARCHIVE,result)
    if result["state"] != "PASS_ORDINARY_PAIR_PUBLICATION_PRECONDITIONS_ONLY":
        print(json.dumps({"state":result["state"],"issue":result.get("issue")}))
        return 2

    save(STAGED, {"schema":"g2-v929-native-manager-pair-staged-input/1","state":"AWAITING_NEW_ADMIN_CONSOLE_BINDING",
                  "previous_selection":roster_ref,"ordinary_preflight":archive,"entries":entries,
                  "required_exit_evidence_path":str(EXIT_LEAF),"preparation_body_bytes":sum(row["bytes"] for row in compiled),
                  "proposed_create_new_per_target":1,"formal_native_starts":0,"formal_native_remaining":1,
                  "formal_dispatch_allowed":False,"protected_selection_effective":False,"site_attempts_issued":0,
                  "site_host":None,"automatic_retries":0,
                  "rebind_after_independent_exit_and_readback":{"selected_components":list(ROLES),"manager_plan_runtime_changes":[]}})
    print(json.dumps({"state":result["state"],"confirmed_absent_leaves":len(result["same_window"]["observed_absent_targets"]),
                      "charged_source_window":result["meter_after_original_close"]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
