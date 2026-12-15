"""Ordinary borrower entry with no fixture ctypes imports."""

import _winapi as win
import base64
from contextlib import ExitStack
from hashlib import sha256
import ast
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from types import ModuleType


HERE=Path(__file__).resolve().parent
ROLES=("ROOT","H","L","W")
CAP=16384
IMAGE=Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V2\python.exe")
LOADER=IMAGE.parent.parent/"G2_R56_DIRECT_SOURCE_V941"/"direct_loader.py"
LOADER_SHA="983ed949a6418d9f2b11a8da8cddff75be1750db22433bc21a01b4fe7cae18a4"
ABI=LOADER.parent/"g2_platform_abi.cp312-win_amd64.pyd"
ABI_SHA="6958505a12a4ed288a32a346cf2ae9a437c72d8d1a1a69728e55e09e6da62079"
server_pid="GetNamedPipeServerProcessId"
client_pid="GetNamedPipeClientProcessId"

def encode(value):
    return json.dumps(value, ensure_ascii=True, separators=(",", ":")).encode("ascii")

def read_source(path, size, digest):
    with path.open("rb", buffering=0) as stream:
        raw = stream.read(size + 1)
    need(len(raw) == size and sha256(raw).hexdigest() == digest, "V824_W_SOURCE")
    return raw

class ControlLane:
    def __init__(self, handle):
        self.handle = handle
        self.read_requests = 0
        self.write_requests = 0
        self.peeks = 0

    def send(self, value):
        body = encode(value)
        need(0 < len(body) <= CAP, "V824_CONTROL_FRAME_WIDTH")
        packet = len(body).to_bytes(4, "little") + body
        self.write_requests += len(packet)
        need(win.WriteFile(self.handle, packet) == (len(packet), 0), "V824_CONTROL_WRITE")

    def receive(self):
        deadline = time.monotonic() + 8
        remaining_polls = 800

        def exact(width):
            nonlocal remaining_polls
            data = bytearray()
            while len(data) < width:
                need(remaining_polls > 0 and time.monotonic() < deadline, "V824_CONTROL_DEADLINE")
                remaining_polls -= 1
                self.peeks += 1
                count, _ = win.PeekNamedPipe(self.handle, 0)
                size = min(width - len(data), count)
                if not size:
                    time.sleep(.01)
                    continue
                self.read_requests += size
                body, status = win.ReadFile(self.handle, size)
                need(status == 0 and len(body) == size, "V824_CONTROL_READ")
                data.extend(body)
            return bytes(data)

        size = int.from_bytes(exact(4), "little")
        need(0 < size <= CAP, "V824_CONTROL_SIZE")
        raw = exact(size)
        value = json.loads(raw)
        need(isinstance(value, dict) and encode(value) == raw, "V824_CONTROL_ENCODING")
        return value

    def receipt(self):
        return {"transport_requested_reads": self.read_requests, "transport_writes": self.write_requests,
                "transport_peeks": self.peeks}

def abi_call(name, *args):
    frame=abi.Frame()
    ordinal=ops[name]
    abi.invoke(frame,ordinal,args)
    value=frame.snapshot()
    need(value["stage"]==2 and value["opcode"]==ordinal,"V1123_CONTROL_API_RETURN")
    frame.ack()
    return value["raw_return"]


def live_birth(handle):
    times=[bytearray(8) for _ in range(4)]
    pid=abi_call("GetProcessId",handle)
    need(pid>0 and abi_call("GetProcessTimes",handle,*times)==1 and not any(times[1]),
         "V1123_CONTROL_LIVE_ORIGINAL")
    return {"pid":pid,"created":str(int.from_bytes(times[0],"little"))}


API={"live_birth":live_birth}


class Lane(ControlLane):
    def expect_peer(self, query, expected):
        seen=bytearray(4)
        need(abi_call(query,self.handle,seen)==1 and int.from_bytes(seen,"little")==expected,
             "V1123_ACTUAL_PIPE_PEER")

    def meter(self):
        return self.receipt()


def make_outbound(session,role,kind,access=2):
    return win.CreateNamedPipe(wire_name(session,role,kind),access|0x80000,1|8,1,8192,8192,1000,0)


def accept(lane):
    end=time.monotonic()+8
    while time.monotonic()<end:
        try:
            win.ConnectNamedPipe(lane.handle)
        except OSError as error:
            if error.winerror==535:
                return
            need(error.winerror==536,"V1123_CONNECT_FAILED")
            time.sleep(.01)
        else:
            return
    raise ValueError("V1123_CONNECT_DEADLINE")


def nowait(pipe):
    win.SetNamedPipeHandleState(pipe,1,None,None)

def need(ok, issue):
    if not ok:
        raise ValueError(issue)

