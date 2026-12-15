"""Run the actual staged loader up to the direct-parent refusal without formal dispatch."""

import _winapi
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
import time

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
MANIFEST=HERE/"candidate_source_set.json"
STAGED=HERE/"STAGED"


def require(condition, issue):
    if not condition:
        raise RuntimeError(issue)


def exact(path,size,digest):
    with path.open("rb",buffering=0) as stream:
        raw=stream.read(size+1)
    require(len(raw)==size and sha256(raw).hexdigest()==digest,"V771_PIN:"+path.name)
    return raw


def baseline():
    path=ROOT/"G2_V770_R56_AUTHENTICATED_DIRECT_PARENT_V1/check_direct_parent.py"
    raw=exact(path,7886,"a4c7de3ce03360944bfd9f3ca57357fbd637cd9d9f6c6298ee19f22c3501dc18")
    old=b"PASS_R56_SAME_ORIGINAL_DIRECT_PARENT_GUARD"
    require(raw.count(old)==2,"V771_REUSE_TERMINAL_MARKER")
    scope={"__name__":"_v771_unchanged_ordinary_parent_fixture","__file__":str(path)}
    exec(compile(raw.replace(old,b"PASS_V771_BOUND_LOADER_DIRECT_PARENT_REFUSAL"),str(path),"exec"),scope)
    scope["HERE"],scope["__file__"]=HERE,str(Path(__file__).resolve())
    return scope


def child(parent, fixture):
    need=fixture["need"]
    need(Path(sys.executable)==fixture["PYTHON"] and sys.version_info[:2]==(3,12) and sys.flags.isolated
         and sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode, "V771_EXACT_CP312")
    need(sys.stdin.buffer.read(1)==b"X" and sys.stdin.buffer.read(1)==b"", "V771_ORIGINAL_STDIN")
    manifest=json.loads(exact(MANIFEST,11000,"e1f608ec3c0d384557ca8651c1de3adc17477f2c3fcb07789e33b6d04f560203"))
    need(not manifest["formal_loader_enabled"] and manifest["formal_R56_starts"]==0 and
         len(manifest["files"])==22, "V771_STAGED_SCOPE")
    selected={Path(row["path"]).name:row for row in manifest["files"]}
    loader_ref=selected["direct_loader.py"]
    path=Path(loader_ref["path"])
    need(path.parent==STAGED and path.name=="direct_loader.py", "V771_LOADER_SOURCE_PATH")
    code=exact(path,loader_ref["bytes"],loader_ref["sha256"])
    loader={"__file__":str(path),"__name__":"_v771_exact_loader_definitions"}
    exec(compile(code,str(path),"exec",dont_inherit=True),loader)
    need(not loader["_QUALIFIED_LOADER_READY"] and
         loader["_ROOT"]==r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V771", "V771_CLOSED_FORMAL_GATE")
    loader["_ROOT"]=str(STAGED)
    original_read=loader["_read_open"]
    read_success,grant_cost,data_calls,source_calls=[],[],[],[]

    def recorded_read(key,charge):
        fd,raw,name=original_read(key,charge)
        item=selected[Path(name).name]
        need(Path(name)==Path(item["path"]) and sha256(raw).hexdigest()==item["sha256"] and
             len(raw)==item["bytes"],"V771_PHYSICAL_STAGED_SOURCE")
        read_success.append({"key":key,"path":name,"requested":len(raw)+1,"sha256":item["sha256"]})
        return fd,raw,name

    def reserve(name,width):
        grant_cost.append((name,width))
        return name!="GetFileType"

    def forbidden_pipe(*args):
        data_calls.append(1)
        raise RuntimeError("V771_FORBIDDEN_BODY_READ")

    def forbidden_source(*args):
        source_calls.append(1)
        raise RuntimeError("V771_FORBIDDEN_SOURCE_REQUEST")

    loader["_read_open"]=recorded_read
    self_birth=fixture["helpers"]()["native_stamp"](_winapi.GetCurrentProcess())
    need(os.getppid()==parent["pid"] and self_birth["pid"]!=parent["pid"],"V771_ACTUAL_PARENT")
    wrong={"pid":self_birth["pid"],"created":self_birth["created"]}
    issuer={"pid":2 if self_birth["pid"]!=2 else 3,"created":"1"}
    window={"attempt":"a"*64,"offer_reader":11,"grant_reader":12}
    adapter={
        "expected_window":window,
        "reader_arguments":{"read_pipe":forbidden_pipe,"reserve":reserve,"parent_original":13,"issuer_original":14,
                            "parent_birth":wrong,"issuer_birth":issuer,"maximum_polls":512,
                            "deadline":time.monotonic()+5},
        "serial_routes":{name:forbidden_source for name in
                         ("observe_originals","reserve_serial_window","acquire_source","release_source")},
        "descendant_control":None,
    }
    try:
        loader["prepare"]("W",role_arguments=["--r56-shared-edge",window["attempt"],"11","12"],
                          authenticated_edge=adapter)
    except ValueError as error:
        need(str(error)=="R56_GRANT_DIRECT_PARENT_REQUIRED","V771_UNEXPECTED_GUARD:"+str(error))
    else:
        raise RuntimeError("V771_WRONG_PARENT_ACCEPTED")
    expected=selected["dual_origin_grant.py"]
    seen=next(item for item in read_success if item["key"]=="dual_origin_grant")
    need(seen["sha256"]==expected["sha256"] and seen["requested"]==8358 and
         Path(sys.modules["dual_origin_grant"].__file__)==Path(expected["path"]), "V771_GUARD_SOURCE_BOUND")
    need(not data_calls and not source_calls and not any(name=="GetFileType" for name,width in grant_cost) and
         ("grant.NtQueryInformationProcess_direct_parent",52) in grant_cost, "V771_EARLY_BOUND_REFUSAL")
    need(not any(item["key"] in ("ROOT","H","L") for item in read_success),"V771_ROLE_BODY_NOT_READ")
    result={"state":"PASS_V771_BOUND_LOADER_DIRECT_PARENT_REFUSAL","loader":loader_ref,
            "guard_loaded_from":seen,"actual_parent":parent,"child":self_birth,
            "source_reads_before_refusal":read_success,
            "source_prefix_requested_before_refusal":sum(item["requested"] for item in read_success),
            "grant_selected_requests":grant_cost,"first_refusal":"R56_GRANT_DIRECT_PARENT_REQUIRED",
            "grant_body_requests":len(data_calls),"live_source_requests":len(source_calls),
            "formal_R56_starts":0,"protected_writes":0,"runtime":sys.version.split()[0]}
    fixture["save"](HERE/"bound_direct_parent.controls.actual.json",result)
    print(result["state"])


if __name__=="__main__":
    fixture=baseline()
    if len(sys.argv)==3 and sys.argv[1]=="--child":
        child(json.loads(sys.argv[2]),fixture)
    else:
        require(len(sys.argv)==1,"V771_FIXTURE_ARGS")
        fixture["parent_fixture"]()
