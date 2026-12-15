"""Bind a postbirth manifest to the current ordinary four-role chain."""

import _winapi as win
import ast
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
from threading import Event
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
    entry = HERE / 'borrower_role.py'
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


class RetainedIssuerScope(ExitStack):
    def __exit__(self, kind, error, trace):
        if kind is not None:
            record_step("ISSUER_CUSTODY_AFTER_FIRST_FAILURE", {"state":"UNKNOWN_NO_RETRY",
                "holder":API["live_birth"](win.GetCurrentProcess()),"issue":str(error)[:200],
                "originals_and_channels_kept":True,"formal_R56_starts":0})
            Event().wait()
        return super().__exit__(kind,error,trace)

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


def acknowledge(lane, role, birth, parent):
    accept(lane)
    lane.expect_peer(client_pid, birth["pid"])
    receipt = lane.receive()
    stdin_context = {"stdin_carrier_pending":True} if role=="ROOT" else {
        "original_stdin_sha256":sha256(stdio_marker(role)).hexdigest()}
    need(receipt == {"step":"ROLE_CONNECTED","role":role,"birth":birth,"direct_parent":parent["pid"],**stdin_context},
         "CHAIN_ROLE_BOOTSTRAP_SCOPE")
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


def run_lease_window(role,lease,sources,source_bytes,identity,request,reply,original,expected,deadline):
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
    record_step("LEASE_CHANNEL_TERMINAL",{"role":role,"report":report})
    return report


def current_root_working_set(sample):
    need(sample["minimum"] == 204800 and sample["maximum"] == 67108864
         and sample["flags"] & 4 and not sample["flags"] & 8,"V1126_ROOT_HARD_WORKING_SET")


