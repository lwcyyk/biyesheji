"""Run the pinned R47 model in the real R812 ordinary supervision component."""

import _winapi as win
import ctypes
from contextlib import ExitStack
from hashlib import sha256
import json
import msvcrt
import os
from pathlib import Path
import subprocess
import sys
from time import monotonic, sleep

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
V828 = ROOT / "G2_V828_R47_R812_BOUNDED_OUTER_COLLECTOR_V1" / "check_r812_normal_outer.py"
V828_SHA = "81ec10707b862472a3df0db95cd83bf09f7bbb00891dcb71086f80a154ea51d9"
SELECTED = HERE / "selected_sources.json"
SELECTED_SHA = "e9abd0b50872a4c60206bde69a97395c8c5e0234d09253bcd9106510f2b1570c"
POLICY = sha256(b"V831 isolated ordinary R812 model Job").hexdigest()
RUN = HERE / "supervisor_writes"
T20 = HERE / "phase_files" / "run"
EVIDENCE_CAP = 524288
RECORD_CAP = 98304
WINDOW_SECONDS = 20
ROLE_LIMIT_BYTES = 256 * 1024 * 1024


def need(ok, issue):
    if not ok:
        raise RuntimeError(issue)


def exact(path, length, digest):
    path = Path(path)
    with path.open("rb", buffering=0) as stream:
        raw = stream.read(length + 1)
    need(len(raw) == length and sha256(raw).hexdigest() == digest, "V831_SOURCE:" + path.name)
    return raw


def load_reference(row, name):
    path = Path(row["path"])
    ns = {"__name__": name, "__file__": str(path)}
    exec(compile(exact(path, row["bytes"], row["sha256"]), str(path), "exec", dont_inherit=True), ns)
    return ns


def selected():
    result = json.loads(exact(SELECTED, 56197, SELECTED_SHA))
    need(result["ordinary_only"] and len(result["runtime"]) == 152 and len(result["fixed"]) == 13,
         "V831_SELECTED_SCOPE")
    return result


def collector():
    return load_reference({"path": str(V828), "bytes": 17510, "sha256": V828_SHA}, "_v831_outer")


def stamp(file):
    s = os.fstat(file.fileno())
    identity = f"{s.st_dev:016x}" + s.st_ino.to_bytes(16, "little").hex()
    return identity, s.st_size, s.st_nlink, s.st_mtime_ns


def hold_originals(stack, kit, rows):
    handles = {}
    for row in rows:
        if row["path"] in handles:
            continue
        stream = stack.enter_context(kit["hold_read"](Path(row["path"])))
        facts = stamp(stream)
        need(facts[:3] == (row["identity"], row["bytes"], row.get("links", 1)),
             "V831_FILE_IDENTITY:" + Path(row["path"]).name)
        handles[row["path"]] = (stream, facts)
    return handles


def bind_job_member_observer(supervisor):
    accounting=supervisor["JobController"].accounting
    sample=supervisor["ResourceObserver"].sample
    dword=supervisor["DWORD"]
    provenance={}

    class JobPidList(ctypes.Structure):
        _fields_=[("assigned",dword),("listed",dword),("pids",ctypes.c_size_t*8)]

    def query_members(job):
        pids,actual=JobPidList(),dword()
        job.api.check("QueryInformationJobObject",job.handle,3,ctypes.byref(pids),
                      ctypes.sizeof(pids),ctypes.byref(actual))
        need(pids.listed<=8 and pids.listed<=pids.assigned,"V832_JOB_LIST_WIDTH")
        return {"assigned":pids.assigned,"listed":pids.listed,"requested_bytes":ctypes.sizeof(pids),
                "pids":list(pids.pids[:pids.listed])}

    def accounting_with_members(self):
        result=accounting(self)
        result["actual_job_members"]=query_members(self)
        return result

    def identify_member(pid,job):
        if pid in provenance:
            return
        need(len(provenance)<4,"V833_EXTRA_MEMBER_BOUND")
        row={"pid":pid,"state":"UNKNOWN","named_open_attempts":1,"close_returned":False}
        provenance[pid]=row
        handle=None
        try:
            handle=win.OpenProcess(0x101000,False,pid)
            need(job.contains(handle) and job.api.call("WaitForSingleObject",handle,0)[0]==258,
                 "V833_MEMBER_MOVED_OR_TERMINAL")
            birth=supervisor["process_times"](job.api,handle)
            image=ctypes.create_unicode_buffer(1024)
            width=dword(len(image))
            job.api.check("QueryFullProcessImageNameW",handle,0,image,ctypes.byref(width))
            need(job.contains(handle) and job.api.call("WaitForSingleObject",handle,0)[0]==258,
                 "V833_MEMBER_UNSTABLE")
            row.update(state="LIVE_ORIGINAL_JOB_MEMBER_QUERY",created=str(birth["creation_time"]),
                       image=image.value,filename_buffer_requested_bytes=2048)
        except (OSError,RuntimeError) as err:
            row.update(issue=str(err)[:180],winerror=getattr(err,"winerror",None))
        finally:
            if handle is not None:
                win.CloseHandle(handle)
                row["close_returned"]=True

    def sample_original_with_tail(self,child,job,after_exit=False):
        result=sample(self,child,job,after_exit=after_exit)
        for pid in result["JOB_AGGREGATE_IO"]["actual_job_members"]["pids"]:
            if pid!=child.pid:
                identify_member(pid,job)
        result["additional_owned_job_members"]=list(provenance.values())
        if after_exit:
            samples=[]
            member=result["JOB_AGGREGATE_IO"]["actual_job_members"]
            for _ in range(4):
                if not member["listed"]:
                    break
                self.deadline.admit()
                sleep(.025)
                member=query_members(job)
                samples.append(member)
            result["original_job_tail_member_checks"]=samples
            result["terminal_job_members_final"]=member
        return result

    supervisor["JobController"].accounting=accounting_with_members
    supervisor["ResourceObserver"].sample=sample_original_with_tail


