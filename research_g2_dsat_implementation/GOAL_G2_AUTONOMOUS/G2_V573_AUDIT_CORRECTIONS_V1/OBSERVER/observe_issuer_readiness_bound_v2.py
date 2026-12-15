"""One scoped protected issuer readiness observation. No Entry/Native launch."""
from contextlib import ExitStack
import ctypes
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
import threading
import types

HERE=Path(__file__).resolve().parent
BASE=HERE.parent.parent
PUBLISH=BASE/"G2_V542_NATIVE_FOUR_OBJECT_PUBLICATION_V1/prepare_protected.py"
ISSUER_SHA="8910ba98300df142d1fa526fc8f537e3db95543501599dc91ab767119bb0465b"
BODY_REQUESTS=13269343
OUTPUT=HERE/"readiness.actual.json"
SLOT=HERE/"readiness.slot.json"
PENDING=HERE/"original.pending.json"
STDOUT=HERE/"issuer.stdout.raw"
STDERR=HERE/"issuer.stderr.raw"

def check(value,reason):
    if not value:raise ValueError(reason)

def bounded(path,cap):
    with path.open("rb",buffering=0) as f:raw=f.read(cap+1)
    check(len(raw)<=cap,"V545_INPUT_WIDTH")
    return raw

def load_publisher():
    raw=bounded(PUBLISH,15435)
    check(len(raw)==15435 and sha256(raw).hexdigest()=="bb1d944a4eef297f3c5b3410d5457cd712da7ebc5cbc04a7ba4154d8d75166df",
          "V545_PUBLISHER_BINDING")
    m=types.ModuleType("_v545_exact_v542")
    m.__file__=str(PUBLISH)
    sys.modules[m.__name__]=m
    exec(compile(raw,str(PUBLISH),"exec"),m.__dict__)
    return m

def valid_id(value):
    return isinstance(value,str) and len(value)==48 and all(c in "0123456789abcdef" for c in value)

def reconcile_inputs(rows,publication,readback,publication_sha):
    check(publication["schema"]=="g2-v542-four-native-publication/1" and
          publication["state"]=="PASS_PUBLICATION_NATIVE_FOUR" and publication["intents"]==4 and
          publication["returned_creates"]==4 and publication["formal_native_starts"]==0 and
          readback["schema"]=="g2-v542-four-native-independent-readback/1" and
          readback["state"]=="PASS_INDEPENDENT_READBACK_NATIVE_FOUR" and
          readback["publication_sha256"]==publication_sha and readback["formal_native_starts"]==0,
          "V545_PUBLICATION_AND_READBACK_REQUIRED")
    joined=[]
    identities=set()
    for row,pub,back in zip(rows,publication["objects"],readback["objects"],strict=True):
        src=row["frozen_source"]
        check(pub["role"]==back["role"]==row["role"] and pub["path"]==back["path"]==row["protected_target"] and
              pub["sha256"]==back["sha256"]==src["sha256"] and pub["bytes"]==back["bytes"]==src["bytes"] and
              pub["descriptor_sha256"]==back["descriptor_sha256"] and pub["owner"]==back["owner"]=="S-1-5-32-544" and
              pub["ordinary_maximum"]==back["ordinary_maximum"]==1179817 and
              pub["identity"]==back["identity"] and valid_id(back["identity"]) and back["identity"] not in identities and
              pub["same_original_handle"] is True and pub["original_closed"] is True and pub["eof"] is True and back["eof"] is True,
              "V545_PUBLISHED_OBJECT_JOIN")
        identities.add(back["identity"])
        joined.append(back)
    check(len(joined)==4 and joined[0]["role"]=="issuer" and joined[0]["sha256"]==ISSUER_SHA,
          "V545_ISSUER_SOURCE_ORDER")
    return joined

def accepted_issuer_output(value,original,subjects):
    check(value["state"]=="PROTECTED_PREPARATION_OBSERVED_ONLY" and not value["issue"] and
          all(value[n] is True for n in ("protected_image","no_job","private_process","paired_carriers_ready",
                                         "terminal_sources","closed")) and
          value["ordinary_process_allow"]&~0x121000==0 and
          value["issuer_pid"]==original["pid"] and int(value["issuer_created"])==int(original["created"]) and
          value["source_file_ids"]==[r["identity"] for r in subjects] and
          value["source_read_requests"]==BODY_REQUESTS and
          value["loaded_initial"]==value["loaded_final"] and value["loaded_initial"]&(1<<11) and
          value["entry_starts"]==0 and value["formal_starts"]==0 and not value["formal_issuer_qualified"],
          "V545_ISSUER_PREPARATION_RECEIPT")
    return value

def raw_record(api,path,body,cap=16384):
    check(len(body)<=cap,"V545_RECORD_CAP")
    api.budget.creation("files")
    api.budget.charge("sealed_record_open_write_flush_close",calls=4,write=len(body),tail=True)
    api.budget.hold()
    stream=None
    closed=False
    try:
        stream=path.open("xb",buffering=0)
        try:
            check(stream.write(body)==len(body),"V545_SHORT_WRITE")
            os.fsync(stream.fileno())
        finally:
            try:
                stream.close()
            except BaseException:
                api.budget.retained.append(stream)
                raise
            else:
                closed=True
    finally:
        if stream is None or closed:
            api.budget.released()
    return {"path":str(path),"bytes":len(body),"sha256":sha256(body).hexdigest()}

