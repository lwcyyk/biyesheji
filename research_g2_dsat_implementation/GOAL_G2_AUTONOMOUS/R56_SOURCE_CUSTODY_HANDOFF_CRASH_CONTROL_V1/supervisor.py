"""One planned source-keeper termination after native handle handoff."""
import ctypes
import datetime
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from ctypes import wintypes as w

HERE=Path(__file__).resolve().parent
GUARDIAN=HERE/"guardian.py"
SAMPLE=HERE/"sample.raw"
for name in ("launch.slot","actual.json","sample.raw","guardian.stdout.raw","guardian.stderr.raw","leaf.stdout.raw","leaf.stderr.raw"):
    assert not (HERE/name).exists()
kernel=ctypes.WinDLL("kernel32",use_last_error=True)
kernel.CreateEventW.argtypes=[ctypes.c_void_p,w.BOOL,w.BOOL,w.LPCWSTR];kernel.CreateEventW.restype=w.HANDLE
kernel.SetEvent.argtypes=[w.HANDLE];kernel.SetEvent.restype=w.BOOL
kernel.CloseHandle.argtypes=[w.HANDLE];kernel.CloseHandle.restype=w.BOOL
kernel.GetCurrentProcess.restype=w.HANDLE
kernel.DuplicateHandle.argtypes=[w.HANDLE,w.HANDLE,w.HANDLE,ctypes.POINTER(w.HANDLE),w.DWORD,w.BOOL,w.DWORD];kernel.DuplicateHandle.restype=w.BOOL
kernel.GetProcessId.argtypes=[w.HANDLE];kernel.GetProcessId.restype=w.DWORD
kernel.GetProcessTimes.argtypes=[w.HANDLE]+[ctypes.POINTER(w.FILETIME)]*4;kernel.GetProcessTimes.restype=w.BOOL
kernel.GetExitCodeProcess.argtypes=[w.HANDLE,ctypes.POINTER(w.DWORD)];kernel.GetExitCodeProcess.restype=w.BOOL
kernel.WaitForSingleObject.argtypes=[w.HANDLE,w.DWORD];kernel.WaitForSingleObject.restype=w.DWORD
kernel.TerminateProcess.argtypes=[w.HANDLE,w.UINT];kernel.TerminateProcess.restype=w.BOOL
kernel.CreateFileW.argtypes=[w.LPCWSTR,w.DWORD,w.DWORD,ctypes.c_void_p,w.DWORD,w.DWORD,w.HANDLE];kernel.CreateFileW.restype=w.HANDLE
kernel.GetFileInformationByHandleEx.argtypes=[w.HANDLE,ctypes.c_int,ctypes.c_void_p,w.DWORD];kernel.GetFileInformationByHandleEx.restype=w.BOOL
kernel.GetFileSizeEx.argtypes=[w.HANDLE,ctypes.POINTER(ctypes.c_int64)];kernel.GetFileSizeEx.restype=w.BOOL
kernel.SetFilePointerEx.argtypes=[w.HANDLE,ctypes.c_int64,ctypes.c_void_p,w.DWORD];kernel.SetFilePointerEx.restype=w.BOOL
kernel.ReadFile.argtypes=[w.HANDLE,ctypes.c_void_p,w.DWORD,ctypes.POINTER(w.DWORD),ctypes.c_void_p];kernel.ReadFile.restype=w.BOOL


class FileIdInfo(ctypes.Structure):
    _fields_=[("volume",ctypes.c_uint64),("file_id",ctypes.c_ubyte*16)]


def retain(reason):
    print("UNKNOWN_CUSTODY_RETAINED:"+reason,flush=True)
    while True:time.sleep(30)


def close(handle):
    if not kernel.CloseHandle(handle):retain("CLOSE")


def identity(handle):
    info,size=FileIdInfo(),ctypes.c_int64()
    if not kernel.GetFileInformationByHandleEx(handle,18,ctypes.byref(info),ctypes.sizeof(info)):
        raise OSError(ctypes.get_last_error(),"FILE_ID")
    if not kernel.GetFileSizeEx(handle,ctypes.byref(size)):raise OSError(ctypes.get_last_error(),"FILE_SIZE")
    return {"identity":f"{info.volume:016x}"+bytes(info.file_id).hex(),"bytes":size.value}


def snapshot(handle):
    values=[w.FILETIME() for _ in range(4)]
    if not kernel.GetProcessTimes(handle,*map(ctypes.byref,values)):
        raise OSError(ctypes.get_last_error(),"PROCESS_TIMES")
    number=lambda x:str((x.dwHighDateTime<<32)|x.dwLowDateTime)
    return {"pid":kernel.GetProcessId(handle),"created":number(values[0]),"exited":number(values[1])}


