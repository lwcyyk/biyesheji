"""Exercise fixed read-only source handoff to two owned ordinary recipients."""

import _winapi as win
from contextlib import ExitStack
import ctypes
from ctypes import wintypes
from hashlib import sha256
import json
from pathlib import Path
import runpy
import subprocess
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
CODE=Path(r"D:\G2-CC02-FormalHostCode-V1")
PY=CODE/"G2_R56_PY312_V2/python.exe"
READ_ONLY=0x120089
QUERY_WAIT_DUP=0x101040


def need(condition,issue):
    if not condition:
        raise RuntimeError(issue)


def exact(path,digest,limit=65536):
    with path.open("rb",buffering=0) as stream:
        raw=stream.read(limit+1)
    need(len(raw)<=limit and sha256(raw).hexdigest()==digest,"V773_PIN:"+path.name)
    return raw


def archive(path,raw):
    with path.open("xb") as stream:
        need(stream.write(raw)==len(raw),"V773_ARCHIVE_WRITE")
    return {"path":str(path),"bytes":len(raw),"sha256":sha256(raw).hexdigest()}


def save(path,value):
    return archive(path,(json.dumps(value,ensure_ascii=False,indent=2)+"\n").encode("utf-8"))


def send(pipe,body):
    return win.WriteFile(pipe,body)==(len(body),0)


def receive_exact(pipe,width):
    out=bytearray()
    while len(out)<width:
        part,status=win.ReadFile(pipe,width-len(out))
        need(status==0 and bool(part),"V773_FIXTURE_PIPE_EOF")
        out.extend(part)
    return bytes(out)


def fixture_recipient(mode,reply,request,count):
    need(Path(sys.executable)==PY and sys.version_info[:2]==(3,12) and sys.flags.isolated
         and sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode,"V773_RECEIVER_RUNTIME")
    need(sys.stdin.buffer.read(1)==b"X" and sys.stdin.buffer.read(1)==b"","V773_ORIGINAL_STDIN")
    original_closes=0
    try:
        for n in range(1,count+1):
            index=n.to_bytes(4,"little")
            need(send(request,b"N"+index),"V773_RECEIVER_NEXT")
            grant=receive_exact(reply,12)
            need(grant[:4]==index,"V773_RECEIVER_ORDINAL")
            handle=int.from_bytes(grant[4:],"little")
            need(handle>0,"V773_RECEIVER_COPY")
            if mode=="early_close_ack":
                need(n==1 and send(request,b"C"+index),"V773_EARLY_CONTROL")
                need(receive_exact(reply,12)==b"\0"*12,"V773_FIXTURE_REFUSAL_RELEASE")
                win.CloseHandle(handle)
                original_closes+=1
                break
            win.CloseHandle(handle)
            original_closes+=1
            need(send(request,b"C"+index),"V773_RECEIVER_CLOSE_ACK")
    finally:
        win.CloseHandle(reply)
        win.CloseHandle(request)
    print(json.dumps({"mode":mode,"local_close_returns":original_closes,"formal_role_called":False},separators=(",",":")))


def fixture_sources(held):
    fixture=ROOT/"G2_V755_PUBLICATION_READBACK_AND_PHYSICAL_ROUTE_V1/check_protected_v753_resolver.py"
    exact(fixture,"d1acb42f739c226740bb8fb8f8f068d9e9e44a38acf86de078feca8597e5753e")
    foundation=runpy.run_path(str(fixture))
    base=ROOT/"G2_V740_R56_SHARED_LIVE_IMAGE_CUSTODY_V1"
    history=json.loads(exact(base/"shared_image_custody.actual.json",
                              "2b424c47b4b533ac543c0f9a635bd4ee0f08209207ef150d3c5f5f33d5a7f659",124331))
    source=base/"check_shared_image_custody.py"
    exact(source,"a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c")
    helpers=runpy.run_path(str(source))
    rows,handles,requested=foundation["original_set"](helpers,history["holders"],CODE/"G2_R56_DIRECT_SOURCE_V753",held)
    return tuple((handles[row["identity"]],row) for row in rows),requested,helpers["file_id"],foundation["read_ack"]


