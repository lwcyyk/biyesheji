"""Join the staged W, its actual creating sender, and the bounded lease issuer."""

import _winapi as win
import base64
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
import ctypes
from ctypes import wintypes
from hashlib import sha256
import json
from pathlib import Path
import runpy
import subprocess
import sys
from uuid import uuid4

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
BUILD=HERE
STAGED=BUILD/"STAGED"
V755=ROOT/"G2_V755_PUBLICATION_READBACK_AND_PHYSICAL_ROUTE_V1"
V760=ROOT/"G2_V760_R56_CURRENT_W_T01_AND_SUITE_V1"
V773=ROOT/"G2_V773_R56_ISSUER_SERIAL_LEASE_CUSTODY_V1"
EPOCH="776".rjust(64,"0")


def need(value, issue):
    if not value:
        raise RuntimeError(issue)


def exact(path,digest,cap=262144):
    with path.open("rb",buffering=0) as stream:
        raw=stream.read(cap+1)
    need(len(raw)<=cap and sha256(raw).hexdigest()==digest,"V776_PIN:"+path.name)
    return raw


def save(path,value):
    raw=(json.dumps(value,ensure_ascii=False,indent=2)+"\n").encode("utf-8")
    with path.open("xb") as out:
        need(out.write(raw)==len(raw),"V776_ARCHIVE_SHORT")
    return {"path":str(path),"bytes":len(raw),"sha256":sha256(raw).hexdigest()}


def defs(path,digest):
    raw=exact(path,digest)
    scope={"__name__":"_v774_fixed_inputs","__file__":str(path)}
    exec(compile(raw,str(path),"exec",dont_inherit=True),scope)
    return scope


def w_script(base, workload, validator):
    script=base["CHILD"].replace("<=1059","<=1060")
    marker="        coverage.before_success_receipt()"
    need(script.count(marker)==1,"V776_WORKLOAD_SITE")
    helper=V760.parent/"G2_V613_R56_SAME_W_CONSUMED_SOURCE_COMPONENT_V1/w_probe.py"
    script=script.replace(marker, f"        workload=run_v760_component(target,{str(HERE/'outputs')!r},"
                          f"{str(helper)!r},{validator['sha256']!r})\n"+marker,1)
    old="result={'state':'ACCEPTED_FIXTURE','image_proof':captures[0],'loader_charge':read_charge}"
    need(script.count(old)==1,"V776_SUMMARY_SITE")
    script=script.replace(old,old[:-1]+",'workload':workload}",1)
    result_marker="result.update(resolver_paths="
    need(script.count(result_marker)==1,"V776_DIAGNOSTIC_RECEIPT_SITE")
    diagnostic = """
if result.get('issue','').startswith('R56_SERIAL_LIVE_') and native is not None:
    try:
        me=call('GetCurrentProcess')
        raw,size=bytearray(4096),bytearray(4)
        if call('K32EnumProcessModulesEx',me,raw,len(raw),size,3)==1:
            extent=int.from_bytes(size,'little')
            if 0<extent<=4096 and extent%8==0:
                images=[]
                for at in range(0,extent,8):
                    path=bytearray(2048)
                    length=call('K32GetModuleFileNameExW',me,int.from_bytes(raw[at:at+8],'little'),path,1024)
                    if 0<length<1024:
                        images.append(bytes(path[:2*length]).decode('utf-16-le'))
                result['readonly_refusal_image_census']=images
    except Exception as error:
        result['readonly_refusal_image_census_issue']=type(error).__name__
"""
    script=script.replace(result_marker,diagnostic+result_marker,1)
    script=workload["WORKLOAD"]+"\n"+script
    compile(script,"<V776 ordinary fixture W>","exec")
    return script


