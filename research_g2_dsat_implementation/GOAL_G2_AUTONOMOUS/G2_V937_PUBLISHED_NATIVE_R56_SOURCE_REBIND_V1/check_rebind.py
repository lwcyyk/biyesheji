"""Join both confirmed publications to their current unapproved source rosters."""

from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
CODE = Path(r"D:\G2-CC02-FormalHostCode-V1")
R56 = BASE / "G2_V935_R56_V912_CONSOLE_REBIND_V1"
NATIVE = BASE / "G2_V936_NATIVE_V928_TWO_OBJECT_PUBLICATION_V1"


def verified(path, digest):
    raw = Path(path).read_bytes()
    assert sha256(raw).hexdigest() == digest, path
    return raw, {"path":str(path),"bytes":len(raw),"sha256":digest}


def doc(path, digest):
    raw, ref = verified(path,digest)
    return json.loads(raw),ref


def save(name, data):
    raw = (json.dumps(data,ensure_ascii=False,indent=2)+"\n").encode()
    path = HERE / name
    with path.open("xb") as f:
        assert f.write(raw) == len(raw)
    return {"path":str(path),"bytes":len(raw),"sha256":sha256(raw).hexdigest()}


def native_rebind():
    package, base_ref = doc(NATIVE/"package.frozen.json","29400f9dafad23e4e7a0d0e2dbd025c92505ab09beef8be3b02e4ef91520a1b9")
    actual, actual_ref = doc(NATIVE/"publication.actual.json","2e0a3d9305c8b235d324d0b5a6ee0963a96c96316b32f32e6b69b2c8523349db")
    readback, readback_ref = doc(NATIVE/"independent_readback.actual.json","abd130a503ee279e4d454b00b650510e4b0885fc5923bd0c7c0d3f5b72f8337e")
    exit_row, exit_ref = doc(CODE/"g2_native_publication_v929.exit.json","ed945f3a0b38e333d5ef5c98dab9b6c41f41329ce0080f644689ed2e7eb42f64")
    old, old_ref = doc(BASE/"G2_V892_NATIVE_PHYSICAL_ROSTER_REBIND_V1/protected_source_route.unapproved.json",
                       "127c2f73b3a744f76bd0dcfce7cd403256eb518322ef86b8e526a1e86aaa7071")
    assert exit_row == readback["independent_exit"] and exit_row["native_exit"] == 0
    assert exit_row["parent_pid"] == package["host"]["pid"] and exit_row["parent_created"] == package["host"]["created"]
    assert exit_row["original_terminal"] and exit_row["original_close_returned"] and exit_row["stdout_eof"] and exit_row["stderr_eof"]
    assert not exit_row["child_job"] and exit_row["child_pid"] == actual["publisher_identity"]["pid"]
    assert exit_row["publication_sha256"] == actual_ref["sha256"] == readback["publication_sha256"]
    assert readback["state"] == "PASS_INDEPENDENT_READBACK_NATIVE_V928_PAIR"
    assert readback["formal_native_starts"] == actual["formal_native_starts"] == 0
    assert actual["intents"] == actual["returned_creates"] == 2 and not old["formal_dispatch_allowed"]
    inputs = package["inputs"]
    plan, _ = doc(Path(inputs["path"]),inputs["sha256"])
    observed = {row["role"]:row for row in readback["objects"]}
    assert set(observed) == {"PositiveManager","LateManagerPlan"}
    before = old["selected_components"]
    stages = {}
    for item in plan["entries"]:
        role = item["role"]
        row = observed[role]
        assert row["path"] == item["protected_target"] and row["eof"] and not row["directory"]
        assert all(row[key] == item["frozen_source"][key] for key in ("bytes","sha256"))
        assert row["identity"] not in {value["identity"] for value in before.values()}
        stages[role] = {**row,"descriptor_protected":True,"readback_state":"PASS"}
    assert len({row["identity"] for row in stages.values()}) == 2
    base_plan_ref=old["rebound_unapproved_plan"]
    base_plan,_=doc(Path(base_plan_ref["path"]),base_plan_ref["sha256"])
    assert not base_plan["dispatch_enabled"] and base_plan["manager_limits"] is None
    assert all(value is None for value in base_plan["formal_approved_resources"].values())
    assert len(base_plan["runtime_sources"]) == 167
    names={before[role]["path"] for role in stages}|{row["path"] for row in stages.values()}
    assert all(row["path"] not in names for field in ("runtime_sources","observer_source_records","protected_role_objects")
               for row in base_plan[field])
    result={**old,"schema":"g2-v937-native-v928-pair-current-source-route-unapproved/1",
            "state":"PASS_V928_PROTECTED_STARTUP_PAIR_REBOUND_ONLY","previous_route":old_ref,
            "selected_components":{**before,**stages},"publisher_package":base_ref,"site_publication":actual_ref,
            "independent_readback":readback_ref,"independent_exit":exit_ref,
            "startup_role_body_delta":{k:row["bytes"]-before[k]["bytes"] for k,row in stages.items()},
            "protected_preparation_attempts_remaining":0}
    return save("native_protected_source_route.unapproved.json",result)