def supervise_model(outer, inputs):
    _, kit = outer["definitions"]("process")
    supervisor = load_reference(inputs["detached_candidate"], "_v834_detached_r812_candidate")
    need(Path(sys.executable) == supervisor["PYTHON"] and sys.version_info[:3] == (3, 12, 14)
         and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode,
         "V831_R812_RUNTIME")
    v = supervisor["PolicyValidator"]()
    caps = {"io_attempts": 8192, "read_requested_bytes": 64 * 1024 * 1024,
            "read_returned_bytes": 64 * 1024 * 1024, "runtime_files": 152,
            "runtime_source_bytes": 64 * 1024 * 1024}
    v.io.configure(caps, {"pre_qpc_" + key: value for key, value in caps.items()})
    with ExitStack() as held:
        originals = hold_originals(held, kit, [*inputs["runtime"], *inputs["fixed"]])
        model = inputs["model"]
        model_pin = held.enter_context(kit["hold_read"](Path(model["path"])))
        model_raw = model_pin.read(model["bytes"] + 1)
        need(len(model_raw) == model["bytes"] and sha256(model_raw).hexdigest() == model["sha256"],
             "V831_ONLY_AUTHORIZED_MODEL_CHILD")
        base_pin = held.enter_context(kit["hold_read"](SELECTED))
        need(sha256(base_pin.read(56198)).hexdigest() == SELECTED_SHA, "V831_INPUT_LOCK")
        v.require_runtime_read_floor(inputs["runtime"])
        for row in inputs["runtime"]:
            v.verify_source_file(row["path"], row["sha256"], row["bytes"])
        for index, row in enumerate(inputs["fixed"]):
            if index == 3:
                v.read_pe_header()
            v.read(row["path"], row["sha256"])
        need(len(v.source_reads) == 166 and v.source_reads[155]["state"] == "PE_HEADER_VERIFIED_NOT_FULL_HASH"
             and v.io.snapshot(pre_qpc=True)["totals"]["read_requested"] == 48918774, "V831_FIXED_READ_ROUTE")
        body_path = Path(model["path"])
        argv = [str(sys.executable), "-I", "-S", "-B", "-u", "-X", "utf8", str(body_path)]
        policy = {"_fixture_only": True, "_explicit_io": v.io, "_policy_sha256": POLICY,
                  "_source_lock_sha256": SELECTED_SHA, "_validated_reads": v.read_bytes,
                  "_source_read_records": v.source_reads, "_pre_qpc_cost": v.io.snapshot(pre_qpc=True),
                  "_windows_build": sys.getwindowsversion().build, "_t20_driver_output_root": str(T20),
                  "output_root": str(RUN), "child_argv": argv,
                  "observer": {"max_api_calls": 8192, "max_samples": 128, "poll_ms": 200,
                               "attribute_buffer_bytes": 4096, "pipe_buffer_bytes": 8192,
                               "pipe_chunk_bytes": 4096, "max_drain_chunks": 16},
                  "evidence": {"witness_bytes": EVIDENCE_CAP, "failure_reserve_bytes": RECORD_CAP,
                               "max_record_bytes": RECORD_CAP, "stdout_raw_bytes": 16384,
                               "stderr_raw_bytes": 8192, "failure_stdout_bytes": 1024},
                  "job": {"commit_limits_enabled": True, "process_commit_bytes": ROLE_LIMIT_BYTES,
                          "job_commit_bytes": ROLE_LIMIT_BYTES},
                  "resources": [{}, {}, {}, {}, {"approved_maximum": {
                       "child_peak_working_set_bytes": ROLE_LIMIT_BYTES,
                       "supervisor_peak_working_set_bytes": ROLE_LIMIT_BYTES}}],
                  "t20_parent_readback_limits": {"calls": 512, "read_requested_bytes": 131081}}
        # The formal policy validator and the formal Driver's main are outside this fixture.
        bind_job_member_observer(supervisor)
        code = supervisor["supervise"](policy)
        need(all(stamp(stream) == seen for stream, seen in originals.values()), "V831_FINAL_SOURCE_IDENTITY")
        outer["document"](HERE / "source_guard.actual.json", {"pinned_objects": len(originals),
                          "separately_pinned_fixture_inputs": 2, "ordinary_scope": True,
                          "same_R812_source_read_meter": v.io.snapshot(pre_qpc=True)["totals"],
                          "exit_before_outer_archive": code, "formal_starts": 0})
    return code


