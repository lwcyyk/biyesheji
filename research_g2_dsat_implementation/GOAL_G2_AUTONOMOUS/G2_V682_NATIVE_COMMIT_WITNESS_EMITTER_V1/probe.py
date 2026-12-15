"""Build the C emitter and exercise it on privately owned local fixture pipes."""

import argparse
from contextlib import ExitStack
import ctypes
from ctypes import wintypes
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace
from uuid import uuid4
import _winapi


HERE=Path(__file__).resolve().parent
BASE=HERE.parent
V681=BASE/"G2_V681_NATIVE_INDEPENDENT_COMMIT_WITNESS_V1"
V654=BASE/"G2_V654_NATIVE_POSITIVE_CLOCK_SAME_BUILD_V1"/"CANDIDATE"/"issuer"/"build.actual.json"


def ref(path):
    data=path.read_bytes()
    return {"path":str(path),"bytes":len(data),"sha256":sha256(data).hexdigest()}


def save(name,data):
    with (HERE/name).open("x",encoding="utf-8",newline="\n") as stream:
        json.dump(data,stream,ensure_ascii=False,indent=2)
        stream.write("\n")


def build():
    previous=json.loads(V654.read_bytes())
    previous_args=previous["args"]
    cl=Path(previous_args[0])
    if cl.name!="cl.exe" or cl.parent.name!="x64" or not cl.is_file():
        raise ValueError("KNOWN_X64_COMPILER_UNAVAILABLE")
    includes=[x for x in previous_args if x.startswith("/IC:\\Program Files")]
    libraries=[x for x in previous_args if x.startswith("/LIBPATH:C:\\Program Files")]
    require_count=(len(includes),len(libraries))
    if require_count!=(4,3):
        raise ValueError("INCLUDE_OR_LIBRARY_SCOPE")
    args=[str(cl),"/nologo","/TC","/std:c11","/W4","/WX","/O1","/MT","/utf-8","/LD",*includes,
          str(HERE/"probe_emitter.c"),"/Fo"+str(HERE/"probe_emitter.obj"),"/link","/NOLOGO","/MACHINE:X64",
          *libraries,"kernel32.lib","/OUT:"+str(HERE/"probe_emitter.dll"),"/IMPLIB:"+str(HERE/"probe_emitter.lib")]
    proc=subprocess.run(args,cwd=HERE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30)
    for name,body in (("compiler.stdout.raw",proc.stdout),("compiler.stderr.raw",proc.stderr)):
        with (HERE/name).open("xb") as out:
            out.write(body)
    save("emitter_build.actual.json",{"state":"COMPILED" if proc.returncode==0 else "BUILD_REFUSED",
         "exit":proc.returncode,"previous_toolchain_record":ref(V654),"commands":args,
         "inputs":[ref(HERE/name) for name in ("g2_commit_witness_emitter_v1.h","probe_emitter.c")],
         "binary":ref(HERE/"probe_emitter.dll") if proc.returncode==0 else None})
    if proc.returncode!=0:
        raise ValueError("EMITTER_BUILD_REFUSED")
    return ref(HERE/"probe_emitter.dll")["sha256"]


class ProbeResult(ctypes.Structure):
    _fields_=[(name,wintypes.DWORD) for name in
              ("calls","read_bytes","write_bytes","tail_calls","written","frame_bytes","issue")] + [
              (name,wintypes.BOOL) for name in ("write_issued","write_returned","close_issued","retained","second_refused")]


