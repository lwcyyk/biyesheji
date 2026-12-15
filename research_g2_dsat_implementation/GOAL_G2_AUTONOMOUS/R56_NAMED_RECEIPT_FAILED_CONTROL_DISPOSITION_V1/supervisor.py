import ctypes,hashlib,json,os,time
from pathlib import Path
from ctypes import wintypes
from types import SimpleNamespace
HERE=Path(__file__).resolve().parent
PLAN=json.loads((HERE/"plan.json").read_bytes())
OLD=HERE.parent/"R56_NAMED_RECEIPT_ISSUER_LIVE_CONTROL_V1"
raw=(OLD/"custody.unknown.json").read_bytes()
assert hashlib.sha256(raw).hexdigest()==PLAN["unknown_sha256"]
unknown=json.loads(raw)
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
k.OpenProcess.argtypes=[wintypes.DWORD,wintypes.BOOL,wintypes.DWORD];k.OpenProcess.restype=wintypes.HANDLE
k.WaitForSingleObject.argtypes=[wintypes.HANDLE,wintypes.DWORD];k.WaitForSingleObject.restype=wintypes.DWORD
k.GetExitCodeProcess.argtypes=[wintypes.HANDLE,ctypes.POINTER(wintypes.DWORD)];k.GetExitCodeProcess.restype=wintypes.BOOL
k.TerminateProcess.argtypes=[wintypes.HANDLE,wintypes.UINT];k.TerminateProcess.restype=wintypes.BOOL
custody={"native_calls":0,"read_requests":0,"live_handles":0,"peak_handles":0,"copies":[],"first":[],"final":[],"closes":[]}
result={"schema":"r56-custody109-failed-control-disposition/1","state":"UNKNOWN","historical_control":"UNKNOWN",
        "historical_raw_streams":"UNKNOWN_UNSEALED_IN_OLD_RETAINER","formal_native_starts":0,"body_writes":0}
with (HERE/"slot").open('xb') as f:f.write(b'ONE_KNOWN_RETAINER_DISPOSITION_NO_RETRY\n');f.flush();os.fsync(f.fileno())
parent=k.OpenProcess(0x1000|0x40|0x100000|1,False,PLAN["pid"])
if not parent:custody_retain("RETAINER_OPEN")
wrapped=SimpleNamespace(_handle=parent,pid=PLAN["pid"])
initial=snapshot(wrapped)
if initial.get("created")!=PLAN["created"] or initial.get("exited")!="0" or initial.get("image","").casefold()!=PLAN["image"].casefold():custody_retain("RETAINER_IDENTITY")
result["retainer_initial"]=initial
assert unknown["guard_state"]["guard_same_original_identity"]
assert unknown["guard_state"]["guard_both_streams_eof"] and unknown["guard_state"]["guard_original_handle_closed"]
assert unknown["guard_state"]["guard_exit"]==1
sealed=(OLD/"guard.stdout.raw").read_bytes()
assert hashlib.sha256(sealed).hexdigest()==PLAN["sealed_guard_stdout_sha256"]
packets=[json.loads(line) for line in sealed.splitlines()]
assert len(packets)==2 and packets[0]["pid"]==0
assert packets[1]["role_process_starts"]==0 and packets[1]["closed"]==109 and packets[1]["sections_closed"]==20
result["known_no_receiver_start"]=True
result["guard_original_terminal_evidence"]=unknown["guard_state"]["guard_terminal"]
result["guard_original_exit"]=1
result["sealed_guard_source_record_sha256"]=PLAN["sealed_guard_stdout_sha256"]
result["historical_raw_streams"]="SEALED; dummy pid-zero ROLE_RESULT does not represent a created child"
for item,ref in zip(unknown["custody"]["copies"],unknown["custody"]["first"]):
    copied=wintypes.HANDLE();custody_charge()
    if not k.DuplicateHandle(parent,item["handle"],k.GetCurrentProcess(),ctypes.byref(copied),0,False,2) or not copied.value:custody_retain("SOURCE_COPY")
    custody["copies"].append({"index":item["index"],"handle":copied.value});custody["live_handles"]+=1
    custody["first"].append({"index":item["index"],**custody_metadata(copied,ref)})
if custody["live_handles"]!=109:custody_retain("SOURCE_COUNT")
result["pre_disposition_record"]=save_raw('before_retainer_disposition.json',(json.dumps({"result":result,"custody":custody},indent=2)+'\n').encode())
if not k.TerminateProcess(parent,0xCC02D150):custody_retain("RETAINER_STOP")
if k.WaitForSingleObject(parent,10000)!=0:custody_retain("RETAINER_STOP_UNKNOWN")
result["retainer_terminal"]=snapshot(wrapped)
if result["retainer_terminal"].get("created")!=PLAN["created"] or int(result["retainer_terminal"].get("exited","0"))<=int(PLAN["created"]):custody_retain("RETAINER_TERMINAL")
for item,ref in zip(custody["copies"],unknown["custody"]["first"]):
    value=custody_metadata(item["handle"],ref)
    if value!={key:ref[key] for key in ("identity","bytes","links","attributes")}:custody_retain("SOURCE_FINAL")
    custody["final"].append({"index":item["index"],**value})
result["before_release_record"]=save_raw('before_source_release.json',(json.dumps({"result":result,"custody":custody},indent=2)+'\n').encode())
while custody["copies"]:
    item=custody["copies"][-1];custody_charge(cleanup=True)
    if not k.CloseHandle(item["handle"]):custody_retain("SOURCE_CLOSE")
    custody["closes"].append({"index":item["index"],"returned":True});custody["copies"].pop();custody["live_handles"]-=1
if not k.CloseHandle(parent):custody_retain("RETAINER_ANCHOR_CLOSE")
result.update(state="PASS_SCOPED_DISPOSITION_HISTORICAL_CONTROL_UNKNOWN",custody=custody,retainer_stop_calls=1,
              keeper_stop_calls=0,leaf_stop_calls=0,historical_retry=False)
save_raw('actual.json',(json.dumps(result,indent=2)+'\n').encode())
