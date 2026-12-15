"""Deliver identical public witness frames from an exact and an unbound endpoint."""

import argparse
from contextlib import ExitStack
import ctypes
from ctypes import wintypes
from hashlib import sha256
import json
from pathlib import Path
import sys
from types import ModuleType, SimpleNamespace
from uuid import uuid4
import _winapi


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
SDK = Path(r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py")
V645 = BASE / "G2_V645_NATIVE_AUTHORITY_REFERENCE_CHANNEL_V1" / "authority_reference_channel.py"
V670 = BASE / "G2_V670_NATIVE_OBSERVER_AUTHORITY_CONNECT_V1" / "fresh_authority_endpoint.py"
V673 = BASE / "G2_V673_NATIVE_REGISTRATION_LIVE_IDENTITY_CONTROL_V1" / "probe.py"
V676 = BASE / "G2_V676_NATIVE_REGISTRATION_TWO_PIPE_ACTUAL_V1" / "probe.py"
PUBLIC_EVENT = {"event":"COMMIT_OBSERVED","commit_sha256":"a"*64,"challenge":"b"*64,"entry_resumes":0}


def load(path, expected, name):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError("FIXTURE_SOURCE_MISMATCH:"+path.name)
    module = ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw,str(path),"exec"),module.__dict__)
    return module


def child(payload,sdk,connector,helpers,bridge):
    api=sdk.Win32(sdk.new_budget(sdk.default_limits()))
    bridge.check_ordinary(api,sdk,connector.require)
    with ExitStack() as held:
        authority=held.enter_context(sdk.OwnedHandle(api,payload["authority_handle"],"fixture_authority_original"))
        deadline=min(api.budget.work_until_ns,sdk.moment_ns()+6_000_000_000)
        pipe=connector.ObserverAuthorityEndpoint(sdk,api,payload["endpoint"]).connect(
            held,authority,payload["authority_birth"],deadline)
        wire=sdk.wire(PUBLIC_EVENT)
        api.write(pipe,wire)
        helpers.emit_ready()
        connector.require(sys.stdin.buffer.read(1)==b"X","FIXTURE_WITNESS_RELEASE")
        pipe.close(tail=True)
    connector.require(api.budget.live_handles==0 and not api.budget.retained,"FIXTURE_WITNESS_CHILD_CLOSE")
    print(json.dumps({"sent_bytes":len(wire),"sha256":sha256(wire).hexdigest()},separators=(",",":")),flush=True)


def available(api, pipe):
    ready=wintypes.DWORD()
    api.budget.charge("fixture_inspect_pending_witness_bytes",read=4)
    api.win(api.PeekNamedPipe(pipe.value,None,0,None,ctypes.byref(ready),None),"fixture witness peek")
    return ready.value