def run_outer(outer, inputs):
    _, kit = outer["definitions"]("process")
    archive = load_reference(inputs["archive"], "_v831_protected_archive")
    intent_path = HERE / "fixture.execution.intent.json"
    need(not intent_path.exists() and not RUN.exists() and not T20.exists(), "V831_ALREADY_ATTEMPTED")
    runtime = outer["RUNTIME"]
    with ExitStack() as held:
        exe, profile = [held.enter_context(kit["hold_read"](p))
                        for p in (runtime, runtime.with_name("python312._pth"))]
        b, pth = exe.read(107313), profile.read(12)
        need(len(b) == 107312 and sha256(b).hexdigest() == kit["EXE_SHA"]
             and len(pth) == 11 and sha256(pth).hexdigest() == kit["PROFILE_SHA"], "V831_OUTER_RUNTIME")
        intent=outer["document"](intent_path, {"ordinary_supervisor_max": 1, "ordinary_model_job_child_max": 1,
                    "absolute_outer_window_seconds": WINDOW_SECONDS, "formal_starts": 0, "automatic_retries": 0})
        start=monotonic()
        deadline=start+WINDOW_SECONDS
        proc=subprocess.Popen([str(runtime),"-I","-S","-B","-u","-X","utf8",str(Path(__file__)),"--supervisor"],
                    cwd=HERE,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,bufsize=0,
                    creationflags=subprocess.CREATE_NO_WINDOW,close_fds=True)
        h=proc._handle
        lanes={name:{"raw":bytearray(),"EOF":False,"PeekNamedPipe":0,"ReadFile":0,"read_requested":0}
               for name in ("stdout","stderr")}
        fees={"rounds":0,"WaitForSingleObject":0}
        birth=None
        abnormal=None
        try:
            birth=kit["native_stamp"](h)
            image=kit["native_image"](h)
            need(birth["pid"]==proc.pid and birth["exited"]=="0" and image==runtime,"V831_OUTER_BIRTH")
            code=outer["drain"](proc,deadline,lanes,fees)
        except BaseException as err:
            abnormal={"state":"UNKNOWN_NO_RETRY","issue":str(err)[:256],"birth":birth}
            outer["document"](HERE/"fixture.abnormal.actual.json",abnormal)
            if win.WaitForSingleObject(h,0)!=0:
                proc.kill()
            while win.WaitForSingleObject(h,1000)!=0:
                pass
            code=win.GetExitCodeProcess(h)
        terminal=kit["native_stamp"](h)
        memory=outer["process_memory"](h)
        proc.returncode=code
        h.Close()
        raw={}
        binary={}
        for name,lane in lanes.items():
            raw[name]=bytes(lane.pop("raw"))
            getattr(proc,name).close()
            binary[name]=outer["record"](HERE/f"supervisor.{name}.raw",raw[name])
    t={**binary,"birth":birth,"terminal":terminal,"exit_code":code,
       "original_close_returned":True,"stdout_EOF":lanes["stdout"]["EOF"],"stderr_EOF":lanes["stderr"]["EOF"],
       "same_original_handle":birth is not None and birth["pid"]==terminal["pid"] and birth["created"]==terminal["created"],
       "supervisor_source_sha256":inputs["detached_candidate"]["sha256"],
       "outer_meter":{**fees,"lanes":lanes},"same_handle_memory":memory,
       "elapsed_seconds":monotonic()-start,"intent":intent}
    terminal_ref=outer["document"](HERE/"supervisor.terminal.actual.json",t)
    need(abnormal is None and code==0 and not raw["stderr"],"V831_SUPERVISOR_NONZERO_OR_INCOMPLETE")
    w=RUN/"SUPERVISOR_WITNESS.jsonl"
    verified=archive["verify_success"](t,raw["stdout"],raw["stderr"],policy_sha256=POLICY,
        supervisor_sha256=t["supervisor_source_sha256"],witness_path=w,witness_cap=EVIDENCE_CAP,
        record_cap=RECORD_CAP,stderr_cap=1024,child_stream_caps={"stdout":16384,"stderr":8192},
        hold_read=kit["hold_read"])
    with kit["hold_read"](w) as stream:
        body=stream.read(verified["witness_bytes"]+1)
    need(len(body)==verified["witness_bytes"] and sha256(body).hexdigest()==verified["witness_sha256"],
         "V831_BOUNDED_WITNESS_REREAD")
    records=[json.loads(line) for line in body.splitlines()]
    suspended=next(row["value"] for row in records if row["stage"]=="CHILD_SUSPENDED")
    after=next(row["value"] for row in records if row["stage"]=="RESOURCE_AFTER_EXIT")
    t20=next(row["value"] for row in records if row["stage"]=="T20_PHASE_READBACK")
    final=records[-1]["value"]
    model=json.loads((HERE/"fixture.actual.json").read_bytes())
    need(suspended["membership_confirmed"] and suspended["child_pid"]==final["child_pid"]
         and suspended["child_creation_time"]==final["child_creation_time"]
         and final["child_exit_code"]==0 and final["owned_handle_cleanup"]["job_closed"]
         and after["terminal_job_members_final"]["listed"]==0 and not after["terminal_job_members_final"]["pids"]
         and not model["process_dispatch_refusals"],"V832_REAL_JOB_AND_CHILD_TERMINAL")
    need(len(t20["files"])==8 and t20["state_witness_sha256"]==model["full_witness"]["sha256"]
         and len(model["exact_ordered_tests"])==28 and model["variant_count"]==54,
         "V831_ONE_CHILD_AND_REAL_T20_READBACK")
    for leaf,row in t20["files"].items():
        proof=model["files"][leaf]
        need(all(row[key]==proof[key] for key in ("bytes","sha256","file_index")), "V831_T20_ORIGINAL:"+leaf)
    samples = [{"stage":row["stage"],"aggregate":row["value"]["JOB_AGGREGATE_IO"]}
               for row in records if "JOB_AGGREGATE_IO" in row["value"]]
    one_member = all(item["aggregate"]["total_processes"] == 1 and
        set(item["aggregate"]["actual_job_members"]["pids"]) <= {suspended["child_pid"]}
        for item in samples) and after["terminal_job_members_final"]["listed"] == 0
    verdict = "PASS_DETACHED_ORDINARY_SINGLE_DECLARED_JOB_MEMBER" if one_member else "EXTRA_JOB_MEMBER_STILL_OBSERVED"
    outer["document"](HERE/"joined.actual.json",{"state":verdict,"all_continuous_job_samples":samples,
        "supervisor_terminal":terminal_ref,"archive":verified,"child_suspended":suspended,
        "child_terminal_and_job":after,"T20":t20,"full_model":model,"formal_starts":0,"protected_writes":0,
        "ordinary_supervisor_starts":1,"ordinary_model_job_child_starts":1,
        "witness_second_read_requests":verified["witness_bytes"]+1})
    print(verdict)


if __name__ == "__main__":
    inputs = selected()
    outer = collector()
    if sys.argv[1:] == ["--supervisor"]:
        raise SystemExit(supervise_model(outer, inputs))
    need(sys.argv[1:] == ["--one-ordinary-fixture"], "V831_ARGUMENTS")
    run_outer(outer, inputs)
