"""Join fixed ordinary readbacks into current source inputs; no formal dispatch."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
PY=Path(r"C:\Program Files\Python314\python.exe")
PINS={
    "native":("G2_V766_CURRENT_SIX_SUCCESSOR_PUBLICATION_V1","5e4f7e0b9d6da9b294417a4f44bf5e38e87500bbb370ce39dfa7ea0312cffbd2"),
    "r56":("G2_V777_R56_V776_PROTECTED_PUBLICATION_HANDOFF_V1","5fb10d584e4fde75ed1191788f3fe8ce5d5d7b167308cbd6a42b3e9cd26db3de"),
}
ROLE_NATIVE={"ManagerActivationReceiver","ReadyStartupJoin","AuthorityReferenceServer","Observer","PositiveManager","R47Supervisor"}


def require(value,issue):
    if not value:
        raise ValueError(issue)


def digest(raw):
    return sha256(raw).hexdigest()


def data(path,cap=262144,pin=None):
    with path.open("rb",buffering=0) as source:
        raw=source.read(cap+1)
    require(len(raw)<=cap and (pin is None or digest(raw)==pin),"V778_BOUND_FILE:"+path.name)
    return raw


def doc(path,cap=262144,pin=None):
    return json.loads(data(path,cap,pin))


def ref(path,raw=None):
    if raw is None:
        raw=data(path)
    return {"path":str(path),"bytes":len(raw),"sha256":digest(raw)}


def receipt(path,cap):
    raw=data(path,cap)
    return json.loads(raw),ref(path,raw)


def fixed(row):
    path=Path(row["path"])
    raw=data(path,row["bytes"],row["sha256"])
    require(len(raw)==row["bytes"],"V778_EXACT_LENGTH:"+path.name)
    return raw


def record(path,body):
    with path.open("xb") as target:
        raw=(json.dumps(body,ensure_ascii=False,indent=2)+"\n").encode("utf-8")
        require(target.write(raw)==len(raw),"V778_REPORT_SHORT")


def package(branch):
    folder,pin=PINS[branch]
    home=ROOT/folder
    return home,doc(home/"package.frozen.json",16384,pin)


def readiness(branch,home,pinned):
    output=home/"publication.actual.json"
    marker=home/("publisher.outer.intent.json" if branch=="native" else "launch.slot.json")
    end=Path(pinned["protected_exit_witness"]) if branch=="native" else home/"launch.actual.json"
    readback=home/"independent_readback.actual.json"
    if output.is_file() and end.is_file():
        return "INDEPENDENT_READBACK_PRESENT" if readback.is_file() else "TERMINAL_READY_FOR_ORDINARY_READBACK"
    if any(path.exists() for path in (marker,end,output,readback,home/"publication.journal.jsonl",home/"launch.pending.json")):
        return "ACTIVITY_WITHOUT_COMPLETE_ORIGINAL_TERMINAL_EVIDENCE"
    return "AWAITING_SITE_PUBLICATION"


READER = ("import sys;from _sha2 import sha256;p,n,h=sys.argv[1:4];raw=sys.stdin.buffer.read(int(n)+1);"
          "assert len(raw)==int(n) and sha256(raw).hexdigest()==h;"
          "sys.argv=[p,*sys.argv[4:]];exec(compile(raw,p,'exec'),{'__name__':'__main__','__file__':p})")


def collect_once(branch,home,pinned):
    state=readiness(branch,home,pinned)
    if state!="TERMINAL_READY_FOR_ORDINARY_READBACK":
        return state
    attempt=HERE/(branch+".ordinary_readback.intent.json")
    result=HERE/(branch+".ordinary_readback.terminal.json")
    if attempt.exists() or result.exists():
        return "ORDINARY_READBACK_PRIOR_ATTEMPT_RETAINED"
    if branch=="native":
        reader=pinned["publisher"]
        args=pinned["ordinary_readback_mode"]
        require(args==["--independent-readback",pinned["wrapper"]["sha256"]],"V778_NATIVE_READER_SCOPE")
    else:
        reader=pinned["artifacts"]["independent_readback.py"]
        args=[pinned["readback_profile"]]
        require(args==["V776"],"V778_R56_READER_SCOPE")
    raw=fixed(reader)
    record(attempt,{"scope":"ordinary readback only","entry":reader,"arguments":args,"formal_starts":0})
    try:
        observed=subprocess.run([str(PY),"-I","-S","-B","-u","-X","utf8","-c",READER,
                                 reader["path"],str(reader["bytes"]),reader["sha256"],*args],
                                input=raw,capture_output=True,timeout=30,cwd=home,check=False)
    except (OSError,subprocess.TimeoutExpired) as error:
        record(result,{"state":"UNKNOWN_NO_RETRY","issue":type(error).__name__,"formal_starts":0})
        return "ORDINARY_READBACK_PRIOR_ATTEMPT_RETAINED"
    passed=observed.returncode==0 and (home/"independent_readback.actual.json").is_file()
    record(result,{"state":"READER_RETURNED" if passed else "UNKNOWN_NO_RETRY","exit":observed.returncode,
                   "stdout_bytes":len(observed.stdout),"stdout_sha256":digest(observed.stdout),
                   "stderr_bytes":len(observed.stderr),"stderr_sha256":digest(observed.stderr),
                   "stderr_prefix":observed.stderr[:1024].decode("utf-8","replace"),"formal_starts":0})
    return "INDEPENDENT_READBACK_PRESENT" if passed else "ORDINARY_READBACK_PRIOR_ATTEMPT_RETAINED"


def index_rows(rows,key,count):
    require(len(rows)==count,"V778_RELEASE_ROW_COUNT")
    indexed={key(row):row for row in rows}
    require(len(indexed)==count,"V778_RELEASE_DUPLICATE_KEY")
    return indexed


def file_key(row):
    return Path(row["path"]).name.casefold()


def role_key(row):
    return row["role"]


def verified_rows(expected,actual,published):
    require(set(expected)==set(actual)==set(published),"V778_RELEASE_ROLE_SET")
    require(len({row["identity"] for row in actual.values()})==len(actual),"V778_RELEASE_ID_ALIAS")
    for role,source in expected.items():
        live,prior=actual[role],published[role]
        require(all(live[k]==source[k] for k in ("path","bytes","sha256")) and
                all(live[k]==prior[k] for k in ("path","bytes","identity","sha256","descriptor_sha256")) and
                len(live["identity"])==48 and live["eof"] is True and
                live["ordinary_maximum"]==prior["ordinary_maximum"]==1179817,
                "V778_SAME_PUBLISHED_OBJECT:"+role)
    return actual


def native_rows(home,p):
    ordinary,readback_ref=receipt(home/"independent_readback.actual.json",65536)
    actual,publication_ref=receipt(home/"publication.actual.json",16384)
    witnessed=doc(Path(p["protected_exit_witness"]),8192)
    require(ordinary["state"]=="PASS_INDEPENDENT_READBACK_NATIVE_R47_SUCCESSORS_ONLY" and
            ordinary["schema"]=="g2-v766-startup-components-independent-readback/1" and
            ordinary["independent_exit"]==witnessed and
            ordinary["publication_sha256"]==witnessed["publication_sha256"]==publication_ref["sha256"] and
            witnessed["publication_path"]==publication_ref["path"],
            "V778_V766_TERMINAL_BINDING")
    require(witnessed["native_exit"]==0 and witnessed["original_terminal"] is True and
            witnessed["original_close_returned"] is True and witnessed["stdout_eof"] is True and
            witnessed["stderr_eof"] is True and witnessed["input_sha256"]==p["inputs"]["sha256"] and
            witnessed["publisher_source_sha256"]==p["publisher"]["sha256"] and
            witnessed["wrapper_source_sha256"]==p["wrapper"]["sha256"] and
            witnessed["child_pid"]==actual["publisher_identity"]["pid"] and
            str(witnessed["child_created"])==str(actual["publisher_identity"]["created"]) and
            actual["state"]=="PASS_PUBLICATION_NATIVE_R47_SUCCESSORS_ONLY" and
            actual["intents"]==actual["returned_creates"]==len(ROLE_NATIVE) and
            actual["formal_native_starts"]==ordinary["formal_native_starts"]==0,"V778_V766_ORIGINAL_SCOPE")
    entries=json.loads(fixed(p["inputs"]))["entries"]
    count=len(ROLE_NATIVE)
    plans=index_rows(entries,role_key,count)
    require(set(plans)==ROLE_NATIVE,"V778_V766_EXPECTED_SCOPE")
    expected={role:{**row["frozen_source"],"path":row["protected_target"]} for role,row in plans.items()}
    return verified_rows(expected,index_rows(ordinary["objects"],role_key,count),
                         index_rows(actual["objects"],role_key,count)),readback_ref


def r56_rows(home,p):
    terminal=doc(home/"launch.actual.json",65536)
    ordinary,readback_ref=receipt(home/"independent_readback.actual.json",65536)
    publication,publication_ref=receipt(home/"publication.actual.json",262144)
    require(terminal["state"]=="PREPARATION_PROCESS_TERMINAL_AND_PUBLICATION_MATCHED" and terminal["exit_code"]==0 and
            terminal["original_identity_confirmed"] and terminal["original_handle_closed"] and terminal["publication_matched"] and
            terminal["formal_starts"]==ordinary["formal_R56_starts"]==0 and
            all(terminal["streams"][name]["EOF"] for name in ("stdout","stderr")) and
            ordinary["state"]=="PASS_SCOPED_ORDINARY_PHYSICAL_READBACK" and ordinary["profile"]==p["readback_profile"] and
            ordinary["publication_digest"]==terminal["publication"]["sha256"]==publication_ref["sha256"] and
            terminal["publication"]["bytes"]==publication_ref["bytes"] and
            publication["state"]=="PREPARED_READONLY_RUNTIME_TREE" and
            ordinary["plan_digest"]==publication["plan_sha256"]==p["artifacts"]["plan.json"]["sha256"],
            "V778_R56_TERMINAL_BINDING")
    plan=json.loads(fixed(p["artifacts"]["plan.json"]))
    directory=ordinary["objects"]["directory"]
    require(len(publication["directories"])==1 and directory["directory"] is True and
            directory["identity"]==publication["directories"][0]["identity"] and
            directory["descriptor_sha256"]==publication["directories"][0]["descriptor_sha256"] and
            publication["directories"][0]["path"]==plan["target_root"]==p["target_root"],
            "V778_R56_DIRECTORY_BINDING")
    actual=index_rows([{**row,"eof":row["EOF"]} for row in ordinary["objects"]["files"]],file_key,22)
    expected=index_rows([{**row,"path":row["target"]} for row in plan["source_files"]],file_key,22)
    published=index_rows(publication["files"],file_key,22)
    selected=verified_rows(expected,actual,published)
    return {"directory":directory,"files":selected,"formal_loader_ready":False},readback_ref


def join_native(rows):
    path=ROOT/"G2_V755_PUBLICATION_READBACK_AND_PHYSICAL_ROUTE_V1/native_current_route.actual.json"
    current=doc(path,pin="83a58ab04fdd138eba057ea51641c292cb2695012f5b5290daca3542b3db2578")["selected"]
    path=ROOT/"G2_V761_NATIVE_CURRENT_AUTHORITY_INTAKE_V1/authority_intake.actual.json"
    intake=doc(path,11874,"18541afbc7cfa422109ee202a150e4d46baad2f4006db007d21d39b9e1a314df")
    path=ROOT/"G2_V717_NATIVE_REBOUND_SUPPLEMENT_BINDER_V1/catalogue.binding.actual.json"
    observer_source=doc(path,pin="90d78a84ff3864a66f45c8834cf13c4c605dd60769e641a234fc2ee46dd30ccf")["catalogue"]
    def admitted(role):
        row=dict(rows[role])
        row.update(role=role,readback_state="PASS",descriptor_protected=True)
        return row
    selected=dict(intake["selected"])
    frozen=dict(intake["frozen"])
    selected["AuthorityReferenceServer"]=admitted("AuthorityReferenceServer")
    frozen["AuthorityReferenceServer"]={k:selected["AuthorityReferenceServer"][k] for k in ("path","bytes","sha256")}
    require(len(selected)==len(frozen)==9,"V778_CURRENT_AUTHORITY_WIDTH")
    observer_items=observer_source["observer_source_records"]
    require(sum(row["role"]=="Observer" for row in observer_items)==1,"V778_SINGLE_OBSERVER_REBIND")
    observer=[admitted("Observer") if row["role"]=="Observer" else row for row in observer_items]
    replacements=("ManagerActivationReceiver","ReadyStartupJoin","AuthorityReferenceServer","PositiveManager")
    current.update({role:admitted(role) for role in replacements})
    return {"source_roles":current,
            "authority_code":{"selected":selected,"frozen":frozen,"parent_ref":intake["parent_ref"]},
            "observer_source_records":observer,"r47_supervisor":admitted("R47Supervisor"),
            "formal_dispatch_allowed":False}


def main():
    cli=argparse.ArgumentParser()
    cli.add_argument("--collect",action="store_true")
    args=cli.parse_args()
    states={}
    for branch in ("native","r56"):
        home,p=package(branch)
        state=collect_once(branch,home,p) if args.collect else readiness(branch,home,p)
        output=HERE/(branch+".physical_route_binding.json")
        if args.collect and state=="INDEPENDENT_READBACK_PRESENT":
            if branch=="native":
                rows,readback_ref=native_rows(home,p)
                roles=join_native(rows)
            else:
                roles,readback_ref=r56_rows(home,p)
            package_path=home/"package.frozen.json"
            binding={"package":ref(package_path,data(package_path,16384,PINS[branch][1])),
                     "independent_readback":readback_ref,
                     "roles":roles,"formal_dispatch_allowed":False,"formal_starts":0}
            if output.exists():
                require(doc(output)==binding,"V778_STALE_PHYSICAL_BINDING:"+branch)
                state="CURRENT_PHYSICAL_BINDING_PRESENT"
            else:
                record(output,binding)
                state="CURRENT_PHYSICAL_BINDING_CREATED"
        states[branch]=state
    print(json.dumps({"site_states":states,"formal_starts":0,"protected_writes":0},ensure_ascii=False))


if __name__=="__main__":
    main()