def run(mode,sources,identity,read_ack,pull,issuer_class):
    own=win.GetCurrentProcess()
    operations={"recipient_live_checks":0,"source_identity_checks":0,"readonly_copies":0,
                "remote_close_probes":0,"local_probe_closes":0,"request_reads":0,"reply_writes":0,
                "peeks":0,"reads":0,"writes":0}
    with ExitStack() as wrap, ExitStack() as inherited:
        rr,rw=win.CreatePipe(None,4096)
        qr,qw=win.CreatePipe(None,4096)
        for h in (rr,qw):
            inherited.callback(win.CloseHandle,h)
        for h in (qr,rw):
            wrap.callback(win.CloseHandle,h)
        def child_copy(h,mask):
            result=win.DuplicateHandle(own,h,own,mask,True,0)
            inherited.callback(win.CloseHandle,result)
            return result
        response=child_copy(rr,READ_ONLY)
        request=child_copy(qw,0x120116)
        command=[str(PY),"-I","-S","-B","-u","-X","utf8",str(Path(__file__)),
                 "--recipient",mode,str(response),str(request),str(len(sources))]
        pi=subprocess.STARTUPINFO(lpAttributeList={"handle_list":[response,request]})
        p=subprocess.Popen(command,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                           startupinfo=pi,creationflags=subprocess.DETACHED_PROCESS,close_fds=True)
        inherited.close()
        creation=int(p._handle)
        birth=pull["live_birth"](creation)
        broker=win.DuplicateHandle(own,creation,own,QUERY_WAIT_DUP,False,0)
        wrap.callback(win.CloseHandle,broker)
        need(pull["granted_access"](broker)==QUERY_WAIT_DUP and pull["live_birth"](broker)==birth,
             "V773_OWNED_RECIPIENT_CAPABILITY")
        def same_recipient():
            operations["recipient_live_checks"]+=1
            return pull["live_birth"](broker)==birth
        def same_source(handle,row):
            operations["source_identity_checks"]+=1
            return identity(handle)==row["identity"]
        def duplicate_readonly(handle):
            operations["readonly_copies"]+=1
            return win.DuplicateHandle(own,handle,broker,READ_ONLY,False,0)
        def retired(handle):
            operations["remote_close_probes"]+=1
            try:
                pending=win.DuplicateHandle(broker,handle,own,0x80,False,0)
            except OSError as error:
                if error.winerror==6:
                    return True
                raise
            win.CloseHandle(pending)
            operations["local_probe_closes"]+=1
            return False
        def write_reply(body):
            operations["reply_writes"]+=1
            operations["writes"]+=len(body)
            return send(rw,body)
        window=issuer_class(sources,verify_recipient=same_recipient,verify_source=same_source,
                            duplicate_readonly=duplicate_readonly,confirm_retired=retired,write_reply=write_reply)
        kernel=ctypes.WinDLL(r"C:\Windows\System32\kernel32.dll",use_last_error=True)
        peek=kernel.PeekNamedPipe
        peek.argtypes=(wintypes.HANDLE,ctypes.c_void_p,wintypes.DWORD,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_void_p)
        peek.restype=wintypes.BOOL
        need(p.stdin.write(b"X")==1,"V773_START_MARKER")
        p.stdin.close()
        refusal=None
        for n in range(1,len(sources)+1):
            for verb in (b"N",b"C"):
                packet=read_ack(peek,qr,operations)
                operations["request_reads"]+=1
                need(packet==verb+n.to_bytes(4,"little"),"V773_EXPECTED_FIXTURE_FRAME")
                try:
                    window.handle_request(packet)
                except ValueError as error:
                    need(mode=="early_close_ack" and n==1 and verb==b"C" and
                         str(error)=="R56_ISSUER_REMOTE_CLOSE_UNCONFIRMED","V773_EXPECTED_CLOSE_REFUSAL")
                    refusal=str(error)
                    need(send(rw,b"\0"*12),"V773_FIXTURE_RELEASE_AFTER_REFUSAL")
                    break
            if refusal is not None:
                break
        final=window.observation()
        p.wait(timeout=8)
        terminal=pull["snapshot"](creation)
        out,err=p.stdout.read(4097),p.stderr.read(4097)
        need(len(out)<=4096 and not err and p.stdout.read(1)==p.stderr.read(1)==b"", "V773_CAPTURE")
        p.stdout.close()
        p.stderr.close()
        need(terminal["created"]==birth["created"] and terminal["pid"]==birth["pid"] and
             terminal["exited"]!="0" and p.returncode==0,"V773_SAME_ORIGINAL_TERMINAL")
        p._handle.Close()
    observed=json.loads(out)
    need(observed["mode"]==mode and not observed["formal_role_called"],"V773_OBSERVED_SCOPE")
    if mode=="normal":
        need(final["state"]=="ALL_LEASES_RELEASED" and final["completed"]==len(sources)==17
             and final["outstanding"] is None and observed["local_close_returns"]==17
             and operations["readonly_copies"]==operations["remote_close_probes"]==17,
             "V773_ALL_ACTUAL_CLOSES")
    else:
        need(final["state"]=="UNKNOWN_NO_RETRY" and final["completed"]==0 and operations["readonly_copies"]==1
             and operations["local_probe_closes"]==1 and final["outstanding"]["ordinal"]==1
             and final["outstanding"]["copy_returned"] and observed["local_close_returns"]==1,
             "V773_OUTSTANDING_PRESERVED")
    return {"mode":mode,"refusal":refusal,"window":final,"operations":operations,"birth":birth,
            "terminal":terminal,"exit_code":p.returncode,"original_handle_closed":True,
            "stdout_EOF":True,"stderr_EOF":True,"stdout":archive(HERE/f"{mode}.stdout.raw",out),
            "stderr":archive(HERE/f"{mode}.stderr.raw",err)}


