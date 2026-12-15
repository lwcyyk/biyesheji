"""Check the unsigned R957 handoff draft and ordinary source originals."""

import ast
from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
import sys
from types import ModuleType


HERE=Path(__file__).resolve().parent
BASE=HERE.parent


def pin(path, expected, length=None):
    raw=path.read_bytes()
    assert sha256(raw).hexdigest()==expected and (length is None or len(raw)==length),path
    return raw,{"path":str(path),"bytes":len(raw),"sha256":expected}


def doc(path,expected):
    raw,info=pin(path,expected)
    return json.loads(raw),info


def save(name,content):
    path=HERE/name
    raw=(json.dumps(content,ensure_ascii=False,indent=2)+"\n").encode()
    with path.open("xb") as stream:
        assert stream.write(raw)==len(raw)
    return {"path":str(path),"bytes":len(raw),"sha256":sha256(raw).hexdigest()}


def check_refusal(source,policy):
    tree=ast.parse(source)
    constants,=(node.value for node in tree.body if isinstance(node,ast.Assign)
                and any(isinstance(key,ast.Name) and key.id=="RESOURCE_NAMES" for key in node.targets))
    call_nodes=[]
    for node in ast.walk(tree):
        if not isinstance(node,ast.FunctionDef):
            continue
        for index,statement in enumerate(node.body):
            if not isinstance(statement,ast.Assign) or ast.unparse(statement.value)!="policy.get('resources', [])":
                continue
            stop=next(i for i in range(index,len(node.body)) if isinstance(node.body[i],ast.Assign)
                      and ast.unparse(node.body[i].value)=="self.document(policy['approval_record'])")
            call_nodes=node.body[index:stop]
    assert len(call_nodes)==4
    assert {ast.unparse(node.func) for source in call_nodes for node in ast.walk(source) if isinstance(node,ast.Call)}<={
        "policy.get","row.get","require","len","enumerate","str","type","bool","row['approved_maximum'].values","positive_int"}
    def require(ok,reason):
        if not ok:
            raise ValueError(reason)
    def positive_int(value,reason):
        require(type(value) is int and value>0,reason)
    try:
        exec(compile(ast.Module(body=call_nodes,type_ignores=[]),"<resource and approval precheck only>","exec"),
             {"policy":policy,"RESOURCE_NAMES":ast.literal_eval(constants),"require":require,"positive_int":positive_int})
    except ValueError as refusal:
        assert str(refusal)=="RESOURCE_LIMIT_NOT_APPROVED"
        return str(refusal)
    raise AssertionError("unapproved resource rows passed early guard")


def ordinary_sources(pub,sdk,api,old,record,candidate,parents):
    target=Path(record["future_target"])
    with pub.ordinary_actor(sdk,api) as (actor,ordinary), ExitStack() as stack:
        held=[]
        for row in parents:
            path=Path(row["path"])
            handle=stack.enter_context(api.open(path,0x120081,directory=True,share=3))
            shape=api.identity(handle,path,directory=True)
            policy=api.descriptor(handle)
            rights=api.allowed_mask(policy["raw"],ordinary)
            assert shape["identity"]==row["identity"] and policy["owner"]==row["owner"]
            assert policy["sha256"]==row["descriptor_sha256"] and rights==row["ordinary_maximum"]
            held.append((handle,path,shape))
        assert held[-1][1]==target.parent
        originals=[]
        for role,row in old.items():
            if role not in ("R47Supervisor","R47ArchiveVerifier"):
                continue
            handle,facts=pub.pin_source(api,stack,row)
            guarded=pub.target_facts(api,handle,Path(row["path"]),ordinary)
            assert all(guarded[key]==row[key] for key in ("identity","bytes","owner","descriptor_sha256","ordinary_maximum"))
            originals.append((handle,facts,{"role":role,**guarded,"sha256":row["sha256"]}))
        assert len(originals)==2
        handle,result=pub.pin_source(api,stack,candidate)
        pub.strict_absence(api,target)
        assert len({result["identity"],*(item[1]["identity"] for item in originals)})==3
        for original,facts,_ in originals:
            api.source_end_identity(original,facts)
        api.source_end_identity(handle,result)
        for handle,path,shape in held:
            assert api.identity(handle,path,directory=True)==shape
        return {"actor":actor,"current_protected_originals":[entry for _,_,entry in originals],
                "local_candidate_identity":result,"parent_originals":parents,"protected_target_absent":str(target)}


