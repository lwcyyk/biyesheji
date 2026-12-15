"""Authenticate three direct-parent startup edges on one ordinary process chain."""

import _winapi as win
import base64
from contextlib import ExitStack
import ctypes
from hashlib import sha256
import json
import os
from pathlib import Path
import msvcrt
import subprocess
import sys
import time
from types import ModuleType


HERE = Path(__file__).resolve().parent
PULL = HERE.parent / "G2_V744_R56_NESTED_ORIGINAL_HANDOFF_V1" / "nested_original_pull.py"
ROLES = ("ROOT", "H", "L", "W")
CAP = 16384
IMAGE = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V2\python.exe")
LOADER = IMAGE.parent.parent / "G2_R56_DIRECT_SOURCE_V941" / "direct_loader.py"
LOADER_SHA = "983ed949a6418d9f2b11a8da8cddff75be1750db22433bc21a01b4fe7cae18a4"
EXE_SHA = "50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869"
PTH_SHA = "dcaaeb85c6c5e7f2a339aa0d2e82e7d0ea12abae357552aa7b8a223e8ae1ead6"
PULL_SHA = "2da57b80082196888a32f57bd52745584668d222a3f7c29d6e3d5857b72c30fb"


def need(ok, issue):
    if not ok:
        raise ValueError(issue)


pull_source = PULL.read_bytes()
need(sha256(pull_source).hexdigest() == PULL_SHA, "CHAIN_PULL_PIN")
API = {"__file__":str(PULL),"__name__":"_v768_proven_original_pull"}
exec(compile(pull_source,str(PULL),"exec",dont_inherit=True),API)
KERNEL, H, D, P = (API[k] for k in ("KERNEL", "H", "D", "P"))
BOOL = ctypes.c_int


def bind(name, result, *args):
    return API["bind"](KERNEL, name, result, *args)


create_named = bind("CreateNamedPipeW", H, ctypes.c_wchar_p, D, D, D, D, D, D, P)
connect_named = bind("ConnectNamedPipe", BOOL, H, P)
pipe_mode = bind("SetNamedPipeHandleState", BOOL, H, P, P, P)
client_pid = bind("GetNamedPipeClientProcessId", BOOL, H, P)
server_pid = bind("GetNamedPipeServerProcessId", BOOL, H, P)
peek = bind("PeekNamedPipe", BOOL, H, P, D, P, P, P)


def encoded(value):
    return json.dumps(value, ensure_ascii=True, separators=(",", ":")).encode("ascii")


def name(session, role):
    return r"\\.\pipe\g2-r56-v825-" + session + "-" + role.lower()


def nowait(pipe):
    mode = D(1)
    need(pipe_mode(pipe, ctypes.byref(mode), None, None), "CHAIN_BYTE_NOWAIT")


class Lane:
    def __init__(self, handle):
        self.handle = handle
        self.read_requests = 0
        self.write_requests = 0
        self.peeks = 0

    def expect_peer(self, query, expected):
        seen = D()
        need(query(self.handle, ctypes.byref(seen)) and seen.value == expected, "CHAIN_ACTUAL_PIPE_PEER")

    def send(self, value):
        body = encoded(value)
        need(0 < len(body) <= CAP, "CHAIN_FRAME_SIZE")
        packet = len(body).to_bytes(4, "little") + body
        self.write_requests += len(packet)
        need(win.WriteFile(self.handle, packet) == (len(packet), 0), "CHAIN_FRAME_SHORT_WRITE")

    def receive(self):
        end = time.monotonic() + 8
        polls = 0

        def exact(n):
            nonlocal polls
            data = bytearray()
            while len(data) < n:
                need(time.monotonic() < end and polls < 800, "CHAIN_FRAME_WAIT_BOUND")
                polls += 1
                self.peeks += 1
                available = D()
                need(peek(self.handle, None, 0, None, ctypes.byref(available), None), "CHAIN_FRAME_PEEK")
                if not available.value:
                    time.sleep(0.01)
                    continue
                width = min(n - len(data), available.value)
                piece, status = win.ReadFile(self.handle, width)
                self.read_requests += width
                need(status == 0 and len(piece) == width, "CHAIN_FRAME_SHORT_READ")
                data.extend(piece)
            return bytes(data)

        size = int.from_bytes(exact(4), "little")
        need(0 < size <= CAP, "CHAIN_FRAME_RECEIVED_WIDTH")
        raw = exact(size)
        obj = json.loads(raw)
        need(type(obj) is dict and encoded(obj) == raw, "CHAIN_FRAME_FORMAT")
        return obj

    def meter(self):
        return {"transport_requested_reads": self.read_requests, "transport_writes": self.write_requests,
                "transport_peeks": self.peeks}


