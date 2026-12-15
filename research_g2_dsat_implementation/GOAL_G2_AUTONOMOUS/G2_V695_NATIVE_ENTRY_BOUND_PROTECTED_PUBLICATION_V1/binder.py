"""Bind the twelve V695 protected objects only after independent terminal evidence."""

import argparse
from contextlib import ExitStack
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
V656 = BASE / "G2_V656_NATIVE_V654_ACTUAL_BINDING_V1"
V688 = BASE / "G2_V688_NATIVE_WITNESS_SAME_BUILD_V1"
V695 = BASE / "G2_V695_NATIVE_ENTRY_BOUND_PROTECTED_PUBLICATION_V1"
RESULT = HERE / "catalogue.binding.actual.json"
ROLE_ORDER = ("S", "ROOT", "Entry", "issuer", "Observer", "PositiveDriver", "PositiveManager",
              "AuthorityRegistration", "CommitWitness", "AuthorityReferenceChannel",
              "AuthorityReferenceServer", "ObserverAuthorityEndpoint")


def require(ok, issue):
    if not ok:
        raise ValueError(issue)


def bound(path, digest):
    body = path.read_bytes()
    require(sha256(body).hexdigest() == digest, "PIN_CHANGED:" + path.name)
    return body


def references():
    helpers_path = V656 / "bind_v654.py"
    helpers_raw = bound(helpers_path, "687d4ffb609c674b19d4a6a22a3b0c9b7bff0c592be06c52f69805e99605d036")
    env = {"__file__": str(helpers_path), "__name__": "_v692_role_binder_helpers"}
    exec(compile(helpers_raw, str(helpers_path), "exec"), env)
    binder, helpers, _, _, _, _ = env["references"]()
    prior_path = V656 / "catalogue.binding.actual.json"
    prior_raw = bound(prior_path, "f2645f584e3900076d06581d3db26d5e4059b4a13c1128477d4527f8fc272de5")
    prior = json.loads(prior_raw)["catalogue"]
    package_path = V695 / "package.frozen.json"
    package_raw = bound(package_path, "f891903065b3c6bbbbd1d2e4268cb730a55a08c49ac4db95974c6b6fb7022c59")
    package = json.loads(package_raw)
    build = json.loads(binder.exact(package["current_build"]))
    manifest = json.loads(binder.exact(package["inputs"]))
    rows = manifest["entries"]
    require(package["state"] == "FROZEN_PREPARATION_ONLY" and not package["formal_dispatch_allowed"]
            and package["formal_native_starts"] == 0 and package["formal_native_remaining"] == 1
            and build["state"] == "FOUR_NATIVE_ROLES_AND_OBSERVER_PAIR_REBOUND"
            and not build["qualified_for_dispatch"] and tuple(row["role"] for row in rows) == ROLE_ORDER
            and not prior["dispatch_enabled"] and prior["runtime_source_count"] == 167,
            "V695_BINDER_SCOPE")
    expected = {role: component["binary"] for role, component in build["builds"].items()}
    update = json.loads(binder.exact(package["entry_original_update"]))
    implementation = next(row for row in update["outputs"]
                          if Path(row["path"]).name == "management_host.positive_candidate_v693.py")
    expected.update(Observer=build["observer"], PositiveDriver=build["positive_driver"],
                    PositiveManager=implementation)
    for row in rows:
        role = row["role"]
        target = Path(row["protected_target"])
        require(target.parent == binder.CODE and row["desired_disposition"] == "CREATE_NEW_ONLY",
                "V695_PROTECTED_TARGET_SCOPE")
        if role in expected:
            require(row["frozen_source"] == expected[role] and target.name == Path(expected[role]["path"]).name,
                    "V695_CURRENT_BUILD_REFERENCE")
    p_candidate = next(row["candidate"] for row in build["isolated_sources"]
                       if Path(row["candidate"]["path"]).name == "g2_native_job_zip_control_v14.py")
    p_actual = prior["P_source_guard"]
    require(p_actual["sha256"] == p_candidate["sha256"] and p_actual["bytes"] == p_candidate["bytes"],
            "V695_P14_UNCHANGED_SOURCE")
    binding_package = dict(package, reuse_existing_P14={"actual_object":p_actual, "unchanged_candidate":p_candidate})
    links={"V656":binder.ref(prior_path,prior_raw),"V695":binder.ref(package_path,package_raw),
           "current_build":package["current_build"],"published_input_plan":package["inputs"]}
    return binder,helpers,prior,binding_package,rows,links