def json_record(api,path,value):
    return raw_record(api,path,(json.dumps(value,ensure_ascii=True,indent=2)+"\n").encode("ascii"))

def run_preparation(sdk,api,issuer,same,ordinary,subjects,report):
    all_pipes=[]
    p=thread=None
    captured=[]
    resume_issued=False
    terminal=False
    pid=None
    try:
        for child_reads in (True,False,False):
            all_pipes.extend(api.pipe(child_reads=child_reads))
        sin,stdin,pout,sout,perr,serr=all_pipes
        stdin.close()
        captured=[sdk.PipeCapture(api,pout,4096),sdk.PipeCapture(api,perr,4096)]
        report["slot"]=json_record(api,SLOT,{"state":"ONE_READINESS_CREATE_INTENT","issuer":issuer,
            "subjects":subjects,"formal_native_starts":0,"entry_starts":0,"automatic_retries":0})
        p,thread,pid=api.create_process(Path(issuer["path"]),("--prepare-protected-source-issuer",ISSUER_SHA),
                     [sin,sout,serr],sin,sout,serr,appcontainer=False)
        report["creation_returned"]=True
        birth=api.fingerprint(p,expected_pid=pid)
        report["birth"]=birth
        token=api.token(p)
        check(not birth["in_job"] and int(birth["exited"])==0 and Path(birth["image"])==Path(issuer["path"]) and
              token["elevated"]==1 and token["type"]==1 and token["user_sid"]==sdk.OWNER_SID and
              not token["appcontainer"],"V545_SUSPENDED_ISSUER_IDENTITY")
        sd=api.descriptor(p)
        mapping=sdk.GenericMapping(0x0020410,0x0020228,0x0120000,0x001fffff)
        allowed=api.allowed_mask(sd["raw"],ordinary,mapping=mapping)
        check(sd["owner"]=="S-1-5-32-544" and sd["protected"] and not allowed&~0x121000,
              "V545_SUSPENDED_ISSUER_DESCRIPTOR")
        report["process_descriptor"]={"owner":sd["owner"],"sha256":sd["sha256"],"ordinary_maximum":allowed}
        for h in (sin,sout,serr):h.close()
        api.source_end_identity(same,issuer)
        for worker in captured:worker.start()
        api.budget.charge("issuer_readiness_resume_once")
        resume_issued=True
        check(api.ResumeThread(thread.value)==1,"V545_RESUME_RESULT")
        thread.close()
        if not api.wait(p,35000,tail=True):
            json_record(api,PENDING,{"state":"ORIGINAL_RETAINED_AFTER_TIMEOUT","birth":birth,
                                    "formal_native_starts":0,"automatic_retries":0})
            # Keep the original live handle and source pins while awaiting termination.
            check(api.WaitForSingleObject(p.value,0xffffffff)==0,"V545_RETAINED_WAIT_UNKNOWN")
        terminal=True
        report["terminal"]=api.terminal_fingerprint(p,birth)
        report["exit_code"]=api.exit_code(p)
        streams=[worker.confirmed(5) for worker in captured]
        report["stdout"]={**raw_record(api,STDOUT,streams[0],4096),"EOF":True}
        report["stderr"]={**raw_record(api,STDERR,streams[1],4096),"EOF":True}
        check(report["exit_code"]==0 and not streams[1] and not PENDING.exists(),"V545_READINESS_EXIT")
        report["issuer_receipt"]=accepted_issuer_output(json.loads(streams[0]),birth,subjects)
    except Exception:
        if p is None and api.budget.retained:
            try:
                json_record(api,PENDING,{"state":"CREATION_RETURN_UNKNOWN_RETAINED",
                                         "formal_native_starts":0,"automatic_retries":0})
            finally:
                threading.Event().wait()
        if p is not None and not terminal:
            if not resume_issued:
                # Dispose only of our own confirmed suspended creation.
                api.budget.charge("stop_owned_unreleased_issuer_once",tail=True)
                api.win(api.TerminateProcess(p.value,246),"owned suspended issuer cleanup")
                terminal=api.wait(p,5000,tail=True)
            if not terminal:
                if not PENDING.exists():
                    json_record(api,PENDING,{"state":"ORIGINAL_RETAINED_AFTER_FIRST_FAILURE","pid":pid,
                                             "formal_native_starts":0,"automatic_retries":0})
                terminal=api.WaitForSingleObject(p.value,0xffffffff)==0
            if not terminal:
                # Ownership remains unresolved. Hold existing process and inputs.
                threading.Event().wait()
        if p is not None and terminal and "terminal" not in report:
            if "birth" in report:
                report["terminal"]=api.terminal_fingerprint(p,report["birth"])
            report["exit_code"]=api.exit_code(p)
        if resume_issued and captured and "stdout" not in report:
            if all(worker.done.wait(5) and worker.eof and not worker.issue for worker in captured):
                report["stdout"]={**raw_record(api,STDOUT,bytes(captured[0].raw),4096),"EOF":True}
                report["stderr"]={**raw_record(api,STDERR,bytes(captured[1].raw),4096),"EOF":True}
        raise
    finally:
        for worker in captured:
            if worker.thread.is_alive() and not worker.done.wait(5):
                try:
                    if not PENDING.exists():
                        json_record(api,PENDING,{"state":"ORIGINAL_STREAM_DRAIN_PENDING","pid":pid,
                                                 "formal_native_starts":0,"automatic_retries":0})
                finally:
                    worker.done.wait()
        if api.budget.retained:
            try:
                if not PENDING.exists():
                    json_record(api,PENDING,{"state":"HANDLE_CLOSE_OR_RETURN_UNCONFIRMED","pid":pid,
                                             "formal_native_starts":0,"automatic_retries":0})
            finally:
                threading.Event().wait()
        for h in reversed(all_pipes):h.close(tail=True)
        if thread is not None:thread.close(tail=True)
        if p is not None:
            check(terminal,"V545_ORIGINAL_OWNERSHIP_UNKNOWN")
            p.close(tail=True)
            report["original_process_closed"]=True

