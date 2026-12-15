"""One ordinary CP312 writer and a real independent cold read, with synthetic lane bytes."""

import _winapi
import ast
import ctypes
from ctypes import wintypes
from hashlib import sha256
import json
import msvcrt
import os
from pathlib import Path
import subprocess
import sys
from time import monotonic, sleep
from types import SimpleNamespace as Box


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RUN = HERE / "fixture_output"
WITNESS = RUN / "SUPERVISOR_WITNESS.jsonl"
RUNTIME = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R47_PY312_SOURCE_ONLY_V1\python.exe")
PINS = {'writer': ('D:\\G2-CC02-FormalHostCode-V1\\G2_R47_PY312_SOURCE_ONLY_V1\\r47_code\\run_dsat_poison28_supervisor_r812.py', 101904, '8f700b4eb80261e0758ef821cbda7fd8795c60e395206a15ffe7078a7010863b'), 'reader': ('D:\\G2-CC02-FormalHostCode-V1\\G2_R47_PY312_SOURCE_ONLY_V1\\r47_code\\archive_receipt_r793.py', 14029, 'ba9c078eefd90d8790b67e8c11ee095feaf2db51e313f7e5bf1c6a3b8dee630d'), 'process': ('G2_V764_R47_SOURCE_ONLY_RUNTIME_CHECK_V1/run_once.py', 5945, '177440e6ecb3f2b4209f0ceb7c7b35aad3d958f335271964048335b47bdfbfe8')}
PAYLOAD = {"stdout": b"R47:\x00\xff\n", "stderr": b"\xe6\x94\xb6\xe5\xb0\xbe\n"}
POLICY = sha256(b"V828 ordinary fixture policy only").hexdigest()
ADMITTED = {'path': 'D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_V827_R47_ADMISSION_RECORD_CAPACITY_V1\\ADMITTED.close-confirmed.actual.jsonl', 'bytes': 78764, 'sha256': '66a64e1ea540c48ba1e5b728ffca23d86a0fd460088246fb43c9bac1d2fffc78'}
WITNESS_CAP = 262144
RECORD_CAP = 98304
FAILURE_RESERVE = 98304
OUTER = {"stdout": bytes.fromhex("5238313200ff0a"), "stderr": bytes.fromhex("e697a5e5bf970a")}
CAPS = {lane:1024 for lane in OUTER}
win = _winapi


def need(ok, issue):
    if not ok:
        raise ValueError(issue)


def read_exact(path, size, check):
    with path.open("rb", buffering=0) as stream:
        raw = stream.read(size + 1)
    need(len(raw) == size and sha256(raw).hexdigest() == check, "V796_PIN:" + path.name)
    return raw


def definitions(name):
    leaf, size, digest = PINS[name]
    path = ROOT / leaf
    body = read_exact(path, size, digest)
    namespace = {"__name__": "_v794_component_" + name, "__file__": str(path)}
    exec(compile(body, str(path), "exec", dont_inherit=True), namespace)
    return body, namespace


def record(path, raw):
    with path.open("xb", buffering=0) as out:
        need(out.write(raw) == len(raw), "V796_ARCHIVE_SHORT")
        os.fsync(out.fileno())
    return {"path": str(path), "bytes": len(raw), "sha256": sha256(raw).hexdigest()}


def document(path, value):
    return record(path, (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))


