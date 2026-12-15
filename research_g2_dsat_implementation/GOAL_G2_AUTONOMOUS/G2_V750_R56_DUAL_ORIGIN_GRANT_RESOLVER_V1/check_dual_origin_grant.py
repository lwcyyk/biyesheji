"""Test correct and substituted live senders on original read-only endpoints."""

import _winapi as win
import base64
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
import ctypes
from hashlib import sha256
import json
from pathlib import Path
import runpy
import subprocess
import sys
from uuid import uuid4


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
V744 = ROOT / "G2_V744_R56_NESTED_ORIGINAL_HANDOFF_V1" / "nested_original_pull.py"
PY312 = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V2\python.exe")
ABI = ROOT / "G2_V749_R56_SERIAL_ADMISSION_SUCCESSOR_BUILD_V1/STAGED/g2_platform_abi.cp312-win_amd64.pyd"
CAP = 8192
ATTEMPT = "750".rjust(64, "0")
CHILD = r"""
import importlib.util,json,sys,time,_winapi
request=json.loads(sys.argv[1])
path=sys.argv[2]
spec=importlib.util.spec_from_file_location('g2_platform_abi',path)
abi=importlib.util.module_from_spec(spec)
spec.loader.exec_module(abi)
if sys.stdin.buffer.read(1)!=b'X':
    raise RuntimeError('V750_FIXTURE_RELEASE')
meter={'operations':0,'metadata_requests':0,'body_requests':0}
def reserve(name,width):
    meter['operations']+=1
    meter['body_requests' if name=='grant.ReadFile' else 'metadata_requests']+=width
    return meter['operations']<1024
reader=GrantReader(abi,_winapi.ReadFile,reserve,**request,maximum_polls=256,deadline=time.monotonic()+5)
try:
    offer,expected=reader.resolve()
    data={'result':'ACCEPTED_FIXTURE','offer':offer.decode('ascii'),'approved':expected}
except ValueError as error:
    data={'result':'REFUSED_FIXTURE','issue':str(error)}
finally:
    for key in ('offer_reader','grant_reader','parent_original','issuer_original'): _winapi.CloseHandle(request[key])
data.update(meter=meter,reader_state=reader.state,all_four_handles_closed=True)
print(json.dumps(data),flush=True)
"""


def need(ok, issue):
    if not ok:
        raise ValueError(issue)


def encoded(value):
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":")).encode("ascii")


need(sha256(V744.read_bytes()).hexdigest() == "2da57b80082196888a32f57bd52745584668d222a3f7c29d6e3d5857b72c30fb",
     "V750_ORIGINAL_OBSERVATION_SOURCE")
API = runpy.run_path(str(V744))
H, D, P = API["H"], API["D"], API["P"]
k = API["KERNEL"]
server = API["bind"](k, "CreateNamedPipeW", H, ctypes.c_wchar_p, D, D, D, D, D, D, P)
connect = API["bind"](k, "ConnectNamedPipe", ctypes.c_int, H, P)


def emit(value):
    sys.stdout.buffer.write(encoded(value) + b"\n")
    sys.stdout.buffer.flush()


def sender(endpoint):
    # The server is created by this process. The authorized reader opens the other end.
    lane = server(endpoint, 2 | 0x80000, 8, 1, CAP, CAP, 1000, None)
    need(lane and lane != ctypes.c_void_p(-1).value, "V750_OUTBOUND_SERVER")
    try:
        emit({"phase": "LISTENING", "process": API["live_birth"](win.GetCurrentProcess())})
        ok = connect(lane, None)
        need(ok or ctypes.get_last_error() == 535, "V750_PIPE_CONNECT")
        config = json.loads(sys.stdin.buffer.readline(CAP + 1))
        body = config["frame"].encode("ascii")
        need(0 < len(body) <= CAP-4, "V750_FIXTURE_FRAME_SIZE")
        packet = len(body).to_bytes(4, "little") + body
        need(win.WriteFile(lane, packet) == (len(packet), 0), "V750_FIXTURE_FRAME_WRITE")
        emit({"phase": "FRAME_WRITTEN", "frame_sha256": sha256(body).hexdigest(), "wire_bytes": len(packet)})
        need(sys.stdin.buffer.read(1) == b"X", "V750_FIXTURE_SENDER_RELEASE")
    finally:
        win.CloseHandle(lane)


