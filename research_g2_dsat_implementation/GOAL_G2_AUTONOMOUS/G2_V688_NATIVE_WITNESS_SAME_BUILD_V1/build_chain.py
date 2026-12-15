"""Rebind the measured witness issuer and all dependent role references."""

from hashlib import sha256
import json
from pathlib import Path


HERE=Path(__file__).resolve().parent
BASE=HERE.parent
CANDIDATE=HERE/"CANDIDATE"
V654=BASE/"G2_V654_NATIVE_POSITIVE_CLOCK_SAME_BUILD_V1"
V684=BASE/"G2_V684_NATIVE_ISSUER_METERED_COMMIT_WITNESS_V1"
V687=BASE/"G2_V687_NATIVE_WITNESS_ORIGINAL_GRANT_STAGE_V1"
PROTECTED=Path(r"D:\G2-CC02-FormalHostCode-V1")
ROLE_ORDER=("S","ROOT","Entry","issuer")


def exact(path,digest):
    body=path.read_bytes()
    if sha256(body).hexdigest()!=digest:
        raise ValueError("PINNED_INPUT_CHANGED:"+path.name)
    return body


def main():
    helper_path=BASE/"G2_V590_NATIVE_P14_REBIND_BUILD_V1"/"build_chain.py"
    helper={"__name__":"_v688_pinned_build","__file__":str(helper_path)}
    exec(compile(exact(helper_path,"14700854539b863aa7b890cc101cafe1df826c3b3ca060c7761c9edc61848f0d"),
                 str(helper_path),"exec"),helper)
    need,ref,create,pinned,record=(helper[k] for k in ("need","ref","create","pinned","record"))
    once,width,build=(helper[k] for k in ("swap_once","swap_define_number","build"))
    original_path=V654/"build_chain.actual.json"
    witness_path=V684/"issuer_build.actual.json"
    python_path=V687/"candidate_build.actual.json"
    old=json.loads(exact(original_path,"808e238dd85fafcd729264444e796ca1b51a6e6db41b6db2f1fb7ac15b2ec1fe"))
    witness=json.loads(exact(witness_path,"1a929b9c40d1a35d0b00dec383f7bdfc85ce87980b74c0e5dfc5a4e57ca28307"))
    python=json.loads(exact(python_path,"14ac2f9bd12eb025ce1bfec8c1a5e2d527fa06fbadeec6a1ac45a082151b34cd"))
    need(witness["state"]=="COMPILED_POST_COMMIT_METERED_WITNESS_CANDIDATE" and
         python["state"]=="WITNESS_ABI_AND_PRE_ACK_BINDING_STAGED_STATIC","WITNESS_PREDECESSOR_STATE")
    need(not old["qualified_for_dispatch"] and not python["formal_dispatch_allowed"],"PREDECESSOR_SCOPE")
    old_c=old["builds"]
    old_tree=V654/"CANDIDATE"
    witness_tree=V684/"CANDIDATE"
    old_names={role:Path(old_c[role]["binary"]["path"]).name for role in ROLE_ORDER}
    names={role:once(leaf,"v654","v688",role) for role,leaf in old_names.items()}
    aliases=dict(zip(old_names.values(),names.values()))
    aliases[Path(witness["binary"]["path"]).name]=names["issuer"]
    helper["NEW_NAMES"]=names
    helper["SOURCE_DIRS"]={role:Path(old_c[role]["source"]["path"]).parent for role in ROLE_ORDER}
    helper["BUILD_FILES"]=dict.fromkeys(ROLE_ORDER,"build.actual.json")
    for role,folder in helper["SOURCE_DIRS"].items():
        need(json.loads((folder/"build.actual.json").read_bytes())==old_c[role],"COMPILER_RECIPE_CHANGED:"+role)
    sources={Path(row["candidate"]["path"]).relative_to(old_tree).as_posix():row["candidate"]
             for row in old["isolated_sources"]}
    witness_sources={Path(row["path"]).relative_to(witness_tree).as_posix():row for row in witness["source_files"]}
    new_witness={"issuer/live_issuer.c","issuer/source_preparation.c","issuer/g2_issuer_metered_commit_witness_v684.h"}
    need(new_witness<=witness_sources.keys(),"WITNESS_SOURCES_MISSING")
    inputs=sources|{name:witness_sources[name] for name in new_witness}
    python_by_name={Path(row["path"]).name:row for row in python["outputs"]}
    observer=python_by_name["g2_native_live_observer_v687.py"]
    driver=python_by_name["observer_driver.positive_v687.py"]
    manager=python_by_name["management_host.positive_candidate_v687.py"]
    for location in tuple(inputs):
        if location==Path(old["observer"]["path"]).name:
            del inputs[location]
    CANDIDATE.mkdir()
    staged=[]
    builds={}

    def rebind_leaves(text):
        for prior,successor in aliases.items():
            text=text.replace(prior,successor)
        return text

    def stage(location,source):
        relative=Path(location)
        text=rebind_leaves(pinned(source).decode())
        if location in ("ROOT/g2_s36_reference_v1.h","Entry/entry_candidate.c"):
            role,macro=("S","G2_FIXED_S_BYTES") if relative.parts[0]=="ROOT" else ("ROOT","G2_ROOT_BYTES")
            before,after=old_c[role]["binary"],builds[role]["binary"]
            text=once(text,before["sha256"],after["sha256"],location)
            text=width(text,macro,before["bytes"],after["bytes"])
        if location=="issuer/issuer_role_images_v1.inc":
            for role in ("Entry","ROOT","S"):
                before,after=old_c[role]["binary"],builds[role]["binary"]
                text=once(text,f'{before["bytes"]}ULL, "{before["sha256"]}"',
                           f'{after["bytes"]}ULL, "{after["sha256"]}"',role)
        body=text.encode()
        if relative.name=="g2_native_job_zip_control_v14.py":
            need(body==pinned(source),"P14_SCOPE_CHANGED")
        need(not any(name in text for name in aliases),"STALE_ROLE_REFERENCE:"+location)
        out=CANDIDATE/relative
        out.parent.mkdir(exist_ok=True)
        create(out,body)
        staged.append({"input":source,"candidate":ref(out,body)})

    for location,source in sorted(inputs.items()):
        if len(Path(location).parts)==1:
            stage(location,source)
    for role in ROLE_ORDER:
        for location,source in sorted(inputs.items()):
            if Path(location).parts[0]==role:
                stage(location,source)
        source_name=Path(old_c[role]["source"]["path"]).name
        builds[role]=build(role,CANDIDATE/role/source_name)
    need(len(staged)==len(inputs),"UNSTAGED_SCOPE_SOURCE")
    observer_file=CANDIDATE/"g2_native_live_observer_v688.py"
    new_observer=rebind_leaves(pinned(observer).decode()).encode()
    obs_ref=ref(observer_file,new_observer)
    new_driver=once(pinned(driver).decode(),observer["sha256"],obs_ref["sha256"],"driver observer pin").encode()
    driver_file=HERE/"observer_driver.positive_v688.py"
    driver_ref=ref(driver_file,new_driver)
    new_manager=rebind_leaves(pinned(manager).decode())
    new_manager=once(new_manager,"native-formal-positive-v687","native-formal-positive-v688","manager protected scope")
    new_manager=once(new_manager,observer["sha256"],obs_ref["sha256"],"manager observer pin")
    new_manager=once(new_manager,driver["sha256"],driver_ref["sha256"],"manager driver pin")
    manager_file=HERE/"management_host.positive_candidate_v688.py"
    for path,body in ((observer_file,new_observer),(driver_file,new_driver),(manager_file,new_manager.encode())):
        need(not any(name.encode() in body for name in aliases),"STALE_PYTHON_NATIVE_ROLE")
        compile(body,str(path),"exec")
        create(path,body)

    binary_references={
        "S":(("ROOT",False),("issuer",False)),
        "ROOT":(("Entry",False),("S",True),("issuer",False)),
        "Entry":(("ROOT",True),("issuer",False)),
        "issuer":(("S",True),("ROOT",True),("Entry",True),("issuer",False)),
    }
    observed={}
    for owner,targets in binary_references.items():
        binary=pinned(builds[owner]["binary"])
        need(not any(str(PROTECTED/name).encode("utf-16le") in binary for name in aliases),
             "STALE_COMPILED_PROTECTED_PATH:"+owner)
        observed[owner]=[]
        for target,needs_digest in targets:
            path=str(PROTECTED/names[target])
            need(path.encode("utf-16le") in binary,"ROLE_PATH_NOT_IN_PE:"+owner+"/"+target)
            image=builds[target]["binary"]
            if needs_digest:
                need(image["sha256"].encode() in binary,"ROLE_SHA_NOT_IN_PE:"+owner+"/"+target)
            observed[owner].append({"target":target,"protected_path":path,"digest_embedded":needs_digest,
                                    "bytes":image["bytes"],"sha256":image["sha256"]})
    need(b"str(witness_grant.value)" in new_observer and
         b"register_issuer_witness(issuer_witness_registrar" in new_manager.encode(),"WITNESS_HANDOFF_REMOVED")
    receipt={"schema":"g2-v688-coherent-witness-native-build/1","state":"FOUR_NATIVE_ROLES_AND_OBSERVER_PAIR_REBOUND",
        "predecessors":[ref(p,p.read_bytes()) for p in (original_path,witness_path,python_path)],
        "build_order":list(ROLE_ORDER),"builds":builds,"isolated_sources":staged,
        "observer":obs_ref,"observer_future_protected_path":str(PROTECTED/observer_file.name),
        "positive_driver":driver_ref,"positive_manager":ref(manager_file,new_manager.encode()),
        "compiled_paths_and_digest_pins":observed,"existing_P14_retained":True,"protected_publications":0,
        "actual_positive_plan_bound":False,"qualified_for_dispatch":False,
        "production_role_starts":0,"formal_native_starts":0,"formal_native_remaining":1}
    record(HERE/"build_chain.actual.json",receipt)
    print(json.dumps({"state":receipt["state"],"roles":len(builds),"PE_reference_rows":sum(map(len,observed.values())),
                      "formal_native_remaining":1}))


if __name__=="__main__":
    main()