class PipeAPI:
    def __init__(self):
        self.kernel = ctypes.WinDLL(r"C:\Windows\System32\kernel32.dll", use_last_error=True)
        h, d, p = wintypes.HANDLE, wintypes.DWORD, ctypes.c_void_p
        signatures = {"CreatePipe": [p, p, p, d], "SetHandleInformation": [h, d, d],
                      "PeekNamedPipe": [h, p, d, p, p, p], "ReadFile": [h, p, d, p, p]}
        for name, signature in signatures.items():
            fn = getattr(self.kernel, name)
            fn.argtypes, fn.restype = signature, wintypes.BOOL
        self.calls = {}

    def call(self, name, *args):
        self.calls[name] = self.calls.get(name, 0) + 1
        ok = getattr(self.kernel, name)(*args)
        return bool(ok), ctypes.get_last_error() if not ok else 0

    def check(self, name, *args):
        ok, error = self.call(name, *args)
        if not ok:
            raise ctypes.WinError(error)
        return True

    def handle(self, name, path, access, share, security, disposition, flags, parent):
        need(name == "CreateFileW" and path == "NUL" and not parent, "V796_NULL_SCOPE")
        return _winapi.CreateFile(path, access, share, 0, disposition, flags, 0)

    def close(self, value):
        self.calls["CloseHandle"] = self.calls.get("CloseHandle", 0) + 1
        _winapi.CloseHandle(value)


def fixture_child():
    need(Path(sys.executable) == RUNTIME and sys.version_info[:3] == (3, 12, 14) and sys.flags.isolated and
         sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode, "V796_FIXED_RUNTIME")
    need(sys.stdin.buffer.read(1) == b"X" and sys.stdin.buffer.read(1) == b"", "V796_ORIGINAL_RELEASE")
    source, module = definitions("writer")
    _, proc = definitions("process")
    birth = proc["native_stamp"](_winapi.GetCurrentProcess())
    started = monotonic()

    def admit(seconds=115, cleanup=False):
        need(monotonic() - started < min(seconds, 8), "V796_FIXTURE_DEADLINE")

    io = module["ExplicitIO"]()
    api = PipeAPI()
    policy = {"_explicit_io": io, "_policy_sha256": POLICY, "output_root": str(RUN),
              "observer": {"pipe_buffer_bytes": 4096, "max_drain_chunks": 20, "pipe_chunk_bytes": 2},
              "evidence": {"stdout_raw_bytes": 64, "stderr_raw_bytes": 64, "max_record_bytes": RECORD_CAP,
                           "witness_bytes": WITNESS_CAP, "failure_reserve_bytes": FAILURE_RESERVE}}
    output = module["OutputController"](api, Box(admit=admit, elapsed=lambda: monotonic()-started), policy)
    try:
        output.open()
        raw = read_exact(Path(ADMITTED["path"]),ADMITTED["bytes"],ADMITTED["sha256"])
        opening=json.loads(raw)["value"]
        opening.update(supervisor_pid=birth["pid"],supervisor_creation_time=int(birth["created"]),policy_digest=POLICY)
        opening["PRE_QPC_COST"]["run_id"]=POLICY
        opening["PRE_QPC_COST"]["fixture_input_scope"]="V828_SELECTED_ROWS_FROM_V826"
        output.append("ADMITTED",opening)
        for lane, raw in PAYLOAD.items():
            need(_winapi.WriteFile(output.handles[lane+"_write"], raw) == (len(raw), 0), "V796_COMPONENT_LANE_WRITE")
        output.release_child_ends()
        output.drain(Box(resumed=False, exited=True))
        need(all(output.eof.values()) and output.raw_counts == {key: len(raw) for key, raw in PAYLOAD.items()},
             "V796_COMPONENT_LANE_EOF")
        output.close_pipes()
        event = {"state": "ALL_EIGHT_T20_PHASE_FILES_READ_BACK", "fixture_model_only": True}
        output.append("T20_PHASE_READBACK", event)
        receipt = {"policy_digest": POLICY, "supervisor_pid": birth["pid"], "supervisor_creation_time": birth["created"],
                   "child_exit_code": 0, "termination_confirmed": True, "termination_requested": False,
                   "exit_status": "EXITED", "primary_error": None, "cleanup_errors": [],
                   "owned_api_cleanup_status": "CLEANUP_CONFIRMED", "T20_readback": event["state"],
                   "stdio_eof_confirmed": dict(output.eof), "fixture_inner_terminal_model_only": True,
                   "owned_handle_cleanup": {"job_closed": True, "process_close_confirmed": True,
                                            "thread_close_confirmed": True, "remaining_pipe_handles": [],
                                            "t20_reader": {"close_returns": 9, "pending": None}},
                   "output_bytes": {"charged_before_receipt": output.charged, "confirmed_before_receipt": output.confirmed,
                                    "child_stdio_raw": output.raw_counts}}
        # Reuse the exact witness fields of the current supervisor's final receipt.
        tree = ast.parse(source)
        main, = (node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "supervise")
        field, = (value for node in ast.walk(main) if isinstance(node, ast.Assign) and isinstance(node.value, ast.Dict)
                  and any(ast.unparse(target) == "receipt['accounting']" for target in node.targets)
                  for key, value in zip(node.value.keys, node.value.values, strict=True)
                  if isinstance(key, ast.Constant) and key.value == "witness_file")
        identity_fields = eval(compile(ast.Expression(field), "<r792-witness-file>", "eval"), {"output": output})
        receipt["accounting"] = {"run_id": POLICY, "receipt_id": POLICY + "/FINAL_RECEIPT/" + str(output.sequence+1),
                                 "witness_file": identity_fields, "raw_prefixes": output.prefix_snapshot(),
                                 "witness_prefix_before_receipt": {k: output.witness_prefix[k] for k in ("sequence", "bytes", "sha256")}}
        output.append("FINAL_RECEIPT", receipt, final=True)
    finally:
        output.close_pipes()
        output.close_file()
    need(output.file_close_returned and not output.handles and not output.close_errors, "V796_COMPONENT_CLOSE_UNKNOWN")
    document(HERE / "fixture.writer.actual.json", {"writer_sha256": sha256(source).hexdigest(), "original": birth,
             "system_pipe_calls": api.calls, "writer_io": io.snapshot(), "both_component_EOF": dict(output.eof),
             "witness_close_returned": True, "formal_starts": 0})
    for lane in ("stdout","stderr"):
        h=msvcrt.get_osfhandle(getattr(sys,lane).fileno())
        body=OUTER[lane]
        need(_winapi.WriteFile(h,body)==(len(body),0),"V828_OUTER_BINARY_WRITE")


