"""Re-emit two observed W artifacts in production format and check the H budget predicate."""

import ast
from hashlib import sha256
import hashlib
import json
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CODE = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V753")
PY = CODE.parent / "G2_R56_PY312_V2" / "python.exe"
TOTAL = 2097152


def need(condition, issue):
    if not condition:
        raise RuntimeError(issue)


def locked(path, digest, limit):
    with path.open("rb",buffering=0) as stream:
        raw = stream.read(limit+1)
    need(len(raw)<=limit and sha256(raw).hexdigest()==digest,"V769_PIN:"+path.name)
    return raw


def file_ref(path, raw):
    return {"path":str(path),"bytes":len(raw),"sha256":sha256(raw).hexdigest()}


class Meter:
    def __init__(self):
        self.payload=0

    def take(self, name, amount):
        need(name=="payload" and type(amount) is int and amount>=0,"V769_DYNAMIC_PAYLOAD")
        self.payload+=amount


def prepare_worker_rows(observed, target):
    variants,witnesses=[],[]
    for row in observed:
        witness=dict(row["witness"])
        need(witness["observation_complete"] and witness["variant_id"]==row["variant_id"] and
             row["result"]["status"]=="PASS","V769_OBSERVED_FULL_VARIANT")
        if row["variant_id"]=="R52-MF-T01/BASE":
            proof=witness.pop("V760_t01")
            need(len(proof["consumed"])==4 and len(proof["extension_images"]["rows"])==2,"V769_T01_SCOPE")
            witness.update(T01_python_consumed=proof["consumed"],T01_loaded_paths=proof["loaded"],
                           T01_extension_backing=proof["extension_images"])
        witnesses.append(witness)
        variants.append({"variant_id":row["variant_id"],"status":"RUNNING","executed":True,
                         "driver_main_entry_observed":True,"original28_and54":"NOT_RUN",**row["result"]})
    need(len(variants)==20 and [item["variant_id"] for item in variants]==target["variant_ids"](),
         "V769_FROZEN_ORDER")
    return {
        "CONTROL_FLOW_WITNESS.json":{"variants":witnesses,"infrastructure_failure":None},
        "LOCAL_RESULTS.json":{"scope":target["SELECTOR"],"variant_ids":target["variant_ids"](),
                              "variants":variants,"passed":True,"Driver_SHA256":target["DRIVER_SHA"],
                              "original28_and54":"NOT_RUN","infrastructure_error":False},
    }


def emit_and_read_back(target, payloads):
    out=HERE/"replayed_worker_shape"
    out.mkdir(exist_ok=False)
    budget=Meter()
    store=target["OwnedStore"](out,budget)
    rows={}
    for name,value in payloads.items():
        first=target["PRE_IO"]["calls"]
        digest=store.emit(name,value)
        after=target["PRE_IO"]["calls"]
        cap=target["SUITE_CAPS"][name]
        stream=out/name
        with stream.open("rb",buffering=0) as source:
            info=os.fstat(source.fileno())
            raw=source.read(cap+1)
            end=os.fstat(source.fileno())
        stable=lambda item:(item.st_dev,item.st_ino,item.st_size,item.st_mtime_ns,item.st_nlink)
        need(stable(info)==stable(end) and info.st_nlink==1 and len(raw)==info.st_size and
             len(raw)<=cap and sha256(raw).hexdigest()==digest and target["canonical"](value)==raw,
             "V769_OUTPUT_ORIGINAL_READBACK")
        need(store.records[name]=={"requested":len(raw),"returned":len(raw),"flush":True,"fsync":True,"close":True},
             "V769_ALL_WRITE_STAGES_RETURNED")
        rows[name]={"file":file_ref(stream,raw),"cap":cap,"remaining":cap-len(raw),
                    "work_io_calls":after-first,"readback_requested":cap+1}
    need(budget.payload==sum(row["file"]["bytes"] for row in rows.values()),"V769_OWNER_WRITE_ACCOUNT")
    name="CONTROL_FLOW_WITNESS.json"
    original_cap=target["SUITE_CAPS"][name]
    new=target["OwnedStore"](out,Meter())
    before=target["PRE_IO"]["calls"]
    try:
        target["SUITE_CAPS"][name]=rows[name]["file"]["bytes"]-1
        try:
            new.emit(name,payloads[name])
        except target["AdmissionError"] as error:
            need(str(error)=="COMPLETE_SUITE_OUTPUT_DOES_NOT_FIT","V769_WRONG_CAPACITY_REFUSAL")
        else:
            raise RuntimeError("V769_ONE_SHORT_ACCEPTED")
    finally:
        target["SUITE_CAPS"][name]=original_cap
    need(target["PRE_IO"]["calls"]==before and not new.records and new.budget.payload==0,"V769_PREWRITE_REFUSAL")
    return rows,budget.payload


