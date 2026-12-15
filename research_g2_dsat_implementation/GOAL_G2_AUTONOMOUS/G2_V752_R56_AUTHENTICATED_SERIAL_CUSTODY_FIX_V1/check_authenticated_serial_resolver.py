"""Compose the exact staged resolver, two real senders, and real serial leases."""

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
import time
from uuid import uuid4


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
V739 = ROOT / "G2_V739_R56_CURRENT_ROLE_BOOTSTRAP_SOURCE_CENSUS_V1"
V740 = ROOT / "G2_V740_R56_SHARED_LIVE_IMAGE_CUSTODY_V1"
V749 = ROOT / "G2_V749_R56_SERIAL_ADMISSION_SUCCESSOR_BUILD_V1"
V750 = ROOT / "G2_V750_R56_DUAL_ORIGIN_GRANT_RESOLVER_V1"
EPOCH = "751".rjust(64, "0")
CAP = 65536
CHILD = r"""
import json,sys,time,_winapi
from _sha2 import sha256

config=json.loads(sys.argv[1])
with open(config['loader'],'rb',buffering=0) as source:
    body=source.read(config['loader_bytes']+1)
if len(body)!=config['loader_bytes'] or sha256(body).hexdigest()!=config['loader_sha256']:
    raise RuntimeError('V751_FIXTURE_EXACT_LOADER')
loader={'__name__':'_fixture_v751_loader','__file__':config['loader']}
exec(compile(body,config['loader'],'exec'),loader)
if loader['_QUALIFIED_LOADER_READY'] is not False or sys.stdin.buffer.read(1)!=b'X' or sys.stdin.buffer.read(1)!=b'':
    raise RuntimeError('V751_FIXTURE_STDIN_OR_GATE')
loader['_ROOT']=config['loader'].rsplit('\\',1)[0]
used={'grant_native_calls':0,'grant_body_requests':0,'grant_metadata_requests':0,'source_requests':0,
      'source_reads':0,'source_writes':0,'budget_reservations':[]}
native=None

def charge(name,width):
    used['grant_native_calls']+=1
    used['grant_body_requests' if name=='grant.ReadFile' else 'grant_metadata_requests']+=width
    return used['grant_native_calls']<=1059

def call(name,*args):
    f=native.Frame()
    native.invoke(f,native.API_NAMES.index(name),args)
    r=f.snapshot()
    if r['stage']!=2: raise RuntimeError('V751_FIXTURE_NATIVE_RETURN')
    f.ack()
    return r['raw_return']

def live(handle):
    times=[bytearray(8) for _ in range(4)]
    if call('GetProcessTimes',handle,*times)!=1 or any(times[1]) or call('WaitForSingleObject',handle,0)!=258:
        raise RuntimeError('V751_FIXTURE_ORIGINAL_LIVE')
    return {'pid':call('GetProcessId',handle),'created':str(int.from_bytes(times[0],'little'))}

def originals():
    return {'holder':live(config['holder_original']),'recipient':live(call('GetCurrentProcess'))}

def reserve_window(wanted):
    used['budget_reservations'].append(wanted)
    return wanted=={'native_calls':207,'native_metadata_read_bytes':43548,'simultaneous_source_handles':2,'source_transfers':17}

def request(tag,ordinal):
    body=tag+ordinal.to_bytes(4,'little')
    used['source_writes']+=len(body)
    if _winapi.WriteFile(config['serial_request'],body)!=(len(body),0):
        raise RuntimeError('V751_FIXTURE_SERIAL_SEND')

def acquire(ordinal,row):
    request(b'N',ordinal)
    used['source_requests']+=1
    data=bytearray()
    while len(data)<12:
        size=12-len(data)
        piece,status=_winapi.ReadFile(config['serial_reply'],size)
        used['source_reads']+=size
        if status!=0 or not piece: raise RuntimeError('V751_FIXTURE_SERIAL_RECEIVE')
        data.extend(piece)
    if int.from_bytes(data[:4],'little')!=ordinal: raise RuntimeError('V751_FIXTURE_SERIAL_ORDINAL')
    return int.from_bytes(data[4:],'little')

def release(ordinal,row):
    request(b'C',ordinal)

resolver=AuthenticatedSerialResolver(role='W',expected_window=config['window'],reader_type=GrantReader,
    reader_arguments={'read_pipe':_winapi.ReadFile,'reserve':charge,'parent_original':config['parent_original'],
      'issuer_original':config['issuer_original'],'parent_birth':config['parent_birth'],'issuer_birth':config['issuer_birth'],
      'maximum_polls':256,'deadline':time.monotonic()+10},
    serial_routes={'observe_originals':originals,'reserve_serial_window':reserve_window,'acquire_source':acquire,'release_source':release},
    descendant_control=None)

def install_resolver(role,window,abi):
    global native
    native=abi
    try:
        return resolver(role,window,abi)
    finally:
        for value in (config['window']['offer_reader'],config['window']['grant_reader'],
                      config['parent_original'],config['issuer_original']):
            _winapi.CloseHandle(value)

args=['--r56-shared-edge',config['window']['attempt'],str(config['window']['offer_reader']),str(config['window']['grant_reader']),
      '--fixture-original-argv']
result={}
try:
    target,read_charge=loader['prepare']('W',role_arguments=args,resolve_shared_edge=install_resolver)
    if target._prepared_role_arguments!=['--fixture-original-argv']: raise RuntimeError('V751_FIXTURE_ORIGINAL_ARGV')
    target.runtime()
    coverage=target._DIRECT_COMPONENTS['shared_runtime_catalogue']
    mapper=sys.modules['serial_image_consumer']
    original=mapper.verify_serial_images
    captures=[]
    def capture(*args):
        observed=original(*args)
        captures.append(target.json.loads(target.json.dumps(observed)))
        return observed
    def refuse_body(row): raise RuntimeError('V751_FIXTURE_SHARED_BODY_READ')
    mapper.verify_serial_images=capture
    try:
        coverage.read_catalogue('W',config['certificate'],config['source_rows'],refuse_body)
        coverage.before_success_receipt()
    finally:
        mapper.verify_serial_images=original
    if len(captures)!=1 or coverage.state!='ROLE_SUCCESS_CUSTODY_CHECKED':raise RuntimeError('V751_FIXTURE_SERIAL_COMPLETION')
    result={'state':'ACCEPTED_FIXTURE','image_proof':captures[0],'loader_charge':read_charge}
except ValueError as error:
    result={'state':'REFUSED_FIXTURE','issue':str(error)}
finally:
    for value in (config['holder_original'],config['serial_reply'],config['serial_request']):
        _winapi.CloseHandle(value)
result.update(resolver=resolver.state,used=used,original_stdio_preserved=True)
print(json.dumps(result,ensure_ascii=True),flush=True)
"""