def relay(pool, proc, capture):
    frame = pool.submit(proc.stdout.readline, CAP+1).result(timeout=8)
    need(0 < len(frame) <= CAP and frame.endswith(b"\n"), "V750_OUTER_FRAME")
    capture.append(frame)
    return json.loads(frame)


def finish(proc, remembered, captured, tail, err):
    live_handle = int(proc._handle)
    terminal = API["snapshot"](live_handle)
    need(proc.returncode == 0 and remembered["pid"] == terminal["pid"] and remembered["created"] == terminal["created"]
         and int(terminal["exited"]) > int(remembered["created"]) and API["wait"](live_handle,0) == 0,
         "V750_FIXTURE_TRUE_TERMINAL")
    need(not err and len(tail) <= CAP, "V750_FIXTURE_STREAM_SCOPE")
    proc._handle.Close()
    return {"birth": remembered, "terminal": terminal,"exit_code": proc.returncode,"original_close_returned": True,
            "stdout_base64":base64.b64encode(b"".join(captured)+tail).decode("ascii"),
            "stderr_base64":base64.b64encode(err).decode("ascii"),"stdout_EOF":True,"stderr_EOF":True}


def case(label, child_code):
    owner = win.GetCurrentProcess()
    endpoints = [r"\\.\pipe\g2-v750-"+uuid4().hex for _ in range(2)]
    senders = [subprocess.Popen([sys.executable,"-I","-S","-B","-u","-X","utf8",str(Path(__file__)),"--sender",endpoint],
                               stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=8,close_fds=True)
               for endpoint in endpoints]
    births = [API["live_birth"](int(p._handle)) for p in senders]
    traces = [[],[]]
    with ThreadPoolExecutor(max_workers=2) as pool, ExitStack() as launch:
        readers = []
        for endpoint, proc, rows, born in zip(endpoints, senders, traces, births, strict=True):
            need(relay(pool, proc, rows) == {"phase":"LISTENING", "process":born}, "V750_FIXTURE_SERVER_BIRTH")
            value=win.CreateFile(endpoint,0x80000000,0,0,3,0x00110000,0)
            launch.callback(win.CloseHandle,value)
            copy=win.DuplicateHandle(owner,value,owner,0x120089,True,0)
            launch.callback(win.CloseHandle,copy)
            readers.append(copy)
        originals=[]
        for proc in senders:
            copy=win.DuplicateHandle(owner,int(proc._handle),owner,0x101000,True,0)
            launch.callback(win.CloseHandle,copy)
            originals.append(copy)
        specs = [birth.copy() for birth in births]
        if label == "exchanged_instances":
            originals.reverse()
            specs.reverse()
        if label == "stale_issuer":
            specs[1]["created"]=str(int(specs[1]["created"])+1)
        cfg={"offer_reader":readers[0],"grant_reader":readers[1],"parent_original":originals[0],"issuer_original":originals[1],
             "parent_birth":specs[0],"issuer_birth":specs[1],"role":"W","attempt":ATTEMPT}
        startup=subprocess.STARTUPINFO(lpAttributeList={"handle_list":readers+originals})
        receiver=subprocess.Popen([str(PY312),"-I","-S","-B","-u","-X","utf8","-c",child_code,
                                   encoded(cfg).decode("ascii"),str(ABI)],
                                 startupinfo=startup,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                                 creationflags=8,close_fds=True,cwd=str(PY312.parent))
        rec_birth=API["live_birth"](int(receiver._handle))
        launch.close()
        offer=encoded({"kind":"ORDINARY_FIXTURE_OFFER","path":"example.dll","role":"W"})
        grant=encoded({"attempt":ATTEMPT,"role":"W","recipient":rec_birth,"offer_sha256":sha256(offer).hexdigest(),
                       "state":"R56_DESCENDANT_GRANT_BOUND"})
        for frame, proc, trace in zip((offer,grant),senders,traces,strict=True):
            config=encoded({"frame":frame.decode("ascii")})+b"\n"
            need(proc.stdin.write(config)==len(config),"V750_FIXTURE_INPUT_SHORT")
            proc.stdin.flush()
            need(relay(pool,proc,trace)=={"phase":"FRAME_WRITTEN","frame_sha256":sha256(frame).hexdigest(),
                                         "wire_bytes":len(frame)+4},"V750_FIXTURE_FRAMES_WRITTEN")
        out,err=receiver.communicate(input=b"X",timeout=10)
        end=finish(receiver,rec_birth,[],out,err)
        result=json.loads(out)
        need(result["all_four_handles_closed"], "V750_RECEIVER_CLOSE")
        rows=[]
        for born,proc,trace in zip(births,senders,traces,strict=True):
            other_out,other_err=proc.communicate(input=b"X",timeout=8)
            rows.append(finish(proc,born,trace,other_out,other_err))
    expected={"exchanged_instances":"R56_GRANT_WRONG_PIPE_SERVER","stale_issuer":"R56_GRANT_SENDER_BIRTH_CHANGED"}
    if label in expected:
        need(result["result"]=="REFUSED_FIXTURE" and result["issue"]==expected[label]
             and result["meter"]["body_requests"]==0,"V750_NEGATIVE_BEFORE_BODY")
    else:
        need(result["result"]=="ACCEPTED_FIXTURE" and result["offer"]==offer.decode("ascii")
             and result["approved"]==sha256(offer).hexdigest(),"V750_POSITIVE_AUTHENTICATED")
    return {"label":label,"receivers":end,"actual_sender_births":births,"required_sender_births":specs,
            "senders":rows,"result":result,"scope":"fixture frames only, local inherited readers"}


