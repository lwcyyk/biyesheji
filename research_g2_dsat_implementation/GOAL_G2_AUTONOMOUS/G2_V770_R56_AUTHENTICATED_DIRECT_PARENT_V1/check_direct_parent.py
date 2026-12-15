"""Observe the direct-parent guard in an ordinary CP312 child; consume no grants."""

import _winapi
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CODE = Path(r"D:\G2-CC02-FormalHostCode-V1")
PYTHON = CODE / "G2_R56_PY312_V2" / "python.exe"
LOADER = CODE / "G2_R56_DIRECT_SOURCE_V753" / "direct_loader.py"
CANDIDATE = HERE / "dual_origin_grant_v770.py"


def need(condition, issue):
    if not condition:
        raise RuntimeError(issue)


def locked_definitions(path, size, digest):
    with path.open("rb", buffering=0) as source:
        raw = source.read(size + 1)
    need(len(raw) == size and sha256(raw).hexdigest() == digest, "V770_LOCKED:" + path.name)
    scope = {"__name__":"_v770_fixed_definitions","__file__":str(path)}
    exec(compile(raw,str(path),"exec",dont_inherit=True),scope)
    return scope


def helpers():
    path = ROOT / "G2_V764_R47_SOURCE_ONLY_RUNTIME_CHECK_V1/run_once.py"
    return locked_definitions(path,5945,"177440e6ecb3f2b4209f0ceb7c7b35aad3d958f335271964048335b47bdfbfe8")


def save(path, value):
    data = (json.dumps(value,ensure_ascii=False,indent=2)+"\n").encode("utf-8")
    return archive(path,data)


def archive(path, raw):
    with path.open("xb") as stream:
        need(stream.write(raw)==len(raw),"V770_ARCHIVE_SHORT")
    return {"path":str(path),"bytes":len(raw),"sha256":sha256(raw).hexdigest()}


def child_fixture(parent):
    need(Path(sys.executable)==PYTHON and sys.version_info[:2]==(3,12) and sys.flags.isolated
         and sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode,"V770_PINNED_CP312")
    need(sys.stdin.buffer.read(1)==b"X" and sys.stdin.buffer.read(1)==b"","V770_CHILD_START_BARRIER")
    loader=locked_definitions(LOADER,9449,"c4da42e3f5f739e6f60f6f3440816ce7b0959302df9a96a3e6180d920be01d51")
    need(loader["_QUALIFIED_LOADER_READY"] is False,"V770_FORMAL_GATE")
    target,loader_cost=loader["prepare"]("W")
    backend=target._DIRECT_COMPONENTS["backend"]
    reader_type=locked_definitions(CANDIDATE,8357,"82e00b01f9562e8462f07f2b07fcc9f9c10df11ddc35897123c00e66e1799540")["GrantReader"]
    child_birth=helpers()["native_stamp"](_winapi.GetCurrentProcess())
    need(child_birth["pid"]==os.getpid() and os.getppid()==parent["pid"],"V770_CHILD_START_ORIGINAL")
    choices={
        "matched_direct_parent":(parent,False,"V770_NEXT_ENDPOINT_CUTOFF",1,3),
        "declared_wrong_direct_parent":({"pid":os.getpid(),"created":child_birth["created"]},
                                        False,"R56_GRANT_DIRECT_PARENT_REQUIRED",0,3),
        "parent_query_budget_refused":(parent,True,"R56_GRANT_READ_ADMISSION",0,2),
    }
    results={}
    for label,(expected,deny,issue,expected_endpoints,issued_steps) in choices.items():
        offered,reserved,endpoints=[],[],[]
        def reserve(name,width):
            reserved.append((name,width))
            return not (deny and name=="grant.NtQueryInformationProcess_direct_parent")
        def no_read(*args):
            offered.append(args)
            raise RuntimeError("V770_OFFER_READ_FORBIDDEN")
        def endpoint(*args):
            endpoints.append(args)
            raise ValueError("V770_NEXT_ENDPOINT_CUTOFF")
        issuer = {"pid":2 if expected["pid"]!=2 else 3,"created":"1"}
        reader=reader_type(backend,no_read,reserve,offer_reader=11,grant_reader=12,parent_original=13,
                           issuer_original=14,parent_birth=expected,issuer_birth=issuer,role="W",
                           attempt="e"*64,maximum_polls=512,deadline=time.monotonic()+3)
        reader.verify_endpoint=endpoint
        try:
            reader.resolve()
        except ValueError as error:
            need(str(error)==issue,"V770_EXPECTED_STOP:"+str(error))
        else:
            raise RuntimeError("V770_UNEXPECTED_ACTUAL_OFFER")
        parent_terms=[(name,width) for name,width in reserved if name.startswith("grant.parent") or "direct_parent" in name]
        need(len(endpoints)==expected_endpoints and not offered and reader.data_requested==0 and
             reader.state=="UNKNOWN_NO_RETRY" and len(parent_terms)-(1 if deny else 0)==issued_steps,
             "V770_EARLY_STOP_ACCOUNT")
        results[label]={"issue":issue,"endpoints_reached":len(endpoints),"grant_body_requested":0,
                        "parent_check_attempted_terms":parent_terms,"parent_terms_issued":issued_steps,
                        "full_selected_requests":len(reserved)}
    result={"state":"PASS_R56_SAME_ORIGINAL_DIRECT_PARENT_GUARD","same_CPython_runtime":sys.version.split()[0],
            "original_parent":parent,"child":child_birth,"controls":results,"protected_loader_prefix":loader_cost,
            "formal_role_mains":0,"protected_writes":0,"credential_reads":0,
            "scope":"Actual single child's kernel parent query; next endpoint is held at a fixture boundary."}
    save(HERE/"direct_parent.controls.actual.json",result)
    print(result["state"])