def encoded(value):
    return json.dumps(value, ensure_ascii=True, separators=(",", ":")).encode("ascii")

def name(session, role):
    return r"\\.\pipe\g2-r56-v825-" + session + "-" + role.lower()

def wire_name(session, role, kind):
    return name(session, role) + "-" + kind

def canonical(value):
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",",":")).encode("ascii")

def record_step(phase, detail):
    raw=canonical({"phase":phase,"detail":detail})+b"\n"
    need(len(raw)<=CAP,"V823_STEP_RECEIPT_CAP")
    with (HERE/"fixture.events.jsonl").open("ab",buffering=0) as stream:
        need(stream.write(raw)==len(raw),"V823_STEP_RECEIPT_WRITE")
        os.fsync(stream.fileno())

def wire_send(handle, body):
    need(0 < len(body) <= CAP, "V823_STARTUP_FRAME_WIDTH")
    packet = len(body).to_bytes(4,"little") + body
    need(win.WriteFile(handle,packet)==(len(packet),0), "V823_STARTUP_FRAME_WRITE")
    return len(packet)

def attempt_for(session, role):
    return sha256((session+":"+role).encode("ascii")).hexdigest()

def stdio_marker(role):
    return ("R56-V823-ORIGINAL-STDIN:" + role + "\n").encode("ascii")

def spawn(role, session, issuer_pid):
    entry = HERE / ("W_entry.py" if role=="W" else "borrower_role.py")
    args = [str(IMAGE), "-I", "-S", "-B", "-u", "-X", "utf8", str(entry), "--role", role, session, str(issuer_pid)]
    proc = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            close_fds=True, creationflags=8)
    record_step("ORDINARY_CREATE_RETURNED", {"role":role,"pid":proc.pid,"parent_pid":os.getpid()})
    marker = stdio_marker(role)
    need(proc.stdin.write(marker) == len(marker), "CHAIN_ORIGINAL_STDIN_WRITE")
    proc.stdin.close()
    return proc

def drain(stream):
    data = stream.read(CAP + 1)
    need(len(data) <= CAP and stream.read(1) == b"", "CHAIN_STREAM_CAP")
    stream.close()
    return data

def streams(proc):
    out, err = drain(proc.stdout), drain(proc.stderr)
    return {"stdout_b64": base64.b64encode(out).decode("ascii"), "stderr_b64": base64.b64encode(err).decode("ascii"),
            "stdout_EOF": True, "stderr_EOF": True}

def pinned_transport_definitions(config):
    payload = {'path': 'D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_V947_R56_V941_CURRENT_SERIAL_LEASE_CHAIN_V1\\workload_payload.py', 'bytes': 11234, 'sha256': '833b8ebac7e3a904975a283ab87ff296e64c16cc76518fb09ff12821d6ba5112'}
    raw = Path(payload["path"]).read_bytes()
    need(len(raw) == payload["bytes"] and sha256(raw).hexdigest() == payload["sha256"],
         "V1117_PINNED_W_SERIAL_ROUTE")
    names = {"used", "native", "charge", "call", "live", "originals", "reserve_window", "request", "acquire", "release"}
    tree = ast.parse(raw, filename=payload["path"])
    rows = [node for node in tree.body if getattr(node,"name",None) in names
            or isinstance(node,ast.Assign) and any(getattr(target,"id",None) in names for target in node.targets)]
    need(len(rows) == len(names), "V1117_SERIAL_ROUTE_SHAPE")
    env = {"time":time,"_winapi":win,"config":config}
    exec(compile(ast.Module(body=rows,type_ignores=[]),payload["path"],"exec"),env)
    return env