def case(match, sdk, channel, connector, witness, helpers, bridge, module_hash, stages):
    api=sdk.Win32(sdk.new_budget(sdk.default_limits()))
    authority_birth=bridge.check_ordinary(api,sdk,witness.require)
    endpoint=r"\\.\pipe\g2-native-authority-v670-"+uuid4().hex
    command=[sys.executable,"-I","-S","-B","-X","utf8",str(Path(__file__)),module_hash]
    wire=sdk.wire(PUBLIC_EVENT)
    with ExitStack() as held:
        server=bridge.named_listen(api,sdk,held,endpoint,connector)
        publisher=bridge.launch(helpers,command,"observer",
                                {"authority_birth":authority_birth,"endpoint":endpoint},
                                _winapi.GetCurrentProcess(),0x101000)
        with publisher:
            try:
                helpers.ready(witness,publisher,"correct_sender" if match else "wrong_sender",stages)
                deadline=min(api.budget.work_until_ns,sdk.moment_ns()+6_000_000_000)
                bridge.listen(api,sdk,server,deadline,witness.require)
                sender_birth=helpers.fingerprint(api,publisher)
                witness.require(sender_birth["exited"]==0 and sender_birth["in_job"],
                                "FIXTURE_WITNESS_SENDER_LIVE")
                expected_handle=SimpleNamespace(value=int(publisher._handle) if match else api.GetCurrentProcess())
                expected_birth=sender_birth if match else authority_birth
                frame=bridge.byte_channel(channel,sdk,api,connector,server,expected_handle,expected_birth)
                try:
                    witness.IndependentCommitWitness(frame,PUBLIC_EVENT["commit_sha256"],connector.verify_original_peer)
                except ValueError as error:
                    witness.require(str(error)=="COMMIT_WITNESS_QUALIFIED_ISSUER","FORMAL_WITNESS_GATE")
                else:
                    raise ValueError("FORMAL_WITNESS_ACCEPTED_ORDINARY_JOB")
                reader=witness._CommitWitnessReader(frame,PUBLIC_EVENT["commit_sha256"],connector.verify_original_peer)
                queued=available(api,server)
                witness.require(queued==len(wire),"FIXTURE_WITNESS_NOT_FULLY_QUEUED")
                before=api.budget.snapshot()
                event=None
                issue=None
                try:
                    event=reader.observed_commit(deadline)
                except ValueError as error:
                    issue=str(error)
                after=api.budget.snapshot()
                remaining=available(api,server)
                if match:
                    witness.require(event==PUBLIC_EVENT and issue is None and remaining==0,"MATCHED_COMMIT_WITNESS")
                else:
                    witness.require(event is None and issue=="AUTHORITY_ENDPOINT_PEER_PID" and queued==remaining,
                                    "UNBOUND_COMMIT_WITNESS_REACHED_BODY")
                try:
                    reader.observed_commit(deadline)
                except ValueError as error:
                    witness.require(str(error)=="COMMIT_WITNESS_ALREADY_SPENT","FIXTURE_RETRY_NOT_REFUSED")
                else:
                    raise ValueError("FIXTURE_RETRY_ACCEPTED")
                stdout,terminal=helpers.finish(witness,api,publisher,sender_birth,idle=False)
                child_report=json.loads(stdout)
                witness.require(child_report=={"sent_bytes":len(wire),"sha256":sha256(wire).hexdigest()},
                                "FIXTURE_WITNESS_BYTES_DIFFER")
                if match:
                    bridge.wait_eof(api,sdk,server,deadline,witness.require)
                return {"case":"bound_sender" if match else "wrong_original",
                        "sender_birth":sender_birth,"expected_birth":expected_birth,
                        "queued_before":queued,"queued_after":remaining,"event_delivered":event is not None,
                        "issue":issue,"read_and_identity_meter":bridge.metered(before,after),
                        "terminal":terminal,"payload":child_report,"witness_pipe_eof_observed":match}
            finally:
                if publisher.poll() is None:
                    publisher.kill()
                    publisher.communicate(timeout=5)
                publisher._handle.Close()


def save(name, data):
    with (HERE/name).open("x",encoding="utf-8",newline="\n") as stream:
        json.dump(data,stream,ensure_ascii=False,indent=2)
        stream.write("\n")


def main():
    parser=argparse.ArgumentParser(add_help=False)
    parser.add_argument("module_hash")
    parser.add_argument("--role",nargs=2)
    args=parser.parse_args()
    sdk=load(SDK,"1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d","_v681_sdk")
    connector=load(V670,"ad393606a9afb9b5dd5123005b73ec21ce91f32b05ae38694fc532f038578add","_v681_connect")
    sources=load(V645,"287b4cd319582076d7b7ec1bc166f31362602334b9a1f0698748d7912c317ebe","_v681_frame")
    helpers=load(V673,"c390af431ba1b5e87dd7ce866aa309952b1c5d6ea6ad41670a0dc0d8de00f6ef","_v681_fixture")
    bridge=load(V676,"d3dcab14380d24504aaa8b2c98a279897596488a86b4327723462a8eb83fff8f","_v681_bridge")
    witness=load(HERE/"independent_commit_observation.py",args.module_hash,"_v681_commit_witness")
    if args.role:
        role,payload=args.role
        witness.require(role=="observer","FIXTURE_SENDER_ROLE")
        child(json.loads(payload),sdk,connector,helpers,bridge)
        return 0
    save("probe.intent.json",{"module_sha256":args.module_hash,"ordinary_children_max":2,"formal_native_starts":0})
    record={"state":"UNKNOWN_NO_RETRY","module_sha256":args.module_hash,"phases":[],"cases":[],
            "formal_native_starts":0,"formal_native_remaining":1,"decision_files_created":0}
    try:
        for match in (True,False):
            record["cases"].append(case(match,sdk,sources.AuthorityReferenceChannel,connector,witness,helpers,bridge,
                                        args.module_hash,record["phases"]))
        witness.require(record["cases"][0]["payload"]==record["cases"][1]["payload"],"FIXTURE_FRAME_DIFFERENCE")
        record["state"]="SAME_FRAME_ONLY_BOUND_ISSUER_DELIVERED"
    except Exception as error:
        record["issue"]={"type":type(error).__name__,"message":str(error)[:256]}
    save("probe.actual.json",record)
    print(json.dumps({"state":record["state"],"cases":len(record["cases"])}))
    return 0 if record["state"]=="SAME_FRAME_ONLY_BOUND_ISSUER_DELIVERED" else 2


if __name__=="__main__":
    raise SystemExit(main())