def native_child(sdk, connector, helpers, bridge, public, payload, dll_hash):
    source=HERE/"probe_emitter.dll"
    connector.require(ref(source)["sha256"]==dll_hash,"FIXTURE_DLL_HASH")
    lib=ctypes.WinDLL(str(source))
    emit=lib.G2ProbeWitness
    emit.argtypes=(wintypes.HANDLE,wintypes.DWORD,ctypes.c_ulonglong,wintypes.LPCWSTR,wintypes.BOOL,
                   wintypes.LPCWSTR,ctypes.c_char_p,ctypes.c_char_p,ctypes.POINTER(ProbeResult))
    emit.restype=wintypes.BOOL
    finish=lib.G2ProbeWitnessFinish
    finish.argtypes=(ctypes.POINTER(ProbeResult),)
    finish.restype=wintypes.BOOL
    api=sdk.Win32(sdk.new_budget(sdk.default_limits()))
    own_birth=bridge.check_ordinary(api,sdk,connector.require)
    with sdk.OwnedHandle(api,payload["authority_handle"],"fixture_authority_original") as authority:
        good=payload["match"]
        original=authority.value if good else api.GetCurrentProcess()
        birth=payload["authority_birth"] if good else own_birth
        report=ProbeResult()
        delivered=bool(emit(original,birth["pid"],birth["created"],birth["image"],birth["in_job"],payload["endpoint"],
                            public["commit_sha256"].encode(),public["challenge"].encode(),ctypes.byref(report)))
        connector.require(bool(report.second_refused) and delivered==good,"FIXTURE_NATIVE_EMIT_DISPOSITION")
        if good:
            connector.require(report.write_issued and report.write_returned and report.retained and
                              report.written==report.frame_bytes and not report.close_issued,"NATIVE_WITNESS_NOT_HELD")
        else:
            connector.require(report.issue==4 and not report.write_issued and not report.retained and report.close_issued,
                              "NATIVE_WRONG_AUTHORITY_WRITE")
        initial={name:getattr(report,name) for name,_ in ProbeResult._fields_}
        helpers.emit_ready()
        connector.require(sys.stdin.buffer.read(1)==b"X","FIXTURE_NATIVE_RELEASE")
        if good:
            connector.require(finish(ctypes.byref(report)) and report.close_issued and not report.retained,
                              "FIXTURE_NATIVE_CUSTODY_CLOSE")
        print(json.dumps({"emitted":delivered,"at_ready":initial,"tail_calls":report.tail_calls,
                          "close_returned":bool(report.close_issued and not report.retained)},separators=(",",":")),flush=True)


def fixture_case(match, sdk, connector, helpers, bridge, channel, witness, public, dll_hash, stages):
    api=sdk.Win32(sdk.new_budget(sdk.default_limits()))
    own_birth=bridge.check_ordinary(api,sdk,witness.require)
    endpoint=r"\\.\pipe\g2-native-authority-v670-"+uuid4().hex
    command=[sys.executable,"-I","-S","-B","-X","utf8",str(Path(__file__)),dll_hash]
    with ExitStack() as held:
        server=bridge.named_listen(api,sdk,held,endpoint,connector)
        child=bridge.launch(helpers,command,"observer",{"authority_birth":own_birth,"endpoint":endpoint,"match":match},
                            _winapi.GetCurrentProcess(),0x101000)
        with child:
            try:
                helpers.ready(witness,child,"native_emitter_match" if match else "native_emitter_wrong_authority",stages)
                original=SimpleNamespace(value=int(child._handle))
                born=helpers.fingerprint(api,child)
                witness.require(born["exited"]==0 and born["in_job"],"NATIVE_EMITTER_LIVE")
                deadline=min(api.budget.work_until_ns,sdk.moment_ns()+6_000_000_000)
                payload_ok=False
                if match:
                    bridge.listen(api,sdk,server,deadline,witness.require)
                    frame=bridge.byte_channel(channel,sdk,api,connector,server,original,born)
                    observation=witness._CommitWitnessReader(frame,public["commit_sha256"],connector.verify_original_peer)
                    payload_ok=observation.observed_commit(deadline)==public
                    witness.require(payload_ok,"NATIVE_WITNESS_RECEIVER_BINDING")
                else:
                    pending=wintypes.DWORD()
                    status=api.PeekNamedPipe(server.value,None,0,None,ctypes.byref(pending),None)
                    error=ctypes.get_last_error() if not status else 0
                    witness.require(pending.value==0 and (status or error in (109,232,233,536)),
                                    "NATIVE_WRONG_SERVER_DATA")
                stdout,terminal=helpers.finish(witness,api,child,born,idle=False)
                if match:
                    bridge.wait_eof(api,sdk,server,deadline,witness.require)
                measured=json.loads(stdout)
                witness.require(measured["emitted"]==match and measured["close_returned"] and
                                measured["at_ready"]["frame_bytes"]==len(sdk.wire(public)),
                                "NATIVE_EMITTER_RECEIPT")
                return {"match":match,"payload_delivered":payload_ok,"native":measured,
                        "original_sender_terminal":terminal,"witness_eof":match}
            finally:
                if child.poll() is None:
                    child.kill()
                    child.communicate(timeout=5)
                child._handle.Close()


