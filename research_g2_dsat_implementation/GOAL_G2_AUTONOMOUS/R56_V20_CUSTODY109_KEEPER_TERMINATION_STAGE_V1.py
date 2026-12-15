"""Stage a fresh, one-shot standard Win32 source-custody termination control."""
import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OLD = ROOT / "R56_V20_CUSTODY109_LIVE_DIAGNOSTIC_V1"
NEW = ROOT / "R56_V20_CUSTODY109_KEEPER_TERMINATION_V1"
assert not NEW.exists()
baseline = json.loads((ROOT / "R56_V20_CUSTODY109_LIVE_LEDGER_V1.json").read_bytes())
pins = {str(Path(row["path"])): row for row in baseline["items"]}
for name in ("supervisor.py", "launch.py", "build_actual.json"):
    path = OLD / name
    assert hashlib.sha256(path.read_bytes()).hexdigest() == pins[str(path)]["sha256"]
source = (OLD / "supervisor.py").read_text(encoding="utf-8")
tree = ast.parse(source)
reused = ("save_raw", "custody_retain", "custody_charge", "custody_metadata", "custody_acquire",
          "pin_charge", "pinned_metadata", "pinned_digest")
segments = {name: ast.get_source_segment(source, next(node for node in tree.body
             if isinstance(node, ast.FunctionDef) and node.name == name)) for name in reused}
# Cache the process pseudo-handle once, instead of requesting it per copied source.
segments["custody_acquire"] = segments["custody_acquire"].replace("k.GetCurrentProcess()", "CURRENT")
classes = "\n\n".join(ast.get_source_segment(source, node) for node in tree.body
                      if isinstance(node, ast.ClassDef))
snapshot_source = (ROOT / "R56_ISSUER_PROTECTED_DEPS_IMPORT_FIXTURE_V1" / "supervisor_v2.py.txt").read_bytes()
assert hashlib.sha256(snapshot_source).hexdigest() == "22e31899ab42c762979a55887fc02c72ce7a89466619b4247f87abe1e9e8fd2b"
snap_tree = ast.parse(snapshot_source)
snapshot = ast.get_source_segment(snapshot_source.decode(), next(node for node in snap_tree.body
               if isinstance(node, ast.FunctionDef) and node.name == "snapshot"))