def close_and_capture(p,birth,pull,sent=None):
    timed_out=False
    try:
        stdout,stderr=p.communicate(input=sent,timeout=15)
    except subprocess.TimeoutExpired:
        timed_out=True
        p.kill()
        stdout,stderr=p.communicate(timeout=5)
    original=int(p._handle)
    end=pull["snapshot"](original)
    need(end["pid"]==birth["pid"] and end["created"]==birth["created"] and int(end["exited"])>0,
         "V776_SAME_ORIGINAL_TERMINAL")
    p._handle.Close()
    return {"birth":birth,"terminal":end,"exit_code":p.returncode,"original_close_returned":True,
            "stdout_base64":base64.b64encode(stdout).decode("ascii"),
            "stderr_base64":base64.b64encode(stderr).decode("ascii"),
            "stdout_EOF":True,"stderr_EOF":True,"timed_out":timed_out},stdout,stderr


def run(held_rows,source_handles,loader,script,base,holder,authority,issuer_type):
    pull=authority["API"]
    own=win.GetCurrentProcess()
    parent=pull["live_birth"](own)
    metrics={"peeks":0,"reads":0,"writes":0,"recipient_checks":0,
             "source_checks":0,"copy_calls":0,"remote_close_probes":0,"probe_closes":0}
    tail={}
    token="g2-r56-v776-"+uuid4().hex
    offer_name=r"\\.\pipe"+"\\"+token+"-p"
    issuer_name=r"\\.\pipe"+"\\"+token+"-i"
    with ExitStack() as keep, ExitStack() as inherited, ThreadPoolExecutor(max_workers=2) as reader:
        offer_server=authority["server"](offer_name,2|0x80000,8,1,8192,8192,1000,None)
        need(offer_server and offer_server!=ctypes.c_void_p(-1).value,"V776_PARENT_OFFER_PIPE")
        keep.callback(win.CloseHandle,offer_server)
        issuer_file=ROOT/"G2_V750_R56_DUAL_ORIGIN_GRANT_RESOLVER_V1/check_dual_origin_grant.py"
        issuer=subprocess.Popen([sys.executable,"-I","-S","-B","-u","-X","utf8",str(issuer_file),"--sender",issuer_name],
                               stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                               creationflags=subprocess.DETACHED_PROCESS,close_fds=True)
        issuer_birth=pull["live_birth"](int(issuer._handle))
        issuer_trace=[]
        need(authority["relay"](reader,issuer,issuer_trace)=={"phase":"LISTENING","process":issuer_birth},
             "V776_EXPECTED_ISSUER_ORIGINAL")
        def inherit_copy(handle,mask):
            copy=win.DuplicateHandle(own,handle,own,mask,True,0)
            inherited.callback(win.CloseHandle,copy)
            return copy
        readers=[]
        for path in (offer_name,issuer_name):
            client=win.CreateFile(path,0x80000000,0,0,3,0x00110000,0)
            inherited.callback(win.CloseHandle,client)
            readers.append(inherit_copy(client,0x120089))
        need(authority["connect"](offer_server,None) or ctypes.get_last_error()==535,"V776_OFFER_CONNECTED")
        parents=[inherit_copy(own,0x101000),inherit_copy(int(issuer._handle),0x101000)]
        reply_r,reply_w=win.CreatePipe(None,4096)
        request_r,request_w=win.CreatePipe(None,4096)
        for handle in (reply_r,request_w):
            inherited.callback(win.CloseHandle,handle)
        for handle in (reply_w,request_r):
            keep.callback(win.CloseHandle,handle)
        reply=inherit_copy(reply_r,0x120089)
        request=inherit_copy(request_w,0x120116)
        same_holder=inherit_copy(own,0x101000)
        certificate={"path":str(HERE/"INERT_SERIAL_FIXTURE_CERTIFICATE.json"),"bytes":64,"sha256":"7"*64}
        window={"attempt":EPOCH,"offer_reader":readers[0],"grant_reader":readers[1]}
        settings={"loader":loader["path"],"loader_sha256":loader["sha256"],"loader_bytes":loader["bytes"],
                  "window":window,"parent_original":parents[0],"issuer_original":parents[1],
                  "parent_birth":parent,"issuer_birth":issuer_birth,"holder_original":same_holder,
                  "serial_reply":reply,"serial_request":request,"certificate":certificate,"source_rows":held_rows}
        childargs=[str(authority["PY312"]),"-I","-S","-B","-u","-X","utf8","-c",script,
                   base["canonical"](settings).decode("ascii")]
        need(len(subprocess.list2cmdline(childargs).encode("utf-16-le"))//2+1<=32767,"V776_CHILD_COMMAND_CAP")
        pi=subprocess.STARTUPINFO(lpAttributeList={"handle_list":readers+parents+[reply,request,same_holder]})
        recipient=subprocess.Popen(childargs,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                                    creationflags=subprocess.DETACHED_PROCESS,close_fds=True,startupinfo=pi,cwd=HERE)
        inherited.close()
        original=int(recipient._handle)
        recipient_birth=pull["live_birth"](original)
        broker=win.DuplicateHandle(own,original,own,0x101040,False,0)
        keep.callback(win.CloseHandle,broker)
        need(pull["granted_access"](broker)==0x101040 and pull["live_birth"](broker)==recipient_birth,
             "V776_SCOPED_BROKER_CAPABILITY")
        offer=base["canonical"]({"schema":"r56-shared-runtime-images/1","role":"W","attempt":EPOCH,
                                 "certificate":certificate,"holder":parent,"recipient":recipient_birth,"files":held_rows})
        grant=base["canonical"]({"state":"R56_DESCENDANT_GRANT_BOUND","role":"W","attempt":EPOCH,
                                 "recipient":recipient_birth,"offer_sha256":sha256(offer).hexdigest()})
        def verify_recipient():
            metrics["recipient_checks"]+=1
            return pull["live_birth"](broker)==recipient_birth
        def verify_source(handle,row):
            metrics["source_checks"]+=1
            return holder["file_id"](handle)==row["identity"]
        def duplicate(handle):
            metrics["copy_calls"]+=1
            return win.DuplicateHandle(own,handle,broker,0x120089,False,0)
        def retired(handle):
            metrics["remote_close_probes"]+=1
            try:
                check=win.DuplicateHandle(broker,handle,own,0x80,False,0)
            except OSError as error:
                if error.winerror==6:
                    return True
                raise
            metrics["probe_closes"]+=1
            win.CloseHandle(check)
            return False
        def reply_wire(body):
            metrics["writes"]+=len(body)
            return win.WriteFile(reply_w,body)==(len(body),0)
        sources=tuple((source_handles[row["identity"]],row) for row in held_rows)
        state=issuer_type(sources,verify_recipient=verify_recipient,verify_source=verify_source,
                          duplicate_readonly=duplicate,confirm_retired=retired,write_reply=reply_wire)
        kernel=ctypes.WinDLL(r"C:\Windows\System32\kernel32.dll",use_last_error=True)
        peek=kernel.PeekNamedPipe
        peek.argtypes=(wintypes.HANDLE,ctypes.c_void_p,wintypes.DWORD,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_void_p)
        peek.restype=wintypes.BOOL
        failure=None
        try:
            packet=len(offer).to_bytes(4,"little")+offer
            need(win.WriteFile(offer_server,packet)==(len(packet),0),"V776_PARENT_OFFER_WRITE")
            raw=base["canonical"]({"frame":grant.decode("ascii")})+b"\n"
            need(issuer.stdin.write(raw)==len(raw),"V776_FIXTURE_ISSUER_SEND")
            issuer.stdin.flush()
            need(authority["relay"](reader,issuer,issuer_trace)==
                 {"phase":"FRAME_WRITTEN","frame_sha256":sha256(grant).hexdigest(),"wire_bytes":len(grant)+4},
                 "V776_FIXTURE_ISSUER_OBSERVED")
            need(recipient.stdin.write(b"X")==1,"V776_WORKER_START_RELEASE")
            recipient.stdin.close()
            recipient.stdin=None
            for n in range(1,len(sources)+1):
                for verb in (b"N",b"C"):
                    frame=base["read_ack"](peek,request_r,metrics)
                    need(frame==verb+n.to_bytes(4,"little"),"V776_SERIAL_PHASE")
                    state.handle_request(frame)
            need(state.observation()["state"]=="ALL_LEASES_RELEASED","V776_ALL_LIVE_LEASES_CLOSED")
        except Exception as error:
            failure=type(error).__name__+":"+str(error)[:256]
            if recipient.stdin is not None and not recipient.stdin.closed:
                recipient.stdin.close()
                recipient.stdin=None
            keep.close()
        w,wstdout,wstderr=close_and_capture(recipient,recipient_birth,pull)
        i,istdout,istderr=close_and_capture(issuer,issuer_birth,pull,b"X")
        i["stdout_base64"]=base64.b64encode(b"".join(issuer_trace)+istdout).decode("ascii")
        tail={"receiver":w,"senders":[i],"issuer_window":state.observation(),"meters":metrics,
              "parent":parent,"offer_frame_bytes":len(offer)+4,"grant_frame_bytes":len(grant)+4}
        if failure is not None or w["timed_out"] or i["timed_out"] or w["exit_code"]!=0 or i["exit_code"]!=0 or wstderr or istderr:
            save(HERE/"fixture_unknown.actual.json",{"state":"UNKNOWN_NO_RETRY","issue":failure,
                "actual":tail,"formal_R56_starts":0})
            raise RuntimeError("V776_FIXTURE_STOP_RETAINED")
    tail["outcome"]=json.loads(wstdout)
    need(tail["outcome"]["state"]=="ACCEPTED_FIXTURE" and tail["outcome"]["image_proof"]["acquired_leases"]==17
         and tail["outcome"]["image_proof"]["all_leases_closed"] and tail["outcome"]["original_stdio_preserved"],
         "V776_COMPLETE_CURRENT_WORKER")
    return tail


def main():
    intent=HERE/"fixture.execution.intent.json"
    need(not intent.exists(),"V776_ALREADY_ATTEMPTED")
    base=defs(V755/"check_protected_v753_resolver.py","d1acb42f739c226740bb8fb8f8f068d9e9e44a38acf86de078feca8597e5753e")
    workload=defs(V760/"check_current_w.py","85a29c2e461f2c1ea6da1e519c6220b1212bfd8250be5a5cc40bd2eacee0159a")
    authority_path=ROOT/"G2_V750_R56_DUAL_ORIGIN_GRANT_RESOLVER_V1/check_dual_origin_grant.py"
    authority=defs(authority_path,"78079456aa32245ff5d4c1a6dc01ef8ad2acaf7516a3f043beeed67c7f1f4b8f")
    issuer=defs(V773/"issuer_serial_window.py","9d79bceb61531a8242e984a04eca4054e293759b6fda8d02c13920253a3a2c6e")
    catalogue=json.loads(exact(BUILD/"candidate_source_set.json",
                               "1acb31734cced3b0254b4d393ba004bdaa03445308ec558cef61683a36838756"))
    fixed={Path(row["path"]).name:row for row in catalogue["files"]}
    need(not catalogue["formal_loader_enabled"] and len(fixed)==22,"V776_FIXED_BUILD")
    for row in fixed.values():
        need(Path(row["path"]).parent==STAGED,"V776_STAGED_SCOPE")
        need(len(exact(Path(row["path"]),row["sha256"],row["bytes"]))==row["bytes"],"V776_EXACT_STAGED_LENGTH")
    build_abi=fixed["g2_platform_abi.cp312-win_amd64.pyd"]
    need(Path(build_abi["path"]).parent==STAGED,"V776_PHYSICAL_ABI_SOURCE")
    script=w_script(base,workload,fixed["targeted_validator.py"])
    v740=ROOT/"G2_V740_R56_SHARED_LIVE_IMAGE_CUSTODY_V1"
    holder=defs(v740/"check_shared_image_custody.py","a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c")
    history=json.loads(exact(v740/"shared_image_custody.actual.json",
                              "2b424c47b4b533ac543c0f9a635bd4ee0f08209207ef150d3c5f5f33d5a7f659"))
    prior=json.loads(exact(ROOT/"G2_V760_R56_CURRENT_W_T01_AND_SUITE_ACTUAL_V1.json",
                           "5932d0b8257c373ba04d160896a6008b48b4a3e653a8fbe5996373d12cd4dfe0",4958))
    old=json.loads(exact(Path(prior["raw"]["path"]),prior["raw"]["sha256"]))
    six={row["module"]:{k:row[k] for k in ("path","identity","bytes","sha256")} for row in old["T01_holder"]}
    need(len(six)==6,"V776_EXACT_T01_SET")
    with ExitStack() as held:
        original_abi_name="g2_platform_abi.cp312-win_amd64.pyd"
        other=[row for row in history["holders"] if Path(row["path"]).name!=original_abi_name]
        rows,sources,requested=base["original_set"](holder,other,STAGED,held)
        need(len(rows)==16,"V776_16_UNCHANGED_MAPPED_ORIGINALS")
        source_fd,source_handle=holder["original_source"](held,Path(build_abi["path"]))
        mapped_abi,meter=holder["check_body"](source_fd,source_handle)
        need((mapped_abi["bytes"],mapped_abi["sha256"])==(build_abi["bytes"],build_abi["sha256"]),
             "V776_SAME_REBUILT_ABI_ORIGINAL")
        rows.append({"path":build_abi["path"],**mapped_abi})
        rows.sort(key=lambda item:item["path"].casefold())
        sources[mapped_abi["identity"]]=source_handle
        requested+=meter["body_and_EOF_requested"]
        pinned_t01=[]
        for name,row in six.items():
            fd,handle=holder["original_source"](held,Path(row["path"]))
            actual,meter=holder["check_body"](fd,handle,row)
            pinned_t01.append((handle,{"module":name,"path":row["path"],**actual,**meter}))
        need(len(rows)==17 and len(set(sources)|{r["identity"] for _,r in pinned_t01})==23,"V776_23_HELD_ORIGINALS")
        save(intent,{"formal_R56_starts":0,"ordinary_W_max":1,"ordinary_issuer_fixture_max":1,
                     "automatic_retries":0,"child_script_sha256":sha256(script.encode()).hexdigest()})
        result=run(rows,sources,fixed["direct_loader.py"],script,base,holder,authority,issuer["IssuerSerialWindow"])
        need(all(holder["file_id"](handle)==row["identity"] for handle,row in pinned_t01)
             and all(holder["file_id"](handle)==key for key,handle in sources.items()),"V776_SAME_HELD_AT_TERMINAL")
    try:
        archive=workload["archive"]
        archive.__globals__["HERE"]=HERE
        independent=archive(result,six)
    except Exception as error:
        save(HERE/"fixture_join_unknown.actual.json",{"state":"UNKNOWN_NO_RETRY",
             "issue":str(error)[:256],"actual":result,"formal_R56_starts":0})
        raise
    save(HERE/"authenticated_same_w.actual.json",{
        "state":"PASS_R56_STAGED_V776_AUTHENTICATED_SAME_W_AND_ISSUER_LEASES",
        "run":result,"independent_inventory":independent,
        "source_lease_originals":len(rows),"source_holder_body_and_EOF_requests":requested,
        "T01_source_hold":[row for _,row in pinned_t01],"all_source_originals_released":True,
        "ordinary_W_count":1,"ordinary_issuer_fixture_count":1,"formal_R56_starts":0,
        "protected_writes":0,"credential_reads":0,"automatic_retries":0,
    })
    print("PASS_R56_STAGED_V776_AUTHENTICATED_SAME_W_AND_ISSUER_LEASES")


if __name__=="__main__":
    main()