def main():
    intent=HERE/"fixture.execution.intent.json"
    result=HERE/"issuer_window.actual.json"
    need(not intent.exists() and not result.exists(),"V773_ALREADY_ATTEMPTED")
    pull_path=ROOT/"G2_V744_R56_NESTED_ORIGINAL_HANDOFF_V1/nested_original_pull.py"
    exact(pull_path,"2da57b80082196888a32f57bd52745584668d222a3f7c29d6e3d5857b72c30fb")
    pull=runpy.run_path(str(pull_path))
    module=runpy.run_path(str(HERE/"issuer_serial_window.py"))
    with ExitStack() as held:
        sources,requested,identity,read_ack=fixture_sources(held)
        need(len(sources)==17,"V773_FIXED_17_SOURCE_SET")
        save(intent,{"ordinary_recipients_max":2,"formal_R56_starts":0,"automatic_retries":0})
        observations=[]
        try:
            for mode in ("normal","early_close_ack"):
                observations.append(run(mode,sources,identity,read_ack,pull,module["IssuerSerialWindow"]))
        except BaseException as error:
            save(HERE/"fixture.stopped.actual.json",{"state":"UNKNOWN_NO_RETRY","retained_cases":observations,
                 "issue":str(error)[:256],"formal_R56_starts":0})
            raise
        need(all(identity(handle)==row["identity"] for handle,row in sources),"V773_ORIGINAL_SOURCES_TERMINAL")
    save(result,{"state":"PASS_R56_ORDINARY_ISSUER_SERIAL_LEASE_CUSTODY",
                 "cases":observations,"source_holders_closed":True,"source_body_and_EOF_requested":requested,
                 "ordinary_recipients":2,"formal_R56_starts":0,"protected_writes":0,"credential_reads":0,
                 "scope":"Real exact protected fixture source handles and ordinary recipient originals. "
                         "The approved issuer, sender authentication, formal roles and their resource scopes remain separate."})
    print("PASS_R56_ORDINARY_ISSUER_SERIAL_LEASE_CUSTODY")


if __name__=="__main__":
    if len(sys.argv)==6 and sys.argv[1]=="--recipient":
        fixture_recipient(sys.argv[2],*(int(value) for value in sys.argv[3:]))
    else:
        need(len(sys.argv)==1,"V773_ARGS")
        main()