declarations = source[source.index('k = ctypes.WinDLL'):source.index('exec(compile(ast.fix_missing_locations')]
leaf = r'''import json,os,sys
sys.path.insert(0,sys.argv[1])
import g2_platform_abi as abi
def call(op,*args):
    frame=abi.Frame();abi.invoke(frame,op,args);value=frame.snapshot();frame.ack();return value
handle=int(sys.argv[2]);flags=bytearray(4);basic=bytearray(56)
assert call(38,handle,flags)["raw_return"]==1 and int.from_bytes(flags,"little")==1
assert call(45,handle,basic)["raw_return"]==0
assert int.from_bytes(basic[4:8],"little")==0x100000
assert call(4,handle,1,0)["raw_return"]==1
current=call(11)["raw_return"];pid=call(12,current)["raw_return"]
times=[bytearray(8) for _ in range(4)]
assert call(13,current,*times)["raw_return"]==1 and int.from_bytes(times[1],"little")==0
created=str(int.from_bytes(times[0],"little"))
print(json.dumps({"phase":"LEAF_READY","pid":pid,"created":created,"event_access":1048576}),flush=True)
wait=call(16,handle,20000)["raw_return"]
closed=call(19,handle)["raw_return"]==1
print(json.dumps({"phase":"LEAF_DONE","pid":pid,"created":created,"wait":wait,"event_closed":closed}),flush=True)
os.write(2,b"custody109-leaf-stderr\n")
raise SystemExit(0 if wait==0 and closed else 1)
'''
header = r'''"""109 real source copies outlive a deliberately terminated source keeper.
The independent supervisor creates the synthetic leaf. No guard G is sent.
"""
import ctypes,hashlib,json,os,subprocess,threading,time
from pathlib import Path
from ctypes import wintypes
HERE=Path(__file__).resolve().parent
GOAL=HERE.parent
GUARD=Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_NATIVE_GUARD_V20_CUSTODY109_V1\guard_fixture.exe")
TARGET=Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V2\python.exe")
DIRECT=Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V20")
build=json.loads((HERE/"build_actual.json").read_bytes())
held_path=GOAL/"R56_NATIVE_GUARD_V20_CUSTODY109_CANDIDATE_V1"/"held_rows.json"
held_raw=held_path.read_bytes()
assert hashlib.sha256(held_raw).hexdigest()==build["held_rows_sha256"]
held_rows=json.loads(held_raw)
assert len(held_rows)==109 and len({r["identity"] for r in held_rows})==109
assert hashlib.sha256(TARGET.read_bytes()).hexdigest()=="50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869"
assert hashlib.sha256((DIRECT/"g2_platform_abi.cp312-win_amd64.pyd").read_bytes()).hexdigest()=="b8c121c53019212a930ab6cd27a16ebc50e51b8223bf296613f7025b54ce348f"
'''
body = r'''
k.CreateEventW.argtypes=[ctypes.c_void_p,wintypes.BOOL,wintypes.BOOL,wintypes.LPCWSTR]
k.CreateEventW.restype=wintypes.HANDLE
k.SetEvent.argtypes=[wintypes.HANDLE];k.SetEvent.restype=wintypes.BOOL
k.TerminateProcess.argtypes=[wintypes.HANDLE,wintypes.UINT];k.TerminateProcess.restype=wintypes.BOOL
k.WaitForSingleObject.argtypes=[wintypes.HANDLE,wintypes.DWORD];k.WaitForSingleObject.restype=wintypes.DWORD
CURRENT=k.GetCurrentProcess()
custody={"native_calls":0,"read_requests":0,"live_handles":0,"peak_handles":0,
         "acquired":False,"copies":[],"first":[],"final":[],"closes":[]}
pin_cost={"calls":0,"read_requests":0}
for name in ("launch.slot","events.jsonl","actual.json","custody.unknown.json"):
    assert not (HERE/name).exists()
with (HERE/"launch.slot").open("xb") as stream:
    stream.write(b"ONE_KEEPER_TERMINATION_ONE_INDEPENDENT_LEAF_NO_G_NO_RETRY\n")
    stream.flush();os.fsync(stream.fileno())
events=(HERE/"events.jsonl").open("x",encoding="utf-8",newline="\n")
def event(stage,**details):
    events.write(json.dumps({"stage":stage,"monotonic_ns":time.monotonic_ns(),**details},separators=(",",":"))+"\n")
    events.flush();os.fsync(events.fileno())
def checked_close(handle):
    if not k.CloseHandle(handle):custody_retain("CLOSE_UNKNOWN")
def stable_terminal(process,initial):
    end=snapshot(process)
    assert end["original_handle_value"]==initial["original_handle_value"]
    assert end["pid"]==initial["pid"] and end["created"]==initial["created"]
    assert int(end["exited"])>int(end["created"])>0 and end["image"].casefold()==initial["image"].casefold()
    return end
class Capture:
    def __init__(self,stream,label,limit):
        import msvcrt
        self.stream=stream;self.label=label;self.handle=msvcrt.get_osfhandle(stream.fileno())
        self.limit=limit;self.raw=bytearray();self.calls=0;self.requests=0
        self.eof=False;self.eof_error=None;self.issue=None;self.first=threading.Event()
        self.thread=threading.Thread(target=self.run,daemon=True);self.thread.start()
    def run(self):
        try:
            while self.calls<16:
                request=min(4096,self.limit+1-len(self.raw))
                if request<=0:raise RuntimeError("STREAM_LIMIT")
                buffer=ctypes.create_string_buffer(request);count=wintypes.DWORD()
                self.calls+=1;self.requests+=request
                ok=bool(k.ReadFile(self.handle,buffer,request,ctypes.byref(count),None))
                error=0 if ok else ctypes.get_last_error()
                if not ok and error==109 or ok and count.value==0:
                    self.eof=True;self.eof_error=error;return
                if not ok:raise OSError(error,"STREAM_READ")
                self.raw.extend(buffer.raw[:count.value])
                if len(self.raw)>self.limit:raise RuntimeError("STREAM_LIMIT")
                if b"\n" in self.raw:self.first.set()
            raise RuntimeError("STREAM_CALL_LIMIT")
        except BaseException as error:
            self.issue={"type":type(error).__name__,"message":str(error)[:256]}
        finally:self.first.set()
    def first_line(self):
        if not self.first.wait(12):custody_retain(self.label+"_READY_TIMEOUT")
        if self.issue or b"\n" not in self.raw:custody_retain(self.label+"_READY_UNKNOWN")
        return json.loads(bytes(self.raw).split(b"\n",1)[0])
    def finish(self):
        self.thread.join(8)
        if self.thread.is_alive() or not self.eof or self.issue:custody_retain(self.label+"_EOF_UNKNOWN")
        saved=save_raw(self.label+".raw",bytes(self.raw))
        self.stream.close()
        return {**saved,"read_calls":self.calls,"read_requests":self.requests,"eof":self.eof,
                "eof_error":self.eof_error,"reader_closed":True}
def write_probe(expect_error):
    target=DIRECT/"direct_loader.py"
    # OPEN_EXISTING, no truncation and no WriteFile anywhere in this control.
    handle=k.CreateFileW(str(target),0x40000000,7,None,3,0x00200000,None)
    opened=bool(handle and handle!=ctypes.c_void_p(-1).value)
    error=0 if opened else ctypes.get_last_error()
    value={"path":str(target),"access":1073741824,"disposition":3,"opened":opened,"error":error,"body_writes":0}
    if opened:
        value["same_object"]=custody_metadata(handle,next(r for r in held_rows if r["path"].casefold()==str(target).casefold()))
        checked_close(handle);value["closed"]=True
    assert error==expect_error and opened==(expect_error==0),value
    return value
result={"schema":"r56-v20-custody109-keeper-termination/1","state":"UNKNOWN",
        "formal_native_starts":0,"formal_admission_calls":0,"guard_role_starts":0,
        "guard_G_sent":False,"leaf_creator":"INDEPENDENT_SUPERVISOR",
        "keeper_termination_calls":0,"source_body_reads_by_observer":0,
        "new_job_objects":0,"source_body_writes":0,"issues":[]}
guard=leaf=None
try:
    pinned_file=k.CreateFileW(str(GUARD),0x80020080,1,None,3,0x00200000,None)
    assert pinned_file and pinned_file!=ctypes.c_void_p(-1).value
    first_pin=pinned_metadata(pinned_file)
    assert first_pin=={"identity":build["protected_binary_identity"],"bytes":build["binary_bytes"]}
    assert pinned_digest(pinned_file,first_pin["bytes"])==build["binary_sha256"]
    assert pinned_metadata(pinned_file)==first_pin
    pinned_section=k.CreateFileMappingW(pinned_file,None,2,0,0,None);assert pinned_section
    inherited=wintypes.HANDLE()
    assert k.DuplicateHandle(CURRENT,pinned_section,CURRENT,ctypes.byref(inherited),4,True,0) and inherited.value
    startup=subprocess.STARTUPINFO();startup.lpAttributeList={"handle_list":[inherited.value]}
    event("GUARD_CREATE_ISSUED")
    guard=subprocess.Popen([str(GUARD),"--fixture-only","--self-section",str(inherited.value)],
        stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,close_fds=True,startupinfo=startup,
        creationflags=subprocess.CREATE_NO_WINDOW)
    checked_close(inherited);result["guard_initial"]=snapshot(guard)
    gout=Capture(guard.stdout,"guard.stdout",8192);gerr=Capture(guard.stderr,"guard.stderr",4096)
    ready=gout.first_line();result["guard_ready"]=ready
    assert ready.get("phase")=="GUARDS_HELD" and ready.get("verified")==109
    assert len(ready.get("sections",[]))==20 and guard.poll() is None
    custody_acquire(guard._handle,ready["source_handles"])
    event("ORDINARY_PEER_REQUIRED",pid=guard.pid,created=result["guard_initial"]["created"])
    marker_path=HERE/"ordinary_peer.actual.json";deadline=time.monotonic()+20
    while not marker_path.exists():
        if guard.poll() is not None or time.monotonic()>deadline:custody_retain("PEER_NOT_CONFIRMED")
        time.sleep(.05)
    marker_raw=marker_path.read_bytes();assert len(marker_raw)<=8192
    marker=json.loads(marker_raw)
    assert marker["state"]=="PASS_SCOPED_ACCESS" and marker["pid"]==guard.pid
    assert marker["created"]==result["guard_initial"]["created"]
    result["ordinary_peer_sha256"]=hashlib.sha256(marker_raw).hexdigest()
    release_event=k.CreateEventW(None,True,False,None);assert release_event
    leaf_event=wintypes.HANDLE()
    assert k.DuplicateHandle(CURRENT,release_event,CURRENT,ctypes.byref(leaf_event),0x100000,True,0) and leaf_event.value
    startup=subprocess.STARTUPINFO();startup.lpAttributeList={"handle_list":[leaf_event.value]}
    event("INDEPENDENT_LEAF_CREATE_ISSUED")
    leaf=subprocess.Popen([str(TARGET),"-I","-S","-B","-u","-X","utf8","-c",LEAF,str(DIRECT),str(leaf_event.value)],
        stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,close_fds=True,startupinfo=startup,
        creationflags=subprocess.CREATE_NO_WINDOW)
    checked_close(leaf_event);result["leaf_initial"]=snapshot(leaf)
    lout=Capture(leaf.stdout,"leaf.stdout",4096);lerr=Capture(leaf.stderr,"leaf.stderr",4096)
    leaf_ready=lout.first_line();result["leaf_ready"]=leaf_ready
    assert leaf_ready["phase"]=="LEAF_READY" and leaf_ready["pid"]==leaf.pid
    assert leaf_ready["created"]==result["leaf_initial"]["created"] and leaf.poll() is None
    result["source_copies_at_termination"]=custody["live_handles"]
    event("KEEPER_TERMINATION_ISSUED",pid=guard.pid,code=0xCC02CAFE)
    result["keeper_termination_calls"]+=1
    assert k.TerminateProcess(int(guard._handle),0xCC02CAFE)
    guard.wait(timeout=10)
    result["guard_terminal"]=stable_terminal(guard,result["guard_initial"])
    result["guard_exit"]=guard.returncode
    assert guard.returncode & 0xffffffff==0xCC02CAFE
    result["guard_stdout"]=gout.finish();result["guard_stderr"]=gerr.finish()
    assert len(bytes(gout.raw).splitlines())==1 and bytes(gerr.raw)==b""
    guard.stdin.close();guard._handle.Close();result["guard_original_released"]=True
    result["leaf_alive_after_keeper"]=leaf.poll() is None
    assert result["leaf_alive_after_keeper"]
    result["write_probe_while_copies_held"]=write_probe(32)
    event("KEEPER_TERMINAL_SOURCE_COPIES_CONTINUED",copies=custody["live_handles"],leaf_alive=True)
    assert k.SetEvent(release_event)
    leaf.wait(timeout=12)
    result["leaf_terminal"]=stable_terminal(leaf,result["leaf_initial"])
    result["leaf_exit"]=leaf.returncode
    result["leaf_stdout"]=lout.finish();result["leaf_stderr"]=lerr.finish()
    messages=[json.loads(line) for line in bytes(lout.raw).splitlines()]
    assert len(messages)==2 and messages[0]==leaf_ready
    assert messages[1]=={"phase":"LEAF_DONE","pid":leaf.pid,"created":leaf_ready["created"],"wait":0,"event_closed":True}
    assert leaf.returncode==0 and bytes(lerr.raw)==b"custody109-leaf-stderr\n"
    leaf._handle.Close();result["leaf_original_released"]=True
    checked_close(release_event)
    for item in custody["copies"]:
        index=item["index"];found=custody_metadata(item["handle"],held_rows[index])
        assert found=={key:custody["first"][index][key] for key in ("identity","bytes","links","attributes")}
        custody["final"].append({"index":index,"path":held_rows[index]["path"],**found})
    before={"schema":"r56-custody109-terminated-keeper-before-release/1",
            "state":"CONTROLLED_KEEPER_TERMINAL_INDEPENDENT_LEAF_ZERO_BOTH_EOF",
            "guard_initial":result["guard_initial"],"guard_terminal":result["guard_terminal"],
            "leaf_initial":result["leaf_initial"],"leaf_terminal":result["leaf_terminal"],
            "guard_G_sent":False,"leaf_creator":"INDEPENDENT_SUPERVISOR",
            "first":custody["first"],"final":custody["final"],
            "streams":{name:result[name] for name in ("guard_stdout","guard_stderr","leaf_stdout","leaf_stderr")},
            "write_probe":result["write_probe_while_copies_held"],
            "native_calls_before_close":custody["native_calls"],"read_requests":custody["read_requests"]}
    custody["before_release_record"]=save_raw("custody.before_release.json",(json.dumps(before,ensure_ascii=True,indent=2)+"\n").encode())
    while custody["copies"]:
        item=custody["copies"][-1];custody_charge(cleanup=True)
        if not k.CloseHandle(item["handle"]):custody_retain("SOURCE_CLOSE_UNKNOWN")
        custody["closes"].append({"index":item["index"],"returned":True})
        custody["copies"].pop();custody["live_handles"]-=1
    result["source_custody"]={"state":"RELEASED_AFTER_KNOWN_TERMINALS_AND_EOF",**custody}
    # Counter below includes this independent post-release metadata observation.
    result["write_probe_after_copies_released"]=write_probe(0)
    result["custody_native_calls_including_post_probe"]=custody["native_calls"]
    result["custody_read_requests_including_post_probe"]=custody["read_requests"]
    checked_close(pinned_section);checked_close(pinned_file)
    result["guard_source_pin_released"]=True
    result["state"]="PASS_SCOPED_109_SOURCE_KEEPER_TERMINATION"
    event("CONTROL_TERMINAL",state=result["state"])
    events.close()
    save_raw("actual.json",(json.dumps(result,ensure_ascii=True,indent=2)+"\n").encode())
    print(json.dumps({"state":result["state"],"copies":len(custody["closes"]),"guard_exit":result["guard_exit"]}),flush=True)
except BaseException as error:
    result["issues"].append({"type":type(error).__name__,"message":str(error)[:1024]})
    event("CONTROL_UNKNOWN",issue=result["issues"][-1])
    custody_retain("FOCUSED_CONTROL_UNKNOWN_NO_RETRY")
'''
supervisor = header + "\n" + declarations + "\n" + classes + "\n" + snapshot + "\n"
supervisor += "\n\n".join(segments.values()) + "\nLEAF = " + repr(leaf) + "\n" + body
launcher = (OLD / "launch.py").read_text(encoding="utf-8")
assert launcher.count('actual["state"] == "PASS_SCOPED_NATIVE_BATCH_FIXTURE"') == 1
launcher = launcher.replace('actual["state"] == "PASS_SCOPED_NATIVE_BATCH_FIXTURE"',
                            'actual["state"] == "PASS_SCOPED_109_SOURCE_KEEPER_TERMINATION"')