def launch_root_under_guard(listeners,session,issuer_pid,identity):
    helper_ref={'path': 'D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_V657_NATIVE_R5_LIVE_JOB_CONTROLS_V1\\run_r5_probe.py', 'bytes': 13606, 'sha256': '55663d9d8389e63ad738592f48a4ea73a35bbb5152f08740401502ee07e0b36d'}
    path=Path(helper_ref["path"])
    raw=path.read_bytes()
    need(len(raw)==helper_ref["bytes"] and sha256(raw).hexdigest()==helper_ref["sha256"],"V1126_R5_FIXTURE_HELPER")
    support={"__name__":"_v1126_kernel_control_helper","__file__":str(path)}
    exec(compile(raw,str(path),"exec"),support)
    kernel=support["kernel_calls"]()
    raw_kernel=ctypes.WinDLL(r"C:\Windows\System32\kernel32.dll",use_last_error=True)
    from ctypes import wintypes
    resume=raw_kernel.ResumeThread
    resume.argtypes,resume.restype=[wintypes.HANDLE],wintypes.DWORD
    hard_ws=raw_kernel.SetProcessWorkingSetSizeEx
    hard_ws.argtypes,hard_ws.restype=[wintypes.HANDLE,ctypes.c_size_t,ctypes.c_size_t,wintypes.DWORD],wintypes.BOOL
    job=kernel.CreateJobObjectW(None,None)
    need(job,"V1126_ROOT_ORDINARY_JOB_CREATE")
    listeners.callback(win.CloseHandle,job)
    settings=support["Extended"]()
    settings.basic.flags=0x2300
    settings.process_limit=128*1024*1024
    settings.job_limit=256*1024*1024
    need(kernel.SetInformationJobObject(job,9,ctypes.byref(settings),ctypes.sizeof(settings)),
         "V1126_ROOT_ORDINARY_JOB_SETTINGS")

    def live_readback(process):
        member=wintypes.BOOL()
        need(kernel.IsProcessInJob(process,job,ctypes.byref(member)) and member.value,"V1126_ROOT_OWN_JOB_ORIGINAL")
        minimum=ctypes.c_size_t()
        maximum=ctypes.c_size_t()
        flags=wintypes.DWORD()
        need(kernel.GetProcessWorkingSetSizeEx(process,ctypes.byref(minimum),ctypes.byref(maximum),ctypes.byref(flags)),
             "V1126_ROOT_HARD_WORKING_SET_READBACK")
        sample={"minimum":minimum.value,"maximum":maximum.value,"flags":flags.value,"fixture_job_member":True}
        current_root_working_set(sample)
        return sample

    def job_readback():
        seen=support["Extended"]()
        used=wintypes.DWORD()
        need(kernel.QueryInformationJobObject(job,9,ctypes.byref(seen),ctypes.sizeof(seen),ctypes.byref(used))
             and used.value==ctypes.sizeof(seen),"V1126_JOB_LIMIT_AND_PEAK")
        need(seen.basic.flags==settings.basic.flags and seen.process_limit==settings.process_limit
             and seen.job_limit==settings.job_limit,"V1126_JOB_SETTINGS_CHANGED")
        return {"flags":seen.basic.flags,"process_commit_limit":seen.process_limit,"job_commit_limit":seen.job_limit,
                "job_process_commit_peak":seen.peak_process,"job_commit_peak":seen.peak_job}

    report={"initial_job":job_readback()}
    carrier=HERE/"root-postbirth-carrier.sha256"
    manifest=HERE/"root-postbirth-unsigned-manifest.json"
    need(not carrier.exists() and not manifest.exists(),"V1136_BIRTH_FILES_ALREADY_PRESENT")
    writer=win.CreateFile(str(carrier),0xc0020080,3,0,1,0x00200000,0)
    empty_identity=identity(writer)
    writer_stream=listeners.enter_context(os.fdopen(msvcrt.open_osfhandle(writer,os.O_WRONLY|os.O_BINARY|os.O_NOINHERIT),
                                                   "wb",buffering=0))
    reader=win.CreateFile(str(carrier),0x80000000,3,0,3,0x00200000,0)
    reader_stream=listeners.enter_context(os.fdopen(msvcrt.open_osfhandle(reader,os.O_RDONLY|os.O_BINARY|os.O_NOINHERIT),
                                                   "rb",buffering=0))
    need(identity(reader)==empty_identity,"V1136_SEPARATE_READONLY_ORIGINAL")
    manifest_pair={}
    create=win.CreateProcess
    def suspended_root(*args):
        original,thread,pid,tid=create(*args[:5],args[5]|4,*args[6:])
        try:
            need(kernel.AssignProcessToJobObject(job,original),"V1126_ASSIGN_OWN_SUSPENDED_ROOT")
            need(hard_ws(original,204800,67108864,6),"V1126_SET_OWN_ROOT_HARD_WORKING_SET")
            report["before_resume"]=live_readback(original)
            birth=API["live_birth"](original)
            payload=canonical({"schema":"g2-r56-postbirth-unsigned-manifest-fixture/1","approved":False,
                "execution_authorized":False,"role_birth":birth,"ordinary_issuer_pid":issuer_pid,"loader_source":LOADER_SHA})
            value=sha256(payload).hexdigest()
            with manifest.open("xb",buffering=0) as stream:
                need(stream.write(payload)==len(payload),"V1136_MANIFEST_WRITE")
                os.fsync(stream.fileno())
            need(writer_stream.write(value.encode("ascii"))==64,"V1136_CARRIER_WRITE")
            os.fsync(writer_stream.fileno())
            writer_stream.close()
            carrier_guard, cstamp=read_guard(listeners,carrier,64,sha256(value.encode("ascii")).hexdigest())
            manifest_guard, mstamp=read_guard(listeners,manifest,len(payload),value)
            ch=msvcrt.get_osfhandle(carrier_guard.fileno())
            mh=msvcrt.get_osfhandle(manifest_guard.fileno())
            need(identity(ch)==empty_identity,"V1136_CARRIER_FILE_ORIGINAL")
            try:
                unexpected=win.CreateFile(str(carrier),0x40000000,3,0,3,0,0)
            except OSError as error:
                need(error.winerror==32,"V1136_PRE_RESUME_CARRIER_SHARE_DENIAL")
            else:
                win.CloseHandle(unexpected)
                raise ValueError("V1136_UNEXPECTED_NEW_WRITER")
            manifest_pair.update({"birth":birth,"digest":value,"manifest_bytes":len(payload),
                "manifest_identity":identity(mh),"carrier_identity":identity(ch),"pre_resume_writer_refusal":32,
                "manifest_file_ref":{"path":str(manifest),"sha256":value,"bytes":len(payload)}})
            def recheck_manifest_originals():
                for stream,expected_stamp,object_id in ((carrier_guard,cstamp,manifest_pair["carrier_identity"]),
                                                        (manifest_guard,mstamp,manifest_pair["manifest_identity"])):
                    stat=os.fstat(stream.fileno())
                    need((stat.st_dev,stat.st_ino,stat.st_size,stat.st_mtime_ns,stat.st_nlink)==expected_stamp
                         and identity(msvcrt.get_osfhandle(stream.fileno()))==object_id,"V1136_MANIFEST_OR_CARRIER_ORIGINAL_CHANGED")
            manifest_pair["recheck"]=recheck_manifest_originals
            need(API["live_birth"](original)==birth,"V1136_SAME_ROOT_BEFORE_RESUME")
            need(resume(thread)==1,"V1126_ROOT_RESUME_RETURN")
        except BaseException as error:
            record_step("OWNED_ROOT_CUSTODY_RETAINED",{"state":"UNKNOWN_NO_RETRY","pid":pid,"issue":str(error)[:160]})
            Event().wait()
        return original,thread,pid,tid
    win.CreateProcess=suspended_root
    try:
        args=[str(IMAGE),"-I","-S","-B","-u","-X","utf8",str(HERE/"borrower_role.py"),"--role","ROOT",session,str(issuer_pid)]
        proc=subprocess.Popen(args,stdin=reader_stream,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                              close_fds=True,creationflags=8)
        record_step("ORDINARY_CREATE_RETURNED",{"role":"ROOT","pid":proc.pid,"parent_pid":os.getpid()})
    finally:
        win.CreateProcess=create
    return proc,report,live_readback,job_readback,manifest_pair