def main():
    if len(sys.argv)==2 and sys.argv[1]=="--build":
        print(build())
        return 0
    parser=argparse.ArgumentParser(add_help=False)
    parser.add_argument("dll_hash")
    parser.add_argument("--role",nargs=2)
    args=parser.parse_args()
    fixture=V681/"probe.py"
    from types import ModuleType
    loader=ModuleType("_v682_fixture_loader")
    loader.__file__=str(fixture)
    raw=fixture.read_bytes()
    if sha256(raw).hexdigest()!="020d3ff0232ab0a14c970553fa1bcdee47b2de45a493e64e9285119f88a7ae39":
        raise ValueError("V681_FIXTURE_HASH")
    exec(compile(raw,str(fixture),"exec"),loader.__dict__)
    sdk=loader.load(loader.SDK,"1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d","_v682_sdk")
    connector=loader.load(loader.V670,"ad393606a9afb9b5dd5123005b73ec21ce91f32b05ae38694fc532f038578add","_v682_connect")
    helpers=loader.load(loader.V673,"c390af431ba1b5e87dd7ce866aa309952b1c5d6ea6ad41670a0dc0d8de00f6ef","_v682_helpers")
    bridge=loader.load(loader.V676,"d3dcab14380d24504aaa8b2c98a279897596488a86b4327723462a8eb83fff8f","_v682_bridge")
    witness=loader.load(V681/"independent_commit_observation.py",
                        "aad9ad2f544b1e73b164eebe6affcf84231acc88c0199bf2238081fa9b94edf1","_v682_witness")
    channel=loader.load(loader.V645,"287b4cd319582076d7b7ec1bc166f31362602334b9a1f0698748d7912c317ebe",
                        "_v682_frame").AuthorityReferenceChannel
    if args.role:
        role,payload=args.role
        witness.require(role=="observer","NATIVE_EMITTER_FIXTURE_ROLE")
        native_child(sdk,connector,helpers,bridge,loader.PUBLIC_EVENT,json.loads(payload),args.dll_hash)
        return 0
    save("probe.intent.json",{"dll_sha256":args.dll_hash,"ordinary_children_max":2,"formal_native_starts":0})
    result={"state":"UNKNOWN_NO_RETRY","dll_sha256":args.dll_hash,"phases":[],"cases":[],
            "formal_native_starts":0,"formal_native_remaining":1}
    try:
        for match in (True,False):
            result["cases"].append(fixture_case(match,sdk,connector,helpers,bridge,channel,witness,
                                               loader.PUBLIC_EVENT,args.dll_hash,result["phases"]))
        result["state"]="NATIVE_EMITTER_DIRECT_MATCH_AND_WRONG_SERVER_REFUSAL"
    except Exception as error:
        result["issue"]={"type":type(error).__name__,"message":str(error)[:256]}
    save("probe.actual.json",result)
    print(json.dumps({"state":result["state"],"cases":len(result["cases"])}))
    return 0 if result["state"].startswith("NATIVE_EMITTER_DIRECT") else 2


if __name__=="__main__":
    raise SystemExit(main())
