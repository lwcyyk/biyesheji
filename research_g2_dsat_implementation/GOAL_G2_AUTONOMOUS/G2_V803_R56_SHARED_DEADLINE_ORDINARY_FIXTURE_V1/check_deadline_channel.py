"""Exercise the shared deadline on one ordinary 17-source close window."""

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
import time

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
CODE=Path(r"D:\G2-CC02-FormalHostCode-V1")
PY=CODE/"G2_R56_PY312_V2/python.exe"
READ_ONLY=0x120089
FINAL_RELEASE=b"CLOSE-OK"
QUERY_WAIT_DUP=0x101040


def need(condition,issue):
    if not condition:
        raise RuntimeError(issue)


def exact(path,digest,limit=65536):
    with path.open("rb",buffering=0) as stream:
        raw=stream.read(limit+1)
    need(len(raw)<=limit and sha256(raw).hexdigest()==digest,"V803_PIN:"+path.name)
    return raw


def archive(path,raw):
    with path.open("xb") as stream:
        need(stream.write(raw)==len(raw),"V803_ARCHIVE_WRITE")
    return {"path":str(path),"bytes":len(raw),"sha256":sha256(raw).hexdigest()}


def save(path,value):
    return archive(path,(json.dumps(value,ensure_ascii=False,indent=2)+"\n").encode("utf-8"))


def send(pipe,body):
    return win.WriteFile(pipe,body)==(len(body),0)


def receive_exact(pipe,width):
    out=bytearray()
    while len(out)<width:
        part,status=win.ReadFile(pipe,width-len(out))
        need(status==0 and bool(part),"V803_FIXTURE_PIPE_EOF")
        out.extend(part)
    return bytes(out)


def fixture_recipient(mode,reply,request,count):
    need(Path(sys.executable)==PY and sys.version_info[:2]==(3,12) and sys.flags.isolated
         and sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode,"V803_RECEIVER_RUNTIME")
    need(sys.stdin.buffer.read(1)==b"X" and sys.stdin.buffer.read(1)==b"","V803_ORIGINAL_STDIN")
    original_closes=0
    try:
        for n in range(1,count+1):
            index=n.to_bytes(4,"little")
            need(send(request,b"N"+index),"V803_RECEIVER_NEXT")
            grant=receive_exact(reply,12)
            need(grant[:4]==index,"V803_RECEIVER_ORDINAL")
            handle=int.from_bytes(grant[4:],"little")
            need(handle>0,"V803_RECEIVER_COPY")
            win.CloseHandle(handle)
            original_closes+=1
            need(send(request,b"C"+index),"V803_RECEIVER_CLOSE_ACK")
        need(receive_exact(reply,12)==count.to_bytes(4,"little")+FINAL_RELEASE,"V803_RECEIVER_FINAL_RELEASE")
    finally:
        win.CloseHandle(reply)
        win.CloseHandle(request)
    print(json.dumps({"mode":mode,"local_close_returns":original_closes,"final_release_received":True,"formal_role_called":False},separators=(",",":")))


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
    current_path=ROOT/"G2_V778_PROTECTED_READBACK_ROUTE_JOIN_V1/r56.physical_route_binding.json"
    current=json.loads(exact(current_path,"c70320d64014749f958ddcf7eeda13472ddbe08926016d9f9b52538274f4b790"))
    abi_leaf="g2_platform_abi.cp312-win_amd64.pyd"
    expected=current["roles"]["files"][abi_leaf]
    rows_from_history=[row if Path(row["path"]).name!=abi_leaf else {**row,"bytes":expected["bytes"],"sha256":expected["sha256"]}
                       for row in history["holders"]]
    folder=CODE/"G2_R56_DIRECT_SOURCE_V776"
    need(folder/abi_leaf==Path(expected["path"]) and not current["formal_dispatch_allowed"],"V803_CURRENT_ABI_SCOPE")
    rows,handles,requested=foundation["original_set"](helpers,rows_from_history,folder,held)
    actual,=(row for row in rows if Path(row["path"]).name==abi_leaf)
    need(all(actual[key]==expected[key] for key in ("path","sha256","bytes","identity")), "V803_CURRENT_ABI_PHYSICAL_ORIGINAL")
    return tuple((handles[row["identity"]],row) for row in rows),requested,helpers["file_id"]


