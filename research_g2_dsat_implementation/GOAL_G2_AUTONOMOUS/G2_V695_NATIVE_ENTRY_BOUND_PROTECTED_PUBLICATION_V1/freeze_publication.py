"""Freeze protected copies of the coherent Native build and its authority modules."""

from hashlib import sha256
import json
from pathlib import Path


HERE=Path(__file__).resolve().parent
BASE=HERE.parent
V655=BASE/"G2_V655_NATIVE_V654_PROTECTED_PUBLICATION_V1"
V688=BASE/"G2_V688_NATIVE_WITNESS_SAME_BUILD_V1"
V690=BASE/"G2_V690_NATIVE_JOB_FREE_TWO_REGISTRATIONS_PREFLIGHT_V1"
ROOT=Path(r"D:\G2-CC02-FormalHostCode-V1")
EXIT=ROOT/"g2_native_publication_v695.exit.json"
ROLES=("S","ROOT","Entry","issuer")
AUX={
    "AuthorityRegistration": (
        "G2_V693_NATIVE_ENTRY_ORIGINAL_AUTHORITY_JOIN_V1/authority_witness_registration_v693.py",
        "e7d09bd10717a938eb33b42e4d728328e8d300702c94fd658ddd2bf84f90fb3f","authority_witness_registration_v693.py"),
    "CommitWitness": (
        "G2_V681_NATIVE_INDEPENDENT_COMMIT_WITNESS_V1/independent_commit_observation.py",
        "aad9ad2f544b1e73b164eebe6affcf84231acc88c0199bf2238081fa9b94edf1","independent_commit_observation_v681.py"),
    "AuthorityReferenceChannel": (
        "G2_V645_NATIVE_AUTHORITY_REFERENCE_CHANNEL_V1/authority_reference_channel.py",
        "287b4cd319582076d7b7ec1bc166f31362602334b9a1f0698748d7912c317ebe","authority_reference_channel_v645.py"),
    "AuthorityReferenceServer": (
        "G2_V647_NATIVE_AUTHORITY_REFERENCE_SERVER_V1/authority_reference_server.py",
        "9b5ef02e88d92c6109369405d3a9719fe510f15c509603826134a8740fa3eb6e","authority_reference_server_v647.py"),
    "ObserverAuthorityEndpoint": (
        "G2_V670_NATIVE_OBSERVER_AUTHORITY_CONNECT_V1/fresh_authority_endpoint.py",
        "ad393606a9afb9b5dd5123005b73ec21ce91f32b05ae38694fc532f038578add","fresh_authority_endpoint_v670.py"),
}


def require(ok,reason):
    if not ok:
        raise ValueError(reason)


def ref(path,body):
    return {"path":str(path),"bytes":len(body),"sha256":sha256(body).hexdigest()}


def exact(path,digest,n=None):
    body=path.read_bytes()
    require((n is None or len(body)==n) and sha256(body).hexdigest()==digest,"PINNED_SOURCE:"+path.name)
    return body


def recorded(row):
    return exact(Path(row["path"]),row["sha256"],row["bytes"])


def edit(text,before,after,count=1):
    require(text.count(before)==count,"PINNED_PUBLICATION_VARIANT:"+before.splitlines()[0][:84])
    return text.replace(before,after)


def wire(value):
    return (json.dumps(value,ensure_ascii=False,indent=2)+"\n").encode()


def put(path,body):
    with path.open("xb") as out:
        assert out.write(body)==len(body)