def collect(binder, helpers, package, entries):
    pub_ref=package["publisher"]
    publisher=binder.module("_v692_frozen_publisher",Path(pub_ref["path"]),binder.exact(pub_ref))
    publisher.sys=helpers.ReaderArguments(package["wrapper"]["sha256"])
    anchors=publisher.publisher()
    sdk, api=publisher.api_for(anchors)
    publication_path=V695/"publication.actual.json"
    independent_path=V695/"independent_readback.actual.json"
    with ExitStack() as held:
        held.callback(publisher.retain_if_unknown, api)
        actor, ordinary=held.enter_context(anchors.ordinary_actor(sdk,api))
        parents=anchors.parents(api,held,ordinary)
        pub_raw=helpers.snapshot_read(api,held,publication_path,16384)
        independent_raw=helpers.snapshot_read(api,held,independent_path,32768)
        publication, independent=map(json.loads,(pub_raw,independent_raw))
        terminal=publisher.external_exit(anchors,api,held,ordinary)
        digest=sha256(pub_raw).hexdigest()
        require(publication["state"]=="PASS_PUBLICATION_CURRENT_TWELVE_ONLY"
                and publication["intents"]==publication["returned_creates"]==len(entries)==12
                and publication["role_starts"]==publication["formal_native_starts"]==0
                and independent["state"]=="PASS_INDEPENDENT_READBACK_CURRENT_TWELVE_ONLY"
                and independent["formal_native_starts"]==0
                and independent["meter_snapshot_before_final_record"]["live_handles"]==0
                and independent["independent_exit"]==terminal
                and independent["publication_sha256"]==terminal["publication_sha256"]==digest
                and terminal["publication_path"]==str(publication_path)
                and terminal["child_pid"]==publication["publisher_identity"]["pid"]
                and str(terminal["child_created"])==str(publication["publisher_identity"]["created"]),
                "V695_ACTUAL_THREE_WAY_ORIGINAL_TERMINAL")
        current=[]
        targets=[(Path(row["protected_target"]),row["frozen_source"]["bytes"]) for row in entries]
        p=package["reuse_existing_P14"]["actual_object"]
        for path,size in (*targets,(Path(p["path"]),p["bytes"])):
            handle=held.enter_context(api.open(path,0x80020080,share=1))
            facts=anchors.target_facts(api,handle,path,ordinary)
            require(facts["bytes"]==size,"V695_PHYSICAL_OBJECT_LENGTH")
            facts.update(sha256=anchors.hash_exact(api,handle,size),eof=True)
            current.append((handle,facts))
        for handle,facts in current:
            api.source_end_identity(handle,facts)
        for handle,expected,initial in parents:
            require(anchors.parent_facts(api,expected[0],handle,expected,ordinary)==initial,
                    "V695_SAME_ORIGINAL_PARENT")
    require(api.budget.live_handles==0 and not api.budget.retained,"V695_ORIGINAL_CLOSE_UNCONFIRMED")
    custody={"actor":actor,"terminal":terminal,"publication":binder.ref(publication_path,pub_raw),
             "independent":binder.ref(independent_path,independent_raw),"meter_after_close":api.budget.snapshot()}
    return publication["objects"],independent["objects"],[f for _,f in current[:-1]],current[-1][1],custody