def r56_catalogue():
    site, site_ref = doc(R56/"launch.actual.json","9f97ebb5cbcf6eb1728c7e681b3825741738d47e2a4b0cb01f057399fda28896")
    pub,pub_ref=doc(R56/"publication.actual.json","dafd80d601467773c7810ee3b8f0e5258b72b58a612ba5317712dece65dc2fe7")
    readback, rb_ref = doc(R56/"independent_readback.actual.json","3de8867da29f0b006288ecf9fb43cd97226b2fe087694431cef9f22c50387715")
    old,old_ref=doc(BASE/"G2_V909_R56_V903_RUNTIME_CATALOGUE_V1/runtime_catalogue.unapproved.json",
                     "ea266d21bac5040f05a798d923844a8d9da4b8bc4fceb22d88310404dccc641b")
    assert site["state"]=="PREPARATION_PROCESS_TERMINAL_AND_PUBLICATION_MATCHED" and site["exit_code"]==0
    assert site["original_handle_closed"] and site["original_identity_confirmed"] and site["formal_starts"]==0
    assert all(row["EOF"] for row in site["streams"].values())
    assert readback["state"]=="PASS_SCOPED_ORDINARY_PHYSICAL_READBACK" and readback["formal_R56_starts"]==0
    assert site["publication"]["sha256"]==readback["publication_digest"]==pub_ref["sha256"]
    assert pub["state"]=="PREPARED_READONLY_RUNTIME_TREE" and len(readback["objects"]["files"]) == 22
    root=CODE/"G2_R56_DIRECT_SOURCE_V912"
    old_root=CODE/"G2_R56_DIRECT_SOURCE_V903"
    rows=old["source_rows"]
    listed={Path(row["path"]).name:row for row in rows if Path(row["path"]).parent==old_root}
    current={Path(row["path"]).name:row for row in readback["objects"]["files"]}
    assert len(listed)==len(current)==22 and listed.keys()==current.keys()
    translation={}
    for name, row in current.items():
        was=listed[name]
        assert Path(row["path"]).parent==root and row["protected"] and row["EOF"] and row["identity"]!=was["identity"]
        translation[was["path"]]=row
    abi="g2_platform_abi.cp312-win_amd64.pyd"
    assert current[abi]["sha256"]==listed[abi]["sha256"] and current[abi]["bytes"]==listed[abi]["bytes"]
    rebound=[translation.get(row["path"],row) for row in rows]
    roster={row["path"].casefold():row for row in rebound}
    assert len(roster)==len({row["identity"] for row in rebound})==106
    helper_path=BASE/"G2_V885_R56_REBASED_BOOTSTRAP_SOURCE_WINDOW_V1/check_rebased_bootstrap_sources.py"
    anchor,helper_ref=verified(helper_path,"21f566cfcf36b08ccb55b6cf969342690a4704166ec7b6e2f781412af90c82e7")
    helper={"__name__":"_v937_readonly_helper","__file__":str(helper_path)}
    exec(compile(anchor,str(helper_path),"exec",dont_inherit=True),helper)
    reader_path=BASE/"G2_V909_R56_V903_RUNTIME_CATALOGUE_V1/rebind_runtime.py"
    source,reader_ref=verified(reader_path,"dc83fdbdc1de3597a0bf154eb48a0f6b0529893048c950f1a7a78c1e42e258ca")
    reader={"__name__":"_v937_source_window","__file__":str(reader_path)}
    exec(compile(source,str(reader_path),"exec",dont_inherit=True),reader)
    reader["NEW"]=root
    support,sdk,api=helper["api_for_reading"]()
    basis={"site_terminal":site_ref,"publication":pub_ref,"physical_readback":rb_ref,"old_catalogue":old_ref,
           "source_window_checker":reader_ref,"ordinary_reader":helper_ref}
    def translated(path):
        return translation[path]["path"] if path in translation else path
    try:
        actor,rows,links,exception,requests,meter=reader["window"](api,sdk,helper,support,roster,readback["objects"]["directory"])
    except (ValueError,OSError,AssertionError,sdk.HostRefusal) as error:
        ref=save("r56_source_window.actual.json",{"state":"UNKNOWN_SOURCE_WINDOW_NO_RETRY","basis":basis,
                 "issue":{"type":type(error).__name__,"message":str(error)[:256]},"meter":api.budget.snapshot(),
                 "V912_publication_verified":True,"formal_R56_starts":0,"formal_loader_enabled":False})
        return ref,"UNKNOWN_SOURCE_WINDOW_NO_RETRY"
    assert requests == old["body_and_EOF_read_requests"] + 1698 == 24265214
    assert len(links)==13 and len(old["existing_T01_rows"])==6
    result={"schema":"g2-v937-r56-v912-rebound-runtime-catalogue/1","state":"VERIFIED_READONLY_V912_RUNTIME_WINDOW_UNAPPROVED",
            "basis":basis,"actor":actor,"source_rows":rows,"published_targets_rebound":22,"current_source_files":106,
            "shared_image_rows":[translated(path) for path in old["proposed_shared_image_rows"]],
            "two_links_pending_shared_proof":[p for p in links if p.casefold()!=exception["path"].casefold()],
            "exact_two_link_native_source":exception,"existing_T01_rows":old["existing_T01_rows"],
            "proposed_role_source_lists":{role:[translated(path) for path in paths] for role,paths in old["proposed_role_source_lists"].items()},
            "body_and_EOF_read_requests":requests,"selected_meter":meter,"formal_loader_enabled":False,
            "formal_R56_starts":0,"formal_R2_credit":0,"V912_publication_verified":True,
            "scope":"Ordinary retained window. Live four-role loading and actual issuer/W receipts remain open."}
    return save("r56_source_window.actual.json",result),result["state"]


def main():
    native_ref = native_rebind()
    r56_ref,r56_state = r56_catalogue()
    refs=save("rebind_index.actual.json",{"native":native_ref,"r56":r56_ref,"r56_source_state":r56_state,
              "formal_native_starts":0,"formal_native_remaining":1,"formal_R56_starts":0})
    print(json.dumps({"rebind":refs,"r56_state":r56_state},ensure_ascii=False))


if __name__=="__main__":
    main()