def run(mode,sources,identity,pull,issuer_class,channel_type):
    own=win.GetCurrentProcess()
    operations={"recipient_live_checks":0,"source_identity_checks":0,"readonly_copies":0,
                "remote_close_probes":0,"local_probe_closes":0,"request_reads":0,"reply_writes":0,
                "peeks":0,"reads":0,"writes":0,"final_release_writes":0,"final_release_bytes":0}
    need(mode=="normal", "V803_NORMAL_ONLY")
    with ExitStack() as wrap, ExitStack() as inherited, ExitStack() as reply_writer:
        rr,rw=win.CreatePipe(None,4096)
        qr,qw=win.CreatePipe(None,4096)
        for h in (rr,qw):
            inherited.callback(win.CloseHandle,h)
        wrap.callback(win.CloseHandle,qr)
        reply_writer.callback(win.CloseHandle,rw)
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
                           startupinfo=pi,creationflags=subprocess.DETACHED_PROCESS,close_fds=True,
                           env={"SystemRoot":r"C:\Windows","WINDIR":r"C:\Windows"})
        inherited.close()
        creation=int(p._handle)
        birth=pull["live_birth"](creation)
        broker=win.DuplicateHandle(own,creation,own,QUERY_WAIT_DUP,False,0)
        wrap.callback(win.CloseHandle,broker)
        need(pull["granted_access"](broker)==QUERY_WAIT_DUP and pull["live_birth"](broker)==birth,
             "V803_OWNED_RECIPIENT_CAPABILITY")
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
        # The one deadline covers the release marker, all request reads, and final notice.
        started = time.monotonic()
        deadline = started + 8
        lease_channel = None
        admission = {"PeekNamedPipe": 0, "ReadFile": 0, "FinalReleaseWriteFile": 0}
        admitted = {"PeekNamedPipe": 4096, "ReadFile": 170, "FinalReleaseWriteFile": 12}

        def reserve(operation, width):
            if admission[operation] + width > admitted[operation]:
                return False
            admission[operation] += width
            return True

        def available(until):
            need(time.monotonic() < until, "V803_ACTUAL_PEEK_DEADLINE")
            count = wintypes.DWORD()
            need(peek(qr,None,0,None,ctypes.byref(count),None), "V803_ACTUAL_PEEK")
            return count.value

        def read_packet(width,until):
            need(time.monotonic() < until, "V803_ACTUAL_READ_DEADLINE")
            body,status=win.ReadFile(qr,width)
            need(status==0,"V803_ACTUAL_REQUEST_READ")
            return body

        def finish_packet(body,until):
            need(time.monotonic() < until and body==len(sources).to_bytes(4,"little")+FINAL_RELEASE,
                 "V803_ACTUAL_FINAL_SCOPE")
            operations["final_release_writes"]+=1
            operations["final_release_bytes"]+=len(body)
            return send(rw,body)

        issue=None
        try:
            need(p.stdin.write(b"X")==1,"V803_START_MARKER")
            p.stdin.close()
            lease_channel=channel_type(window,deadline=deadline,poll_limit=1024,now=time.monotonic,pause=time.sleep,
                                      reserve=reserve,peek=available,read=read_packet,finish=finish_packet).run_once()
            operations["request_reads"]=lease_channel["read_calls"]
            operations["peeks"]=lease_channel["peeks"]
            operations["reads"]=lease_channel["read_requested"]
            if lease_channel["state"]!="ALL_LEASES_RELEASED_AND_NOTIFIED":
                issue=lease_channel["issue"]
            lease_channel["elapsed_seconds"]=time.monotonic()-started
            lease_channel["admitted_requested_bytes"]=admission
        except Exception as err:
            issue=type(err).__name__+":"+str(err)[:200]
        finally:
            if not p.stdin.closed:
                p.stdin.close()
            reply_writer.close()
        final=window.observation()
        delayed=False
        while True:
            try:
                p.wait(timeout=8)
                break
            except subprocess.TimeoutExpired:
                if not delayed:
                    save(HERE/"fixture.wait_overrun.json",{"birth":birth,"state":"LIVE_ORIGINAL_RETAINED"})
                delayed=True
        terminal=pull["snapshot"](creation)
        out,err=p.stdout.read(4097),p.stderr.read(4097)
        out_eof=len(out)<=4096 and p.stdout.read(1)==b""
        err_eof=len(err)<=4096 and p.stderr.read(1)==b""
        p.stdout.close()
        p.stderr.close()
        p._handle.Close()
    capture={"mode":mode,"issue":issue,"window":final,"operations":operations,"birth":birth,
             "terminal":terminal,"exit_code":p.returncode,"original_handle_closed":True,"channel":lease_channel,
             "stdout_EOF":out_eof,"stderr_EOF":err_eof,"delayed":delayed,
             "stdout":archive(HERE/"normal.stdout.raw",out),"stderr":archive(HERE/"normal.stderr.raw",err)}
    save(HERE/"normal.terminal.actual.json",capture)
    need(issue is None and lease_channel is not None and lease_channel["state"]=="ALL_LEASES_RELEASED_AND_NOTIFIED" and
         not delayed and out_eof and err_eof and not err and p.returncode==0 and
         terminal["created"]==birth["created"] and terminal["pid"]==birth["pid"] and terminal["exited"]!="0",
         "V803_SAME_ORIGINAL_TERMINAL")
    observed=json.loads(out)
    need(observed["mode"]==mode and not observed["formal_role_called"] and observed["final_release_received"] is True and
         observed["local_close_returns"]==17 and operations["recipient_live_checks"]==68 and
         operations["readonly_copies"]==operations["remote_close_probes"]==17 and
         operations["final_release_writes"]==1 and operations["local_probe_closes"]==0,
         "V803_COMPLETE_LIVE_POST_CLOSE_AND_RELEASE")
    return capture


