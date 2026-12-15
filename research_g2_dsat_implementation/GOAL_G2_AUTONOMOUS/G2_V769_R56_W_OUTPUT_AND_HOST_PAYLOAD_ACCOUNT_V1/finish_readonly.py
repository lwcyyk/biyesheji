"""Finish the capacity join using the two existing scratch outputs, without emitting again."""

from hashlib import sha256
import hashlib
import json
import os
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent


def main():
    fixture=HERE/"check_output_account.py"
    original=fixture.read_bytes()
    assert sha256(original).hexdigest()=="8e9c3c0859efb7b0a0945cdfb949dfb5abad4f6f9e4ad46c69c13eea3fa67e25"
    model={"__name__":"_v769_existing_fixture","__file__":str(fixture)}
    exec(compile(original,str(fixture),"exec",dont_inherit=True),model)
    locked,need,ref=(model[k] for k in ("locked","need","file_ref"))
    need(Path(sys.executable)==model["PY"] and sys.version_info[:2]==(3,12),"V769_READONLY_RUNTIME")
    result=HERE/"w_output_and_host_payload.actual.json"
    need(not result.exists(),"V769_FINAL_ACCOUNT_ALREADY_WRITTEN")
    code=model["CODE"]
    validator=code/"targeted_validator.py"
    body=locked(validator,"34213dfc3af7d1de0994471d7b75d58fc74470d136e77aa81de9ebdc1e84ee32",94068)
    h=locked(code/"trusted_h.py","48419354c12ff233472c642d980bea5ad2b8ca03509fb997b727e3ff04a636f2",63878)
    target={"__name__":"_v769_current_protected_output_definitions","__file__":str(validator),
            "json":json,"hashlib":hashlib,"os":os,"Path":Path,"ACTIVE_BUDGET":None,
            "PRE_IO":{"calls":0,"read_bytes":0}}
    exec(compile(body,str(validator),"exec",dont_inherit=True),target)
    ancestor=ROOT/"G2_V760_R56_CURRENT_W_T01_AND_SUITE_V1"
    old_rows=ancestor/"outputs/LOCAL_CONTROL_FLOW_WITNESS.jsonl"
    observed=locked(old_rows,"9ba51e46752b4eb2fc412bdfa557cbbbc9af9878f2cfad69b339a60aa67b0f8d",128147)
    inventory_path=ancestor/"output_inventory.actual.json"
    inventory_raw=locked(inventory_path,"82f751ec5c39e97aa3daeeff365132828562c82106741cc7203967ba4a1e8523",21910)
    actual_subject=[row for row in json.loads(inventory_raw)["files"] if len(Path(row["relative"]).parts)==2]
    need(all(row["bytes"]<=target["SUBJECT_CAPS"][Path(row["relative"]).name] for row in actual_subject),
         "V769_EXISTING_SUBJECT_OUTPUT_CAP")
    payloads=model["prepare_worker_rows"]([json.loads(line) for line in observed.splitlines()],target)
    outputs=HERE/"replayed_worker_shape"
    verified={}
    for name,value in payloads.items():
        expected=target["canonical"](value)
        path=outputs/name
        cap=target["SUITE_CAPS"][name]
        with path.open("rb",buffering=0) as source:
            first=os.fstat(source.fileno())
            raw=source.read(cap+1)
            last=os.fstat(source.fileno())
        original_key=lambda row:(row.st_dev,row.st_ino,row.st_size,row.st_mtime_ns,row.st_nlink)
        need(original_key(first)==original_key(last) and first.st_nlink==1 and raw==expected and len(raw)<=cap,
             "V769_EXISTING_OUTPUT_EXACT_BYTES")
        verified[name]={"file":ref(path,raw),"cap":cap,"remaining":cap-len(raw),"readback_requested":cap+1}

    name="CONTROL_FLOW_WITNESS.json"
    cap=target["SUITE_CAPS"][name]
    meter=model["Meter"]()
    store=target["OwnedStore"](outputs,meter)
    try:
        target["SUITE_CAPS"][name]=verified[name]["file"]["bytes"]-1
        try:
            store.emit(name,payloads[name])
        except target["AdmissionError"] as error:
            need(str(error)=="COMPLETE_SUITE_OUTPUT_DOES_NOT_FIT","V769_UNEXPECTED_BOUNDARY")
        else:
            raise RuntimeError("V769_SHORT_CAP_ACCEPTED")
    finally:
        target["SUITE_CAPS"][name]=cap
    need(not store.records and meter.payload==target["PRE_IO"]["calls"]==0,"V769_NO_REPEAT_WRITES")

    lock_path=ROOT.parent/"2026-11-17_r52/SOURCE_LOCK.json"
    lock=locked(lock_path,"8c228d4c0d83b55a2e99241323b49c35818d3cc173508e32eb6f8b7852e47601",65536)
    budget_ref=next(row for row in json.loads(lock)["delivery_files"]
                    if Path(row["path"]).name=="R52_MINIMAL_RESOURCE_BUDGET.json")
    proposed=json.loads(locked(Path(budget_ref["path"]),budget_ref["sha256"],budget_ref["bytes"]))
    ceiling=next(row["proposed_maximum"]["joint_payload_bytes"] for row in proposed["resources"] if row["resource_id"]=="R6")
    file_caps=20*sum(target["SUBJECT_CAPS"].values())+sum(target["SUITE_CAPS"].values())
    pipe=3*4096
    selected=file_caps+pipe
    root=locked(code/"root_provider.py","5792526326b22311aee418ee1eead5ee07c17737cd5acb62e8a76fe85758e049",67656)
    need(file_caps==1294336 and selected==1306624 and b'len(summary) <= 4096' in body and
         b'len(wire) <= 4096' in body and b'len(raw) <= 4096, "FINAL_ACCOUNT_CAP"' in root,
         "V769_SELECTED_CAP_TERMS")
    data={"state":"PASS_W_OUTPUT_READBACK_AND_H_CAPACITY_CONTROLS",
          "runtime":sys.version.split()[0],"observed_normal_basis":ref(old_rows,observed),
          "independent_subject_inventory":ref(inventory_path,inventory_raw),"historic_locked_budget":budget_ref,
          "actual_subject_files":len(actual_subject),"actual_subject_bytes":sum(row["bytes"] for row in actual_subject),
          "previous_writer_stop":{"exit_code":1,"issue":"V769_PIN:R52_MINIMAL_RESOURCE_BUDGET.json",
             "cause":"Fixture constant transcribed the budget digest incorrectly.",
             "state":"TWO_FILES_WRITTEN_AND_CHECKED_BEFORE_LATER_BUDGET_PIN_REFUSAL"},
          "verified_existing_worker_format_outputs":verified,
          "read_only_join_writer_calls":target["PRE_IO"]["calls"],"one_byte_short_payload":meter.payload,
          "selected_inner_caps":{"file_caps":file_caps,"three_guarded_pipe_writes":pipe,"subtotal":selected,
                                 "nominal_remaining_before_H_ROOT_and_pipe":ceiling-selected},
          "actual_H_payload_predicate":model["actual_host_predicate"](h,ceiling,selected),
          "formal_R56_starts":0,"formal_native_starts":0,"protected_writes":0,
          "scope":"Normal W artifact format replay and subsequent read-only verification; H only its exact joint-cap predicate with modeled values."}
    with result.open("x",encoding="utf-8",newline="\n") as out:
        json.dump(data,out,indent=2)
        out.write("\n")
    print(data["state"])


if __name__=="__main__":
    main()