def catalogue(binder, helpers, old, package, entries, published, independent, current, p14):
    require(len(entries)==len(published)==len(independent)==len(current)==12,"V695_COMPLETE_TWELVE")
    count=len(binder.ROLES)
    core=binder.apply_binding(old,package,entries[:count],published[:count],independent[:count],current[:count],p14,helpers)
    forbidden={row["identity"] for row in (*old["runtime_sources"],*core["runtime_sources"],
               *old["positive_bootstrap_originals"].values())}
    staged={}
    for entry,first,second,now in zip(entries[count:],published[count:],independent[count:],current[count:],strict=True):
        role=entry["role"]
        verified=helpers.classify_authority(entry,now)
        require(first["role"]==second["role"]==role and first["same_original_handle"] is True
                and first["original_closed"] is True and first["eof"] is second["eof"] is True
                and all(first[key]==second[key]==verified[key] for key in binder.JOIN_KEYS),
                "V695_AUXILIARY_PUBLICATION_OR_ID_MISMATCH")
        require(verified["identity"] not in forbidden,"V695_AUXILIARY_ID_ALIAS")
        forbidden.add(verified["identity"])
        staged[role]=verified
    result={key:core[key] for key in ("runtime_sources","runtime_source_count","runtime_body_bytes",
               "observer_source_records","command_codec_objects","P_source_guard","protected_role_objects",
               "formal_approved_resources")}
    result.update(positive_bootstrap_originals={role:staged.pop(role) for role in ("PositiveDriver","PositiveManager")},
                  authority_bootstrap_originals=staged,protected_catalogue_reference=None,
                  dispatch_enabled=False,formal_native_starts=0,formal_native_remaining=1)
    return result


def shape_control(binder,helpers,old,package,entries):
    """Pure structural checks. These rows never leave memory as physical evidence."""
    template=old["P_source_guard"].copy()
    current=[]
    original=[]
    independent=[]
    for index,row in enumerate(entries,1):
        material=dict(template,role=row["role"],path=row["protected_target"],identity=f"{index:048x}",
                      bytes=row["frozen_source"]["bytes"],sha256=row["frozen_source"]["sha256"],eof=True)
        current.append(material)
        original.append(dict(material,same_original_handle=True,original_closed=True))
        independent.append(material.copy())
    data=catalogue(binder,helpers,old,package,entries,original,independent,current,template)
    require(data["runtime_source_count"]==167 and len(data["authority_bootstrap_originals"])==5
            and not data["dispatch_enabled"],"V695_STRUCTURAL_COUNT")
    bad=[row.copy() for row in independent]
    bad[-1]["identity"]="f"*48
    try:
        catalogue(binder,helpers,old,package,entries,original,bad,current,template)
    except ValueError as error:
        require(str(error)=="V695_AUXILIARY_PUBLICATION_OR_ID_MISMATCH","V695_UNEXPECTED_SHAPE_REFUSAL")
    else:
        raise ValueError("V695_SHAPE_ACCEPTED_DIFFERENT_ID")
    for series in (original,independent,current):
        series[-1]["identity"]=series[-2]["identity"]
    try:
        catalogue(binder,helpers,old,package,entries,original,independent,current,template)
    except ValueError as error:
        require(str(error)=="V695_AUXILIARY_ID_ALIAS","V695_UNEXPECTED_ALIAS_REFUSAL")
    else:
        raise ValueError("V695_SHAPE_ACCEPTED_ALIAS")
    print(json.dumps({"state":"V695_STRUCTURAL_ONLY","runtime_core":167,"authority_auxiliary":5,
                      "different_identity_refused":True,"same_object_alias_refused":True,"dispatch_enabled":False}))


def main():
    parser=argparse.ArgumentParser(add_help=False)
    parser.add_argument("--shape-control",action="store_true")
    args=parser.parse_args()
    binder,helpers,prior,package,entries,links=references()
    if args.shape_control:
        shape_control(binder,helpers,prior,package,entries)
        return 0
    required=(V695/"publication.actual.json",V695/"independent_readback.actual.json",Path(package["protected_exit_witness"]))
    missing=[str(path) for path in required if not path.is_file()]
    if missing:
        print(json.dumps({"state":"WAITING_FOR_V695_PUBLICATION_AND_READBACK","missing":missing,"dispatch_enabled":False}))
        return 3
    require(not RESULT.exists(),"V695_ACTUAL_BINDING_SLOT_ALREADY_USED")
    published,independent,current,p14,custody=collect(binder,helpers,package,entries)
    bound=catalogue(binder,helpers,prior,package,entries,published,independent,current,p14)
    binder.save(RESULT,binder.as_wire({"schema":"g2-v692-V695-physical-binding/1",
            "state":"TWELVE_PROTECTED_ORIGINALS_BOUND_ONLY","links":links,"ordinary_custody":custody,
            "catalogue":bound,"qualified_for_dispatch":False}))
    print(json.dumps({"state":"TWELVE_PROTECTED_ORIGINALS_BOUND_ONLY","dispatch_enabled":False}))
    return 0


if __name__=="__main__":
    raise SystemExit(main())