def main():
    v957=BASE/"G2_V957_R47_SYSTEM_RUNTIME_PIN_SUCCESSOR_V1"
    record,record_ref=doc(v957/"pin_rebind.actual.json","d5c1e24063ae1eed4072a537ad9715382a969316d0ccd4f1b2f23f42eb1fc5b2")
    candidate=record["local_candidate"]
    raw,candidate_ref=pin(Path(candidate["path"]),candidate["sha256"],candidate["bytes"])
    assert candidate_ref==candidate and record["updated_system_tuple_count"]==18
    assert record["other_source_bytes_roundtrip_identical"] and record["formal_R47_starts"]==0
    stage=record["staged_catalogue"]
    roster,stage_ref=doc(Path(stage["path"]),stage["sha256"])
    assert roster["staged_supervisor"]==candidate and len(roster["files"])==152
    assert roster["approved"] is False and roster["closure_verified"] is False
    assert roster["G4_resolution_approved"] is False and roster["supervisor_sha256"] is None
    assert roster["future_protected_target"]==record["future_target"]

    history,history_ref=doc(BASE/"G2_V849_PARTIAL_ACCEPTANCE_V1.json",
                           "06b2e87daccb45bdb3ded952ae5c06e1c227a37703526b1d8bca3e47acbe4fa3")
    parent,parent_ref=doc(BASE/"G2_V847_R47_REFUSAL_ARCHIVE_PAIR_PUBLICATION_V1/ordinary_preflight.actual.json",
                          "8e8149bbd8a0535cf3242e21696ee705be8858739373259443bd75c6673ed852")
    old_path=BASE.parent/"2026-12-08_r849/supervisor.policy.unapproved.json"
    prior_policy,prior_ref=doc(old_path,"7c319682a647cb67eb079a725ae60945fb6662ade3308c4fe079e81a2fb7a63c")
    assert prior_policy["approved"] is False and prior_policy["execution_authorized"] is False
    assert all(row["approved_maximum"] is None for row in prior_policy["resources"])
    policy={**prior_policy,"supervisor_sha256":candidate["sha256"],"runtime_origin_lock":stage_ref}
    assert {key for key in policy if policy[key]!=prior_policy[key]}=={"supervisor_sha256","runtime_origin_lock"}
    refusal=check_refusal(raw,policy)

    helper_path=BASE/"G2_V885_R56_REBASED_BOOTSTRAP_SOURCE_WINDOW_V1/check_rebased_bootstrap_sources.py"
    helper,helper_ref=pin(helper_path,"21f566cfcf36b08ccb55b6cf969342690a4704166ec7b6e2f781412af90c82e7")
    namespace={"__file__":str(helper_path),"__name__":"_v958_r47_only_readonly"}
    exec(compile(helper,str(helper_path),"exec",dont_inherit=True),namespace)
    pub,sdk,api=namespace["api_for_reading"]()
    facts=ordinary_sources(pub,sdk,api,history["R47_pair"]["protected_objects"],record,candidate,parent["parents"])
    meter=api.budget.snapshot()
    assert all(meter[field]==0 for field in ("live_handles","process_starts","write_requests","created_files"))
    draft=save("supervisor.policy.r957.unapproved.json",policy)
    result=save("handoff_preflight.actual.json",{"schema":"g2-v958-r47-r957-unapproved-handoff-preflight/1",
        "state":"R957_PHYSICAL_SOURCE_PREFLIGHT_PASS_FORMAL_POLICY_REFUSED",
        "sources":{"V957_candidate":record_ref,"V957_staged_runtime_catalogue":stage_ref,
                   "V849_prior_protected_pair":history_ref,"V847_parent_anchors":parent_ref,
                   "R849_prior_unapproved_policy":prior_ref,"ordinary_helper":helper_ref},
        "policy_draft":draft,"candidate":candidate,"refusal":refusal,"refusal_before_approval_document":True,
        "ordinary_source_window":facts,"selected_named_budget":meter,"formal_dispatch_allowed":False,
        "publication_dispatched":False,"formal_R47_starts":0,"formal_native_starts":0,"formal_native_remaining":1,
        "new_role_starts":0,"protected_writes":0})
    print(json.dumps({"state":"R957_PHYSICAL_SOURCE_PREFLIGHT_PASS_FORMAL_POLICY_REFUSED","refusal":refusal,
                      "meter":{"calls":meter["calls"],"reads":meter["read_requests"]},"actual":result},ensure_ascii=False))


if __name__=="__main__":
    main()
