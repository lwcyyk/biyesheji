"""Observe a real ordinary CP312 failure frame, without launching a formal role."""

from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace as Box

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RUNTIME = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R47_PY312_SOURCE_ONLY_V1\python.exe")
RUN = HERE / "fixture_output"
WITNESS = RUN / "SUPERVISOR_WITNESS.jsonl"
POLICY_SHA = "c" * 64
FRAME_CAP = 1024
WITNESS_CAP = 131072


def need(condition, issue):
    if not condition:
        raise RuntimeError(issue)


def locked(path, size, digest):
    with path.open("rb", buffering=0) as source:
        body = source.read(size + 1)
    need(len(body) == size and sha256(body).hexdigest() == digest, "V765_LOCKED:" + path.name)
    return body


def definition_module(path, size, digest):
    scope = {"__name__":"_v765_verified_fixture_definitions","__file__":str(path)}
    exec(compile(locked(path,size,digest),str(path),"exec",dont_inherit=True),scope)
    return scope


def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode("utf-8")


def save(path, value):
    data = (json.dumps(value,ensure_ascii=False,indent=2) + "\n").encode("utf-8")
    with path.open("xb") as out:
        need(out.write(data) == len(data), "V765_ARCHIVE_SHORT")
    return {"path":str(path),"bytes":len(data),"sha256":sha256(data).hexdigest()}


def archive_raw(path, payload):
    with path.open("xb") as out:
        need(out.write(payload) == len(payload), "V765_RAW_SHORT")
    return {"path":str(path),"bytes":len(payload),"sha256":sha256(payload).hexdigest()}


def process_helpers():
    prior = ROOT/"G2_V764_R47_SOURCE_ONLY_RUNTIME_CHECK_V1/run_once.py"
    return definition_module(prior,5945,"177440e6ecb3f2b4209f0ceb7c7b35aad3d958f335271964048335b47bdfbfe8")


def child_fixture():
    need(Path(sys.executable) == RUNTIME and sys.version_info[:2] == (3,12) and sys.flags.isolated
         and sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode, "V765_EXACT_FIXTURE_RUNTIME")
    need(sys.stdin.buffer.read(1) == b"X" and sys.stdin.buffer.read(1) == b"", "V765_FIXTURE_STDIN_BARRIER")
    import _winapi
    fixture = ROOT/"G2_V758_R47_T20_DESCRIPTOR_CUSTODY_V1/descriptor_custody.controls.actual.json"
    rows = json.loads(locked(fixture,9306,"2ed2eef254b9b6e5635239ba8adb8044ad95aa196d08eb33a99516b9a8602ec7"))
    summary = next(row["normal_summary"] for row in rows["controls"] if row["mode"] == "normal")
    module_path = HERE/"run_dsat_poison28_supervisor_r765.py"
    candidate = definition_module(module_path,101676,"02675a9fe351dc1983bfd44c2afabb95232fb44facd61b6bef9f8b7cf08de124")
    resource_count, fds = 0, iter(range(10,14))

    def fake_pipe(name, *args):
        if name == "CreatePipe":
            args[0]._obj.value, args[1]._obj.value = next(fds), next(fds)

    def admit(*args, **kwargs):
        nonlocal resource_count
        resource_count += 1

    class FailSyncOnce:
        def __init__(self):
            self.entries = 0

        def __getattr__(self, name):
            return getattr(os,name)

        def fsync(self, descriptor):
            self.entries += 1
            if self.entries == 2:
                raise OSError("V765_FIXTURE_FSYNC_RESULT_UNKNOWN")
            os.fsync(descriptor)

    io = candidate["ExplicitIO"]()
    policy = {"_explicit_io":io,"_policy_sha256":POLICY_SHA,"output_root":str(RUN),
              "observer":{"pipe_buffer_bytes":4096},
              "evidence":{"witness_bytes":WITNESS_CAP,"failure_reserve_bytes":16384,"max_record_bytes":8192,
                          "failure_stdout_bytes":FRAME_CAP}}
    kit = process_helpers()
    self_birth = kit["native_stamp"](_winapi.GetCurrentProcess())
    observer = Box(parent_pid=self_birth["pid"],parent_creation=int(self_birth["created"]))
    tested = candidate["OutputController"]
    tested.emit_failure_stdout.__globals__["os"] = FailSyncOnce()
    output = tested(Box(handle=lambda *args:9,check=fake_pipe),Box(admit=admit),policy)
    child = Box(pid=None,creation_time="UNKNOWN",exited=False)
    output.open()
    try:
        output.append("ADMITTED",{"PRE_QPC_COST":{"scope":"ordinary fixture"}})
        try:
            output.append("T20_PHASE_READBACK",summary)
        except OSError as error:
            need(str(error)=="V765_FIXTURE_FSYNC_RESULT_UNKNOWN", "V765_EXPECTED_FSYNC_REFUSAL")
        else:
            raise RuntimeError("V765_FSYNC_REFUSAL_MISSING")
        try:
            output.append("FINAL_RECEIPT",{"scope":"fixture"},final=True)
        except candidate["AdmissionError"] as error:
            need(str(error)=="WITNESS_UNAVAILABLE", "V765_FINAL_MUST_REFUSE_POISONED_WITNESS")
        else:
            raise RuntimeError("V765_FINAL_ACCEPTED")
    finally:
        output.close_file()
    need(output.witness_object and output.file_close_returned and output.poisoned, "V765_ORIGINAL_WRITER_STATE")
    output.emit_failure_stdout(observer,child,None,False)
    try:
        output.emit_failure_stdout(observer,child,None,False)
    except candidate["AdmissionError"] as error:
        need(str(error)=="FAILURE_STDOUT_ALREADY_SPENT", "V765_DUPLICATE_REFUSAL")
    else:
        raise RuntimeError("V765_DUPLICATE_FAILURE_FRAME")
    snap=io.snapshot()
    save(HERE/"fixture.writer_meter.json",{"explicit":snap,"modeled_deadline_checks":resource_count,
         "formal_supervisor_entry_called":False,"replayed_stdout_writes":0})
    return 1


