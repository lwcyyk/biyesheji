"""Measure the conservative field-width projection on R834's exact failure emitter."""

import _winapi as win
from contextlib import ExitStack
from hashlib import sha256
import ast
import json
import os
from pathlib import Path
import subprocess
import sys
from time import monotonic
from types import SimpleNamespace as Box


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
R834 = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R47_PY312_SOURCE_ONLY_V1\r47_code\run_dsat_poison28_supervisor_r834.py")
R834_PIN = "5dfc1c4b49dd02920f1e93c08cd971d41ee5aa1e9a8fc4ee56cdb0299fff7303"
V828 = ROOT / "G2_V828_R47_R812_BOUNDED_OUTER_COLLECTOR_V1" / "check_r812_normal_outer.py"
V828_PIN = "81ec10707b862472a3df0db95cd83bf09f7bbb00891dcb71086f80a154ea51d9"


def need(ok, issue):
    if not ok:
        raise RuntimeError(issue)


def source(path, size, digest):
    with path.open("rb", buffering=0) as stream:
        raw = stream.read(size + 1)
    need(len(raw) == size and sha256(raw).hexdigest() == digest, "V837_SOURCE:" + path.name)
    return raw


def definitions(path, raw, label):
    mapping = {"__name__": label, "__file__": str(path)}
    exec(compile(raw, str(path), "exec", dont_inherit=True), mapping)
    return mapping


def worst_shape(raw, r):
    cap = r["EVIDENCE_BYTES"]
    event_range = str((1 << 64) - 1)
    object_id = {"device": event_range, "file_index": str((1 << 128) - 1)}
    leaves = ["STATE_WITNESS.json", *(f"T20_{v}_{p}.json" for v in r["T20_TERMINAL_TAGS"] for p in r["T20_TERMINAL_PHASES"])]
    leaf = max(leaves, key=len)
    observer = Box(parent_pid=(1 << 32) - 1, parent_creation=int(event_range))
    child = Box(pid=(1 << 32) - 1, creation_time=int(event_range), exited=False)
    t20_state = {"close_returns": 9,
                 "pending": {"leaf": leaf, "identity": object_id, "close_issued": False}}
    t20 = Box(custody=lambda: t20_state)
    io = r["ExplicitIO"]()
    ctrl = r["OutputController"](None, Box(admit=lambda *args, **kwargs: None),
                                 {"_explicit_io":io, "_policy_sha256":"f"*64,
                                  "evidence":{"failure_stdout_bytes":r["FAILURE_STDOUT_CAP"]}})
    ctrl.witness_object = object_id
    ctrl.witness_prefix.update(sequence=cap, bytes=cap, sha256="f"*64)
    ctrl.charged=cap
    ctrl.io.uncertain_serialized=cap
    tree=ast.parse(raw)
    method=next(node for parent in tree.body if isinstance(parent,ast.ClassDef)
        and parent.name=="OutputController" for node in parent.body
        if isinstance(node,ast.FunctionDef) and node.name=="emit_failure_stdout")
    assignment=next(n for n in method.body if isinstance(n,ast.Assign)
                    and any(isinstance(k,ast.Name) and k.id=="record" for k in n.targets))
    fields=eval(compile(ast.Expression(assignment.value),str(R834),"eval"),dict(r),
        {"self":ctrl,"observer":observer,"child":child,"t20_meter":t20,"final_committed":False})
    return ctrl, observer, child, t20, r["canonical"](fields)+b"\n"


def emit_once(outer, raw, r):
    need(Path(sys.executable)==outer["RUNTIME"] and sys.version_info[:3]==(3,12,14),"V837_CP312")
    need(sys.stdin.buffer.read(2)==b"X","V837_RELEASE")
    ctrl,observer,child,t20,expected=worst_shape(raw,r)
    need(len(expected)<=r["FAILURE_STDOUT_CAP"]==1024,"V837_FROZEN_CAP")
    ctrl.emit_failure_stdout(observer,child,t20,False)
    duplicate=None
    try:
        ctrl.emit_failure_stdout(observer,child,t20,False)
    except r["AdmissionError"] as error:
        duplicate=str(error)
    need(duplicate=="FAILURE_STDOUT_ALREADY_SPENT","V837_DUPLICATE")
    counter=ctrl.io.snapshot()["totals"]
    need(counter["write_requested"]==counter["write_accepted"]==len(expected),"V837_ACTUAL_WRITE_TARIFF")
    outer["document"](HERE/"emitter.actual.json",
        {"state":"ONE_ACTUAL_FAILURE_STDOUT_WRITE","exact_projected_bytes":len(expected),
         "duplicate_refusal":duplicate,"actual_meter":counter,"formal_starts":0})