def need(ok, label):
    if not ok:
        raise ValueError(label)


def canonical(value):
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":")).encode("ascii")


def pinned(path, sha):
    raw=path.read_bytes()
    need(sha256(raw).hexdigest()==sha,"V751_FIXTURE_EXACT_INPUT")
    return raw


def original_set(held, old, folder, opened):
    rows=[]
    sources={}
    total=0
    for expected in old:
        path=Path(expected["path"])
        if path.name=="g2_platform_abi.cp312-win_amd64.pyd":
            path=folder/path.name
            pin=None
        else:
            pin=expected
        fd, handle=held["original_source"](opened,path)
        current, meter=held["check_body"](fd,handle,pin)
        need((current["bytes"],current["sha256"])==(expected["bytes"],expected["sha256"]),"V751_STAGED_ABI_REBIND")
        source={"path":str(path),**current}
        rows.append(source)
        sources[current["identity"]]=handle
        total+=meter["body_and_EOF_requested"]
    rows.sort(key=lambda row:row["path"].casefold())
    return rows,sources,total


def read_ack(peek, handle, state):
    end=time.monotonic()+9
    out=bytearray()
    while len(out)<5:
        need(time.monotonic()<end,"V751_FIXTURE_ACK_DEADLINE")
        current=wintypes.DWORD()
        need(peek(handle,None,0,None,ctypes.byref(current),None),"V751_FIXTURE_ACK_PEEK")
        state["peeks"]+=1
        count=min(5-len(out),current.value)
        if count:
            body,status=win.ReadFile(handle,count)
            need(status==0 and len(body)==count,"V751_FIXTURE_ACK_WIDTH")
            state["reads"]+=count
            out.extend(body)
        else:
            time.sleep(0.002)
    return bytes(out)


