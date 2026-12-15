"""Check the native parent query and image set in a fresh ordinary CP312 child."""

from hashlib import sha256
import importlib.util
import json
import os
from pathlib import Path
import sys
import time

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent


def need(condition, issue):
    if not condition:
        raise RuntimeError(issue)


def exact(path,size,digest):
    with path.open("rb",buffering=0) as source:
        raw=source.read(size+1)
    need(len(raw)==size and sha256(raw).hexdigest()==digest,"V775_INPUT_PIN:"+path.name)
    return raw


def definitions(path,size,digest):
    raw=exact(path,size,digest)
    ns={"__name__":"_v775_verified_definitions","__file__":str(path)}
    exec(compile(raw,str(path),"exec",dont_inherit=True),ns)
    return ns


def prior_fixture():
    path=ROOT/"G2_V770_R56_AUTHENTICATED_DIRECT_PARENT_V1/check_direct_parent.py"
    raw=exact(path,7886,"a4c7de3ce03360944bfd9f3ca57357fbd637cd9d9f6c6298ee19f22c3501dc18")
    marker=b"PASS_R56_SAME_ORIGINAL_DIRECT_PARENT_GUARD"
    need(raw.count(marker)==2,"V775_BASE_FIXTURE_TERMINAL_MARKER")
    ns={"__name__":"_v775_existing_original_controller","__file__":str(path)}
    exec(compile(raw.replace(marker,b"PASS_V775_FIXED_ABI_PARENT_AND_IMAGE_SET"),str(path),"exec"),ns)
    ns["HERE"],ns["__file__"]=HERE,str(Path(__file__).resolve())
    return ns


def normalize_abi(images, path):
    key=os.path.normcase(os.path.normpath(str(path)))
    need(images.count(key)==1,"V775_EXACT_ABI_IN_CENSUS")
    return sorted("<g2-platform-abi>" if image==key else image for image in images)