def save(name,data):
    with (HERE/name).open("xb") as stream:
        stream.write(data);stream.flush();os.fsync(stream.fileno())
    return {"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest()}


def drain(handle):
    data=bytearray();reads=[];eof=False
    for _ in range(3):
        buffer,got=ctypes.create_string_buffer(4096),w.DWORD()
        ctypes.set_last_error(0)
        ok=bool(kernel.ReadFile(handle,buffer,4096,ctypes.byref(got),None))
        error=0 if ok else ctypes.get_last_error()
        reads.append({"request":4096,"returned":ok,"bytes":got.value,"error":error})
        if not ok:
            if error==109:eof=True;break
            raise OSError(error,"LEAF_STREAM")
        if got.value==0:eof=True;break
        data.extend(buffer.raw[:got.value])
        if len(data)>4096:raise RuntimeError("LEAF_STREAM_CAP")
    return bytes(data),reads,eof


def write_access():
    ctypes.set_last_error(0)
    handle=kernel.CreateFileW(str(SAMPLE),0x40000000,1,None,3,0x00200000,None)
    opened=bool(handle and handle!=ctypes.c_void_p(-1).value)
    error=0 if opened else ctypes.get_last_error()
    if opened:close(handle)
    return {"opened":opened,"error":error,"bytes_written":0}


with (HERE/"launch.slot").open("xb") as stream:
    stream.write(b"ONE_SOURCE_AND_CHILD_HANDLE_HANDOFF_KEEPER_TERMINATION_CONTROL\n");stream.flush();os.fsync(stream.fileno())
result={"schema":"r56-source-custody-handoff-crash-control/1","at":datetime.datetime.now().astimezone().isoformat(),
        "state":"UNKNOWN","guardian_source_sha256":hashlib.sha256(GUARDIAN.read_bytes()).hexdigest(),
        "formal_native_starts":0,"prior_unknown_retried":False,"closes":[]}
guardian=None;copies={};event=None;creation_pending=False
try:
    event_name="Local\\G2R56Custody-"+str(os.getpid())+"-"+os.urandom(16).hex()
    ctypes.set_last_error(0)
    event=kernel.CreateEventW(None,True,False,event_name)
    if not event or ctypes.get_last_error()==183:raise RuntimeError("UNIQUE_EVENT_REQUIRED")
    creation_pending=True
    guardian=subprocess.Popen([sys.executable,"-I","-S","-B",str(GUARDIAN),event_name],
                              stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                              close_fds=True,creationflags=subprocess.CREATE_NO_WINDOW)
    creation_pending=False;result["guardian_initial"]=snapshot(guardian._handle)
    first=guardian.stdout.readline(8193)
    if len(first)>8192:raise RuntimeError("HANDOFF_RECORD_CAP")
    offer=json.loads(first)
    if offer.get("phase")!="TRANSFER_READY" or offer["keeper_pid"]!=guardian.pid:
        raise RuntimeError("HANDOFF_RECORD_UNCONFIRMED")
    result["offer"]=offer
    for name,key in (("source","source_handle"),("leaf_process","leaf_process_handle"),
                     ("leaf_stdout","leaf_stdout_handle"),("leaf_stderr","leaf_stderr_handle")):
        slot=w.HANDLE()
        if not kernel.DuplicateHandle(guardian._handle,w.HANDLE(int(offer[key])),kernel.GetCurrentProcess(),
                                      ctypes.byref(slot),0,False,2) or not slot.value:
            retain("DUPLICATE_"+name)
        copies[name]=slot.value
    source_first=identity(copies["source"]);leaf_first=snapshot(copies["leaf_process"])
    if source_first!={"identity":offer["source_identity"],"bytes":7}:
        raise RuntimeError("SOURCE_HANDOFF_IDENTITY")
    if leaf_first["pid"]!=offer["leaf_pid"] or leaf_first["created"]!=offer["leaf_created"] or leaf_first["exited"]!="0":
        raise RuntimeError("LEAF_HANDOFF_IDENTITY")
    result["source_duplicate_initial"]=source_first;result["leaf_duplicate_initial"]=leaf_first
    guardian.stdin.write(b"A\n");guardian.stdin.flush()
    second=guardian.stdout.readline(8193)
    ack=json.loads(second)
    if ack!={"phase":"READERS_CLOSED","keeper_pid":guardian.pid,"source_still_held":True}:
        raise RuntimeError("READERS_CLOSE_UNCONFIRMED")
    result["guardian_original_leaf_readers_closed"]=True
    stop_code=0xCC02CAFE
    if not kernel.TerminateProcess(guardian._handle,stop_code):retain("GUARDIAN_TERMINATION")
    result["planned_guardian_termination_requests"]=1
    if kernel.WaitForSingleObject(guardian._handle,5000)!=0:retain("GUARDIAN_TERMINAL")
    tail,guardian_err=guardian.communicate()
    result["guardian_terminal"]=snapshot(guardian._handle);result["guardian_exit"]=guardian.returncode
    result["guardian.stdout.raw"]=save("guardian.stdout.raw",first+second+tail)
    result["guardian.stderr.raw"]=save("guardian.stderr.raw",guardian_err)
    result["guardian_both_eof"]=True
    if result["guardian_initial"]["created"]!=result["guardian_terminal"]["created"] or (guardian.returncode & 0xffffffff)!=stop_code:
        raise RuntimeError("GUARDIAN_ORIGINAL_IDENTITY")
    guardian._handle.Close();result["guardian_original_process_handle_closed"]=True;guardian=None
    result["leaf_live_after_guardian_exit"]=kernel.WaitForSingleObject(copies["leaf_process"],0)==258
    if not result["leaf_live_after_guardian_exit"]:raise RuntimeError("LEAF_NOT_LIVE_AFTER_KEEPER")
    result["write_access_while_observer_holds_source"]=write_access()
    if result["write_access_while_observer_holds_source"]!={"opened":False,"error":32,"bytes_written":0}:
        raise RuntimeError("SOURCE_LOCK_NOT_RETAINED")
    if not kernel.SetEvent(event):retain("LEAF_RELEASE_EVENT")
    if kernel.WaitForSingleObject(copies["leaf_process"],5000)!=0:retain("LEAF_TERMINAL")
    leaf_last=snapshot(copies["leaf_process"]);exit_code=w.DWORD()
    if not kernel.GetExitCodeProcess(copies["leaf_process"],ctypes.byref(exit_code)):retain("LEAF_EXIT")
    result["leaf_duplicate_terminal"]=leaf_last;result["leaf_exit"]=exit_code.value
    out,out_reads,out_eof=drain(copies["leaf_stdout"]);err,err_reads,err_eof=drain(copies["leaf_stderr"])
    result["leaf.stdout.raw"]=save("leaf.stdout.raw",out);result["leaf.stderr.raw"]=save("leaf.stderr.raw",err)
    result["leaf_stdout_reads"]=out_reads;result["leaf_stderr_reads"]=err_reads
    result["leaf_stdout_eof"]=out_eof;result["leaf_stderr_eof"]=err_eof
    messages=[json.loads(line) for line in out.splitlines()]
    if (leaf_last["created"]!=leaf_first["created"] or leaf_last["pid"]!=leaf_first["pid"] or leaf_last["exited"]=="0"
            or exit_code.value!=0 or not out_eof or not err_eof or err!=b"leaf-stderr\n"
            or len(messages)!=2 or messages[0]["phase"]!="LEAF_READY" or messages[1]["phase"]!="LEAF_DONE"
            or any(item["pid"]!=leaf_first["pid"] for item in messages)
            or messages[1]["wait"]!=0 or not messages[1]["event_closed"]):
        raise RuntimeError("LEAF_COMPLETE_EVIDENCE")
    result["source_duplicate_final"]=identity(copies["source"])
    if result["source_duplicate_final"]!=source_first:raise RuntimeError("SOURCE_FINAL_IDENTITY")
    if not kernel.SetFilePointerEx(copies["source"],0,None,0):raise OSError(ctypes.get_last_error(),"SOURCE_REWIND")
    buffer,got=ctypes.create_string_buffer(8),w.DWORD()
    if not kernel.ReadFile(copies["source"],buffer,8,ctypes.byref(got),None) or got.value!=7:
        raise RuntimeError("SOURCE_FINAL_CONTENT")
    source_raw=buffer.raw[:got.value]
    if hashlib.sha256(source_raw).hexdigest()!=offer["source_sha256"]:raise RuntimeError("SOURCE_HASH")
    eof_buffer,eof_got=ctypes.create_string_buffer(1),w.DWORD()
    if not kernel.ReadFile(copies["source"],eof_buffer,1,ctypes.byref(eof_got),None) or eof_got.value!=0:
        raise RuntimeError("SOURCE_EOF")
    result["source_final_eof"]=True
    result["source_final_sha256"]=hashlib.sha256(source_raw).hexdigest()
    for name in ("leaf_stdout","leaf_stderr","leaf_process","source"):
        handle=copies.pop(name);close(handle);result["closes"].append({"kind":name,"returned":True})
    close(event);event=None;result["closes"].append({"kind":"release_event","returned":True})
    result["write_access_after_observer_release"]=write_access()
    if result["write_access_after_observer_release"]!={"opened":True,"error":0,"bytes_written":0}:
        raise RuntimeError("SOURCE_RELEASE_NOT_OBSERVED")
    result["state"]="PASS_SCOPED_CUSTODY_HANDOFF_CRASH_CONTROL"
except BaseException as error:
    result.update(state="UNKNOWN_OR_FAIL",error_type=type(error).__name__,error=str(error)[:512])
    with (HERE/"unknown.actual.json").open("x",encoding="utf-8") as stream:
        json.dump(result,stream,indent=2,ensure_ascii=True);stream.flush();os.fsync(stream.fileno())
    retain("CONTROL_FAILURE")
with (HERE/"actual.json").open("x",encoding="utf-8",newline="\n") as stream:
    json.dump(result,stream,indent=2,ensure_ascii=True);stream.write("\n");stream.flush();os.fsync(stream.fileno())
print(json.dumps({"state":result["state"],"keeper_exit":result["guardian_exit"],"leaf_exit":result["leaf_exit"]}))