def parent(outer, raw, r):
    _,kit=outer["definitions"]("process")
    marker=HERE/"fixture.execution.intent.json"
    need(not marker.exists(),"V837_ALREADY_ATTEMPTED")
    runtime=outer["RUNTIME"]
    expected=worst_shape(raw,r)[-1]
    with (kit["hold_read"](runtime) as exe,kit["hold_read"](runtime.with_name("python312._pth")) as profile):
        b,pth=exe.read(107313),profile.read(12)
        need(len(b)==107312 and sha256(b).hexdigest()==kit["EXE_SHA"] and
             len(pth)==11 and sha256(pth).hexdigest()==kit["PROFILE_SHA"],"V837_RUNTIME_PIN")
        intent=outer["document"](marker,{"state":"ONE_ORDINARY_EMITTER","formal_starts":0,"starts_max":1,
                                       "automatic_retries":0,"expected_frame_sha256":sha256(expected).hexdigest()})
        deadline=monotonic()+8
        p=subprocess.Popen([str(runtime),"-I","-S","-B","-u","-X","utf8",str(Path(__file__)),"--emit"],
                           cwd=HERE,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                           bufsize=0,creationflags=subprocess.CREATE_NO_WINDOW,close_fds=True)
        h=p._handle
        lanes={name:{"raw":bytearray(),"EOF":False,"PeekNamedPipe":0,"ReadFile":0,"read_requested":0}
               for name in ("stdout","stderr")}
        meter={"rounds":0,"WaitForSingleObject":0}
        birth=None
        failure=None
        try:
            birth=kit["native_stamp"](h)
            need(birth["pid"]==p.pid and birth["exited"]=="0" and kit["native_image"](h)==runtime,
                 "V837_ORIGINAL_BIRTH")
            need(p.stdin.write(b"X")==1,"V837_RELEASE_WRITE")
            p.stdin.close()
            code=outer["drain"](p,deadline,lanes,meter)
        except BaseException as error:
            failure=str(error)[:256]
            outer["document"](HERE/"fixture.abnormal.actual.json",{"state":"UNKNOWN_NO_RETRY","issue":failure})
            if not p.stdin.closed:
                p.stdin.close()
            if win.WaitForSingleObject(h,0)!=0:
                p.kill()
            while win.WaitForSingleObject(h,1000)!=0:
                pass
            code=win.GetExitCodeProcess(h)
        terminal=kit["native_stamp"](h)
        p.returncode=code
        h.Close()
        raw= {name:bytes(lane.pop("raw")) for name,lane in lanes.items()}
        raw_records={}
        for name,body in raw.items():
            getattr(p,name).close()
            raw_records[name]=outer["record"](HERE/f"emitter.{name}.raw",body)
    observation={"birth":birth,"terminal":terminal,"exit_code":code,"original_closed":True,"failure":failure,
                 "raw_lanes":raw_records,"meter":{**meter,"lanes":lanes},"intent":intent}
    terminal_ref=outer["document"](HERE/"emitter.terminal.actual.json",observation)
    need(failure is None and code==0 and birth["pid"]==terminal["pid"] and birth["created"]==terminal["created"]
         and int(terminal["exited"])>0 and all(lanes[n]["EOF"] for n in lanes)
         and raw["stdout"]==expected and not raw["stderr"],"V837_ACTUAL_FRAME_AND_EOF")
    model=json.loads((HERE/"emitter.actual.json").read_bytes())
    need(model["duplicate_refusal"]=="FAILURE_STDOUT_ALREADY_SPENT"
         and model["actual_meter"]["write_accepted"]==len(expected),"V837 SINGLE SPEND")
    result={"state":"PASS_R834_FAILURE_STDOUT_WIDTH_PROJECTION","original_terminal":terminal_ref,
            "actual_emitter_receipt":outer["record"](HERE/"width_projection.raw",expected),
            "selected_maximum_bytes":len(expected),"fixed_wire_capacity":r["FAILURE_STDOUT_CAP"],
            "unused_wire_bytes":r["FAILURE_STDOUT_CAP"]-len(expected),
            "ordinary_starts":1,"formal_starts":0,"protected_writes":0,"automatic_retries":0,
            "scope":"Synthetic maximal scalar-width projection for fixed failure stdout serializer. No formal witness, approved policy, or full R47 failure path was invoked."}
    outer["document"](HERE/"joined.actual.json",result)
    print(result["state"])


if __name__=="__main__":
    outer=definitions(V828,source(V828,17510,V828_PIN),"_v837_outer")
    raw=source(R834,101904,R834_PIN)
    r834=definitions(R834,raw,"_v837_r834")
    if sys.argv[1:]==["--emit"]:
        emit_once(outer,raw,r834)
    else:
        need(sys.argv[1:]==["--one-ordinary-fixture"],"V837_ARGUMENTS")
        parent(outer,raw,r834)