def child(parent, kit):
    need(Path(sys.executable)==kit["PYTHON"] and sys.version_info[:2]==(3,12) and sys.flags.isolated
         and sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode,"V775_EXACT_RUNTIME")
    need(sys.stdin.buffer.read(1)==b"X" and sys.stdin.buffer.read(1)==b"","V775_CREATION_BARRIER")
    observed=ROOT/"G2_V774_R56_SAME_W_AUTHENTICATED_ISSUER_JOIN_V1"
    old=json.loads(exact(observed/"parent_import_image_delta.actual.json",5114,
                          "d5787e4a8e417b620996c8fae4be4bab2d9e1afdc641e39b759a195c837016c1"))
    diagnostic=observed/"check_parent_import_image_delta.py"
    pin=json.loads((ROOT/"G2_V774_R56_AUTHENTICATED_IMAGE_GATE_AND_IMPORT_DELTA_ACTUAL_V1.json").read_bytes())
    anchor=pin["standalone_image_diagnostic_source"]
    need(Path(anchor["path"])==diagnostic,"V775_EXACT_DIAGNOSTIC_PATH")
    census=definitions(diagnostic,anchor["bytes"],anchor["sha256"])["census"]
    binary=HERE/"build/g2_platform_abi.cp312-win_amd64.pyd"
    exact(binary,34816,"6958505a12a4ed288a32a346cf2ae9a437c72d8d1a1a69728e55e09e6da62079")
    spec=importlib.util.spec_from_file_location("g2_platform_abi",binary)
    backend=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(backend)
    need(len(backend.API_NAMES)==56 and backend.API_NAMES[45]=="NtQueryObjectBasic56"
         and backend.API_NAMES[53:]==("GetNamedPipeServerProcessId","GetNamedPipeClientProcessId",
                                    "GetCurrentParentProcessId"),"V775_FIXED_SLOT")
    self_handle,before=census(backend)
    original_abi=ROOT/"G2_V771_R56_DIRECT_PARENT_SUCCESSOR_BUILD_V1/STAGED/g2_platform_abi.cp312-win_amd64.pyd"
    need(normalize_abi(before,binary)==normalize_abi(old["baseline_images"],original_abi),
         "V775_OLD_IMAGE_SET_EXACT_WITH_ABI_PATH_REBIND")
    reader_type=definitions(HERE/"dual_origin_grant.py",7415,
                            "f15ba89a113ef928f8c4fbc4478b7b8b6ec05cb872297f77f43cadc64365b82a")["GrantReader"]
    _,after_definitions=census(backend)
    need(before==after_definitions,"V775_NO_NEW_IMAGE_FROM_READER_DEFINITIONS")
    frame=backend.Frame()
    try:
        backend.invoke(frame,55,(self_handle,))
    except ValueError:
        need(frame.snapshot()["stage"]==0,"V775_ARITY_REJECTED_BEFORE_DISPATCH")
    else:
        raise RuntimeError("V775_SLOT_WITH_HANDLE_ACCEPTED")
    frame=backend.Frame()
    backend.invoke(frame,55,())
    fact=frame.snapshot()
    need(fact["stage"]==2 and fact["opcode"]==55 and fact["return_kind"]==3
         and fact["raw_return"]==parent["pid"]==os.getppid() and fact["raw_transferred"]==48,
         "V775_EXACT_ACTUAL_PARENT_QUERY")
    frame.ack()

    controls={}
    for label,pid,deny,issue,endpoint_count in (
        ("matched",parent["pid"],False,"V775_NEXT_ENDPOINT_TEST_BOUNDARY",1),
        ("mismatched",os.getpid(),False,"R56_GRANT_DIRECT_PARENT_REQUIRED",0),
        ("query_budget_refused",parent["pid"],True,"R56_GRANT_READ_ADMISSION",0),
    ):
        charges,endpoints=[],[]
        def reserve(name,width):
            charges.append([name,width])
            return not (deny and name=="GetCurrentParentProcessId")
        def no_read(*args):
            raise RuntimeError("V775_GRANT_BODY_READ_FORBIDDEN")
        def endpoint(*args):
            endpoints.append(1)
            raise ValueError("V775_NEXT_ENDPOINT_TEST_BOUNDARY")
        reader=reader_type(backend,no_read,reserve,offer_reader=11,grant_reader=12,parent_original=13,
                           issuer_original=14,parent_birth={"pid":pid,"created":parent["created"]},
                           issuer_birth={"pid":2 if pid!=2 else 3,"created":"1"},role="W",
                           attempt="f"*64,maximum_polls=512,deadline=time.monotonic()+3)
        reader.verify_endpoint=endpoint
        try:
            reader.resolve()
        except ValueError as error:
            need(str(error)==issue,"V775_PARENT_REFUSAL:"+str(error))
        else:
            raise RuntimeError("V775_NO_GRANT_SHOULD_COMPLETE")
        query_terms=[row for row in charges if row[0]=="GetCurrentParentProcessId"]
        need(query_terms==[["GetCurrentParentProcessId",52]] and len(endpoints)==endpoint_count
             and reader.data_requested==0 and reader.state=="UNKNOWN_NO_RETRY","V775_BEFORE_GRANT_EFFECTS")
        controls[label]={"issue":issue,"endpoints_reached":len(endpoints),"body_requests":reader.data_requested,
                         "declared_query_charge":query_terms[0],"budget_refused_before_query":deny}
    _,final=census(backend)
    need(final==before and len(final)==17 and "ctypes" not in sys.modules,"V775_NO_NEW_IMAGE_FROM_PARENT_QUERY")
    result={"state":"PASS_V775_FIXED_ABI_PARENT_AND_IMAGE_SET","runtime":sys.version.split()[0],"parent":parent,
            "baseline_from_V774":normalize_abi(old["baseline_images"],original_abi),
            "before":before,"after_reader":after_definitions,"after_query":final,"slot_names":list(backend.API_NAMES),
            "opcode":55,"returned_pid":fact["raw_return"],"transferred_struct_bytes":fact["raw_transferred"],
            "wrong_arity_rejected_before_dispatch":True,"controls":controls,"actual_grant_body_reads":0,
            "formal_R56_starts":0,"protected_writes":0,
            "scope":"Ordinary real CP312 process with current-process query; authenticated endpoints and workload are outside this control."}
    kit["save"](HERE/"fixed_parent.controls.actual.json",result)
    print(result["state"])


if __name__=="__main__":
    fixture=prior_fixture()
    if len(sys.argv)==3 and sys.argv[1]=="--child":
        child(json.loads(sys.argv[2]),fixture)
    else:
        need(len(sys.argv)==1,"V775_FIXTURE_ARGS")
        fixture["parent_fixture"]()
