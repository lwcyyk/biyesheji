"""Publish the four exact V541 inputs once, or independently read them back."""
from contextlib import ExitStack, contextmanager
import ctypes
from ctypes import wintypes
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
import types

HERE=Path(__file__).resolve().parent
CODE=Path(r"D:\G2-CC02-FormalHostCode-V1")
SDK=CODE/"cc02_windows_host_1a8397bec67994ad.py"
PYTHON=Path(r"C:\Program Files\Python314\python.exe")
CONSOLE=Path(r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe")
HOST_BORN=134406621264898708
HOST_PID=30756
PLAN_SHA="f391ee1028c4044f0ec66ab0486b0f8ea7fd981fbcfcb400c64a31bccf4a11d6"
PARENTS=(
    (Path("D:/"), "ea66413a6641093105000000000005000000000000000000",
     "548bcbdd7b0c6b4d4df07b2c0eebbe74414d8826b5dd0d436ffa8a2a3421fb86","S-1-5-18",False,1245631,0xC0040),
    (CODE, "ea66413a66410931fc8a1b00000002000000000000000000",
     "25c1eb75a58ca3b7ca6d4453d299ed5d9b0373be4e7fda5eb4b508201138728a","S-1-5-32-544",True,1179817,0xD0156),
)
LEAVES={"issuer":"g2_native_source_issuer_v449.exe","Entry":"g2_native_entry_authority_v510.exe",
        "ROOT":"g2_native_outer_entry_v510.exe","S":"g2_native_supervisor_v510.exe"}
JOURNAL=HERE/"publication.journal.jsonl"
OUTPUT=HERE/"publication.actual.json"
READBACK=HERE/"independent_readback.actual.json"

def need(ok,reason):
    if not ok:raise ValueError(reason)

def exact(path,size,digest):
    with path.open("rb",buffering=0) as f: body=f.read(size+1)
    need(len(body)==size and sha256(body).hexdigest()==digest,"V542_FROZEN_INPUT")
    return body

def sdk_api():
    body=exact(SDK,187148,"1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d")
    sdk=types.ModuleType("_v542_win32")
    sdk.__file__=str(SDK)
    sys.modules[sdk.__name__]=sdk
    exec(compile(body,str(SDK),"exec"),sdk.__dict__)
    limits=sdk.default_limits()
    limits["R2"].update(work_calls=1024,tail_calls=192,work_read_bytes=5*1024*1024,tail_read_bytes=262144)
    limits["R3"]["handles"]=24
    limits["R4"].update(files=4,directories=0)
    limits["R6"]["write_bytes"]=2097152
    limits["R7"]["retained_bytes"]=2097152
    return sdk,sdk.Win32(sdk.new_budget(limits))

def plan_rows():
    p=json.loads(exact(HERE/"inputs.json",2883,PLAN_SHA))
    rows=p["entries"]
    need(p["schema"]=="g2-v541-four-object-protected-preparation-input/1" and
         list(LEAVES)==[r["role"] for r in rows] and p["publisher_not_run"] is True and
         p["formal_native_starts"]==0 and p["explicit_body_bytes"]==1003008 and
         sum(x["frozen_source"]["bytes"] for x in rows)==1003008,"V542_PLAN_SCHEMA")
    for row in rows:
        need(Path(row["protected_target"])==CODE/LEAVES[row["role"]] and
             row["desired_disposition"]=="CREATE_NEW_ONLY","V542_TARGET_SCOPE")
    return rows

def attached_console(sdk,api,stack):
    sdk.verified_admin(api,job_free=True)
    need(os.getppid()==HOST_PID,"V542_EXISTING_CONSOLE_PARENT")
    api.budget.charge("open_original_admin_console")
    h=api.OpenProcess(0x101000,False,HOST_PID)
    original=stack.enter_context(sdk.OwnedHandle(api,h,"original_admin_console"))
    info=api.fingerprint(original,expected_pid=HOST_PID)
    token=api.token(original)
    need(int(info["created"])==HOST_BORN and not int(info["exited"]) and not info["in_job"] and
         Path(info["image"])==CONSOLE and token["user_sid"]==sdk.OWNER_SID and token["type"]==1 and
         token["elevated"]==1 and not token["appcontainer"] and not api.wait(original,0),
         "V542_EXISTING_ADMIN_CONSOLE_FACTS")
    return original,info

@contextmanager
def ordinary_actor(sdk,api):
    process=types.SimpleNamespace(value=api.GetCurrentProcess())
    tk=api.token(process)
    need(tk["user_sid"]==sdk.OWNER_SID and tk["type"]==1 and tk["elevated"]==0 and not tk["appcontainer"],
         "V542_ORDINARY_ACTOR")
    actor=api.fingerprint(process,expected_pid=os.getpid())
    first=wintypes.HANDLE()
    api.budget.charge("open_ordinary_primary")
    api.win(api.OpenProcessToken(process.value,10,ctypes.byref(first)),"ordinary primary")
    with sdk.OwnedHandle(api,first.value,"ordinary primary") as primary:
        second=wintypes.HANDLE()
        api.budget.charge("duplicate_readonly_identification")
        api.win(api.DuplicateTokenEx(primary.value,8,None,1,2,ctypes.byref(second)),"ordinary identification")
        with sdk.OwnedHandle(api,second.value,"ordinary identification") as ordinary:
            yield actor,ordinary

def parent_facts(api,path,handle,expected,token):
    _,id_,digest,owner,protected,mask,denied=expected
    ident=api.identity(handle,path,directory=True)
    sd=api.descriptor(handle)
    actual=api.allowed_mask(sd["raw"],token)
    need(ident["identity"]==id_ and sd["owner"]==owner and sd["protected"]==protected and
         sd["sha256"]==digest and actual==mask and not actual&denied,"V542_PROTECTED_PARENT_BINDING")
    return {"path":str(path),"identity":id_,"descriptor_sha256":digest,"owner":owner,"ordinary_maximum":actual}

def parents(api,stack,token):
    pinned=[]
    for expected in PARENTS:
        path=expected[0]
        h=stack.enter_context(api.open(path,0x120081,directory=True,share=3))
        pinned.append((h,expected,parent_facts(api,path,h,expected,token)))
    return pinned

def rewind(api,handle):
    k=ctypes.WinDLL("kernel32",use_last_error=True)
    f=k.SetFilePointerEx
    f.argtypes=[ctypes.c_void_p,ctypes.c_int64,ctypes.c_void_p,ctypes.c_uint32]
    f.restype=ctypes.c_int32
    api.budget.charge("SetFilePointerEx_exact_object")
    api.win(f(handle.value,0,None,0),"rewind exact object")

def strict_absence(api,path):
    k=ctypes.WinDLL("kernel32",use_last_error=True)
    f=k.GetFileAttributesW
    f.argtypes=[ctypes.c_wchar_p];f.restype=ctypes.c_uint32
    api.budget.charge("GetFileAttributesW_precreation")
    value=f(str(path))
    need(value==0xffffffff and ctypes.get_last_error()==2,"V542_TARGET_PRESENT_OR_UNKNOWN")

def hash_exact(api,handle,size):
    hasher=sha256()
    left=size
    while left:
        count=min(65536,left)
        body=api.read(handle,count)
        need(len(body)==count,"V542_SHORT_SOURCE")
        hasher.update(body)
        left-=count
    need(not api.read(handle,1),"V542_NONTERMINAL_SOURCE")
    return hasher.hexdigest()

def pin_source(api,stack,record):
    path=Path(record["path"])
    h=stack.enter_context(api.open(path,0x80020080,share=1))
    obs=api.identity(h,path)
    need(obs["bytes"]==record["bytes"],"V542_SOURCE_LENGTH")
    need(hash_exact(api,h,record["bytes"])==record["sha256"],"V542_SOURCE_SHA256")
    api.source_end_identity(h,obs)
    return h,obs

def target_facts(api,handle,path,token):
    facts=api.identity(handle,path)
    sd=api.descriptor(handle)
    mask=api.allowed_mask(sd["raw"],token)
    need(sd["owner"]=="S-1-5-32-544" and sd["protected"] and
         sd["sha256"]=="226a6add4c98313094c94a82945235a9c4a03bf7ba46659b746d5d199ef812b2" and
         mask==1179817 and not mask&0xD0156,"V542_TARGET_AUTHORITY")
    return {**facts,"path":str(path),"owner":sd["owner"],"descriptor_sha256":sd["sha256"],"ordinary_maximum":mask}

def change_one(api,source,original,record,target,descriptor,verify,event):
    rewind(api,source)
    event("CREATE_NEW_INTENT",str(target))
    with api.open(target,0xc0020080,create=True,sddl=descriptor,share=1) as output:
        event("CREATE_NEW_RETURNED",str(target))
        initial=api.identity(output,target)
        need(initial["bytes"]==0,"V542_NEW_FILE_NOT_EMPTY")
        check=sha256()
        left=record["bytes"]
        while left:
            count=min(65536,left)
            raw=api.read(source,count)
            need(len(raw)==count,"V542_COPY_SHORT")
            check.update(raw)
            for start in range(0,len(raw),8192):
                api.write(output,raw[start:start+8192])
            left-=count
        need(not api.read(source,1) and check.hexdigest()==record["sha256"],"V542_SOURCE_COPY_CHANGED")
        api.source_end_identity(source,original)
        api.flush(output)
        rewind(api,output)
        need(hash_exact(api,output,record["bytes"])==record["sha256"],"V542_TARGET_READBACK")
        facts=verify(output)
        need(facts["identity"]==initial["identity"] and facts["bytes"]==record["bytes"],"V542_TARGET_IDENTITY")
        api.source_end_identity(output,facts)
    result={**facts,"sha256":record["sha256"],"same_original_handle":True,"eof":True,"original_closed":True}
    event("CLOSED_AND_READ_BACK",result)
    return result

def journal_event(api,journal,stage,value,*,tail=False):
    raw=(json.dumps({"stage":stage,"value":value},ensure_ascii=True,separators=(",",":"))+"\n").encode("ascii")
    need(len(raw)<=4096,"V542_JOURNAL_WIDTH")
    api.budget.charge("publication_journal_write_fsync",calls=2,write=len(raw),tail=tail)
    need(journal.write(raw)==len(raw),"V542_JOURNAL_SHORT")
    os.fsync(journal.fileno())

def receipt(api,path,record):
    body=(json.dumps(record,ensure_ascii=True,indent=2)+"\n").encode("ascii")
    need(len(body)<=16384,"V542_REPORT_LIMIT")
    api.budget.charge("publication_report_open_write_flush_close",calls=4,write=len(body),tail=True)
    with path.open("xb",buffering=0) as f:
        need(f.write(body)==len(body),"V542_SHORT_REPORT")
        os.fsync(f.fileno())

def publish(sdk,api,rows):
    need(not JOURNAL.exists() and not OUTPUT.exists() and not READBACK.exists(),"V542_PUBLICATION_ALREADY_RECORDED")
    result={"schema":"g2-v542-four-native-publication/1","state":"UNKNOWN_NO_RETRY",
            "formal_native_starts":0,"automatic_retries":0,
            "intents":0,"returned_creates":0,"objects":[]}
    j=None
    try:
        with ExitStack() as stack:
            console,result["original_console"]=attached_console(sdk,api,stack)
            token=stack.enter_context(api.linked_ordinary_token())
            held_parents=parents(api,stack,token)
            for row in rows: strict_absence(api,Path(row["protected_target"]))
            sources=[pin_source(api,stack,row["frozen_source"]) for row in rows]
            need(len({x[1]["identity"] for x in sources})==4,"V542_SOURCE_ALIAS")
            api.budget.charge("publication_journal_create")
            j=JOURNAL.open("xb",buffering=0)
            api.budget.hold()
            journal_event(api,j,"BEGIN_WITH_PINNED_SOURCES",[row[1] for row in sources])
            result["parents"]=[row[2] for row in held_parents]
            descriptor="O:BAG:BAD:P(A;;FA;;;SY)(A;;FA;;;BA)(A;;RC;;;OW)(A;;FRFX;;;"+sdk.OWNER_SID+")"
            def event(stage,value):
                journal_event(api,j,stage,value)
                if stage=="CREATE_NEW_INTENT": result["intents"]+=1
                if stage=="CREATE_NEW_RETURNED": result["returned_creates"]+=1
            for role,(source,original) in zip(rows,sources,strict=True):
                target=Path(role["protected_target"])
                f=change_one(api,source,original,role["frozen_source"],target,descriptor,
                             lambda handle:target_facts(api,handle,target,token),event)
                result["objects"].append({"role":role["role"],**f})
            for h,expected,before in held_parents:
                need(parent_facts(api,expected[0],h,expected,token)==before,"V542_PARENT_CHANGED")
            for source,original in sources:api.source_end_identity(source,original)
            need(not api.wait(console,0) and
                 api.fingerprint(console,expected_pid=HOST_PID)==result["original_console"],
                 "V542_CONSOLE_NOT_CONTINUOUS")
            journal_event(api,j,"ALL_TARGETS_OBSERVED",len(result["objects"]))
        result["state"]="PASS_PUBLICATION_NATIVE_FOUR"
    except Exception as e:
        result["issue"]={"type":type(e).__name__,"message":str(e)[:512],"winerror":getattr(e,"winerror",None)}
        if j is not None:
            try:
                journal_event(api,j,"FIRST_FAILURE_RETAIN",result["issue"],tail=True)
            except Exception as journal_error:
                result["journal_issue"]=type(journal_error).__name__
    finally:
        if j is not None:
            try:
                api.budget.charge("publication_journal_close",tail=True)
                j.close()
                api.budget.released()
            except Exception as close_error:
                result["journal_close_issue"]=type(close_error).__name__
                result["state"]="UNKNOWN_CUSTODY"
    result["meter"]=api.budget.snapshot()
    if api.budget.retained or api.budget.live_handles:result["state"]="UNKNOWN_CUSTODY"
    if j is not None:receipt(api,OUTPUT,result)
    print(json.dumps(result,ensure_ascii=True))
    return 0 if result["state"]=="PASS_PUBLICATION_NATIVE_FOUR" else 2

def readback(sdk,api,rows):
    need(not READBACK.exists(),"V542_INDEPENDENT_READBACK_ALREADY_RECORDED")
    with OUTPUT.open("rb",buffering=0) as f: raw=f.read(16385)
    need(len(raw)<=16384,"V542_PUBLICATION_REPORT_WIDTH")
    published=json.loads(raw)
    need(published["schema"]=="g2-v542-four-native-publication/1" and
         published["state"]=="PASS_PUBLICATION_NATIVE_FOUR" and published["returned_creates"]==4 and
         len(published["objects"])==4,"V542_PUBLICATION_NOT_QUALIFIED")
    result={"schema":"g2-v542-four-native-independent-readback/1","publication_sha256":sha256(raw).hexdigest(),
            "objects":[],"formal_native_starts":0}
    with ordinary_actor(sdk,api) as (actor,token),ExitStack() as stack:
        result["actor"]=actor
        held=parents(api,stack,token)
        for row,pub in zip(rows,published["objects"],strict=True):
            path=Path(row["protected_target"])
            frozen=row["frozen_source"]
            h=stack.enter_context(api.open(path,0x80020080,share=1))
            observed=target_facts(api,h,path,token)
            need(pub["role"]==row["role"] and observed["path"]==pub["path"] and
                 observed["identity"]==pub["identity"] and observed["bytes"]==frozen["bytes"] and
                 observed["descriptor_sha256"]==pub["descriptor_sha256"] and
                 hash_exact(api,h,frozen["bytes"])==frozen["sha256"] and pub["sha256"]==frozen["sha256"],
                 "V542_ORDINARY_READBACK")
            api.source_end_identity(h,observed)
            result["objects"].append({"role":row["role"],**observed,"sha256":frozen["sha256"],"eof":True})
        for h,expected,before in held:
            need(parent_facts(api,expected[0],h,expected,token)==before,"V542_READBACK_PARENT_CHANGED")
    need(not api.budget.live_handles and not api.budget.retained,"V542_ORDINARY_CLOSE_UNKNOWN")
    result.update(state="PASS_INDEPENDENT_READBACK_NATIVE_FOUR",meter=api.budget.snapshot())
    receipt(api,READBACK,result)
    print(json.dumps({"state":result["state"],"objects":len(result["objects"])}))
    return 0

def main():
    need(len(sys.argv)==2 and sys.argv[1] in ("--publish","--independent-readback"),"V542_MODE")
    need(Path(sys.executable)==PYTHON and sys.flags.isolated and sys.flags.no_site and
         sys.dont_write_bytecode and sys.flags.utf8_mode,"V542_PYTHON_FLAGS")
    need(len(exact(PYTHON,106328,"467014615a5255aca450ae88100dd2caf887da87657f00e3c2171ec44a685aec"))==106328,
         "V542_PYTHON_SOURCE")
    sdk,api=sdk_api()
    rows=plan_rows()
    return publish(sdk,api,rows) if sys.argv[1]=="--publish" else readback(sdk,api,rows)

if __name__=="__main__":
    raise SystemExit(main())
