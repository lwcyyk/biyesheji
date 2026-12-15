import ctypes,hashlib,json,pathlib,sys
from ctypes import wintypes
if sys.stdin.buffer.read(1)!=b"G":raise RuntimeError("HANDSHAKE")
HERE=pathlib.Path(__file__).resolve().parent;GOAL=HERE.parent;CAND=GOAL/"R56_ABI_READONLY_SDK_SECTION_CANDIDATE_V2";sha=lambda b:hashlib.sha256(b).hexdigest();binary=(CAND/"build/g2_platform_abi.cp312-win_amd64.pyd").read_bytes();assert sha(binary)=="880872f9474930d023f0d10a698a0a0c641a625a875f9fe99ce2dc8c093151b9";sys.path.insert(0,str(CAND/"build"));import g2_platform_abi as abi
k=ctypes.WinDLL("kernel32",use_last_error=True);k.CreateFileMappingW.argtypes=[wintypes.HANDLE,ctypes.c_void_p,wintypes.DWORD,wintypes.DWORD,wintypes.DWORD,wintypes.LPCWSTR];k.CreateFileMappingW.restype=wintypes.HANDLE;k.MapViewOfFile.argtypes=[wintypes.HANDLE,wintypes.DWORD,wintypes.DWORD,wintypes.DWORD,ctypes.c_size_t];k.MapViewOfFile.restype=ctypes.c_void_p;k.UnmapViewOfFile.argtypes=[ctypes.c_void_p];k.UnmapViewOfFile.restype=wintypes.BOOL;k.GetCurrentProcess.restype=wintypes.HANDLE;k.DuplicateHandle.argtypes=[wintypes.HANDLE,wintypes.HANDLE,wintypes.HANDLE,ctypes.POINTER(wintypes.HANDLE),wintypes.DWORD,wintypes.BOOL,wintypes.DWORD];k.DuplicateHandle.restype=wintypes.BOOL;k.CloseHandle.argtypes=[wintypes.HANDLE];k.CloseHandle.restype=wintypes.BOOL
size=187148;data=bytes(range(251))*(size//251)+bytes(range(size%251));digest=sha(data);owned=[];closed=[]
def own(name,h):
 assert h;owned.append((name,h));return h
def finish(name,h):
 owned.remove((name,h));ok=bool(k.CloseHandle(h));closed.append({"name":name,"returned":ok});assert ok
def call(handle):
 output=bytearray(size);frame=abi.Frame();abi.invoke(frame,53,(handle,output));saved=frame.snapshot();frame.ack();return saved,output
result={"schema":"r56-abi-readonly-sdk-section-control/1","state":"UNKNOWN","formal_native_starts":0,"credential_reads":0,"prior_unknown_retried":False};cur=k.GetCurrentProcess()
try:
 mapping=own("full_mapping",k.CreateFileMappingW(wintypes.HANDLE(-1),None,4,0,size,None));view=k.MapViewOfFile(mapping,2,0,0,size);assert view;ctypes.memmove(view,data,size);assert k.UnmapViewOfFile(view)
 writable,badbytes=call(mapping);assert writable["stage"]==2 and not writable["raw_return"] and writable["section_reason"]==1 and writable["section_access"]!=4 and not any(badbytes)
 ro=wintypes.HANDLE();assert k.DuplicateHandle(cur,mapping,cur,ctypes.byref(ro),4,False,0);own("readonly",ro.value);finish("full_mapping",mapping)
 good,out=call(ro.value);assert good["stage"]==2 and good["raw_return"]==1 and good["effect"]==0 and good["raw_transferred"]==size and good["section_access"]==4 and good["section_reason"]==0 and good["copy_fault"]==0 and good["view_address"]==0 and good["unmap_returned"]==1 and out==data and sha(out)==digest
 invalid,invalidbytes=call(0);assert invalid["stage"]==2 and not invalid["raw_return"] and invalid["section_reason"]==1 and not any(invalidbytes)
 for length in (size-1,size+1):
  frame=abi.Frame()
  try:abi.invoke(frame,53,(ro.value,bytearray(length)));raise AssertionError("nonexact buffer accepted")
  except ValueError:assert frame.snapshot()["stage"]==0
 finish("readonly",ro.value)
 short=own("short_mapping",k.CreateFileMappingW(wintypes.HANDLE(-1),None,4,0,65536,None));short_ro=wintypes.HANDLE();assert k.DuplicateHandle(cur,short,cur,ctypes.byref(short_ro),4,False,0);own("short_readonly",short_ro.value);finish("short_mapping",short)
 small,smallbytes=call(short_ro.value);assert small["stage"]==2 and not small["raw_return"] and small["section_reason"]==2 and small["view_address"]==0 and not any(smallbytes);finish("short_readonly",short_ro.value)
 result.update(state="PASS_SCOPED_ABI_SECTION",good=good,writable=writable,invalid=invalid,short_section=small,buffer_lengths_rejected=[size-1,size+1],synthetic_sha256=digest,all_handles_closed=True)
except BaseException as ex:result.update(state="UNKNOWN_OR_FAIL",error_type=type(ex).__name__,error=str(ex)[:500])
finally:
 while owned:
  name,h=owned.pop();ok=bool(k.CloseHandle(h));closed.append({"name":name,"returned":ok})
  if not ok:result["state"]="UNKNOWN_CLEANUP"
 result["closes"]=closed;result["limitations"]="ordinary synthetic pagefile sections only; no in-page fault or forced unmap failure, issuer/source binding, mapped I/O charging, full R1-R8 or formal roles"
 with (HERE/"actual.json").open("x",encoding="utf-8",newline="\n") as h:json.dump(result,h,ensure_ascii=True,indent=2);h.write("\n")
print(json.dumps({"state":result["state"],"error":result.get("error")}),flush=True)