def verify_bridge(stdout, terminal, kit):
    need(0 < len(stdout) <= FRAME_CAP and stdout.count(b"\n") == 1,"V765_OUTER_FRAME_BOUND_AND_SINGLETON")
    row = json.loads(stdout)
    need(canonical(row)+b"\n"==stdout and row["schema"]=="r47-outer-failure/1"
         and row["policy_sha256"]==POLICY_SHA and row["supervisor_pid"]==terminal["pid"]
         and row["supervisor_created"]==terminal["created"],"V765_FRAME_ORIGINAL_BINDING")
    with kit["hold_read"](WITNESS) as source:
        before=os.fstat(source.fileno())
        body=source.read(WITNESS_CAP+1)
        after=os.fstat(source.fileno())
    identity=lambda info:(info.st_dev,info.st_ino,info.st_size,info.st_nlink,info.st_mtime_ns)
    need(identity(before)==identity(after) and len(body)==before.st_size<=WITNESS_CAP and before.st_nlink==1 and
         row["witness_object"]=={"device":str(before.st_dev),"file_index":str(before.st_ino)},
         "V765_ORIGINAL_WITNESS_BINDING")
    confirmed=row["prefix"]
    used=body[:confirmed["bytes"]]
    previous, count = "0"*64, 0
    for line in used.splitlines(keepends=True):
        event=json.loads(line)
        supplied=event.pop("sha256")
        count+=1
        need(event["previous_sha256"]==previous and event["seq"]==count and
             sha256(canonical(event)).hexdigest()==supplied and canonical({**event,"sha256":supplied})+b"\n"==line,
             "V765_PUBLISHED_PREFIX_MISMATCH")
        previous=supplied
    need(count==confirmed["sequence"]==1 and previous==confirmed["sha256"] and
         row["witness_charged"]==len(body) and not row["final_witness_committed"] and
         row["witness_close_returned"] and row["witness_uncertain"]==len(body)-len(used)==1737,
         "V765_KEEP_UNCONFIRMED_TAIL")
    tail=body[len(used):]
    event=json.loads(tail)
    digest=event.pop("sha256")
    need(event["stage"]=="T20_PHASE_READBACK" and event["previous_sha256"]==previous
         and sha256(canonical(event)).hexdigest()==digest,"V765_AMBIGUOUS_VALID_TAIL_POSITIVE")
    return {"status":"INDEPENDENT_FAILURE_FRAME_AND_PUBLISHED_PREFIX_BOUND",
            "witness_path":str(WITNESS),"witness_sha256":sha256(body).hexdigest(),
            "witness_body_bytes":len(body),"witness_read_requests":WITNESS_CAP+1,
            "owner_record":row,"structural_tail_bytes":len(tail),
            "tail_status":"UNCONFIRMED","complete_final_receipt":False}


