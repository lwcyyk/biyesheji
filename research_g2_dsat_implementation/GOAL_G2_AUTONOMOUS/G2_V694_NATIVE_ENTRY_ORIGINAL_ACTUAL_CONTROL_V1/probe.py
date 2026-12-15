"""Join control registration and observer connection on real ordinary pipes."""

import argparse
from contextlib import ExitStack
import ctypes
from ctypes import wintypes
from hashlib import sha256
import json
from pathlib import Path
import sys
import time
import traceback
from types import ModuleType, SimpleNamespace
from uuid import uuid4
import _winapi


HERE=Path(__file__).resolve().parent
BASE=HERE.parent
SDK=Path(r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py")
V645=BASE/"G2_V645_NATIVE_AUTHORITY_REFERENCE_CHANNEL_V1"/"authority_reference_channel.py"
V670=BASE/"G2_V670_NATIVE_OBSERVER_AUTHORITY_CONNECT_V1"/"fresh_authority_endpoint.py"
V673=BASE/"G2_V673_NATIVE_REGISTRATION_LIVE_IDENTITY_CONTROL_V1"/"probe.py"
V681=BASE/"G2_V681_NATIVE_INDEPENDENT_COMMIT_WITNESS_V1"/"independent_commit_observation.py"
PUBLIC_EVENT={"event":"COMMIT_OBSERVED","commit_sha256":"a"*64,"challenge":"b"*64,"entry_resumes":0}


def load(path, digest, name):
    source=path.read_bytes()
    if sha256(source).hexdigest()!=digest:
        raise ValueError("FIXTURE_SOURCE_CHANGED:"+path.name)
    module=ModuleType(name)
    module.__file__=str(path)
    sys.modules[name]=module
    exec(compile(source,str(path),"exec"),module.__dict__)
    return module


def named_listen(api, sdk, held, name, connector):
    connector.require(connector.LOCAL_ENDPOINT.fullmatch(name),"FIXTURE_LOCAL_LISTENER")
    api.budget.charge("fixture_private_pipe_listener")
    value=api.CreateNamedPipeW(name,3|0x80000,1|8,1,4096,4096,1000,None)
    return held.enter_context(sdk.OwnedHandle(api,value,"fixture_registration_listener"))


def listen(api, sdk, pipe, deadline, require):
    for _ in range(800):
        require(sdk.moment_ns()<deadline,"FIXTURE_CONNECTION_CUTOFF")
        api.budget.charge("fixture_listener_connect_poll")
        returned=api.ConnectNamedPipe(pipe.value,None)
        error=ctypes.get_last_error() if not returned else 0
        if returned or error==535:
            return
        require(error==536,"FIXTURE_LISTENER_ERROR:"+str(error))
        time.sleep(0.005)
    raise ValueError("FIXTURE_LISTENER_POLL_CAP")


def byte_channel(channel_type, sdk, api, connector, pipe, original, birth):
    """Real ordinary peer and mode checks for the existing frame implementation."""
    api.budget.charge("fixture_reference_mode_resolution",calls=2)
    query=ctypes.WinDLL(r"C:\Windows\System32\kernel32.dll",use_last_error=True).GetNamedPipeHandleStateW
    query.argtypes=(wintypes.HANDLE,ctypes.POINTER(wintypes.DWORD),ctypes.c_void_p,ctypes.c_void_p,
                    ctypes.c_void_p,ctypes.c_void_p,wintypes.DWORD)
    query.restype=wintypes.BOOL
    frame=SimpleNamespace(sdk=sdk,api=api,pipe=pipe,authority=original,birth=birth,pipe_state=query,
                          phase="manifest_ref",sequence=0,maximum_request=2048,maximum_response=2048,
                          maximum_polls=600,interval_ns=1_000_000,polls_left=600,bytes_left=2048)
    for name in ("check_time","read_exact","exchange"):
        setattr(frame,name,getattr(channel_type,name).__get__(frame))

    def verify():
        connector.verify_original_peer(api,pipe,original,birth,server_end=False)
        mode=wintypes.DWORD()
        api.budget.charge("fixture_current_reference_mode",read=4)
        api.win(query(pipe.value,ctypes.byref(mode),None,None,None,None,0),"fixture reference mode")
        connector.require(mode.value & 3==1,"FIXTURE_REFERENCE_MODE")

    frame.verify_endpoint=verify
    return frame


def check_ordinary(api, sdk, require):
    own=SimpleNamespace(value=api.GetCurrentProcess())
    token=api.token(own)
    require(token["user_sid"]==sdk.OWNER_SID and token["type"]==1 and token["elevated"]==0
            and not token["appcontainer"], "FIXTURE_ORDINARY_TOKEN_REQUIRED")
    birth=api.fingerprint(own,expected_pid=api.GetProcessId(own.value))
    require(birth["in_job"],"FIXTURE_REQUIRES_EXISTING_ORDINARY_JOB")
    return birth


def wait_eof(api, sdk, pipe, deadline, require):
    for _ in range(600):
        require(sdk.moment_ns()<deadline,"FIXTURE_PIPE_EOF_DEADLINE")
        available=wintypes.DWORD()
        api.budget.charge("fixture_terminal_pipe_peek",read=4,tail=True)
        status=api.PeekNamedPipe(pipe.value,None,0,None,ctypes.byref(available),None)
        error=ctypes.get_last_error() if not status else 0
        if not status and error==109 and available.value==0:
            return
        require(status and available.value==0,"FIXTURE_PIPE_AFTER_TERMINAL")
        time.sleep(0.005)
    raise ValueError("FIXTURE_PIPE_EOF_POLL_CAP")


def metered(before, after):
    return {k:after[k]-before[k] for k in ("calls","read_requests","write_requests","tail_calls",
                                         "tail_read_requests","tail_write_requests","live_handles")}


def act_authority(payload, sdk, rtl, channel_type, connector, helpers, witness_reader):
    require=rtl.require
    api=sdk.Win32(sdk.new_budget(sdk.default_limits()))
    authority_birth=check_ordinary(api,sdk,require)
    with ExitStack() as held:
        manager=held.enter_context(sdk.OwnedHandle(api,payload["manager_handle"],"fixture_manager_original"))
        rtl.verify_original(api,manager,payload["manager_birth"])
        require(payload["manager_birth"]["in_job"],"FIXTURE_MANAGER_JOB")
        control=named_listen(api,sdk,held,payload["control"],connector)
        data=named_listen(api,sdk,held,payload["data"],connector)
        require(rtl.valid_witness_endpoint(payload["witness"]),"FIXTURE_WITNESS_LISTEN_SCOPE")
        api.budget.charge("fixture_witness_listen")
        value=api.CreateNamedPipeW(payload["witness"],3|0x80000,1|8,1,4096,4096,1000,None)
        commit_pipe=held.enter_context(sdk.OwnedHandle(api,value,"fixture_commit_listener"))
        helpers.emit_ready()
        deadline=min(api.budget.work_until_ns,sdk.moment_ns()+8_000_000_000)
        listen(api,sdk,control,deadline,require)
        reader=byte_channel(channel_type,sdk,api,connector,control,manager,payload["manager_birth"])
        try:
            rtl.WitnessRegistrationServer(reader,held,authority_birth,payload["data"],Path(sys.executable),
                                          payload["witness"],Path(sys.executable),Path(sys.executable))
        except ValueError as error:
            require(str(error)=="REGISTRATION_SERVER_QUALIFIED_ORIGINALS","FORMAL_GATE_SHAPE")
        else:
            raise ValueError("FORMAL_GATE_ACCEPTED_ORDINARY_JOB")
        registrar=rtl._WitnessRegistrationExchange(reader,held,authority_birth,payload["data"],Path(sys.executable),
                                                     payload["witness"],Path(sys.executable),Path(sys.executable))
        start=api.budget.snapshot()
        receipt=registrar._serve_once(deadline,lambda birth: birth["in_job"])
        after_reg=api.budget.snapshot()
        second=registrar._serve_issuer_once(deadline,lambda birth: birth["in_job"])
        after_issuer_reg=api.budget.snapshot()
        issuer,issuer_birth=registrar.original_for_commit_witness()
        entry,entry_birth=registrar.original_entry_for_reference_exchange()
        listen(api,sdk,commit_pipe,deadline,require)
        witness_transport=byte_channel(channel_type,sdk,api,connector,commit_pipe,issuer,issuer_birth)
        witness=witness_reader._CommitWitnessReader(witness_transport,PUBLIC_EVENT["commit_sha256"],
                                                     connector.verify_original_peer)
        require(witness.observed_commit(deadline)==PUBLIC_EVENT,"FIXTURE_ORIGINAL_ISSUER_COMMIT")
        api.write(commit_pipe,b"K")
        wait_eof(api,sdk,commit_pipe,deadline,require)
        require(api.wait(issuer,1000,tail=True),"FIXTURE_ISSUER_ORIGINAL_TERMINAL")
        issuer_terminal=api.terminal_fingerprint(issuer,issuer_birth)
        require(api.exit_code(issuer)==0 and issuer is registrar.issuer,"FIXTURE_ISSUER_ORIGINAL_EXIT")
        issuer.close(tail=True)
        require(api.wait(entry,1500,tail=True),"FIXTURE_ENTRY_ORIGINAL_TERMINAL")
        entry_terminal=api.terminal_fingerprint(entry,entry_birth)
        require(api.exit_code(entry)==0 and entry is registrar.entry,"FIXTURE_ENTRY_ORIGINAL_EXIT")
        entry.close(tail=True)
        commit_pipe.close(tail=True)
        observer,observer_birth=registrar.original_for_reference_exchange()
        listen(api,sdk,data,deadline,require)
        peer=connector.verify_original_peer(api,data,observer,observer_birth,server_end=True)
        pipe_reader=byte_channel(channel_type,sdk,api,connector,data,observer,observer_birth)
        require(pipe_reader.read_exact(1,deadline)==b"R","FIXTURE_DATA_REQUEST")
        api.write(data,b"K")
        wait_eof(api,sdk,data,deadline,require)
        require(api.wait(observer,1000,tail=True),"FIXTURE_REGISTERED_OBSERVER_TERMINAL")
        terminal=api.terminal_fingerprint(observer,observer_birth)
        terminal["image_and_job_observed"]="VERIFIED_LIVE_ON_REGISTERED_ORIGINAL_BEFORE_DATA"
        require(api.exit_code(observer)==0 and observer is registrar.observer,"FIXTURE_REGISTERED_ORIGINAL_EXIT")
        observer.close(tail=True)
        data.close(tail=True)
        control.close(tail=True)
    require(api.budget.live_handles==0 and not api.budget.retained,"FIXTURE_AUTHORITY_HANDLE_RETENTION")
    print(json.dumps({"receipt":receipt,"data_peer":peer,"same_registered_original_terminal":terminal,
                      "formal_job_gate_rejected":True,"data_eof":True,
                      "issuer_receipt":second,"same_issuer_original_terminal":issuer_terminal,
                      "same_entry_original_terminal":entry_terminal,
                      "issuer_registration_meter":metered(after_reg,after_issuer_reg),"witness_eof":True,
                      "registration_meter":metered(start,after_reg),
                      "data_custody_and_final_close_meter":metered(after_reg,api.budget.snapshot()),
                      "all_closed":True},separators=(",",":")),flush=True)


def act_observer(payload, sdk, channel_type, connector, helpers):
    require=connector.require
    api=sdk.Win32(sdk.new_budget(sdk.default_limits()))
    birth=check_ordinary(api,sdk,require)
    with ExitStack() as held:
        authority=held.enter_context(sdk.OwnedHandle(api,payload["authority_handle"],"fixture_authority_original"))
        helpers.emit_ready()
        require(sys.stdin.buffer.read(1)==b"X","FIXTURE_RELEASE_AFTER_ACK")
        deadline=min(api.budget.work_until_ns,sdk.moment_ns()+8_000_000_000)
        pipe=connector.ObserverAuthorityEndpoint(sdk,api,payload["data"]).connect(
            held,authority,payload["authority_birth"],deadline)
        api.write(pipe,b"R")
        frame=byte_channel(channel_type,sdk,api,connector,pipe,authority,payload["authority_birth"])
        require(frame.read_exact(1,deadline)==b"K","FIXTURE_DATA_ACK")
        frame.verify_endpoint()
        pipe.close(tail=True)
    require(api.budget.live_handles==0 and not api.budget.retained,"FIXTURE_OBSERVER_HANDLE_RETENTION")
    print(json.dumps({"birth":birth,"authority_pid":payload["authority_birth"]["pid"],
                      "data_ack":True,"all_closed":True,"meter":api.budget.snapshot()},separators=(",",":")),flush=True)


def act_issuer(payload,sdk,rtl,channel_type,connector,helpers):
    api=sdk.Win32(sdk.new_budget(sdk.default_limits()))
    check_ordinary(api,sdk,rtl.require)
    with ExitStack() as held:
        authority=held.enter_context(sdk.OwnedHandle(api,payload["authority_handle"],"fixture_witness_authority"))
        helpers.emit_ready()
        rtl.require(sys.stdin.buffer.read(1)==b"X" and rtl.valid_witness_endpoint(payload["witness"]),
                    "ISSUER_FIXTURE_RELEASE")
        deadline=min(api.budget.work_until_ns,sdk.moment_ns()+8_000_000_000)
        api.budget.charge("fixture_issuer_witness_open_once")
        value=api.CreateFileW(payload["witness"],0xc0000000,0,None,3,0x00110000,None)
        pipe=held.enter_context(sdk.OwnedHandle(api,value,"fixture_issuer_opened_witness"))
        mode=wintypes.DWORD(1)
        api.budget.charge("fixture_issuer_witness_nowait")
        api.win(api.SetNamedPipeHandleState(pipe.value,ctypes.byref(mode),None,None),"fixture issuer nowait")
        frame=byte_channel(channel_type,sdk,api,connector,pipe,authority,payload["authority_birth"])
        frame.verify_endpoint()
        body=sdk.wire(PUBLIC_EVENT)
        api.write(pipe,body)
        rtl.require(frame.read_exact(1,deadline)==b"K","FIXTURE_WITNESS_DATA_ACK")
        frame.verify_endpoint()
        pipe.close(tail=True)
    rtl.require(not api.budget.live_handles and not api.budget.retained,"FIXTURE_WITNESS_CLOSE")
    print(json.dumps({"sent_bytes":len(body),"all_closed":True}),flush=True)


def launch(helpers, command, role, args, parent_source, access):
    owner=_winapi.GetCurrentProcess()
    value=_winapi.DuplicateHandle(owner,parent_source,owner,access,True,0)
    try:
        field="manager_handle" if role=="authority" else "authority_handle"
        payload=args | {field:int(value)}
        return helpers.spawn(command+["--role",role,json.dumps(payload,separators=(",",":"))],(value,))
    finally:
        _winapi.CloseHandle(value)


def run(sdk, rtl, channel_type, connector, helpers, witness_reader, module_hash, phases):
    require=rtl.require
    api=sdk.Win32(sdk.new_budget(sdk.default_limits()))
    owner=check_ordinary(api,sdk,require)
    control_name=r"\\.\pipe\g2-native-authority-v670-"+uuid4().hex
    data_name=r"\\.\pipe\g2-native-authority-v670-"+uuid4().hex
    witness_name=r"\\.\pipe\g2-native-commit-v684-"+uuid4().hex
    command=[sys.executable,"-I","-S","-B","-X","utf8",str(Path(__file__)),module_hash]
    children=[]
    try:
        authority=launch(helpers,command,"authority",{"manager_birth":owner,"control":control_name,"data":data_name,"witness":witness_name},
                         _winapi.GetCurrentProcess(),rtl.QUERY_WAIT|0x40)
        children.append(authority)
        helpers.ready(rtl,authority,"authority_listeners",phases)
        authority_birth=helpers.fingerprint(api,authority)
        phases.append({"state":"AUTHORITY_LIVE","birth":authority_birth})
        original=SimpleNamespace(value=int(authority._handle))
        with ExitStack() as held:
            deadline=min(api.budget.work_until_ns,sdk.moment_ns()+8_000_000_000)
            ctl=connector.ObserverAuthorityEndpoint(sdk,api,control_name).connect(held,original,authority_birth,deadline)
            phases.append({"state":"CONTROL_ORIGINAL_CONNECTED"})
            observer=launch(helpers,command,"observer",{"authority_birth":authority_birth,"data":data_name},
                            int(authority._handle),rtl.QUERY_WAIT)
            children.append(observer)
            helpers.ready(rtl,observer,"observer_waiting_for_registration",phases)
            birth=helpers.fingerprint(api,observer)
            phases.append({"state":"OBSERVER_LIVE","birth":birth})
            borrowed=SimpleNamespace(value=int(observer._handle))
            read=byte_channel(channel_type,sdk,api,connector,ctl,original,authority_birth)
            callback=rtl.AuthorityRegistrationClient(read)
            before=api.budget.snapshot()
            phases.append({"state":"REGISTRATION_ENTERED","authority_exit":authority.poll(),"observer_exit":observer.poll()})
            receipt=callback(authority_original=original,authority_control=ctl,observer_original=borrowed,
                             observer_birth=birth,endpoint=data_name,deadline_ns=deadline)
            after=api.budget.snapshot()
            require(receipt=={"state":rtl.BOUND,"observer_birth":birth,
                              "authority_birth":authority_birth,"endpoint":data_name},"FIXTURE_WIRE_RECEIPT")
            phases.append({"state":"REGISTRATION_RECEIPT_VERIFIED_BEFORE_RELEASE","observer_birth":birth})
            issuer=launch(helpers,command,"issuer",{"authority_birth":authority_birth,"witness":witness_name},
                          int(authority._handle),rtl.QUERY_WAIT)
            children.append(issuer)
            helpers.ready(rtl,issuer,"issuer_waiting_for_witness_registration",phases)
            issuer_birth=helpers.fingerprint(api,issuer)
            borrowed_issuer=SimpleNamespace(value=int(issuer._handle))
            entry=helpers.spawn(command+["--role","entry","{}"])
            children.append(entry)
            helpers.ready(rtl,entry,"entry_waiting_for_original_registration",phases)
            entry_birth=helpers.fingerprint(api,entry)
            borrowed_entry=SimpleNamespace(value=int(entry._handle))
            before_issuer=api.budget.snapshot()
            second=callback.register_issuer(authority_original=original,authority_control=ctl,issuer_original=borrowed_issuer,
                                            issuer_birth=issuer_birth,entry_original=borrowed_entry,entry_birth=entry_birth,
                                            endpoint=witness_name,deadline_ns=deadline)
            after_issuer=api.budget.snapshot()
            require(second=={"state":rtl.ISSUER_BOUND,"issuer_birth":issuer_birth,"entry_birth":entry_birth,
                             "authority_birth":authority_birth,"endpoint":witness_name},"FIXTURE_ISSUER_WIRE_RECEIPT")
            phases.append({"state":"ISSUER_WITNESS_REGISTRATION_BEFORE_RELEASE","issuer_birth":issuer_birth})
            issuer_stdout,issuer_end=helpers.finish(rtl,api,issuer,issuer_birth,idle=False)
            entry_stdout,entry_end=helpers.finish(rtl,api,entry,entry_birth,idle=True)
            issuer_payload=json.loads(issuer_stdout)
            require(issuer_payload=={"sent_bytes":len(sdk.wire(PUBLIC_EVENT)),"all_closed":True},
                    "FIXTURE_WITNESS_SENDER_RECEIPT")
            obs_stdout,obs_end=helpers.finish(rtl,api,observer,birth,idle=False)
            auth_stdout,auth_end=helpers.finish(rtl,api,authority,authority_birth,idle=False)
            wait_eof(api,sdk,ctl,deadline,require)
            ctl.close(tail=True)
        obs,auth=json.loads(obs_stdout),json.loads(auth_stdout)
        require(obs["data_ack"] and obs["all_closed"] and obs["authority_pid"]==authority_birth["pid"]
                and auth["receipt"]==receipt and auth["data_peer"]==birth and auth["data_eof"]
                and auth["all_closed"] and auth["formal_job_gate_rejected"] and api.budget.live_handles==0
                and auth["issuer_receipt"]==second and auth["witness_eof"]
                and auth["same_issuer_original_terminal"]["exited"]==issuer_end["exited"]
                and all(auth["same_entry_original_terminal"][k]==entry_end[k] for k in ("pid","created","exited","image"))
                and not api.budget.retained,"FIXTURE_TWO_PIPE_JOIN")
        native_end=auth["same_registered_original_terminal"]
        require(all(native_end[k]==obs_end[k] for k in ("pid","created","exited","image")),"FIXTURE_TERMINAL_DISAGREEMENT")
        for name,data in (("authority.payload.stdout.raw",auth_stdout),("observer.payload.stdout.raw",obs_stdout),
                          ("issuer.payload.stdout.raw",issuer_stdout),("entry.payload.stdout.raw",entry_stdout)):
            with (HERE/name).open("xb") as stream:
                require(stream.write(data)==len(data),"FIXTURE_STREAM_WRITE")
        return {"registration_receipt_observer":birth,"manager_registration_meter":metered(before,after),
                "authority_measurements":auth,"observer_measurements":obs,"issuer_receipt":second,
                "manager_issuer_registration_meter":metered(before_issuer,after_issuer),
                "held_manager_originals_terminal":{"observer":obs_end,"issuer":issuer_end,"entry":entry_end,"authority":auth_end},"control_eof":True}
    finally:
        for role,p in reversed(list(zip(("authority","observer","issuer","entry"),children,strict=False))):
            natural = p.poll()
            if natural is None:
                p.kill()
            stdout,stderr = p.communicate(timeout=5)
            phases.append({"state":"LOCAL_FIXTURE_TERMINAL_COLLECTED","role":role,"pid":p.pid,
                           "natural_exit_before_cleanup":natural,"final_exit":p.returncode,
                           "remaining_stdout_bytes":len(stdout),"stderr_bytes":len(stderr)})
            if stderr:
                with (HERE/(role+".stderr.raw")).open("xb") as out:
                    out.write(stderr[:8192])
            p._handle.Close()


def save(name, content):
    with (HERE/name).open("x",encoding="utf-8",newline="\n") as stream:
        json.dump(content,stream,ensure_ascii=False,indent=2)
        stream.write("\n")


def main():
    parser=argparse.ArgumentParser(add_help=False)
    parser.add_argument("module_hash")
    parser.add_argument("--role",nargs=2)
    args=parser.parse_args()
    sdk=load(SDK,"1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d","_v674_sdk")
    sources=load(V645,"287b4cd319582076d7b7ec1bc166f31362602334b9a1f0698748d7912c317ebe","_v674_frame")
    connector=load(V670,"ad393606a9afb9b5dd5123005b73ec21ce91f32b05ae38694fc532f038578add","_v674_connect")
    helpers=load(V673,"c390af431ba1b5e87dd7ce866aa309952b1c5d6ea6ad41670a0dc0d8de00f6ef","_v674_fixture")
    rtl=load(HERE.parent/"G2_V693_NATIVE_ENTRY_ORIGINAL_AUTHORITY_JOIN_V1"/"authority_witness_registration_v693.py",args.module_hash,"_v693_registrar")
    witness_reader=load(V681,"aad9ad2f544b1e73b164eebe6affcf84231acc88c0199bf2238081fa9b94edf1","_v689_witness")
    channel=sources.AuthorityReferenceChannel
    if args.role:
        role, raw = args.role
        payload = json.loads(raw)
        if role == "authority":
            act_authority(payload,sdk,rtl,channel,connector,helpers,witness_reader)
        elif role == "observer":
            act_observer(payload,sdk,channel,connector,helpers)
        elif role == "issuer":
            act_issuer(payload,sdk,rtl,channel,connector,helpers)
        elif role == "entry":
            rtl.require(payload=={},"ENTRY_FIXTURE_SCOPE")
            check_ordinary(sdk.Win32(sdk.new_budget(sdk.default_limits())),sdk,rtl.require)
            helpers.emit_ready()
            rtl.require(sys.stdin.buffer.read(1)==b"X","ENTRY_FIXTURE_RELEASE")
        else:
            raise ValueError("FIXTURE_ROLE")
        return 0
    save("probe.intent.json",{"registrar_sha256":args.module_hash,"ordinary_children_max":4,"formal_native_starts":0})
    result={"state":"UNKNOWN_NO_RETRY","registrar_sha256":args.module_hash,"phases":[],
            "formal_native_starts":0,"formal_native_remaining":1}
    try:
        result["observed"]=run(sdk,rtl,channel,connector,helpers,witness_reader,args.module_hash,result["phases"])
        result["state"]="ISSUER_AND_ENTRY_ORIGINALS_ACKNOWLEDGED_AND_WITNESS_OBSERVED"
    except Exception as error:
        result["issue"]={"type":type(error).__name__,"message":str(error)[:256],
                         "frames":[{"leaf":Path(t.filename).name,"line":t.lineno,"function":t.name}
                                   for t in traceback.extract_tb(error.__traceback__)[-8:]]}
    save("probe.actual.json",result)
    print(json.dumps({"state":result["state"]}))
    return 0 if result["state"]=="ISSUER_AND_ENTRY_ORIGINALS_ACKNOWLEDGED_AND_WITNESS_OBSERVED" else 2


if __name__=="__main__":
    raise SystemExit(main())