def main():
    need(sha256(ABI.read_bytes()).hexdigest()=="b8c121c53019212a930ab6cd27a16ebc50e51b8223bf296613f7025b54ce348f",
         "V750_ABI_PIN")
    need(sha256(PY312.read_bytes()).hexdigest()=="50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869",
         "V750_PY312_PIN")
    source=(HERE/"dual_origin_grant.py").read_text(encoding="utf-8")
    child=source+"\n"+CHILD
    compile(child,"<V750 ordinary recipient fixture>","exec")
    path=HERE/"dual_origin_resolver.actual.json"
    need(not path.exists(),"V750_FIXTURE_ALREADY_ATTEMPTED")
    with (HERE/"fixture.intent.json").open("x",encoding="utf-8") as f:
        json.dump({"scope":"ordinary dual-origin channels and V749 ABI","formal_starts":0,"automatic_retries":0},f)
    rows=[case(name,child) for name in ("normal","exchanged_instances","stale_issuer")]
    result={"state":"PASS_ORDINARY_DUAL_ORIGIN_AUTHENTICATED_FRAMES_ONLY","cases":rows,"ordinary_fixture_starts":9,
            "formal_R56_starts":0,"protected_writes":0,"automatic_retries":0}
    with path.open("x",encoding="utf-8",newline="\n") as out:
        json.dump(result,out,ensure_ascii=False,indent=2)
        out.write("\n")
    print(result["state"])


if __name__ == "__main__":
    if len(sys.argv)==3 and sys.argv[1]=="--sender":
        sender(sys.argv[2])
    else:
        need(len(sys.argv)==1,"V750_FIXTURE_SCOPE")
        main()