def parent_fixture():
    launch=HERE/"fixture.execution.intent.json"
    need(not launch.exists() and not RUN.exists(),"V765_FIXTURE_ALREADY_ATTEMPTED")
    kit=process_helpers()
    profile=RUNTIME.with_name("python312._pth")
    with kit["hold_read"](RUNTIME) as executable, kit["hold_read"](profile) as config:
        binary=executable.read(107313)
        pth=config.read(12)
        need(len(binary)==107312 and sha256(binary).hexdigest()==kit["EXE_SHA"] and
             len(pth)==11 and sha256(pth).hexdigest()==kit["PROFILE_SHA"],"V765_PINNED_RUNTIME")
        saved=save(launch,{"fixture_max":1,"formal_starts":0,"automatic_retries":0,
                            "runtime_sha256":kit["EXE_SHA"],"profile_sha256":kit["PROFILE_SHA"]})
        args=[str(RUNTIME),"-I","-S","-B","-u","-X","utf8",str(Path(__file__).resolve()),"--fixture-child"]
        child=subprocess.Popen(args,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                               cwd=HERE,close_fds=True,creationflags=subprocess.DETACHED_PROCESS)
        original=int(child._handle)
        birth=kit["native_stamp"](original)
        image=kit["native_image"](original)
        need(birth["exited"]=="0" and birth["pid"]==child.pid and image==RUNTIME,"V765_ORIGINAL_BIRTH")
        timed_out=False
        try:
            stdout,stderr=child.communicate(input=b"X",timeout=15)
        except subprocess.TimeoutExpired:
            timed_out=True
            child.kill()
            stdout,stderr=child.communicate(timeout=5)
        terminal=kit["native_stamp"](original)
        need(terminal["pid"]==birth["pid"] and terminal["created"]==birth["created"]
             and int(terminal["exited"])>0, "V765_ORIGINAL_TERMINAL")
        child._handle.Close()
    observation={"birth":birth,"terminal":terminal,"image":str(image),"same_original_handle":True,
                 "original_close_returned":True,"stdout_EOF":True,"stderr_EOF":True,"exit_code":child.returncode,
                 "stdout":archive_raw(HERE/"fixture.stdout.raw",stdout),"stderr":archive_raw(HERE/"fixture.stderr.raw",stderr),
                 "intent":saved,"fixture_starts":1,"formal_28_54_starts":0,"formal_native_starts":0,"automatic_retries":0}
    try:
        need(not timed_out and child.returncode==1 and not stderr,"V765_EXPECTED_FIXTURE_EXIT")
        report=verify_bridge(stdout,terminal,kit)
        meter=json.loads((HERE/"fixture.writer_meter.json").read_bytes())
        callsites=meter["explicit"]["callsites"]
        for site in ("failure.stdout.binary","failure.stdout.write","witness.fstat.opened"):
            need(callsites["QPC_SCOPED_COST/"+site]["attempts"]==1,"V765_ONE_ISSUED_CALL:"+site)
        need(callsites["QPC_SCOPED_COST/failure.stdout.write"]["write_requested"]==len(stdout),"V765_STDOUT_DEBIT")
    except (OSError,ValueError,RuntimeError) as error:
        save(HERE/"outer_unknown.actual.json",{"state":"UNKNOWN_NO_RETRY","observation":observation,"issue":str(error)[:256]})
        raise
    save(HERE/"failure_stdout_join.actual.json",{"state":"PASS_INDEPENDENT_FAILURE_STDOUT_FIXTURE","observation":observation,
          "independent":report,"raw_frame_bytes":len(stdout),"whole_frame_cap":FRAME_CAP,
          "added_selected_calls":{"opened_witness_fstat":1,"failure_QPC":1,"failure_binary_mode":1,"failure_write":1},
          "protected_writes":0,"actual_approval_or_formal_role_calls":0})
    print("PASS_INDEPENDENT_FAILURE_STDOUT_FIXTURE")


if __name__=="__main__":
    if sys.argv[1:]==["--fixture-child"]:
        raise SystemExit(child_fixture())
    need(not sys.argv[1:],"V765_FIXTURE_ARGS")
    parent_fixture()