def accept(lane):
    end = time.monotonic() + 8
    while time.monotonic() < end:
        if connect_named(lane.handle, None):
            return
        status = ctypes.get_last_error()
        if status == 535:
            return
        need(status == 536, "CHAIN_CONNECT_UNKNOWN")
        time.sleep(0.01)
    raise ValueError("CHAIN_CONNECT_DEADLINE")


def wire_name(session, role, kind):
    return name(session, role) + "-" + kind


def make_outbound(session, role, kind, access=2):
    value = create_named(wire_name(session, role, kind), access|0x80000, 1|8, 1, 8192, 8192, 1000, None)
    need(value and value != ctypes.c_void_p(-1).value, "V823_STARTUP_LISTENER")
    return value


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
    entry = HERE/"W_entry.py" if role=="W" else Path(__file__)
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
    if role == "ROOT":
        need(authorization == {"step":"ROLE_AUTHORIZED","role":"ROOT"}, "V823_ROOT_FIXTURE_SCOPE")
        target,charge=module.prepare(role)
    else:
        need(set(authorization)=={"step","role","parent","issuer","parent_original","issuer_original"}
             and authorization["step"]=="ROLE_AUTHORIZED" and authorization["role"]==role,
             "V823_DESCENDANT_CONTEXT")
        borrowed=(authorization["parent_original"],authorization["issuer_original"])
        body_reads=[]
        def reserve(operation,width):
            body_reads.append((operation,width))
            return len(body_reads)<=512

        def unavailable(*args):
            raise RuntimeError("V823_RUNTIME_LEASES_OUTSIDE_PREFIX_SCOPE")

        with ExitStack() as handles:
            for handle in borrowed:
                handles.callback(win.CloseHandle,handle)
            readers=[]
            for kind in ("offer","grant","reply"):
                handle=win.CreateFile(wire_name(session,role,kind),0x80000000,0,0,3,0x00110000,0)
                handles.callback(win.CloseHandle,handle)
                current=win.GetCurrentProcess()
                restricted=win.DuplicateHandle(current,handle,current,0x120089,False,0)
                handles.callback(win.CloseHandle,restricted)
                readers.append(restricted)
            token=attempt_for(session,role)
            args=["--r56-shared-edge",token,str(readers[0]),str(readers[1]),"--fixture-prelude"]
            context={"expected_window":{"attempt":token,"offer_reader":readers[0],"grant_reader":readers[1]},
                     "reader_arguments":{"read_pipe":win.ReadFile,"reserve":reserve,"parent_original":borrowed[0],
                                         "issuer_original":borrowed[1],"parent_birth":authorization["parent"],
                                         "issuer_birth":authorization["issuer"],"maximum_polls":256,
                                         "deadline":time.monotonic()+5},
                     "serial_routes":{**{key:unavailable for key in ("observe_originals","reserve_serial_window",
                                                                     "acquire_source","release_source")},
                                      "reply_reader":readers[2]},
                     "descendant_control":None}
            target,charge=module.prepare(role,role_arguments=args,authenticated_edge=context)
            catalogue=target._DIRECT_COMPONENTS["shared_runtime_catalogue"]
            need(target._prepared_role_arguments==["--fixture-prelude"]
                 and catalogue.role==role and catalogue.attempt==token and catalogue.state=="CREATED"
                 and len(catalogue.shareable)==1, "V823_AUTHENTICATED_PREFIX")
            wire=sum(width for name,width in body_reads if name=="grant.ReadFile")
            need(wire>8 and len(body_reads)>=36,"V823_ACTUAL_GRANT_IO")
            proof={"direct_parent":authorization["parent"],"issuer":authorization["issuer"],"attempt":token,
                   "frame_read_bytes":wire,"grant_native_calls":len(body_reads),
                   "catalogue_prefix_only":True,"borrowed_closed":False}
        proof["borrowed_closed"]=True
    selected={"ROOT":"root_provider.py","H":"trusted_h.py","L":"targeted_validator.py","W":"targeted_validator.py"}
    need(Path(target.__file__)==LOADER.parent/selected[role] and target._DIRECT_COMPONENTS["loader_charge"]==charge,
         "V768_EXACT_ROLE_PREFIX")
    return {"role":role,"file":target.__file__,"named_loader_charge":charge,
            "loader_file_requested":9450,"formal_role_main_called":False,"formal_gate_open":False,
            "authenticated_edge":proof}


