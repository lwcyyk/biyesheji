"""Single nonformal inherited-pipe peer-ID control using the candidate ABI."""
import ctypes
import datetime
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time
from ctypes import wintypes as w

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ABI = ROOT / "R56_ABI_PIPE_PEER_ID_CANDIDATE_V1" / "build" / "g2_platform_abi.cp312-win_amd64.pyd"
PYTHON = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V2\python.exe")
assert hashlib.sha256(ABI.read_bytes()).hexdigest() == "b8c121c53019212a930ab6cd27a16ebc50e51b8223bf296613f7025b54ce348f"
assert hashlib.sha256(PYTHON.read_bytes()).hexdigest() == "50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869"
for name in ("launch.slot", "actual.json", "stdout.raw", "stderr.raw"):
    assert not (HERE / name).exists()

CHILD = r'''import _sha2,json,sys
from pathlib import Path
if sys.stdin.buffer.read(1)!=b"G": raise RuntimeError("NO_RELEASE")
abi_file=Path(sys.argv[1]);parent_pid=int(sys.argv[2]);parent_created=sys.argv[3]
assert _sha2.sha256(abi_file.read_bytes()).hexdigest()=="b8c121c53019212a930ab6cd27a16ebc50e51b8223bf296613f7025b54ce348f"
sys.path.insert(0,str(abi_file.parent));import g2_platform_abi as abi
assert len(abi.API_NAMES)==55 and abi.API_NAMES[53:]==("GetNamedPipeServerProcessId","GetNamedPipeClientProcessId")
events=[];rows=[];handles=[int(x) for x in sys.argv[4:]];retained=[]
def call(op,*args):
    frame=abi.Frame();retained.append(frame)
    abi.invoke(frame,op,args);saved=frame.snapshot();events.append(saved)
    frame.ack();retained.remove(frame);return saved
try:
    for label,h in zip(("anonymous","named_client"),handles):
        flags=bytearray(4);assert call(38,h,flags)["raw_return"]==1 and int.from_bytes(flags,"little")&1
        assert call(4,h,1,0)["raw_return"]==1
        item={"kind":label,"observations":[]}
        for op in (53,54):
            value=bytearray(4);saved=call(op,h,value)
            item["observations"].append({"opcode":op,"returned":saved["raw_return"],"last_error":saved["last_error"],"pid":int.from_bytes(value,"little")})
        rows.append(item)
    invalid=[]
    for op in (53,54):
        value=bytearray(4);saved=call(op,0,value)
        assert saved["raw_return"]==0 and saved["last_error"]==6
        invalid.append(saved)
    rejected=[]
    for op in (53,54):
        for length in (3,8):
            frame=abi.Frame()
            try:abi.invoke(frame,op,(handles[0],bytearray(length)))
            except ValueError:
                assert frame.snapshot()["stage"]==0;rejected.append({"opcode":op,"length":length,"stage":0})
            else:raise AssertionError("BUFFER_ACCEPTED")
    parent=call(20,0x101000,False,parent_pid)
    assert parent["raw_return"] and parent["effect"]==2
    parent_handle=parent["raw_return"]
    try:
        values=[bytearray(8) for _ in range(4)];assert call(13,parent_handle,*values)["raw_return"]==1
        actual_created=str(int.from_bytes(values[0],"little"));actual_exited=int.from_bytes(values[1],"little")
        assert actual_created==parent_created and actual_exited==0
    finally:assert call(19,parent_handle)["raw_return"]==1
    for item in rows:
        for observation in item["observations"]:
            assert observation["returned"]==1 and observation["pid"]==parent_pid
    for saved in invalid:assert saved["last_error"]==6
    result={"schema":"r56-pipe-peer-abi-child/1","state":"PASS_SCOPED_CONTROL","rows":rows,
            "invalid_handles":invalid,"rejected_buffers":rejected,"parent_created":actual_created,
            "events":events,"formal_native_starts":0,"formal_authority":False,
            "scope":"controlled creator PID metadata, not proof of a writer or generic anonymous-pipe contract"}
finally:
    closes=[]
    for h in handles:
        saved=call(19,h);closes.append(saved["raw_return"]==1)
    assert all(closes)
    assert not retained
result["pipe_handles_closed"]=closes
print(json.dumps(result,separators=(",",":"),ensure_ascii=True),flush=True)
'''