def protected_prefix(role, session, authorization):
    need(role in ROLES and Path(sys.executable)==IMAGE and sys.version_info[:2]==(3,12)
         and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode
         and tuple(map(Path,sys.path))==(IMAGE.parent/"DLLs",IMAGE.parent/"Lib",IMAGE.parent), "V768_RUNTIME")
    with LOADER.open("rb",buffering=0) as source:
        body=source.read(9450)
    need(len(body)==9449 and sha256(body).hexdigest()==LOADER_SHA,"V768_PROTECTED_LOADER_BYTES")
    module=ModuleType("_v768_bound_v753")
    module.__file__=str(LOADER)
    exec(compile(body,str(LOADER),"exec",dont_inherit=True),module.__dict__)
    need(module._QUALIFIED_LOADER_READY is False and Path(module._ROOT)==LOADER.parent,"V768_FORMAL_GATE")
    proof = None
    manifest_observation=None
    if role == "ROOT":
        need(authorization == {"step":"ROLE_AUTHORIZED","role":"ROOT"}, "V823_ROOT_FIXTURE_SCOPE")
        target,charge=module.prepare(role)
        target.runtime()
        counter={"calls":0,"read_bytes":0}
        digest,carrier=target.read_manifest_bootstrap(counter,[])
        manifest_path=HERE/"root-postbirth-unsigned-manifest.json"
        with manifest_path.open("rb",buffering=0) as stream:
            manifest_info=os.fstat(stream.fileno())
            need(0<manifest_info.st_size<=4096,"V1136_MANIFEST_WIDTH")
            raw=stream.read(manifest_info.st_size+1)
            eof=stream.read(1)==b""
        need(len(raw)==manifest_info.st_size and eof and sha256(raw).hexdigest()==digest,
             "V1136_MANIFEST_READ_AND_DIGEST")
        manifest=json.loads(raw)
        birth=API["live_birth"](win.GetCurrentProcess())
        need(manifest.get("role_birth")==birth and manifest.get("ordinary_issuer_pid")==os.getppid()
             and manifest.get("approved") is False and manifest.get("execution_authorized") is False,
             "V1136_ACTUAL_ROOT_BIRTH_AND_UNSIGNED_SCOPE")
        manifest_observation={"birth":birth,"digest":digest,"manifest_volume":manifest_info.st_dev,
            "manifest_file_id":manifest_info.st_ino,"manifest_eof":eof,"manifest_bytes":len(raw),
            "manifest_requests":manifest_info.st_size+2,"carrier":carrier,"carrier_requests":counter,
            "approved":False}
    else:
        need(set(authorization)=={"step","role","parent","issuer","parent_original","issuer_original",
                                  "deadline","certificate","source_rows"}
             and authorization["step"]=="ROLE_AUTHORIZED" and authorization["role"]==role,
             "V1117_DESCENDANT_CONTEXT")
        with ExitStack() as handles:
            for token in (authorization["parent_original"],authorization["issuer_original"]):
                handles.callback(win.CloseHandle,token)
            readers=[]
            own=win.GetCurrentProcess()
            for kind in ("offer","grant","reply"):
                handle=win.CreateFile(wire_name(session,role,kind),0x80000000,0,0,3,0x00110000,0)
                handles.callback(win.CloseHandle,handle)
                restricted=win.DuplicateHandle(own,handle,own,0x120089,False,0)
                handles.callback(win.CloseHandle,restricted)
                readers.append(restricted)
            sending=win.CreateFile(wire_name(session,role,"request"),0x40000000,0,0,3,0x00110000,0)
            handles.callback(win.CloseHandle,sending)
            request=win.DuplicateHandle(own,sending,own,0x120116,False,0)
            handles.callback(win.CloseHandle,request)
            token=attempt_for(session,role)
            config={"deadline":authorization["deadline"],"issuer_original":authorization["issuer_original"],
                    "serial_request":request,"serial_reply":readers[2]}
            routes=pinned_transport_definitions(config)
            window={"attempt":token,"offer_reader":readers[0],"grant_reader":readers[1]}
            context={"expected_window":window,
                     "reader_arguments":{"read_pipe":win.ReadFile,"reserve":routes["charge"],
                        "parent_original":authorization["parent_original"],"issuer_original":authorization["issuer_original"],
                        "parent_birth":authorization["parent"],"issuer_birth":authorization["issuer"],
                        "maximum_polls":256,"deadline":authorization["deadline"]},
                     "serial_routes":{**{key:routes[value] for key,value in (
                        ("observe_originals","originals"),("reserve_serial_window","reserve_window"),
                        ("acquire_source","acquire"),("release_source","release"))},"reply_reader":readers[2]},
                     "descendant_control":None}
            args=["--r56-shared-edge",token,str(readers[0]),str(readers[1]),"--fixture-prelude"]
            target,charge=module.prepare(role,role_arguments=args,authenticated_edge=context)
            routes["native"]=target._DIRECT_COMPONENTS["backend"]
            target.runtime()
            catalogue=target._DIRECT_COMPONENTS["shared_runtime_catalogue"]
            need(catalogue.role==role and catalogue.attempt==token and catalogue.state=="CREATED"
                 and len(catalogue.shareable)==17,"V1117_AUTHENTICATED_PREFIX")
            mapper=sys.modules["serial_image_consumer"]
            method=mapper.verify_serial_images
            proofs=[]
            def observe(*values):
                report=method(*values)
                proofs.append(report)
                return report
            def refuse_local_reader(row):
                raise RuntimeError("V1117_SHARED_ONLY_COMPONENT_NO_LOCAL_READ")
            mapper.verify_serial_images=observe
            try:
                catalogue.read_catalogue(role,authorization["certificate"],authorization["source_rows"],refuse_local_reader)
                catalogue.before_success_receipt()
            finally:
                mapper.verify_serial_images=method
            used=routes["used"]
            need(len(proofs)==1 and proofs[0]["all_leases_closed"] and catalogue.state=="ROLE_SUCCESS_CUSTODY_CHECKED"
                 and used["source_reads"]==204 and used["source_writes"]==170,"V1117_RELEASED_CURRENT_LEASES")
            proof={"direct_parent":authorization["parent"],"issuer":authorization["issuer"],"attempt":token,
                   "frame_read_bytes":used["grant_body_requests"]-12,"final_release_body_bytes":12,
                   "named_lease_account":used,"image_proof":proofs[0],"borrowed_closed":False}
        proof["borrowed_closed"]=True
    selected={"ROOT":"root_provider.py","H":"trusted_h.py","L":"targeted_validator.py","W":"targeted_validator.py"}
    need(Path(target.__file__)==LOADER.parent/selected[role] and target._DIRECT_COMPONENTS["loader_charge"]==charge,
         "V768_EXACT_ROLE_PREFIX")
    return {"role":role,"file":target.__file__,"named_loader_charge":charge,
            "loader_file_requested":9450,"formal_role_main_called":False,"formal_gate_open":False,
            "authenticated_edge":proof,"manifest_observation":manifest_observation}