def main():
    need(Path(sys.executable)==Path('C:\\Program Files\\Python314\\python.exe'), "V945_CP314_CONTROLLER_REQUIRED")
    result_path = HERE / "nested_chain.actual.json"
    need(not result_path.exists(), "CHAIN_SCOPE_ALREADY_USED")
    with (HERE / "fixture.intent.json").open("x", encoding="utf-8") as stream:
        json.dump({"scope":"ordinary postbirth unsigned manifest and four-role release", "formal_R56_starts":0, "automatic_retries":0}, stream)
    borrower=HERE / "borrower_role.py"
    need(sha256(borrower.read_bytes()).hexdigest()=='b25cf1c1a14fe19cc4b1bc9062287c50e1567d77466bbb4919d492e573cf1a98',"V1123_BORROWER_EXACT_SOURCE")
    need(sha256((HERE / "W_entry.py").read_bytes()).hexdigest() == '2909a5a78c837b3bbe1d0deb9fdf9a7db03165c8e0f56cd2d6ea068e9ee4a4ff',"V1126_W_EXACT_SOURCE")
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
    with RetainedIssuerScope() as listeners:
        frozen=json.loads((HERE/"fixture.dependencies.json").read_bytes())
        lease,sources,source_bytes,identity,t01,all_sources,source_read_calls=hold_W_sources(listeners)
        serial_replies={role:make_outbound(session,role,"reply") for role in ROLES[1:]}
        serial_requests={role:make_outbound(session,role,"request",access=1) for role in ROLES[1:]}
        for endpoint in (*serial_replies.values(),*serial_requests.values()):
            listeners.callback(win.CloseHandle,endpoint)
        lease_reports={}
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
        root,root_resource,root_live_readback,root_job_readback,manifest_pair=launch_root_under_guard(listeners,session,issuer_birth["pid"],identity)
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
                item["message"]["deadline"]=monotonic()+8
                item["message"]["certificate"]=item["offer"]["certificate"]
                item["message"]["source_rows"]=item["offer"]["files"]
                if role=="W":
                    item["message"]["component"]={key:frozen[key] for key in
                        ("payload","loader","overlay","workload_helper","worker_source")}
                lanes[role].send(item["message"])
                accept(grants[role])
                grants[role].expect_peer(client_pid,roots[role]["pid"])
                item["actual_grant_frame_bytes"]=wire_send(grants[role].handle,grant)
                item["actual_offer_bound_frame_bytes"]=len(body)+4
                for endpoint in (serial_replies[role],serial_requests[role]):
                    transport=Lane(endpoint)
                    accept(transport)
                    transport.expect_peer(client_pid,roots[role]["pid"])
                lease_reports[role]=run_lease_window(role,lease,sources,source_bytes,identity,
                    serial_requests[role],serial_replies[role],caps[role],roots[role],item["message"]["deadline"])
                need(lease_reports[role]["channel"]["state"]=="ALL_LEASES_RELEASED_AND_NOTIFIED",
                     "V1117_ISSUER_WINDOW_INCOMPLETE")
            receipt=lanes[role].receive()
            need(receipt.get("step")=="ROLE_PREFIX_RECEIPT" and receipt.get("role")==role,
                 "V823_EARLY_PREFIX_FRAME")
            if role=="ROOT":
                observed=receipt["prefix"]["manifest_observation"]
                need(observed["birth"]==manifest_pair["birth"] and observed["digest"]==manifest_pair["digest"]
                     and observed["approved"] is False and observed["manifest_eof"] and observed["carrier"]["eof"]
                     and observed["manifest_bytes"]==manifest_pair["manifest_bytes"],"V1136_CHILD_SAME_MANIFEST_AND_BIRTH")
                for key, volume, file_id in (("carrier_identity",observed["carrier"]["volume"],observed["carrier"]["file_id"]),
                                              ("manifest_identity",observed["manifest_volume"],observed["manifest_file_id"])):
                    raw=bytes.fromhex(manifest_pair[key])
                    need(volume==int.from_bytes(raw[:8],"big") and file_id==int.from_bytes(raw[8:],"little"),
                         "V1136_SAME_IMPORTED_CARRIER_AND_MANIFEST_FILE_IDS")
                manifest_pair["root_readback"]=observed
                manifest_pair["recheck"]()
                root_resource["live_after_prefix"]=root_live_readback(original)
                root_resource["live_job"]=root_job_readback()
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
            payload["files"]=[row for _,row in sources]
            payload["certificate"]={"path":str(HERE/(child+"_INERT_FIXTURE_CERTIFICATE.json")),"bytes":64,"sha256":"7"*64}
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
        start_role(ROLES[-1])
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
        root_resource["job_after_all_original_role_terminals"]=root_job_readback()
        manifest_pair.pop("recheck")()
        manifest_pair["original_guards_rechecked_after_W_and_ROOT_terminal"]=True
        root._handle.Close()
        data = streams(root)
        outcomes["ROOT"].update(original_end={"terminal": root_terminal, "exit_code": 0, "original_closed": True},
                                streams=data, role_receipt=validated_streams(data, "ROOT"))
        need(all(identity(h)==row["identity"] for h,row in [*sources,*t01]),"V824_SOURCE_TERMINAL_IDENTITY")
        for fd,handle,record in all_sources.values():
            facts=os.fstat(fd)
            need(identity(handle)==record["identity"] and
                 (facts.st_size,facts.st_mtime_ns,facts.st_nlink)==
                 (record["bytes"],record["mtime_ns"],record["links"]),
                 "V943_TERMINAL_FULL_SOURCE_WINDOW")
        full_source_window = {"runtime_sources_until_all_terminals":len(all_sources),
                              "selected_source_body_and_EOF_requests":source_bytes,
                              "full_source_window_calls":source_read_calls,
                              "T01_holder":[row for _,row in t01]}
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
    need(all(charges[role]["authenticated_edge"]["final_release_body_bytes"]==12 for role in ("H","L")),
         "V1117_BOTH_ROLE_RELEASES")
    need(all(lease_reports[role]["channel"]["final_release_returned"] for role in ("H","L","W")),
         "V1126_ALL_FINAL_RELEASES_RETURNED")
    workload=outcomes["W"]["role_receipt"]["workload"]
    need((len(workload["variants"]),workload["budget"]["faults"],workload["budget"]["callbacks"])==(20,37,66),
         "V1126_SAME_W_COMPLETE")
    witness=workload["witness"]
    witness_path=Path(witness["path"])
    need(witness_path==HERE/"outputs"/"LOCAL_CONTROL_FLOW_WITNESS.jsonl" and 0<witness["bytes"]<=524288,
         "V1126_W_WITNESS_SCOPE")
    with witness_path.open("rb",buffering=0) as stream:
        body=stream.read(witness["bytes"]+1)
    need(len(body)==witness["bytes"] and sha256(body).hexdigest()==witness["sha256"],"V1126_W_WITNESS_DIGEST")
    variants=[json.loads(line) for line in body.splitlines()]
    need([row["variant_id"] for row in variants]==workload["variants"] and
         all(row["result"]["status"]=="PASS" for row in variants),"V1126_W_VARIANT_ORDER")
    t01=workload["t01"]
    held_t01={row["module"]:row for row in full_source_window["T01_holder"]}
    for module_key in ("_compression","bz2","lzma","shutil"):
        row=t01["consumed"][module_key]
        need(row["source_closed"] and all(row[key]==held_t01[module_key][key] for key in ("path","identity","bytes","sha256")),
             "V1126_W_T01_BODY")
    observed={row["path"]:row for row in t01["extension_images"]["rows"]}
    for module_key in ("_bz2","_lzma"):
        current=held_t01[module_key]
        row=observed[current["path"]]
        need(row["identity"]==current["identity"] and row["bytes"]==current["bytes"] and row["same_ntstatus"]==0
             and row["unmap_returned"] and row["source_closed"],"V1126_W_T01_IMAGE")
    result={"state":"PASS_ORDINARY_POSTBIRTH_MANIFEST_AND_FOUR_ROLE_RELEASE_FULL_W","issuer":issuer_birth,
            "authenticated_child_edges":3,"serial_windows":lease_reports,"root_resource":root_resource,"W_workload":workload,"manifest_pair":manifest_pair,
            "full_source_window":full_source_window,"runtime":str(IMAGE),"loader_prefix":charges,
            "roles":outcomes,"edges":edges,"issuer_side_control_counters":measures,
            "all_issuer_relay_capabilities_and_listeners_closed":True,
            "ordinary_fixture_starts":4,"formal_R56_starts":0,"formal_native_starts":0,
            "protected_writes":0,"automatic_retries":0}
    with result_path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print(result["state"])


if __name__ == "__main__":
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