def read_guard(stack,path,width,digest):
    original=win.CreateFile(str(path),0x80000000,1,0,3,0x00200000,0)
    try:
        fd=msvcrt.open_osfhandle(original,os.O_RDONLY|os.O_BINARY)
    except OSError:
        win.CloseHandle(original)
        raise
    stream=stack.enter_context(os.fdopen(fd,"rb",buffering=0))
    before=os.fstat(fd)
    raw=stream.read(width+1)
    need(len(raw)==width and sha256(raw).hexdigest()==digest and before.st_nlink==1,"V768_RUNTIME_SOURCE_BINDING")
    return stream,(before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_nlink)


def role_program(role, session, issuer_pid):
    expected = stdio_marker(role)
    original_bootstrap = sys.stdin.buffer.read(len(expected) + 1)
    need(original_bootstrap == expected, "CHAIN_ORIGINAL_STDIN_PRESERVED")
    endpoint = win.CreateFile(name(session, role), 0xC0000000, 0, 0, 3, 0x00110000, 0)
    try:
        nowait(endpoint)
        lane = Lane(endpoint)
        lane.expect_peer(server_pid, issuer_pid)
        lane.send({"step": "ROLE_CONNECTED", "role": role, "birth": API["live_birth"](win.GetCurrentProcess()),
                   "direct_parent": os.getppid(), "original_stdin_sha256": sha256(original_bootstrap).hexdigest()})
        authorization=lane.receive()
        prefix_receipt = protected_prefix(role,session,authorization)
        lane.send({"step":"ROLE_PREFIX_RECEIPT","role":role,"prefix":prefix_receipt})
        if role != "W":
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


def acknowledge(lane, role, birth, parent):
    accept(lane)
    lane.expect_peer(client_pid, birth["pid"])
    receipt = lane.receive()
    need(receipt == {"step": "ROLE_CONNECTED", "role": role, "birth": birth, "direct_parent": parent["pid"],
                     "original_stdin_sha256": sha256(stdio_marker(role)).hexdigest()}, "CHAIN_ROLE_BOOTSTRAP_SCOPE")
    return receipt


def validated_streams(value, role):
    need(value["stdout_EOF"] and value["stderr_EOF"] and not value["stderr_b64"], "CHAIN_DUAL_EOF")
    expected = json.loads(base64.b64decode(value["stdout_b64"], validate=True))
    need(expected["role"] == role and expected["state"] == "FIXTURE_ROLE_COMPLETE"
         and expected["prefix"]["role"] == role and expected["prefix"]["formal_role_main_called"] is False
         and expected["prefix"]["formal_gate_open"] is False, "CHAIN_RAW_ROLE_SCOPE")
    return expected


COUNT=17
RELEASE=COUNT.to_bytes(4,"little")+b"CLOSE-OK"
monotonic=time.monotonic
sleep=time.sleep


def pinned_definitions(path,length,digest):
    path=Path(path)
    with path.open("rb",buffering=0) as handle:
        raw=handle.read(length+1)
    need(len(raw)==length and sha256(raw).hexdigest()==digest,"V824_SOURCE_PIN")
    state={"__name__":"_v824_scoped_dependencies","__file__":str(path)}
    exec(compile(raw,str(path),"exec",dont_inherit=True),state)
    return state