def drain(proc, deadline, lanes, meter):
    handles = {name: msvcrt.get_osfhandle(getattr(proc, name).fileno()) for name in lanes}
    terminal = False
    while not (terminal and all(lane["EOF"] for lane in lanes.values())):
        need(monotonic() < deadline and meter["rounds"] < 700, "V810_OUTER_DEADLINE")
        meter["rounds"] += 1
        for name, lane in lanes.items():
            if lane["EOF"]:
                continue
            lane["PeekNamedPipe"] += 1
            try:
                available, _ = win.PeekNamedPipe(handles[name], 0)
            except OSError as error:
                if error.winerror != 109:
                    raise
                lane["EOF"] = True
                continue
            if available:
                count = min(available, 256, CAPS[name] + 1 - len(lane["raw"]))
                need(count > 0, "V810_LANE_CAP")
                lane["ReadFile"] += 1
                lane["read_requested"] += count
                raw, status = win.ReadFile(handles[name], count)
                need(status == 0 and 0 < len(raw) <= count, "V810_LANE_READ")
                lane["raw"].extend(raw)
                need(len(lane["raw"]) <= CAPS[name], "V810_LANE_WIDTH")
        wait_ms = max(0, min(20, int((deadline - monotonic()) * 1000)))
        if terminal:
            if not all(lane["EOF"] for lane in lanes.values()):
                sleep(wait_ms / 1000)
        else:
            meter["WaitForSingleObject"] += 1
            terminal = win.WaitForSingleObject(proc._handle, wait_ms) == 0
    return win.GetExitCodeProcess(proc._handle)