def main():
    old_path=V655/"package.frozen.json"
    old_raw=exact(old_path,"0d4f6041893da7cf63d12d12517eb3b5f3e6ca6632962ab281270f14d4f54253")
    old=json.loads(old_raw)
    require(old["formal_native_starts"]==0 and not old["formal_dispatch_allowed"],"OLD_PREPARATION_SCOPE")
    build_path=V688/"build_chain.actual.json"
    build_raw=exact(build_path,"c4e7c26189e72a5194b293efb9d6d67b88a05d1b6f1133a3bd964cc2faa3b036")
    build=json.loads(build_raw)
    require(build["state"]=="FOUR_NATIVE_ROLES_AND_OBSERVER_PAIR_REBOUND"
            and build["formal_native_starts"]==0 and build["protected_publications"]==0
            and not build["qualified_for_dispatch"],"COHERENT_BUILD_SCOPE")
    console=json.loads((V690/"package.frozen.json").read_bytes())["console"]
    require(console=={"pid":31048,"created":"134410971836257375"},"VERIFIED_CONSOLE_BINDING")
    values={role:build["builds"][role]["binary"] for role in ROLES}
    values["Observer"]=build["observer"]
    values["PositiveDriver"]=build["positive_driver"]
    updated_path=BASE/'G2_V693_NATIVE_ENTRY_ORIGINAL_AUTHORITY_JOIN_V1/candidate_build.actual.json'
    updated_raw=exact(updated_path,'7e62d9db24fb66ef1f889c82c43a49d28c8378ad5ecaf9903627f3aa2db81cbb')
    control_path=BASE/'G2_V694_NATIVE_ENTRY_ORIGINAL_ACTUAL_CONTROL_V1/probe.actual.json'
    control_raw=exact(control_path,'ef9810806aed454a0d060a9571a37f6627b8afaaed7ebd726f2324b788d8c87a')
    entry_update=json.loads(updated_raw)
    require(json.loads(control_raw)["state"]=="ISSUER_AND_ENTRY_ORIGINALS_ACKNOWLEDGED_AND_WITNESS_OBSERVED","ENTRY_ACTUAL_COMPONENT_CONTROL")
    require(not (BASE/"G2_V691_NATIVE_WITNESS_PROTECTED_PUBLICATION_V1"/"publisher.outer.intent.json").exists(),"V691_PRIOR_ATTEMPT_REQUIRES_READBACK_FIRST")
    values["PositiveManager"]=next(row for row in entry_update["outputs"]
                                 if Path(row["path"]).name=="management_host.positive_candidate_v693.py")
    leaves={role:Path(row["path"]).name for role,row in values.items()}
    for role,row in values.items():
        require(("v693" if role=="PositiveManager" else "v688") in leaves[role],"NEW_CANDIDATE_LEAF")
        recorded(row)
    for role,(relative,digest,leaf) in AUX.items():
        path=BASE/relative
        values[role]=ref(path,exact(path,digest))
        leaves[role]=leaf
    require(len(values)==len(set(leaves.values()))==12,"PROTECTED_FILE_SET")
    require(not any((ROOT/name).exists() for name in leaves.values()) and not EXIT.exists(),"TARGET_ALREADY_PRESENT")
    total=sum(row["bytes"] for row in values.values())
    journal_rows_upper=3*len(values)+3
    inner_write_upper=total+4096*journal_rows_upper+2*16384
    require(inner_write_upper<=2*1024**2,"V695_PUBLICATION_WRITE_CAP")
    rows=[{"role":role,"frozen_source":row,"protected_target":str(ROOT/leaves[role]),
           "desired_disposition":"CREATE_NEW_ONLY"} for role,row in values.items()]
    inputs_path=HERE/"inputs.json"
    inputs_raw=wire({"schema":"g2-v695-current-twelve-publication/1","entries":rows,"body_bytes":total,
                     "formal_native_starts":0,"automatic_retries":0,"create_new_per_leaf":1})
    inputs=ref(inputs_path,inputs_raw)
    publisher_path=HERE/"publish_frozen.py"
    previous=recorded(old["publisher"]).decode().replace("\r\n","\n")
    line=next(line for line in previous.splitlines() if line.startswith("LEAVES="))
    publisher=edit(previous,line,f"LEAVES={leaves!r}")
    publisher=edit(publisher,old["inputs"]["sha256"],inputs["sha256"])
    publisher=edit(publisher,"INPUT_SIZE="+str(old["inputs"]["bytes"]),"INPUT_SIZE="+str(inputs["bytes"]))
    publisher=edit(publisher,Path(old["protected_exit_witness"]).name,EXIT.name)
    publisher=edit(publisher,'    return module\n\ndef rows(pub):',
                   '    module.HOST_PID=31048\n    module.HOST_BORN=134410971836257375\n'
                   '    return module\n\ndef rows(pub):')
    publisher=edit(publisher,"value['parent_pid']==30756 and str(value['parent_created'])=='134406621264898708'",
                   "value['parent_pid']==31048 and str(value['parent_created'])=='134410971836257375'")
    publisher=(publisher.replace("V655_","V695_").replace("g2-v655-","g2-v695-")
               .replace("current-seven","current-twelve").replace("CURRENT_SEVEN_ONLY","CURRENT_TWELVE_ONLY")
               .replace("of the seven current","of the twelve current"))
    publisher_raw=publisher.encode()
    compile(publisher_raw,str(publisher_path),"exec")
    pub=ref(publisher_path,publisher_raw)
    wrapper_path=HERE/"publish_from_existing_console.ps1"
    wrapper=recorded(old["wrapper"]).decode().replace("\r\n","\n")
    require(str(V655) in wrapper,"PREVIOUS_WRAPPER_ROOT_MISMATCH")
    wrapper=edit(wrapper,str(V655),str(HERE))
    wrapper=edit(wrapper,Path(old["protected_exit_witness"]).name,EXIT.name)
    wrapper=edit(wrapper,"$PID -ne 30756","$PID -ne 31048")
    wrapper=edit(wrapper,"134406621264898708","134410971836257375",2)
    wrapper=edit(wrapper,old["publisher"]["sha256"],pub["sha256"],3)
    wrapper=edit(wrapper,old["inputs"]["sha256"],inputs["sha256"],2)
    wrapper=edit(wrapper,f'f.read({old["publisher"]["bytes"]+1})',f'f.read({pub["bytes"]+1})')
    wrapper=edit(wrapper,f'len(b)=={old["publisher"]["bytes"]}',f'len(b)=={pub["bytes"]}')
    wrapper=(wrapper.replace("V655_","V695_").replace("g2-v655-","g2-v695-")
             .replace("G2V655Publication","G2V695Publication").replace("CURRENT_SEVEN_ONLY","CURRENT_TWELVE_ONLY"))
    wrapper_raw=wrapper.encode()
    wrapper_ref=ref(wrapper_path,wrapper_raw)
    fence=chr(96)*3
    text=recorded(old["site_command"]).decode().split(fence+"powershell\n",1)[1].split("\n"+fence,1)[0]
    text=edit(text,old["wrapper"]["path"],str(wrapper_path))
    text=edit(text,old["wrapper"]["sha256"],wrapper_ref["sha256"],2)
    text=edit(text,f'new({old["wrapper"]["bytes"]})',f'new({wrapper_ref["bytes"]})')
    command=text.replace("V655_","V695_")
    command_path=HERE/"SITE_COMMAND.md"
    command_body=("# V695 十二件保护发布\n\nPID 31048 的原管理员 Windows PowerShell 中执行整行一次。"
                  "此命令只复制冻结原字节及保全独立退出回证。\n\n"+fence+"powershell\n"
                  +command+"\n"+fence+"\n").encode()
    interop=HERE/"PublicationInterop.dll"
    interop_data=recorded(old["interop"])
    package=dict(schema="g2-v695-protected-publication-package/1",state="FROZEN_PREPARATION_ONLY",
        previous_publication=ref(old_path,old_raw),current_build=ref(build_path,build_raw),
        entry_original_update=ref(updated_path,updated_raw),entry_original_control=ref(control_path,control_raw),
        console=console,inputs=inputs,publisher=pub,wrapper=wrapper_ref,
        interop=ref(interop,interop_data),site_command=ref(command_path,command_body),
        protected_exit_witness=str(EXIT),protected_code_files=12,protected_creates_max=13,
        publisher_file_creates_max=14,publisher_body_write_bytes=total,
        inner_write_upper_bytes=inner_write_upper,journal_rows_upper=journal_rows_upper,
        readback_cli=["--independent-readback",wrapper_ref["sha256"]],automatic_retries=0,
        publisher_starts_actual=0,verification_role_starts=0,formal_native_starts=0,
        formal_native_remaining=1,formal_dispatch_allowed=False)
    outputs={inputs_path:inputs_raw,publisher_path:publisher_raw,wrapper_path:wrapper_raw,
             command_path:command_body,interop:interop_data,HERE/"package.frozen.json":wire(package)}
    require(not any(path.exists() for path in outputs),"FROZEN_OUTPUT_SLOT_USED")
    for path,raw in outputs.items():
        put(path,raw)
    print(json.dumps({"state":package["state"],"files":len(values),"body":total,"upper":inner_write_upper},ensure_ascii=False))


if __name__=="__main__":
    main()