def hold_W_sources(stack):
    frozen = json.loads((HERE / "fixture.dependencies.json").read_bytes())
    lease = {name: pinned_definitions(Path(row["path"]), row["bytes"], row["sha256"])
             for name, row in frozen["lease_dependencies"].items()}
    holder_pin=frozen["T01_holder_helper"]
    holder=pinned_definitions(Path(holder_pin["path"]),holder_pin["bytes"],holder_pin["sha256"])
    catalogue_pin=frozen["current_catalogue"]
    with Path(catalogue_pin["path"]).open("rb",buffering=0) as source:
        data=source.read(catalogue_pin["bytes"]+1)
    need(len(data)==catalogue_pin["bytes"] and sha256(data).hexdigest()==catalogue_pin["sha256"],
         "V943_CURRENT_SOURCE_CATALOGUE_PIN")
    catalogue=json.loads(data)
    need(catalogue["source_file_count"]==106 and catalogue["formal_loader_enabled"] is False,
         "V943_CATALOGUE_SCOPE")
    all_originals={}
    read_requests=read_calls=0
    for row in catalogue["source_rows"]:
        path=Path(row["path"])
        fd,handle=holder["original_source"](stack,path)
        observed,meter=holder["check_body"](fd,handle,row)
        info=os.fstat(fd)
        need(info.st_nlink==row["links"] and not info.st_file_attributes&0x400,
             "V943_CURRENT_SOURCE_LINK_OR_REPARSE")
        read_requests+=meter["body_and_EOF_requested"]
        read_calls+=meter["reads"]
        all_originals[str(path).casefold()]=(fd,handle,{**observed,"path":str(path),"links":info.st_nlink,
                                                       "mtime_ns":info.st_mtime_ns,**meter})
    t01=[]
    for row in frozen["T01_rows"]:
        _,handle,seen=all_originals[row["path"].casefold()]
        t01.append((handle,{**seen,"module":row["module"]}))
    sources=[]
    for path in catalogue["proposed_shared_image_rows"]:
        _,handle,seen=all_originals[path.casefold()]
        sources.append((handle,{k:seen[k] for k in ("identity","bytes","sha256","path")}))
    need(len(all_originals)==len({row["identity"] for _,_,row in all_originals.values()})==106
         and len(sources)==17 and len(t01)==6,"V943_SOURCE_PARTITIONS")
    return lease,tuple(sources),read_requests,holder["file_id"],t01,all_originals,read_calls


def send(handle, body):
    need(win.WriteFile(handle,body)==(len(body),0),"V824_PIPE_WRITE")


def run_W_lease_window(lease,sources,source_bytes,identity,request,reply,original,expected,deadline):
    own=win.GetCurrentProcess()
    api=API
    need(api["live_birth"](original)==expected and api["granted_access"](original)==0x101040,
         "V824_W_ORIGINAL_DUP_AUTHORITY")
    costs = {"live": 0, "identity": 0, "duplicate": 0, "retirement_probe": 0, "probe_close": 0,
             "object_compare": 0, "reply_wire_bytes": 0, "final_wire_bytes": 0}
    retirements = []
    compare = ctypes.WinDLL(r"C:\Windows\System32\KernelBase.dll", use_last_error=True).CompareObjectHandles
    compare.argtypes = (H, H)
    compare.restype = BOOL
    reservations = {"PeekNamedPipe": 0, "ReadFile": 0, "FinalReleaseWriteFile": 0}
    caps = {"PeekNamedPipe": 4096, "ReadFile": 170, "FinalReleaseWriteFile": 12}

    def reserve(operation, width):
        candidate = reservations[operation] + width
        if candidate > caps[operation]:
            return False
        reservations[operation] = candidate
        return True

    def same_recipient():
        costs["live"] += 1
        return api["live_birth"](original) == expected

    def same_source(handle, row):
        costs["identity"] += 1
        return identity(handle) == row["identity"]

    def duplicate_readonly(handle):
        costs["duplicate"] += 1
        return win.DuplicateHandle(own, handle, original, 0x120089, False, 0)

    def retired(source, handle):
        need(monotonic() < deadline, "V820_RETIREMENT_DEADLINE")
        event = {"ordinal": len(retirements) + 1, "probe_returned": False,
                 "probe_error": None, "comparison": None, "probe_close_returned": None}
        retirements.append(event)
        costs["retirement_probe"] += 1
        try:
            probe = win.DuplicateHandle(original, handle, own, 0x80, False, 0)
        except OSError as error:
            event["probe_error"] = error.winerror
            if error.winerror == 6:
                return True
            raise
        event["probe_returned"] = True
        event["probe_close_returned"] = False
        try:
            need(monotonic() < deadline, "V820_OBJECT_COMPARE_DEADLINE")
            costs["object_compare"] += 1
            ctypes.set_last_error(0)
            same = bool(compare(source, probe))
            error = ctypes.get_last_error()
            event["comparison"] = {"same": same, "winerror": error}
        finally:
            costs["probe_close"] += 1
            win.CloseHandle(probe)
            event["probe_close_returned"] = True
        return not same and error == 1656

    def write_reply(body):
        need(monotonic() < deadline and len(body) == 12, "V818_LEASE_REPLY")
        costs["reply_wire_bytes"] += len(body)
        send(reply, body)
        return True

    def peek(until):
        need(monotonic() < until, "V818_ISSUER_PEEK_DEADLINE")
        available, _ = win.PeekNamedPipe(request, 0)
        return available

    def read(width, until):
        need(monotonic() < until, "V818_ISSUER_READ_DEADLINE")
        body, status = win.ReadFile(request, width)
        need(status == 0, "V818_ISSUER_READ")
        return body

    def finish(body, until):
        need(monotonic() < until and body == RELEASE, "V818_ISSUER_RELEASE")
        costs["final_wire_bytes"] += len(body)
        send(reply, body)
        return True

    window = lease["window"]["IssuerSerialWindow"](sources, verify_recipient=same_recipient,
              verify_source=same_source, duplicate_readonly=duplicate_readonly, confirm_retired=retired,
              write_reply=write_reply)
    channel = lease["channel"]["IssuerChannel"](window, deadline=deadline, poll_limit=1024, now=monotonic,
                 pause=sleep, reserve=reserve, peek=peek, read=read, finish=finish).run_once()
    report={"channel":channel,"lease_costs":costs,"reservations":reservations,
            "retirements":retirements,"source_body_and_EOF_requested":source_bytes}
    record_step("W_LEASE_CHANNEL_TERMINAL",report)
    return report