kernel = ctypes.WinDLL("kernel32", use_last_error=True)
kernel.CreatePipe.argtypes = [ctypes.POINTER(w.HANDLE), ctypes.POINTER(w.HANDLE), ctypes.c_void_p, w.DWORD]
kernel.CreatePipe.restype = w.BOOL
kernel.CreateNamedPipeW.argtypes = [w.LPCWSTR,w.DWORD,w.DWORD,w.DWORD,w.DWORD,w.DWORD,w.DWORD,ctypes.c_void_p]
kernel.CreateNamedPipeW.restype = w.HANDLE
kernel.CreateFileW.argtypes = [w.LPCWSTR,w.DWORD,w.DWORD,ctypes.c_void_p,w.DWORD,w.DWORD,w.HANDLE]
kernel.CreateFileW.restype = w.HANDLE
kernel.ConnectNamedPipe.argtypes = [w.HANDLE,ctypes.c_void_p]
kernel.ConnectNamedPipe.restype = w.BOOL
kernel.DuplicateHandle.argtypes = [w.HANDLE,w.HANDLE,w.HANDLE,ctypes.POINTER(w.HANDLE),w.DWORD,w.BOOL,w.DWORD]
kernel.DuplicateHandle.restype = w.BOOL
kernel.GetCurrentProcess.restype = w.HANDLE
kernel.CloseHandle.argtypes = [w.HANDLE]
kernel.CloseHandle.restype = w.BOOL
kernel.GetProcessTimes.argtypes = [w.HANDLE]+[ctypes.POINTER(w.FILETIME)]*4
kernel.GetProcessTimes.restype = w.BOOL


def retain(reason):
    print("UNKNOWN_RETAINED:"+reason,flush=True)
    while True:time.sleep(30)


def close(handle):
    if not kernel.CloseHandle(handle):retain("CLOSE")


def snapshot(handle):
    values=[w.FILETIME() for _ in range(4)]
    if not kernel.GetProcessTimes(handle,*map(ctypes.byref,values)):
        raise OSError(ctypes.get_last_error(),"PROCESS_TIMES")
    number=lambda x:str((x.dwHighDateTime<<32)|x.dwLowDateTime)
    return {"created":number(values[0]),"exited":number(values[1])}


with (HERE/"launch.slot").open("xb") as stream:
    stream.write(b"ONE_ABI_NAMED_AND_ANONYMOUS_INHERITED_PIPE_CONTROL\n");stream.flush();os.fsync(stream.fileno())
result={"schema":"r56-pipe-peer-abi-supervision/1","at":datetime.datetime.now().astimezone().isoformat(),
        "state":"UNKNOWN","formal_native_starts":0,"payload_writes_to_test_pipes":0,"closes":[]}