def role_program(role, session, issuer_pid):
    if role=="ROOT":
        stdin_context={"stdin_carrier_pending":True}
    else:
        expected=stdio_marker(role)
        original_bootstrap=sys.stdin.buffer.read(len(expected)+1)
        need(original_bootstrap==expected,"CHAIN_ORIGINAL_STDIN_PRESERVED")
        stdin_context={"original_stdin_sha256":sha256(original_bootstrap).hexdigest()}
    endpoint = win.CreateFile(name(session, role), 0xC0000000, 0, 0, 3, 0x00110000, 0)
    try:
        nowait(endpoint)
        lane = Lane(endpoint)
        lane.expect_peer(server_pid, issuer_pid)
        lane.send({"step": "ROLE_CONNECTED", "role": role, "birth": API["live_birth"](win.GetCurrentProcess()),
                   "direct_parent": os.getppid(), **stdin_context})
        authorization=lane.receive()
        prefix_receipt = protected_prefix(role,session,authorization)
        lane.send({"step":"ROLE_PREFIX_RECEIPT","role":role,"prefix":prefix_receipt})
        if role != ROLES[-1]:
            child_role = ROLES[ROLES.index(role)+1]
            offer_pipe=make_outbound(session,child_role,"offer")
            child = spawn(child_role, session, issuer_pid)
            creation = int(child._handle)
            birth = API["live_birth"](creation)
            lane.send({"step": "OFFER_CHILD", "role": child_role, "birth": birth, "creation_original": creation})
            permit=lane.receive()
            need(permit.get("step")=="CHILD_ORIGINALS_HELD" and permit.get("role")==child_role
                 and permit.get("birth")==birth and permit["offer"]["role"]==child_role, "CHAIN_CHILD_ACK")
            need(API["live_birth"](creation) == birth, "CHAIN_CHILD_LIVE_BEFORE_ORIGINAL_CLOSE")
            child._handle.Close()
            # This wrapper has transferred wait/exit ownership to the issuer.
            child._child_created = False
            lane.send({"step": "PARENT_CREATION_ORIGINAL_CLOSED", "role": child_role, "birth": birth})
            try:
                offer_lane=Lane(offer_pipe)
                accept(offer_lane)
                offer_lane.expect_peer(client_pid,birth["pid"])
                wire_send(offer_pipe,canonical(permit["offer"]))
                captured = streams(child)
                lane.send({"step": "CHILD_STREAMS", "role": child_role, **captured})
            finally:
                win.CloseHandle(offer_pipe)
        need(lane.receive() == {"step": "ROLE_FINISH", "role": role}, "CHAIN_ROLE_FINISH")
        sys.stdout.buffer.write(encoded({"role": role, "state": "FIXTURE_ROLE_COMPLETE", "control": lane.meter(),"prefix":prefix_receipt})+b"\n")
        sys.stdout.buffer.flush()
    finally:
        win.CloseHandle(endpoint)

if __name__=="__main__":
    need(len(sys.argv)==5 and sys.argv[1]=="--role" and sys.argv[2] in ROLES[:-1],"V1126_BORROWER_MODE")
    need(Path(sys.executable)==IMAGE and "_ctypes" not in sys.modules,"V1123_NO_FIXTURE_CTYPES_IN_BORROWER")
    read_source(ABI,34816,ABI_SHA)
    spec=importlib.util.spec_from_file_location("g2_platform_abi",ABI)
    abi=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(abi)
    ops={name:index for index,name in enumerate(abi.API_NAMES)}
    role_program(sys.argv[2],sys.argv[3],int(sys.argv[4]))