def process_memory(original):
    class Counters(ctypes.Structure):
        _fields_ = [("cb",wintypes.DWORD),("page_faults",wintypes.DWORD)] + [
            (name,ctypes.c_size_t) for name in ("peak_ws","current_ws","peak_pool_pages","pool_pages",
                "peak_nonpaged_pool","nonpaged_pool","current_commit","peak_commit","private_commit")]
    memory=Counters()
    memory.cb=ctypes.sizeof(memory)
    need(memory.cb==80,"V828_X64_COUNTER_WIDTH")
    k=ctypes.WinDLL(r"C:\Windows\System32\kernel32.dll",use_last_error=True)
    query=k.K32GetProcessMemoryInfo
    query.argtypes=(wintypes.HANDLE,ctypes.POINTER(Counters),wintypes.DWORD)
    query.restype=wintypes.BOOL
    if not query(original,ctypes.byref(memory),memory.cb):
        return {"state":"UNKNOWN","requested":80,"winerror":ctypes.get_last_error()}
    return {"state":"KERNEL_COUNTERS_RETURNED","requested":80,
            **{name:getattr(memory,name) for name in ("peak_ws","current_ws","current_commit","peak_commit","private_commit")}}


def save_lanes(proc, lanes):
    bodies, rows = {}, {}
    for name,lane in lanes.items():
        raw=bytes(lane.pop("raw"))
        bodies[name]=raw
        getattr(proc,name).close()
        rows[name]=record(HERE/f"fixture.{name}.raw",raw)
        rows[name+"_EOF"]=lane["EOF"]
    return bodies, rows