def main():
    need(Path(sys.executable)==Path('C:\\Program Files\\Python314\\python.exe'), "V945_CP314_CONTROLLER_REQUIRED")
    result_path = HERE / "nested_chain.actual.json"
    need(not result_path.exists(), "CHAIN_SCOPE_ALREADY_USED")
    with (HERE / "fixture.intent.json").open("x", encoding="utf-8") as stream:
        json.dump({"scope":"ordinary four-deep original custody", "formal_R56_starts":0, "automatic_retries":0}, stream)
    session = os.urandom(16).hex()
    issuer = win.GetCurrentProcess()
    issuer_birth = API["live_birth"](issuer)
    outcomes = {}
    edges = {}
    roots = {}
    caps = {}
    retained = {}
    issued = {}
    grants = {}
    r56abi = LOADER.parent/"g2_platform_abi.cp312-win_amd64.pyd"
    with ExitStack() as listeners:
        frozen=json.loads((HERE/"fixture.dependencies.json").read_bytes())
        lease,sources,source_bytes,identity,t01,all_sources,source_read_calls=hold_W_sources(listeners)
        prefix_replies={role:make_outbound(session,role,"reply") for role in ("H","L")}
        for endpoint in prefix_replies.values():
            listeners.callback(win.CloseHandle,endpoint)
        W_reply=make_outbound(session,"W","reply")
        W_request=make_outbound(session,"W","request",access=1)
        listeners.callback(win.CloseHandle,W_reply)
        listeners.callback(win.CloseHandle,W_request)
        W_component={}
        guards = [read_guard(listeners, IMAGE, 107312, EXE_SHA),
                  read_guard(listeners, IMAGE.with_name("python312._pth"), 11, PTH_SHA)]
        lanes = {}
        for role in ROLES:
            value = create_named(name(session, role), 3|0x80000, 1|8, 1, 32768, 32768, 1000, None)
            need(value and value != ctypes.c_void_p(-1).value, "CHAIN_LISTENER_CREATE")
            listeners.callback(win.CloseHandle, value)
            lanes[role] = Lane(value)
            if role!="ROOT":
                grant=make_outbound(session,role,"grant")
                listeners.callback(win.CloseHandle,grant)
                grants[role]=Lane(grant)
        root = spawn("ROOT", session, issuer_birth["pid"])
        original = int(root._handle)
        roots["ROOT"] = API["live_birth"](original)
        caps["ROOT"] = win.DuplicateHandle(issuer, original, issuer, API["QUERY_WAIT_DUP_PARENT"], False, 0)
        listeners.callback(win.CloseHandle, caps["ROOT"])
        outcomes["ROOT"] = {"connected": acknowledge(lanes["ROOT"], "ROOT", roots["ROOT"], issuer_birth)}
        def start_role(role):
            if role=="ROOT":
                lanes[role].send({"step":"ROLE_AUTHORIZED","role":role})
            else:
                item=issued[role]
                body=canonical(item["offer"])
                grant=canonical({"state":"R56_DESCENDANT_GRANT_BOUND","role":role,
                                 "attempt":attempt_for(session,role),"recipient":roots[role],
                                 "offer_sha256":sha256(body).hexdigest()})
                if role=="W":
                    item["message"]["deadline"]=monotonic()+8
                    item["message"]["component"]={key:frozen[key] for key in
                        ("payload","loader","overlay","workload_helper","worker_source")}
                    item["message"]["certificate"]=item["offer"]["certificate"]
                    item["message"]["source_rows"]=item["offer"]["files"]
                lanes[role].send(item["message"])
                accept(grants[role])
                grants[role].expect_peer(client_pid,roots[role]["pid"])
                item["actual_grant_frame_bytes"]=wire_send(grants[role].handle,grant)
                item["actual_offer_bound_frame_bytes"]=len(body)+4
                if role in prefix_replies:
                    reply_lane=Lane(prefix_replies[role])
                    accept(reply_lane)
                    reply_lane.expect_peer(client_pid,roots[role]["pid"])
                if role=="W":
                    for endpoint in (W_reply,W_request):
                        transport=Lane(endpoint)
                        accept(transport)
                        transport.expect_peer(client_pid,roots[role]["pid"])
                    W_component["lease_window"]=run_W_lease_window(lease,sources,source_bytes,identity,
                                                       W_request,W_reply,caps[role],roots[role],item["message"]["deadline"])
                    need(W_component["lease_window"]["channel"]["state"]=="ALL_LEASES_RELEASED_AND_NOTIFIED",
                         "V824_W_WINDOW_UNKNOWN")
            receipt=lanes[role].receive()
            need(receipt.get("step")=="ROLE_PREFIX_RECEIPT" and receipt.get("role")==role,
                 "V823_EARLY_PREFIX_FRAME")
            record_step("ROLE_PREFIX_RECEIPT",{"role":role,"birth":roots[role],"prefix":receipt["prefix"]})

        for index in range(len(ROLES)-1):
            role, child = ROLES[index:index+2]
            lane = lanes[role]
            need(API["live_birth"](caps[role]) == roots[role], "CHAIN_PARENT_ORIGINAL_BEFORE_RELEASE")
            start_role(role)
            offer = lane.receive()
            need(offer["step"] == "OFFER_CHILD" and offer["role"] == child, "CHAIN_CHILD_OFFER")
            pull = API["OriginalPull"](caps[role], roots[role], IMAGE)
            verified = pull.pull(offer["creation_original"], offer["birth"])
            roots[child] = verified["birth"]
            retained[child] = pull
            caps[child] = win.DuplicateHandle(caps[role], offer["creation_original"], issuer,
                                             API["QUERY_WAIT_DUP_PARENT"], False, 0)
            listeners.callback(win.CloseHandle,caps[child])
            need(API["granted_access"](caps[child])==API["QUERY_WAIT_DUP_PARENT"]
                 and API["live_birth"](caps[child])==roots[child], "CHAIN_NEXT_PARENT_TABLE_CAPABILITY")
            local_parent = win.DuplicateHandle(issuer,caps[role],caps[child],0x101000,False,0)
            local_issuer = win.DuplicateHandle(issuer,issuer,caps[child],0x101000,False,0)
            payload = {"schema":"r56-shared-runtime-images/1","role":child,"attempt":attempt_for(session,child),
                       "certificate":{"path":str(HERE/"ORDINARY_PREFIX_CERTIFICATE.json"),"bytes":64,"sha256":"7"*64},
                       "holder":issuer_birth,"recipient":roots[child],
                       "files":[{"path":str(r56abi),"bytes":34816,
                                 "sha256":"6958505a12a4ed288a32a346cf2ae9a437c72d8d1a1a69728e55e09e6da62079",
                                 "identity":"ea66413a66410931a6cd1c00000001000000000000000000"}]}
            message = {"step":"ROLE_AUTHORIZED","role":child,"parent":roots[role],"issuer":issuer_birth,
                       "parent_original":local_parent,"issuer_original":local_issuer}
            if child=="W":
                payload["files"]=[row for _,row in sources]
                payload["certificate"]={"path":str(HERE/"INERT_W_FIXTURE_CERTIFICATE.json"),"bytes":64,"sha256":"7"*64}
            issued[child] = {"offer":payload,"message":message}
            lane.send({"step":"CHILD_ORIGINALS_HELD","role":child,"birth":roots[child],"offer":payload})
            closed = lane.receive()
            need(closed == {"step": "PARENT_CREATION_ORIGINAL_CLOSED", "role": child, "birth": roots[child]}, "CHAIN_PARENT_CLOSE_FRAME")
            held = pull.terminal_and_close(0)
            need(held == {"state": "ORIGINAL_STILL_LIVE", "original_closed": False}, "CHAIN_CHILD_STILL_HELD")
            edges[role + "->" + child] = {"verified_child": verified, "parent_original_close_confirmed": True,
                                         "retained_child_still_live": True, "issuer_has_relay_capability": child != "W"}
            record_step("CHILD_ORIGINAL_BOUND",{"role":child,"birth":roots[child],"parent":roots[role]})
            outcomes[child] = {"connected": acknowledge(lanes[child], child, roots[child], roots[role])}
        start_role("W")
        for index in range(len(ROLES)-1, 0, -1):
            child, role = ROLES[index], ROLES[index-1]
            lanes[child].send({"step": "ROLE_FINISH", "role": child})
            end = retained[child].terminal_and_close(8000)
            need(end["exit_code"] == 0 and end["original_closed"], "CHAIN_CHILD_TERMINAL")
            data = lanes[role].receive()
            need(data["step"] == "CHILD_STREAMS" and data["role"] == child, "CHAIN_CHILD_STREAMS_SCOPE")
            outcomes[child].update(original_end=end, streams=data, role_receipt=validated_streams(data, child))
            record_step("ROLE_ORIGINAL_TERMINAL",{"role":child,"terminal":end,"stdout_EOF":data["stdout_EOF"],
                                                  "stderr_EOF":data["stderr_EOF"]})
        lanes["ROOT"].send({"step": "ROLE_FINISH", "role": "ROOT"})
        root.wait(timeout=8)
        root_terminal = API["snapshot"](original)
        need(root.returncode == 0 and root_terminal["pid"] == roots["ROOT"]["pid"]
             and root_terminal["created"] == roots["ROOT"]["created"] and API["wait"](original, 0) == 0,
             "CHAIN_ROOT_TERMINAL")
        root._handle.Close()
        data = streams(root)
        outcomes["ROOT"].update(original_end={"terminal": root_terminal, "exit_code": 0, "original_closed": True},
                                streams=data, role_receipt=validated_streams(data, "ROOT"))
        need(all(identity(h)==row["identity"] for h,row in [*sources,*t01]),"V824_SOURCE_TERMINAL_IDENTITY")
        W_component["sources_held_until_W_terminal"]=23
        for fd,handle,record in all_sources.values():
            facts=os.fstat(fd)
            need(identity(handle)==record["identity"] and
                 (facts.st_size,facts.st_mtime_ns,facts.st_nlink)==
                 (record["bytes"],record["mtime_ns"],record["links"]),
                 "V943_TERMINAL_FULL_SOURCE_WINDOW")
        W_component["full_runtime_sources_held_until_all_terminals"]=len(all_sources)
        W_component["full_source_window_calls"]=source_read_calls
        W_component["T01_holder"]=[row for _,row in t01]
        measures = {role: lane.meter() for role, lane in lanes.items()}
        for stream,before in guards:
            end=os.fstat(stream.fileno())
            need((end.st_dev,end.st_ino,end.st_size,end.st_mtime_ns,end.st_nlink)==before,
                 "V768_RUNTIME_ORIGINAL_CHANGED")
    charges={role: value["role_receipt"]["prefix"] for role,value in outcomes.items()}
    for parent,child in zip(ROLES,ROLES[1:]):
        receipt=charges[child]["authenticated_edge"]
        need(receipt["direct_parent"]==roots[parent] and receipt["issuer"]==issuer_birth
             and receipt["borrowed_closed"] and receipt["attempt"]==attempt_for(session,child)
             and receipt["frame_read_bytes"] == issued[child]["actual_grant_frame_bytes"]+
                                                 issued[child]["actual_offer_bound_frame_bytes"],
             "V823_AUTHENTICATION_AND_CHAIN_JOIN")
    work=outcomes["W"]["role_receipt"]["workload"]
    resolver_paths=outcomes["W"]["role_receipt"]["current_published_resolver_paths"]
    need(resolver_paths=={name:str(LOADER.parent/(name+".py")) for name in
                          ("dual_origin_grant","authenticated_serial_resolver")},
         "V943_LIVE_CURRENT_RELEASE_MODULE_PATHS")
    need(len(work["variants"])==20 and work["budget"]["faults"]==37 and work["budget"]["callbacks"]==66,
         "V824_COMPLETE_W_ROSTER")
    need(outcomes["W"]["role_receipt"]["images"]==17 and W_component["lease_window"]["channel"]["final_release_returned"],
         "V824_W_RELEASE_AND_IMAGES")
    wit=work["witness"]
    path=Path(wit["path"])
    need(path==HERE/"outputs"/"LOCAL_CONTROL_FLOW_WITNESS.jsonl" and 0<wit["bytes"]<=524288,
         "V824_WITNESS_SCOPE")
    with path.open("rb",buffering=0) as stream:
        body=stream.read(wit["bytes"]+1)
    need(len(body)==wit["bytes"] and sha256(body).hexdigest()==wit["sha256"],"V824_WITNESS_HASH")
    variants=[json.loads(line) for line in body.splitlines()]
    need(len(variants)==20 and [item["variant_id"] for item in variants]==work["variants"]
         and all(item["result"]["status"]=="PASS" for item in variants),"V824_WITNESS_ORDER")
    held={row["module"]:row for row in W_component["T01_holder"]}
    t=work["t01"]
    for source in ("_compression","bz2","lzma","shutil"):
        row=t["consumed"][source]
        need(row["source_closed"] and all(row[k]==held[source][k] for k in ("path","identity","bytes","sha256")),
             "V824_T01_CONSUMED_"+source)
    checked={row["path"]:row for row in t["extension_images"]["rows"]}
    for source in ("_bz2","_lzma"):
        row=checked[held[source]["path"]]
        need(row["identity"]==held[source]["identity"] and row["bytes"]==held[source]["bytes"] and row["same_ntstatus"]==0
             and row["unmap_returned"] and row["source_closed"],"V824_T01_IMAGE_"+source)
    result = {"state": "PASS_ORDINARY_AUTHORIZED_FOUR_LEVEL_CHAIN_FULL_SAME_W", "issuer": issuer_birth,
              "authenticated_child_edges":3,"W_component":W_component,
              "runtime":str(IMAGE),"runtime_sources_held_to_all_terminals":True,"loader_prefix":charges,
              "loader_prefix_requested_bytes":sum(v["named_loader_charge"]["read_bytes"]+
                                                  v["loader_file_requested"] for v in charges.values()),
              "loader_named_calls_excluding_outer_loader_file":sum(v["named_loader_charge"]["win32"]
                                                                   for v in charges.values()),
              "roles": outcomes, "edges": edges, "issuer_side_control_counters": measures,
              "all_issuer_relay_capabilities_and_listeners_closed": True,
              "ordinary_fixture_starts": 4, "formal_starts": 0, "protected_writes": 0, "automatic_retries": 0}
    with result_path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print(result["state"])


if __name__ == "__main__":
    if len(sys.argv) == 5 and sys.argv[1] == "--role":
        role_program(sys.argv[2], sys.argv[3], int(sys.argv[4]))
    else:
        need(len(sys.argv) == 1, "CHAIN_FIXTURE_ARGUMENTS")
        try:
            main()
        except BaseException as error:
            marker = HERE / "fixture.stopped.actual.json"
            if (HERE / "fixture.intent.json").is_file() and not marker.exists():
                with marker.open("x",encoding="utf-8",newline="\n") as out:
                    json.dump({"state":"UNKNOWN_NO_RETRY","type":type(error).__name__,"issue":str(error)[:384],
                               "formal_R56_starts":0},out,ensure_ascii=False)
                    out.write("\n")
            raise
