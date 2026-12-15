"""109 real source copies outlive a deliberately terminated source keeper.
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

k = ctypes.WinDLL("kernel32", use_last_error=True)
k.GetProcessTimes.argtypes = [wintypes.HANDLE] + [ctypes.POINTER(wintypes.FILETIME)] * 4
k.GetProcessTimes.restype = wintypes.BOOL
k.QueryFullProcessImageNameW.argtypes = [wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR, ctypes.POINTER(wintypes.DWORD)]
k.QueryFullProcessImageNameW.restype = wintypes.BOOL
k.IsProcessInJob.argtypes = [wintypes.HANDLE, wintypes.HANDLE, ctypes.POINTER(wintypes.BOOL)]
k.IsProcessInJob.restype = wintypes.BOOL
k.GetCurrentProcess.argtypes = []
k.GetCurrentProcess.restype = wintypes.HANDLE
k.DuplicateHandle.argtypes = [wintypes.HANDLE, wintypes.HANDLE, wintypes.HANDLE, ctypes.POINTER(wintypes.HANDLE),
                              wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
k.DuplicateHandle.restype = wintypes.BOOL
k.CloseHandle.argtypes = [wintypes.HANDLE]
k.CloseHandle.restype = wintypes.BOOL
k.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p,
                          wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
k.CreateFileW.restype = wintypes.HANDLE
k.GetFileInformationByHandleEx.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
k.GetFileInformationByHandleEx.restype = wintypes.BOOL
k.ReadFile.argtypes = [wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(wintypes.DWORD), ctypes.c_void_p]
k.ReadFile.restype = wintypes.BOOL
k.CreateFileMappingW.argtypes = [wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD,
                                wintypes.DWORD, wintypes.LPCWSTR]
k.CreateFileMappingW.restype = wintypes.HANDLE

class FileIdInfo(ctypes.Structure):
    _fields_ = [("volume", ctypes.c_uint64), ("file_id", ctypes.c_ubyte * 16)]

class FileStandardInfo(ctypes.Structure):
    _fields_ = [("allocation", ctypes.c_int64), ("length", ctypes.c_int64), ("links", wintypes.DWORD),
                ("delete_pending", ctypes.c_ubyte), ("directory", ctypes.c_ubyte)]

class FileTagInfo(ctypes.Structure):
    _fields_ = [("attributes", wintypes.DWORD), ("tag", wintypes.DWORD)]
def snapshot(process):
    handle_value = int(process._handle)
    handle = wintypes.HANDLE(handle_value)
    created, exited, kernel, user = (wintypes.FILETIME() for _ in range(4))
    observation = {"pid": process.pid, "original_handle_value": str(handle_value)}
    if k.GetProcessTimes(handle, ctypes.byref(created), ctypes.byref(exited), ctypes.byref(kernel), ctypes.byref(user)):
        ticks = lambda ft: (ft.dwHighDateTime << 32) | ft.dwLowDateTime
        observation.update(created=str(ticks(created)), exited=str(ticks(exited)))
    else:
        observation["process_times_error"] = ctypes.get_last_error()
    width = wintypes.DWORD(32768)
    image = ctypes.create_unicode_buffer(width.value)
    if k.QueryFullProcessImageNameW(handle, 0, image, ctypes.byref(width)):
        observation["image"] = image.value
    else:
        observation["image_error"] = ctypes.get_last_error()
    in_job = wintypes.BOOL()
    if k.IsProcessInJob(handle, None, ctypes.byref(in_job)):
        observation["in_job"] = bool(in_job.value)
    else:
        observation["in_job_error"] = ctypes.get_last_error()
    return observation
def save_raw(name, data):
    with (HERE / name).open("xb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}

def custody_retain(reason):
    record = {"state": "UNKNOWN_RETAINED", "reason": reason, "custody": custody,
              "guard_state": globals().get("result", {})}
    path = HERE / "custody.unknown.json"
    if not path.exists():
        with path.open("x", encoding="utf-8", newline="\n") as stream:
            json.dump(record, stream, ensure_ascii=True, indent=2)
            stream.write("\n"); stream.flush(); os.fsync(stream.fileno())
    print("UNKNOWN_SOURCE_CUSTODY_RETAINED:" + reason, flush=True)
    while True: time.sleep(30)

def custody_charge(request=0, cleanup=False):
    limit = 1500 if cleanup else 1200
    if custody["native_calls"] + 1 > limit or custody["read_requests"] + request > 32768:
        custody_retain("BUDGET")
    custody["native_calls"] += 1
    custody["read_requests"] += request

def custody_metadata(handle, reference):
    ident, standard, tag = FileIdInfo(), FileStandardInfo(), FileTagInfo()
    for kind, item in ((18, ident), (1, standard), (9, tag)):
        custody_charge(ctypes.sizeof(item))
        if not k.GetFileInformationByHandleEx(handle, kind, ctypes.byref(item), ctypes.sizeof(item)):
            custody_retain("METADATA_" + str(kind))
    value = {"identity": f"{ident.volume:016x}" + bytes(ident.file_id).hex(),
             "bytes": standard.length, "links": standard.links, "attributes": tag.attributes}
    if (value["identity"] != reference["identity"] or value["bytes"] != reference["bytes"]
            or standard.links < 1 or standard.delete_pending or standard.directory or tag.attributes & 0x400):
        custody_retain("SOURCE_OBJECT_MISMATCH")
    return value

def custody_acquire(process, values):
    if len(values) != 109 or len(set(values)) != 109 or any(type(value) is not int or not 0 < value < (1 << 64) - 1 for value in values):
        custody_retain("SOURCE_HANDLE_LIST")
    for index, (raw, reference) in enumerate(zip(values, held_rows)):
        target = wintypes.HANDLE()
        custody_charge()
        if not k.DuplicateHandle(int(process), raw, CURRENT, ctypes.byref(target), 0, False, 2) or not target.value:
            custody_retain("DUPLICATE_OUTPUT_" + str(index))
        custody["copies"].append({"index": index, "handle": int(target.value)})
        custody["live_handles"] += 1
        custody["peak_handles"] = max(custody["peak_handles"], custody["live_handles"])
        custody["first"].append({"index": index, "path": reference["path"], **custody_metadata(target, reference)})
    custody["acquired"] = True

def pin_charge(request=0):
    if pin_cost["calls"] + 1 > 100 or pin_cost["read_requests"] + request > 2097152:
        raise RuntimeError("SELF_PIN_LIMIT")
    pin_cost["calls"] += 1
    pin_cost["read_requests"] += request

def pinned_metadata(handle):
    ident, standard, tag = FileIdInfo(), FileStandardInfo(), FileTagInfo()
    for info_class, item in ((18, ident), (1, standard), (9, tag)):
        pin_charge(ctypes.sizeof(item))
        if not k.GetFileInformationByHandleEx(handle, info_class, ctypes.byref(item), ctypes.sizeof(item)):
            raise OSError(ctypes.get_last_error(), "SELF_PIN_METADATA")
    if standard.length < 0 or standard.links != 1 or standard.delete_pending or standard.directory or tag.attributes & 0x400:
        raise RuntimeError("SELF_PIN_SHAPE")
    return {"identity": f"{ident.volume:016x}" + bytes(ident.file_id).hex(), "bytes": standard.length}

def pinned_digest(handle, length):
    digest, remaining = hashlib.sha256(), length
    while remaining:
        request = min(65536, remaining)
        buffer, received = ctypes.create_string_buffer(request), wintypes.DWORD()
        pin_charge(request)
        if not k.ReadFile(handle, buffer, request, ctypes.byref(received), None) or received.value != request:
            raise OSError(ctypes.get_last_error(), "SELF_PIN_READ")
        digest.update(buffer.raw[:received.value])
        remaining -= received.value
    byte, received = ctypes.create_string_buffer(1), wintypes.DWORD()
    pin_charge(1)
    if not k.ReadFile(handle, byte, 1, ctypes.byref(received), None) or received.value != 0:
        raise RuntimeError("SELF_PIN_EOF")
    return digest.hexdigest()
LEAF = 'import json,os,sys\nsys.path.insert(0,sys.argv[1])\nimport g2_platform_abi as abi\ndef call(op,*args):\n    frame=abi.Frame();abi.invoke(frame,op,args);value=frame.snapshot();frame.ack();return value\nhandle=int(sys.argv[2]);flags=bytearray(4);basic=bytearray(56)\nassert call(38,handle,flags)["raw_return"]==1 and int.from_bytes(flags,"little")==1\nassert call(45,handle,basic)["raw_return"]==0\nassert int.from_bytes(basic[4:8],"little")==0x100000\nassert call(4,handle,1,0)["raw_return"]==1\ncurrent=call(11)["raw_return"];pid=call(12,current)["raw_return"]\ntimes=[bytearray(8) for _ in range(4)]\nassert call(13,current,*times)["raw_return"]==1 and int.from_bytes(times[1],"little")==0\ncreated=str(int.from_bytes(times[0],"little"))\nprint(json.dumps({"phase":"LEAF_READY","pid":pid,"created":created,"event_access":1048576}),flush=True)\nwait=call(16,handle,20000)["raw_return"]\nclosed=call(19,handle)["raw_return"]==1\nprint(json.dumps({"phase":"LEAF_DONE","pid":pid,"created":created,"wait":wait,"event_closed":closed}),flush=True)\nos.write(2,b"custody109-leaf-stderr\\n")\nraise SystemExit(0 if wait==0 and closed else 1)\n'

k.CreateEventW.argtypes=[ctypes.c_void_p,wintypes.BOOL,wintypes.BOOL,wintypes.LPCWSTR]
k.CreateEventW.restype=wintypes.HANDLE
k.SetEvent.argtypes=[wintypes.HANDLE];k.SetEvent.restype=wintypes.BOOL
k.TerminateProcess.argtypes=[wintypes.HANDLE,wintypes.UINT];k.TerminateProcess.restype=wintypes.BOOL
k.WaitForSingleObject.argtypes=[wintypes.HANDLE,wintypes.DWORD];k.WaitForSingleObject.restype=wintypes.DWORD
k.GetProcessId.argtypes=[wintypes.HANDLE];k.GetProcessId.restype=wintypes.DWORD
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
    # Windows can return ERROR_GEN_FAILURE for terminal image queries.
    # The original process handle stays owned and open throughout this check.
    assert k.WaitForSingleObject(int(process._handle),0)==0
    assert k.GetProcessId(int(process._handle))==initial["pid"]
    end=snapshot(process)
    assert initial["image"] and initial["exited"]=="0"
    assert end["original_handle_value"]==initial["original_handle_value"]
    assert end["pid"]==initial["pid"] and end["created"]==initial["created"]
    assert int(end["exited"])>int(end["created"])>0
    if "image" in end:
        assert end["image"].casefold()==initial["image"].casefold()
    else:
        assert end.get("image_error")==31
    end["same_original_handle_terminal_confirmed"]=True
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
    handle=k.CreateFileW(str(target),0x40000080,7,None,3,0x00200000,None)
    opened=bool(handle and handle!=ctypes.c_void_p(-1).value)
    error=0 if opened else ctypes.get_last_error()
    value={"path":str(target),"access":1073741952,"disposition":3,"opened":opened,"error":error,"body_writes":0}
    if opened:
        value["same_object"]=custody_metadata(handle,next(r for r in held_rows if r["path"].casefold()==str(target).casefold()))
        checked_close(handle);value["closed"]=True
    assert error==expect_error and opened==(expect_error==0),value
    return value
result={"schema":"r56-v20-custody109-keeper-termination/2","state":"UNKNOWN",
        "formal_native_starts":0,"formal_admission_calls":0,"guard_role_starts":0,
        "guard_G_sent":False,"leaf_creator":"INDEPENDENT_SUPERVISOR",
        "keeper_termination_calls":0,"source_body_reads_by_observer":0,
        "new_job_objects":0,"source_body_writes":0,"historical_v1":"UNKNOWN_PRESERVED_AND_DISPOSED", "control_version":2,"issues":[]}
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