owned=[];duplicates=[];process=None;creation_pending=False
try:
    reader,writer=w.HANDLE(),w.HANDLE()
    if not kernel.CreatePipe(ctypes.byref(reader),ctypes.byref(writer),None,8192):retain("CREATE_PIPE_OUTPUTS")
    owned.extend([("anonymous_reader",reader.value),("anonymous_writer",writer.value)])
    name=r"\\.\pipe\G2-R56-PeerId-"+str(os.getpid())+"-"+os.urandom(16).hex()
    server=kernel.CreateNamedPipeW(name,0x80002,8,1,4096,4096,0,None)
    if not server or server==ctypes.c_void_p(-1).value:raise OSError(ctypes.get_last_error(),"NAMED_SERVER")
    owned.append(("named_server",server))
    client=kernel.CreateFileW(name,0x80000080,0,None,3,0,None)
    if not client or client==ctypes.c_void_p(-1).value:raise OSError(ctypes.get_last_error(),"NAMED_CLIENT")
    owned.append(("named_client",client));ctypes.set_last_error(0)
    connected=bool(kernel.ConnectNamedPipe(server,None));connect_error=0 if connected else ctypes.get_last_error()
    if not connected and connect_error!=535:raise OSError(connect_error,"CONNECT")
    result["named_connect"]={"returned":connected,"error":connect_error,"first_instance":True,"reject_remote":True}
    for h in (reader.value,client):
        slot=w.HANDLE()
        if not kernel.DuplicateHandle(kernel.GetCurrentProcess(),h,kernel.GetCurrentProcess(),ctypes.byref(slot),0,True,2) or not slot.value:
            retain("DUPLICATE_OUTPUT")
        duplicates.append(slot.value)
    parent=snapshot(kernel.GetCurrentProcess());result["creator_pid"]=os.getpid();result["creator_times"]=parent
    startup=subprocess.STARTUPINFO();startup.lpAttributeList={"handle_list":duplicates}
    creation_pending=True
    process=subprocess.Popen([str(PYTHON),"-I","-S","-B","-X","utf8","-c",CHILD,str(ABI),str(os.getpid()),parent["created"]]+[str(h) for h in duplicates],
                             stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,close_fds=True,
                             startupinfo=startup,creationflags=subprocess.CREATE_NO_WINDOW)
    creation_pending=False;result["pid"]=process.pid;result["initial"]=snapshot(process._handle)
    while duplicates:
        h=duplicates.pop();close(h);result["closes"].append({"kind":"parent_inherited_duplicate","returned":True})
    for kind,h in list(owned):
        if kind in ("anonymous_writer","named_server"):
            owned.remove((kind,h));close(h);result["closes"].append({"kind":kind,"returned":True})
    result["writers_closed_before_child_release"]=True
    try:stdout,stderr=process.communicate(b"G",timeout=20)
    except subprocess.TimeoutExpired:
        result["timeout_observed"]=True;print("UNKNOWN_CHILD_RETAINED",flush=True);stdout,stderr=process.communicate()
    result["terminal"]=snapshot(process._handle);result["exit"]=process.returncode;result["both_eof_via_communicate"]=True
    for filename,data in (("stdout.raw",stdout),("stderr.raw",stderr)):
        with (HERE/filename).open("xb") as stream:stream.write(data);stream.flush();os.fsync(stream.fileno())
        result[filename]={"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest()}
    child=json.loads(stdout);result["child"]=child
    same=result["initial"]["created"]==result["terminal"]["created"] and result["initial"]["exited"]=="0" and result["terminal"]["exited"]!="0"
    result["same_original_child"]=same
    if not result.get("timeout_observed") and same and process.returncode==0 and not stderr and child["state"]=="PASS_SCOPED_CONTROL":result["state"]="PASS_SCOPED_CONTROL"
    else:result["state"]="UNKNOWN_OR_FAIL"
    process._handle.Close();result["original_child_handle_closed"]=True;process=None
except BaseException as error:
    result.update(state="UNKNOWN_OR_FAIL",error_type=type(error).__name__,error=str(error)[:512])
    if creation_pending:retain("CREATION")
    if process is not None:
        if process.stdin is not None:process.stdin.close();process.stdin=None
        process.communicate();result["terminal"]=snapshot(process._handle);process._handle.Close();result["original_child_handle_closed"]=True
finally:
    while duplicates:close(duplicates.pop())
    while owned:
        kind,h=owned.pop();close(h);result["closes"].append({"kind":kind,"returned":True})
    with (HERE/"actual.json").open("x",encoding="utf-8",newline="\n") as stream:
        json.dump(result,stream,indent=2,ensure_ascii=True);stream.write("\n");stream.flush();os.fsync(stream.fileno())
print(json.dumps({"state":result["state"],"pid":result.get("pid"),"exit":result.get("exit")}))