def run_role(helpers, rows, sources, loader, child_script, wrong):
    before=helpers["API"]["live_birth"]
    cap=helpers["finish"]
    relay=helpers["relay"]
    endpoints=[r"\\.\pipe\g2-r56-v751-"+uuid4().hex for _ in range(2)]
    senders=[subprocess.Popen([sys.executable,"-I","-S","-B","-u","-X","utf8",str(V750/"check_dual_origin_grant.py"),"--sender",path],
                              stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=8,close_fds=True)
             for path in endpoints]
    born=[before(int(p._handle)) for p in senders]
    traces=[[],[]]
    own=win.GetCurrentProcess()
    k32=ctypes.WinDLL(r"C:\Windows\System32\kernel32.dll",use_last_error=True)
    peek=k32.PeekNamedPipe
    peek.argtypes=(wintypes.HANDLE,ctypes.c_void_p,wintypes.DWORD,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_void_p)
    peek.restype=wintypes.BOOL
    with ThreadPoolExecutor(max_workers=2) as pool, ExitStack() as controller, ExitStack() as inherited:
        def copy(handle,mask):
            value=win.DuplicateHandle(own,handle,own,mask,True,0)
            inherited.callback(win.CloseHandle,value)
            return value
        readers=[]
        witnesses=[]
        for proc,where,trace,stamp in zip(senders,endpoints,traces,born,strict=True):
            need(relay(pool,proc,trace)=={"phase":"LISTENING","process":stamp},"V751_FIXTURE_SENDER_ID")
            value=win.CreateFile(where,0x80000000,0,0,3,0x00110000,0)
            inherited.callback(win.CloseHandle,value)
            readers.append(copy(value,0x120089))
            witnesses.append(copy(int(proc._handle),0x101000))
        expected=list(born)
        if wrong:
            witnesses.reverse()
            expected.reverse()
        serial_r,serial_w=win.CreatePipe(None,4096)
        request_r,request_w=win.CreatePipe(None,4096)
        for value in (serial_r,request_w): inherited.callback(win.CloseHandle,value)
        for value in (serial_w,request_r): controller.callback(win.CloseHandle,value)
        serial_reply=copy(serial_r,0x120089)
        serial_request=copy(request_w,0x120116)
        holder=copy(own,0x101000)
        epoch="751".rjust(64,"0")
        certificate={"path":str(HERE/"INERT_SERIAL_FIXTURE_CERTIFICATE.json"),"sha256":"7"*64,"bytes":64}
        window={"attempt":epoch,"offer_reader":readers[0],"grant_reader":readers[1]}
        config={"loader":loader["path"],"loader_sha256":loader["sha256"],"loader_bytes":loader["bytes"],
                "window":window,"parent_original":witnesses[0],"issuer_original":witnesses[1],
                "parent_birth":expected[0],"issuer_birth":expected[1],"holder_original":holder,
                "serial_reply":serial_reply,"serial_request":serial_request,"certificate":certificate,"source_rows":rows}
        startup=subprocess.STARTUPINFO(lpAttributeList={"handle_list":readers+witnesses+[serial_reply,serial_request,holder]})
        python=helpers["PY312"]
        receiving=subprocess.Popen([str(python),"-I","-S","-B","-u","-X","utf8","-c",child_script,canonical(config).decode("ascii")],
                                    stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=8,
                                    close_fds=True,startupinfo=startup,cwd=str(python.parent))
        inherited.close()
        original=int(receiving._handle)
        receiver_birth=before(original)
        offer=canonical({"schema":"r56-shared-runtime-images/1","role":"W","attempt":epoch,"certificate":certificate,
                         "holder":before(own),"recipient":receiver_birth,"files":rows})
        grant=canonical({"state":"R56_DESCENDANT_GRANT_BOUND","role":"W","attempt":epoch,
                         "recipient":receiver_birth,"offer_sha256":sha256(offer).hexdigest()})
        for proc,payload,trace in zip(senders,(offer,grant),traces,strict=True):
            line=canonical({"frame":payload.decode("ascii")})+b"\n"
            need(proc.stdin.write(line)==len(line),"V751_FIXTURE_FRAME_WRITE")
            proc.stdin.flush()
            need(relay(pool,proc,trace)=={"phase":"FRAME_WRITTEN","frame_sha256":sha256(payload).hexdigest(),
                                        "wire_bytes":len(payload)+4},"V751_FIXTURE_AUTH_FRAMES")
        need(receiving.stdin.write(b"X")==1,"V751_FIXTURE_ORIGINAL_STDIN")
        receiving.stdin.close()
        released=0
        meter={"reads":0,"writes":0,"peeks":0}
        with ThreadPoolExecutor(max_workers=2) as capture:
            out=capture.submit(receiving.stdout.read,65537)
            err=capture.submit(receiving.stderr.read,65537)
            failure = None
            try:
                if not wrong:
                    for ordinal,row in enumerate(rows,1):
                        index=ordinal.to_bytes(4,"little")
                        need(read_ack(peek,request_r,meter)==b"N"+index,"V751_SERIAL_REQUEST_ORDER")
                        need(before(original)==receiver_birth,"V751_SERIAL_ORIGINAL_RECIPIENT")
                        remote=win.DuplicateHandle(own,sources[row["identity"]],original,0x120089,False,0)
                        frame=index+remote.to_bytes(8,"little")
                        need(win.WriteFile(serial_w,frame)==(12,0),"V751_SERIAL_FILE_GRANT")
                        meter["writes"]+=12
                        need(read_ack(peek,request_r,meter)==b"C"+index,"V751_SERIAL_RELEASE_ORDER")
                        try:
                            old=win.DuplicateHandle(original,remote,own,0x80,False,0)
                        except OSError as error:
                            need(error.winerror==6,"V751_SERIAL_CLOSE_UNKNOWN")
                        else:
                            win.CloseHandle(old)
                            raise ValueError("V751_SERIAL_SOURCE_STILL_PRESENT")
                        released+=1
            except Exception as error:
                failure = type(error).__name__ + ':' + str(error)[:256]
                controller.close()
            try:
                receiving.wait(timeout=12)
            except subprocess.TimeoutExpired:
                failure = failure or 'V752_OWNED_FIXTURE_RECEIVER_TIMEOUT'
                controller.close()
                if receiving.poll() is None:
                    receiving.terminate()
                receiving.wait(timeout=6)
            stdout,stderr=out.result(timeout=2),err.result(timeout=2)
        if failure is not None or receiving.returncode != 0:
            terminal = helpers['API']['snapshot'](original)
            receiving._handle.Close()
            stopped_senders=[]
            for proc,birth,trace in zip(senders,born,traces,strict=True):
                tail,errors=proc.communicate(input=b'X',timeout=9)
                stopped_senders.append(cap(proc,birth,trace,tail,errors))
            failure_path=HERE/('fixture_failure_stale.actual.json' if wrong else 'fixture_failure_normal.actual.json')
            with failure_path.open('x',encoding='utf-8',newline='\n') as stream:
                json.dump({'state':'UNKNOWN_NO_RETRY','issue':failure,'exit_code':receiving.returncode,
                           'receiver_terminal':terminal,'receiver_stdout_b64':base64.b64encode(stdout).decode('ascii'),
                           'receiver_stderr_b64':base64.b64encode(stderr).decode('ascii'),'sender_terminals':stopped_senders},stream,indent=2)
                stream.write('\n')
            raise RuntimeError('V752_FIXTURE_FAILURE_RETAINED')
        if wrong:
            try:
                residual,status=win.ReadFile(request_r,5)
            except OSError as error:
                need(error.winerror==109,"V751_REFUSAL_CONTROL_TERMINAL")
            else:
                need(status==109 and not residual,"V751_REFUSAL_UNEXPECTED_SOURCE_REQUEST")
        result=json.loads(stdout)
        rec=cap(receiving,receiver_birth,[],stdout,stderr)
        peer_rows=[]
        for proc,birth,trace in zip(senders,born,traces,strict=True):
            out,err=proc.communicate(input=b"X",timeout=9)
            peer_rows.append(cap(proc,birth,trace,out,err))
    need(result["original_stdio_preserved"],"V751_ORIGINAL_STREAM_EVIDENCE")
    if wrong:
        need(result["state"]=="REFUSED_FIXTURE" and result["issue"]=="R56_GRANT_WRONG_PIPE_SERVER"
             and result["used"]["source_requests"]==result["used"]["grant_body_requests"]==released==0,
             "V751_REFUSAL_FIRST_SOURCE_SCOPE")
    else:
        proof=result["image_proof"]
        need(result["state"]=="ACCEPTED_FIXTURE" and len(proof["matched"])==released==17
             and proof["local_mapped_source_handle_peak"]==2 and proof["all_leases_closed"],"V751_ACTUAL_SERIAL_PROOF")
    return {"wrong_senders":wrong,"issuer_serial_meter":meter,"receiver":rec,"senders":peer_rows,
            "verified_releases":released,"outcome":result}