def actual_host_predicate(source, inner_ceiling, proposed_ceiling):
    tree=ast.parse(source)
    check=[node for node in ast.walk(tree) if isinstance(node,ast.Expr) and isinstance(node.value,ast.Call)
           and any(isinstance(arg,ast.Constant) and arg.value=="JOINT_PAYLOAD_BOUND_UNPROVEN" for arg in node.value.args)]
    need(len(check)==1,"V769_HOST_PREDICATE")
    check_code=compile(ast.Module(body=check,type_ignores=[]),str(CODE/"trusted_h.py"),"exec")
    host_minimum=8

    def run(inner_limit, other_limit, expected):
        outer=[{} for _ in range(8)]
        outer[5]={"approved_limit":{"host_payload_bytes":host_minimum,"joint_payload_bytes":TOTAL}}
        inner={"resources":[{} for _ in range(8)]}
        inner["resources"][5]={"approved_maximum":{"joint_payload_bytes":inner_limit}}
        fault=None
        def require(condition,message):
            if not condition:
                raise ValueError(message)
        try:
            exec(check_code,{"require":require,"rows":outer,"inner":inner,
                             "contributions":[inner_limit,host_minimum,other_limit,0]})
        except ValueError as error:
            fault=str(error)
        need(fault==expected,"V769_HOST_CONTRIBUTION_TEST")
        return {"inner":inner_limit,"host_structural_minimum":host_minimum,
                "modeled_other_cap":other_limit,"sum":inner_limit+host_minimum+other_limit,"refusal":fault}

    return {"saturated_inner":run(inner_ceiling,0,"JOINT_PAYLOAD_BOUND_UNPROVEN"),
            "arithmetic_exact_edge":run(proposed_ceiling,TOTAL-proposed_ceiling-host_minimum,None),
            "one_over":run(proposed_ceiling,TOTAL-proposed_ceiling-host_minimum+1,"JOINT_PAYLOAD_BOUND_UNPROVEN"),
            "scope":"H cumulative inequality only; the minimum structural H bytes are not a sufficient H allowance."}