def parent_fixture():
    intent=HERE/"fixture.execution.intent.json"
    terminal_path=HERE/"fixture.terminal.actual.json"
    need(not intent.exists() and not terminal_path.exists(),"V770_FIXTURE_ALREADY_ATTEMPTED")
    kit=helpers()
    pth=PYTHON.with_name("python312._pth")
    with kit["hold_read"](PYTHON) as binary, kit["hold_read"](pth) as profile:
        image= binary.read(107313)
        config=profile.read(12)
        need(len(image)==107312 and sha256(image).hexdigest()==kit["EXE_SHA"] and
             len(config)==11 and sha256(config).hexdigest()==kit["PROFILE_SHA"],"V770_EXECUTION_SOURCE")
        stamp=kit["native_stamp"](_winapi.GetCurrentProcess())
        parent={"pid":stamp["pid"],"created":stamp["created"]}
        slot=save(intent,{"ordinary_W_prefix_max":1,"formal_R56_starts":0,"automatic_retries":0,
                          "parent":parent,"protected_writes":0})
        args=[str(PYTHON),"-I","-S","-B","-u","-X","utf8",str(Path(__file__).resolve()),"--child",
              json.dumps(parent,separators=(",",":"))]
        p=subprocess.Popen(args,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                           cwd=HERE,close_fds=True,creationflags=subprocess.DETACHED_PROCESS)
        handle=int(p._handle)
        birth=kit["native_stamp"](handle)
        need(birth["pid"]==p.pid and birth["exited"]=="0" and kit["native_image"](handle)==PYTHON,"V770_BIRTH")
        timed_out=False
        try:
            stdout,stderr=p.communicate(input=b"X",timeout=12)
        except subprocess.TimeoutExpired:
            timed_out=True
            p.kill()
            stdout,stderr=p.communicate(timeout=5)
        terminal=kit["native_stamp"](handle)
        need(terminal["pid"]==birth["pid"] and terminal["created"]==birth["created"]
             and int(terminal["exited"])>0,"V770_SAME_ORIGINAL_TERMINAL")
        p._handle.Close()
    ok=not timed_out and p.returncode==0 and not stderr and stdout.strip()==b"PASS_R56_SAME_ORIGINAL_DIRECT_PARENT_GUARD"
    receipt={"state":"PASS_ORDINARY_DIRECT_PARENT_ORIGINAL_TERMINAL" if ok else "UNKNOWN_NO_RETRY",
             "intent":slot,"parent":parent,"birth":birth,"terminal":terminal,"exit":p.returncode,
             "actual_original_closed":True,"stdout_EOF":True,"stderr_EOF":True,"timed_out":timed_out,
             "stdout":archive(HERE/"fixture.stdout.raw",stdout),"stderr":archive(HERE/"fixture.stderr.raw",stderr),
             "formal_R56_starts":0,"ordinary_starts":1}
    save(terminal_path,receipt)
    print(receipt["state"])
    need(ok,"V770_ORIGINAL_ATTEMPT_RETAINED")


if __name__=="__main__":
    if len(sys.argv)==3 and sys.argv[1]=="--child":
        child_fixture(json.loads(sys.argv[2]))
    else:
        need(len(sys.argv)==1,"V770_FIXTURE_ARGS")
        parent_fixture()