def main():
    sender_path=V750/"check_dual_origin_grant.py"
    evidence=json.loads((ROOT/"G2_V750_R56_DUAL_ORIGIN_GRANT_RESOLVER_ACTUAL_V1.json").read_bytes())
    pinned(sender_path,evidence["ordinary_driver"]["sha256"])
    helpers=runpy.run_path(str(sender_path))
    resolver=pinned(V750/"dual_origin_grant.py",evidence["resolver"]["sha256"]).decode("utf-8")
    child_script=resolver+"\n"+(HERE/"authenticated_serial_resolver.py").read_text(encoding="utf-8")+"\n"+CHILD
    compile(child_script,"<V751 receiver fixture>","exec")
    loader=next(x for x in json.loads((V749/"candidate_source_set.json").read_bytes())["files"] if Path(x["path"]).name=="direct_loader.py")
    holder_path=V740/"check_shared_image_custody.py"
    pinned(holder_path,"a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c")
    held=runpy.run_path(str(holder_path))
    past=json.loads(pinned(V740/"shared_image_custody.actual.json","2b424c47b4b533ac543c0f9a635bd4ee0f08209207ef150d3c5f5f33d5a7f659"))
    result_path=HERE/"authenticated_serial_resolver.actual.json"
    need(not result_path.exists(),"V751_FIXTURE_ALREADY_RECORDED")
    with (HERE/"fixture.execution.intent.json").open("x",encoding="utf-8") as stream:
        json.dump({"scope":"ordinary W candidate resolver composition","formal_R56_starts":0,"automatic_retries":0},stream)
    with ExitStack() as retained:
        rows,sources,total=original_set(held,past["holders"],V749/"STAGED",retained)
        cases=[run_role(helpers,rows,sources,loader,child_script,wrong) for wrong in (False,True)]
        need(all(held["file_id"](sources[x["identity"]])==x["identity"] for x in rows),"V751_TERMINAL_SOURCE_IDS")
    result={"state":"PASS_AUTHENTICATED_SERIAL_LOADER_W_FIXTURE_ONLY","cases":cases,
            "holder_requested_body_and_EOF":total,"holder_sources_closed":True,
            "ordinary_fixture_starts":6,"formal_R56_starts":0,"protected_writes":0,"automatic_retries":0}
    with result_path.open("x",encoding="utf-8",newline="\n") as stream:
        json.dump(result,stream,ensure_ascii=False,indent=2)
        stream.write("\n")
    print(result["state"])


if __name__ == "__main__":
    main()