launcher = launcher.replace('and actual.get("guard_final", {}).get("linked_validated") == actual.get("guard_final", {}).get("linked_closed") == 1',
    'and actual.get("guard_G_sent") is False and actual.get("keeper_termination_calls") == 1\n'
    '            and actual.get("leaf_exit") == 0 and actual.get("source_custody", {}).get("live_handles") == 0')
for content in (leaf, supervisor, launcher):
    ast.parse(content)
assert 'guard.communicate' not in supervisor and 'guard.stdin.write' not in supervisor
assert 'k.WriteFile' not in supervisor and 'TerminateJobObject' not in supervisor
NEW.mkdir()
def write(name, raw):
    with (NEW / name).open('xb') as stream:
        stream.write(raw)
    return {"path": str(NEW / name), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
items = [write('supervisor.py', supervisor.encode()), write('launch.py', launcher.encode()),
         write('build_actual.json', (OLD/'build_actual.json').read_bytes()), write('leaf.py.txt', leaf.encode())]
stage = {"schema":"r56-custody109-keeper-termination-stage/1","state":"PASS_STATIC_SCOPED",
         "supervisor_sha256":items[0]['sha256'],"items":items,
         "guard_sends_G":False,"leaf_creator":"INDEPENDENT_SUPERVISOR",
         "planned_guard_terminations":1,"formal_native_starts":0,"reused_functions":list(reused),
         "formal_joint_R1_R8":"UNKNOWN","old_sources_unchanged":True}
write('stage_actual.json',(json.dumps(stage,indent=2)+'\n').encode())
print(json.dumps({"state":stage['state'],"directory":str(NEW),"items":items},ensure_ascii=True))