def main():
    intent=HERE/"fixture.execution.intent.json"
    result=HERE/"issuer_window.actual.json"
    need(not intent.exists() and not result.exists(),"V803_ALREADY_ATTEMPTED")
    pull_path=ROOT/"G2_V744_R56_NESTED_ORIGINAL_HANDOFF_V1/nested_original_pull.py"
    exact(pull_path,"2da57b80082196888a32f57bd52745584668d222a3f7c29d6e3d5857b72c30fb")
    pull=runpy.run_path(str(pull_path))
    issuer=ROOT/"G2_V790_R56_ISSUER_POST_PROBE_CUSTODY_V1/issuer_serial_window_v790.py"
    exact(issuer,"b7d1bb65d14057f5f5788e721818e0bc72d38b4da9cf2702039038d63a72991e")
    module=runpy.run_path(str(issuer))
    shared_path=Path('D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_V800_R56_ISSUER_SHARED_DEADLINE_V1\\issuer_channel.py')
    shared=exact(shared_path,'dbeb5075ab894cd1025c0d3336127c5c615414d29c18b194cc466f5172e44183',4379)
    channel={"__file__":str(shared_path),"__name__":"_v803_deadline_channel"}
    exec(compile(shared,str(shared_path),"exec",dont_inherit=True),channel)
    with ExitStack() as held:
        sources,requested,identity=fixture_sources(held)
        need(len(sources)==17,"V803_FIXED_17_SOURCE_SET")
        save(intent,{"ordinary_recipients_max":1,"formal_R56_starts":0,"automatic_retries":0})
        observations=[]
        try:
            observations.append(run("normal",sources,identity,pull,module["IssuerSerialWindow"],channel["IssuerChannel"]))
        except BaseException as error:
            save(HERE/"fixture.stopped.actual.json",{"state":"UNKNOWN_NO_RETRY","retained_cases":observations,
                 "issue":str(error)[:256],"formal_R56_starts":0})
            raise
        need(all(identity(handle)==row["identity"] for handle,row in sources),"V803_ORIGINAL_SOURCES_TERMINAL")
    save(result,{"state":"PASS_R56_ORDINARY_SHARED_DEADLINE_FINAL_RELEASE",
                 "cases":observations,"source_holders_closed":True,"source_body_and_EOF_requested":requested,
                 "ordinary_recipients":1,"formal_R56_starts":0,"protected_writes":0,"credential_reads":0,
                 "scope":"Real exact protected fixture source handles and ordinary recipient originals. "
                         "The approved issuer, sender authentication, formal roles and their resource scopes remain separate."})
    print("PASS_R56_ORDINARY_SHARED_DEADLINE_FINAL_RELEASE")


if __name__=="__main__":
    if len(sys.argv)==6 and sys.argv[1]=="--recipient":
        fixture_recipient(sys.argv[2],*(int(value) for value in sys.argv[3:]))
    else:
        need(len(sys.argv)==1,"V803_ARGS")
        main()