def fixture_parent():
    _, kit=definitions("process")
    _, archive=definitions("reader")
    intent=HERE/"fixture.execution.intent.json"
    need(not intent.exists() and not RUN.exists(),"V828_ALREADY_ATTEMPTED")
    with (kit["hold_read"](RUNTIME) as exe,kit["hold_read"](RUNTIME.with_name("python312._pth")) as profile):
        binary,pth=exe.read(107313),profile.read(12)
        need(len(binary)==107312 and sha256(binary).hexdigest()==kit["EXE_SHA"]
             and len(pth)==11 and sha256(pth).hexdigest()==kit["PROFILE_SHA"],"V828_RUNTIME_PIN")
        slot=document(intent,{"scope":"ONE_ORDINARY_R812_COMPONENT","starts_max":1,"automatic_retries":0,
                              "formal_starts":0,"outer_absolute_window_seconds":12,"tail_wait_ms":2000})
        start=monotonic()
        deadline=start+12
        args=[str(RUNTIME),"-I","-S","-B","-u","-X","utf8",str(Path(__file__).resolve()),"--child"]
        proc=subprocess.Popen(args,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                              cwd=HERE,bufsize=0,close_fds=True,creationflags=subprocess.CREATE_NO_WINDOW,
                              env={"SystemRoot":r"C:\Windows","WINDIR":r"C:\Windows"})
        original=proc._handle
        lanes={name:{"raw":bytearray(),"EOF":False,"PeekNamedPipe":0,"ReadFile":0,"read_requested":0}
               for name in CAPS}
        meter={"rounds":0,"WaitForSingleObject":0}
        birth=None
        try:
            birth=kit["native_stamp"](original)
            image=kit["native_image"](original)
            need(birth["pid"]==proc.pid and birth["exited"]=="0" and image==RUNTIME,"V828_BIRTH")
            initial_memory=process_memory(original)
            need(proc.stdin.write(b"X")==1,"V828_RELEASE")
            proc.stdin.close()
            exit_code=drain(proc,deadline,lanes,meter)
            terminal=kit["native_stamp"](original)
            terminal_memory=process_memory(original)
            elapsed=monotonic()-start
            need(terminal["pid"]==birth["pid"] and terminal["created"]==birth["created"]
                 and int(terminal["exited"])>0 and elapsed<12,"V828_SAME_ORIGINAL_TERMINAL")
        except Exception as error:
            if not proc.stdin.closed:
                proc.stdin.close()
            stopped={"state":"UNKNOWN_NO_RETRY","birth":birth,"issue":str(error)[:256],
                     "meter":meter,"original_closed":False,
                     "raw_prefixes":{name:bytes(lane["raw"]).hex() for name,lane in lanes.items()}}
            document(HERE/"fixture.unknown.actual.json",stopped)
            if _winapi.WaitForSingleObject(original,0)!=0:
                proc.kill()
            if _winapi.WaitForSingleObject(original,2000)!=0:
                document(HERE/"fixture.original.retained.json",{"state":"UNKNOWN_RETAINED_ORIGINAL","birth":birth})
                while _winapi.WaitForSingleObject(original,1000)!=0:
                    pass
            proc.returncode=_winapi.GetExitCodeProcess(original)
            terminal=kit["native_stamp"](original)
            original.Close()
            _, rows=save_lanes(proc,lanes)
            document(HERE/"fixture.unknown_terminal.actual.json",
                     {**stopped,**rows,"terminal":terminal,"original_closed":True,"exit_code":proc.returncode})
            raise
        proc.returncode=exit_code
        original.Close()
        raw_lanes,rows=save_lanes(proc,lanes)
    result={**rows,"birth":birth,"terminal":terminal,"image":str(image),"exit_code":exit_code,
            "same_original_handle":True,"original_close_returned":True,"create_through_terminal_seconds":elapsed,
            "supervisor_source_sha256":PINS["writer"][2],"outer_meter":{**meter,"lanes":lanes},
            "same_handle_memory":{"birth":initial_memory,"terminal":terminal_memory},"intent":slot}
    terminal_ref=document(HERE/"fixture.terminal.actual.json",result)
    need(exit_code==0 and raw_lanes==OUTER,"V828_OUTER_BINARY_LANES")
    verified=archive["verify_success"](result,raw_lanes["stdout"],raw_lanes["stderr"],policy_sha256=POLICY,
             supervisor_sha256=PINS["writer"][2],witness_path=WITNESS,witness_cap=WITNESS_CAP,record_cap=RECORD_CAP,
             stderr_cap=CAPS["stderr"],child_stream_caps={lane:64 for lane in PAYLOAD},hold_read=kit["hold_read"])
    need(all(verified["child_raw_streams"][lane]["sha256"]==sha256(raw).hexdigest() for lane,raw in PAYLOAD.items()),
         "V828_REBUILT_INNER_RAW")
    with kit["hold_read"](WITNESS) as stream:
        first=stream.readline(RECORD_CAP+1)
    step=json.loads(first)
    need(step["stage"]=="ADMITTED" and len(step["value"]["PRE_QPC_COST"]["source_reads"])==166
         and step["value"]["supervisor_pid"]==birth["pid"] and len(first)>8192,"V828_ACTUAL_ADMITTED")
    document(HERE/"joined.actual.json",{"state":"PASS_R812_ORDINARY_NORMAL_BOUNDED_OUTER_AND_ARCHIVE",
        "terminal":terminal_ref,"verified":verified,"opening_record_bytes":len(first),
        "opening_workload_source_rows":166,"opening_read_request_cap_bytes":RECORD_CAP+1,
        "fixture_starts":1,"formal_starts":0,"automatic_retries":0,"protected_writes":0,
        "inner_Job_T20_and_role_fields_modeled":True})
    print("PASS_R812_ORDINARY_NORMAL_BOUNDED_OUTER_AND_ARCHIVE")


if __name__=="__main__":
    if sys.argv[1:]==["--child"]:
        fixture_child()
    else:
        need(sys.argv[1:]==["--one-ordinary-fixture"],"V828_ARGUMENTS")
        fixture_parent()