def main():
    check(len(sys.argv)==2 and sys.argv[1]=="--prepare-issuer-once","V545_SCOPE")
    pub=load_publisher()
    check(Path(sys.executable)==pub.PYTHON and sys.flags.isolated and sys.flags.no_site and
          sys.dont_write_bytecode and sys.flags.utf8_mode,"V545_PYTHON_SCOPE")
    pub.exact(pub.PYTHON,106328,"467014615a5255aca450ae88100dd2caf887da87657f00e3c2171ec44a685aec")
    check(pub.OUTPUT.is_file() and pub.READBACK.is_file(),"V545_V542_ACTUAL_RECEIPTS_MISSING")
    check(not any(p.exists() for p in (SLOT,PENDING,OUTPUT,STDOUT,STDERR)),"V545_ALREADY_ATTEMPTED")
    raw=bounded(pub.OUTPUT,16384)
    subjects=reconcile_inputs(pub.plan_rows(),json.loads(raw),json.loads(bounded(pub.READBACK,16384)),sha256(raw).hexdigest())
    sdk,_=pub.sdk_api()
    limits=sdk.default_limits()
    limits["R1"]["process_starts"]=1
    limits["R2"].update(work_calls=1024,tail_calls=1024,work_read_bytes=4194304,tail_read_bytes=262144)
    limits["R3"]["handles"]=32
    limits["R6"]["write_bytes"]=131072
    limits["R7"]["retained_bytes"]=131072
    api=sdk.Win32(sdk.new_budget(limits))
    report={"state":"UNKNOWN_NO_RETRY","formal_native_starts":0,"entry_starts":0,"automatic_retries":0,
           "creation_returned":False,"protected_writes":0}
    try:
        with ExitStack() as held:
            console,birth=pub.attached_console(sdk,api,held)
            report["console"]=birth
            ordinary=held.enter_context(api.linked_ordinary_token())
            parents=pub.parents(api,held,ordinary)
            pinned=[]
            for subject in subjects:
                path=Path(subject["path"])
                h=held.enter_context(api.open(path,0x80020080,share=1))
                row=pub.target_facts(api,h,path,ordinary)
                check(all(row[n]==subject[n] for n in ("path","identity","bytes","ordinary_maximum","descriptor_sha256")) and
                      pub.hash_exact(api,h,subject["bytes"])==subject["sha256"],"V545_FRESH_SOURCE_PIN")
                api.source_end_identity(h,subject)
                pinned.append(h)
            run_preparation(sdk,api,subjects[0],pinned[0],ordinary,subjects,report)
            for pin,subject in zip(pinned,subjects,strict=True):api.source_end_identity(pin,subject)
            for h,expected,before in parents:
                check(pub.parent_facts(api,expected[0],h,expected,ordinary)==before,"V545_PARENT_CHANGED")
            check(not api.wait(console,0),"V545_CONSOLE_ENDED_DURING_OBSERVATION")
        check(not api.budget.retained and api.budget.live_handles==0,"V545_RELEASE_UNKNOWN")
        report["state"]="PASS_PROTECTED_ISSUER_READINESS_ONLY"
    except Exception as e:
        report["issue"]={"type":type(e).__name__,"message":str(e)[:256],"winerror":getattr(e,"winerror",None)}
    report["meter_snapshot_stage"]="BEFORE_FINAL_RECORD"
    report["final_record_success_suffix"]={"file_creation_reservations":1,"temporary_owned_handles":1,
        "selected_file_operations":4,"write_requested_bytes_basis":"INDEPENDENT_FINAL_FILE_LENGTH"}
    report["meter"]=api.budget.snapshot()
    if SLOT.exists():json_record(api,OUTPUT,report)
    print(json.dumps(report,ensure_ascii=True),flush=True)
    return 0 if report["state"]=="PASS_PROTECTED_ISSUER_READINESS_ONLY" else 2

if __name__=="__main__":
    raise SystemExit(main())