def main():
    need(Path(sys.executable)==PY and sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site
         and sys.dont_write_bytecode and sys.flags.utf8_mode, "V769_CURRENT_CP312")
    out=HERE/"w_output_and_host_payload.actual.json"
    need(not out.exists() and not (HERE/"replayed_worker_shape").exists(),"V769_ALREADY_MEASURED")
    source=CODE/"targeted_validator.py"
    body=locked(source,"34213dfc3af7d1de0994471d7b75d58fc74470d136e77aa81de9ebdc1e84ee32",94068)
    host=locked(CODE/"trusted_h.py","48419354c12ff233472c642d980bea5ad2b8ca03509fb997b727e3ff04a636f2",63878)
    target={"__name__":"_v769_current_protected_output_definitions","__file__":str(source),
            "json":json,"os":os,"hashlib":hashlib,"Path":Path,"ACTIVE_BUDGET":None,
            "PRE_IO":{"calls":0,"read_bytes":0}}
    exec(compile(body,str(source),"exec",dont_inherit=True),target)
    prior=ROOT/"G2_V760_R56_CURRENT_W_T01_AND_SUITE_V1"
    witness=prior/"outputs/LOCAL_CONTROL_FLOW_WITNESS.jsonl"
    observed=locked(witness,"9ba51e46752b4eb2fc412bdfa557cbbbc9af9878f2cfad69b339a60aa67b0f8d",128147)
    inventory_path=prior/"output_inventory.actual.json"
    inventory_raw=locked(inventory_path,"82f751ec5c39e97aa3daeeff365132828562c82106741cc7203967ba4a1e8523",21910)
    inventory=json.loads(inventory_raw)
    actual_subject=[x for x in inventory["files"] if len(Path(x["relative"]).parts)==2]
    for row in actual_subject:
        need(row["bytes"]<=target["SUBJECT_CAPS"][Path(row["relative"]).name],"V769_SUBJECT_CAP")
    subject_total=sum(row["bytes"] for row in actual_subject)
    payloads=prepare_worker_rows([json.loads(line) for line in observed.splitlines()],target)
    written,selected=emit_and_read_back(target,payloads)
    subjects=20*sum(target["SUBJECT_CAPS"].values())
    suite=sum(target["SUITE_CAPS"].values())
    counted_frame_caps={"L_to_W_bootstrap":4096,"W_stdout_summary":4096,"L_stdout_final_account":4096}
    need(b'len(summary) <= 4096' in body and b'len(wire) <= 4096' in body,"V769_INNER_PIPE_CAP_SHAPE")
    final=CODE/"root_provider.py"
    final_source=locked(final,"5792526326b22311aee418ee1eead5ee07c17737cd5acb62e8a76fe85758e049",67656)
    need(b'len(raw) <= 4096, "FINAL_ACCOUNT_CAP"' in final_source,"V769_L_FINAL_ACCOUNT_CAP")
    old_path=ROOT.parent/"2026-11-17_r52/R52_MINIMAL_RESOURCE_BUDGET.json"
    old=json.loads(locked(old_path,"0ea8abc6e254da206767b78511c0cd008b95cf7569574c27b3407eb21393a897",16384))
    inner=next(row["proposed_maximum"]["joint_payload_bytes"] for row in old["resources"] if row["resource_id"]=="R6")
    partial=subjects+suite+sum(counted_frame_caps.values())
    need(subjects+suite==1294336 and partial==1306624 and inner==TOTAL,"V769_EXACT_SELECTED_ARITHMETIC")
    host_cases=actual_host_predicate(host,inner,partial)
    result={
        "state":"PASS_CURRENT_R56_W_ARTIFACT_WRITER_AND_H_PAYLOAD_BOUNDARY_CONTROLS",
        "runtime":sys.version.split()[0],"witness_basis":file_ref(witness,observed),
        "independent_subject_file_inventory":file_ref(inventory_path,inventory_raw),
        "actual_subject_files":len(actual_subject),"actual_subject_file_bytes":subject_total,
        "replayed_worker_files":written,"replayed_two_file_payload_bytes":selected,
        "one_byte_short_creates":0,"one_byte_short_io_calls":0,
        "inner_selected_caps":{"subject_files":subjects,"suite":suite,"three_application_pipe_writes":counted_frame_caps,
                               "partial_selected_total":partial,"against_global_remaining_before_other_owners":TOTAL-partial},
        "actual_H_payload_predicate":host_cases,"formal_R56_starts":0,"formal_native_starts":0,"protected_writes":0,
        "scope":"Archived normal synthetic W rows replayed through the current physical writer. "
                "The H inequality is evaluated with synthetic limits; full failure diagnostics, all other role writes, "
                "wrapper copying and external storage have no approved whole-run upper bound here."
    }
    with out.open("x",encoding="utf-8",newline="\n") as stream:
        json.dump(result,stream,indent=2)
        stream.write("\n")
    print(result["state"])


if __name__=="__main__":
    main()
