"""Synthetic source keeper; its planned termination is controlled by supervisor."""
import ctypes
import hashlib
import json
import msvcrt
import os
from pathlib import Path
import subprocess
import sys
import time
from ctypes import wintypes as w

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "sample.raw"
EVENT = sys.argv[1]
assert EVENT.startswith("Local\\G2R56Custody-") and len(sys.argv) == 2
kernel = ctypes.WinDLL("kernel32", use_last_error=True)
kernel.CreateFileW.argtypes = [w.LPCWSTR,w.DWORD,w.DWORD,ctypes.c_void_p,w.DWORD,w.DWORD,w.HANDLE]
kernel.CreateFileW.restype = w.HANDLE
kernel.WriteFile.argtypes = [w.HANDLE,ctypes.c_void_p,w.DWORD,ctypes.POINTER(w.DWORD),ctypes.c_void_p]
kernel.WriteFile.restype = w.BOOL
kernel.FlushFileBuffers.argtypes = [w.HANDLE]
kernel.FlushFileBuffers.restype = w.BOOL
kernel.CloseHandle.argtypes = [w.HANDLE]
kernel.CloseHandle.restype = w.BOOL
kernel.GetFileInformationByHandleEx.argtypes = [w.HANDLE,ctypes.c_int,ctypes.c_void_p,w.DWORD]
kernel.GetFileInformationByHandleEx.restype = w.BOOL
kernel.GetProcessTimes.argtypes = [w.HANDLE]+[ctypes.POINTER(w.FILETIME)]*4
kernel.GetProcessTimes.restype = w.BOOL


class FileIdInfo(ctypes.Structure):
    _fields_=[("volume",ctypes.c_uint64),("file_id",ctypes.c_ubyte*16)]


def source_id(handle):
    item=FileIdInfo()
    if not kernel.GetFileInformationByHandleEx(handle,18,ctypes.byref(item),ctypes.sizeof(item)):
        raise OSError(ctypes.get_last_error(),"SOURCE_ID")
    return f"{item.volume:016x}"+bytes(item.file_id).hex()


def process_times(handle):
    items=[w.FILETIME() for _ in range(4)]
    if not kernel.GetProcessTimes(handle,*map(ctypes.byref,items)):
        raise OSError(ctypes.get_last_error(),"PROCESS_TIMES")
    value=lambda x:str((x.dwHighDateTime<<32)|x.dwLowDateTime)
    return {"created":value(items[0]),"exited":value(items[1])}


LEAF=r'''import ctypes,json,os,sys
from ctypes import wintypes as w
k=ctypes.WinDLL("kernel32",use_last_error=True)
k.OpenEventW.argtypes=[w.DWORD,w.BOOL,w.LPCWSTR];k.OpenEventW.restype=w.HANDLE
k.WaitForSingleObject.argtypes=[w.HANDLE,w.DWORD];k.WaitForSingleObject.restype=w.DWORD
k.CloseHandle.argtypes=[w.HANDLE];k.CloseHandle.restype=w.BOOL
h=k.OpenEventW(0x100000,False,sys.argv[1])
if not h:raise OSError(ctypes.get_last_error(),"LEAF_EVENT")
print(json.dumps({"phase":"LEAF_READY","pid":os.getpid()}),flush=True)
wait=k.WaitForSingleObject(h,15000)
closed=bool(k.CloseHandle(h))
print(json.dumps({"phase":"LEAF_DONE","pid":os.getpid(),"wait":wait,"event_closed":closed}),flush=True)
os.write(2,b"leaf-stderr\n")
raise SystemExit(0 if wait==0 and closed else 1)
'''

keeper=None
child=None
try:
    writer=kernel.CreateFileW(str(SOURCE),0x40000000,1,None,1,0x00200000,None)
    if not writer or writer==ctypes.c_void_p(-1).value:
        raise OSError(ctypes.get_last_error(),"CREATE_NEW_SAMPLE")
    data=b'{"z":0}'
    buffer=ctypes.create_string_buffer(data);written=w.DWORD()
    if not kernel.WriteFile(writer,buffer,len(data),ctypes.byref(written),None) or written.value!=len(data):
        raise OSError(ctypes.get_last_error(),"SAMPLE_WRITE")
    if not kernel.FlushFileBuffers(writer):raise OSError(ctypes.get_last_error(),"SAMPLE_FLUSH")
    if not kernel.CloseHandle(writer):raise OSError(ctypes.get_last_error(),"SAMPLE_WRITER_CLOSE_UNKNOWN")
    keeper=kernel.CreateFileW(str(SOURCE),0x80020080,1,None,3,0x00200000,None)
    if not keeper or keeper==ctypes.c_void_p(-1).value:raise OSError(ctypes.get_last_error(),"KEEPER_OPEN")
    identity=source_id(keeper)
    child=subprocess.Popen([sys.executable,"-I","-S","-B","-c",LEAF,EVENT],stdin=subprocess.DEVNULL,
                           stdout=subprocess.PIPE,stderr=subprocess.PIPE,close_fds=True,
                           creationflags=subprocess.CREATE_NO_WINDOW)
    initial=process_times(child._handle)
    print(json.dumps({"phase":"TRANSFER_READY","keeper_pid":os.getpid(),"source_handle":str(int(keeper)),
                      "source_identity":identity,"source_bytes":7,"source_sha256":hashlib.sha256(data).hexdigest(),
                      "leaf_pid":child.pid,"leaf_created":initial["created"],"leaf_process_handle":str(int(child._handle)),
                      "leaf_stdout_handle":str(msvcrt.get_osfhandle(child.stdout.fileno())),
                      "leaf_stderr_handle":str(msvcrt.get_osfhandle(child.stderr.fileno()))}),flush=True)
    if sys.stdin.buffer.readline(16)!=b"A\n":raise RuntimeError("NO_HANDOFF_ACK")
    child.stdout.close();child.stderr.close()
    print(json.dumps({"phase":"READERS_CLOSED","keeper_pid":os.getpid(),"source_still_held":True}),flush=True)
    while True:time.sleep(30)
except BaseException as error:
    print(json.dumps({"phase":"UNKNOWN_RETAINED","type":type(error).__name__,"message":str(error)[:512]}),flush=True)
    while True:time.sleep(30)
