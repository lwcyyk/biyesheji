import ctypes,hashlib,json,pathlib,sys
from ctypes import wintypes
if sys.stdin.buffer.read(1)!=b"G":raise RuntimeError("HANDSHAKE")
HERE=pathlib.Path(__file__).resolve().parent;CAND=HERE.parent/"R56_ABI_READONLY_SDK_SECTION_INJECTED_V1/build";binary=(CAND/"g2_platform_abi.cp312-win_amd64.pyd").read_bytes();assert hashlib.sha256(binary).hexdigest()=="4f2089f7b30fbcb1c4eb3c185a45c5b6fb931afcae08cf816901db2851e2ccc5";sys.path.insert(0,str(CAND));import g2_platform_abi as abi
k=ctypes.WinDLL("kernel32",use_last_error=True);k.CreateFileMappingW.argtypes=[wintypes.HANDLE,ctypes.c_void_p,wintypes.DWORD,wintypes.DWORD,wintypes.DWORD,wintypes.LPCWSTR];k.CreateFileMappingW.restype=wintypes.HANDLE;k.GetCurrentProcess.restype=wintypes.HANDLE;k.DuplicateHandle.argtypes=[wintypes.HANDLE,wintypes.HANDLE,wintypes.HANDLE,ctypes.POINTER(wintypes.HANDLE),wintypes.DWORD,wintypes.BOOL,wintypes.DWORD];k.DuplicateHandle.restype=wintypes.BOOL;k.CloseHandle.argtypes=[wintypes.HANDLE];k.CloseHandle.restype=wintypes.BOOL
owned=[];closes=[];result={"schema":"r56-abi-readonly-sdk-section-injected-control/1","state":"UNKNOWN","formal_native_starts":0,"test_only":True,"credential_reads":0}
def own(name,h):
 assert h;owned.append((name,h));return h
def finish(name,h):
 owned.remove((name,h));ok=bool(k.CloseHandle(h));closes.append({"name":name,"returned":ok});assert ok
try:
 mapping=own("writer_section",k.CreateFileMappingW(wintypes.HANDLE(-1),None,4,0,187148,None));ro=wintypes.HANDLE();cur=k.GetCurrentProcess();assert k.DuplicateHandle(cur,mapping,cur,ctypes.byref(ro),4,False,0);own("readonly_section",ro.value);finish("writer_section",mapping)
 output=bytearray(187148);frame=abi.Frame();abi.invoke(frame,53,(ro.value,output));saved=frame.snapshot();result["injected_return"]=saved
 assert saved["stage"]==2 and saved["raw_return"]==0 and saved["effect"]==4 and saved["section_reason"]==4 and saved["copy_fault"]==0xc0000006 and saved["unmap_returned"]==0 and saved["unmap_error"]==5 and saved["view_address"]!=0 and not any(output)
 cleanup=abi.Frame();abi.invoke(cleanup,50,(saved["view_address"],));clean=cleanup.snapshot();result["explicit_unmap"]=clean
 if clean["stage"]!=2 or clean["raw_return"]!=1:raise RuntimeError("EXPLICIT_UNMAP_UNKNOWN_NO_RETRY")
 cleanup.ack();frame.ack();finish("readonly_section",ro.value);result.update(state="PASS_SCOPED_INJECTED_BOTH_FAULTS",explicit_unmap_attempts=1,buffer_unchanged=True)
except BaseException as ex:result.update(state="UNKNOWN_OR_FAIL",error_type=type(ex).__name__,error=str(ex)[:500])
finally:
 while owned:
  name,h=owned.pop();ok=bool(k.CloseHandle(h));closes.append({"name":name,"returned":ok})
  if not ok:result["state"]="UNKNOWN_CLEANUP"
 result["closes"]=closes;result["limitations"]="test-only injected ABI deliberately simulates an unmap failure; not a real OS unmap failure or formal role"
 with (HERE/"actual.json").open("x",encoding="utf-8",newline="\n") as h:json.dump(result,h,ensure_ascii=True,indent=2);h.write("\n")
print(json.dumps({"state":result["state"],"error":result.get("error")}),flush=True)
