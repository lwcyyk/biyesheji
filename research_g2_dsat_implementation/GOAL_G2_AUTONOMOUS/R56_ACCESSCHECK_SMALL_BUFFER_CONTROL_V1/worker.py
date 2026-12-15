import ctypes,hashlib,json,pathlib,sys
from ctypes import wintypes
if sys.stdin.buffer.read(1)!=b"G":raise RuntimeError("HANDSHAKE")
HERE=pathlib.Path(__file__).resolve().parent;k=ctypes.WinDLL("kernel32",use_last_error=True);a=ctypes.WinDLL("advapi32",use_last_error=True)
k.CreateFileW.argtypes=[wintypes.LPCWSTR,wintypes.DWORD,wintypes.DWORD,ctypes.c_void_p,wintypes.DWORD,wintypes.DWORD,wintypes.HANDLE];k.CreateFileW.restype=wintypes.HANDLE;k.CloseHandle.argtypes=[wintypes.HANDLE];k.CloseHandle.restype=wintypes.BOOL;k.GetCurrentProcess.restype=wintypes.HANDLE
a.GetKernelObjectSecurity.argtypes=[wintypes.HANDLE,wintypes.DWORD,ctypes.c_void_p,wintypes.DWORD,ctypes.POINTER(wintypes.DWORD)];a.GetKernelObjectSecurity.restype=wintypes.BOOL
a.OpenProcessToken.argtypes=[wintypes.HANDLE,wintypes.DWORD,ctypes.POINTER(wintypes.HANDLE)];a.OpenProcessToken.restype=wintypes.BOOL
a.DuplicateTokenEx.argtypes=[wintypes.HANDLE,wintypes.DWORD,ctypes.c_void_p,ctypes.c_int,ctypes.c_int,ctypes.POINTER(wintypes.HANDLE)];a.DuplicateTokenEx.restype=wintypes.BOOL
class Mapping(ctypes.Structure):_fields_=[("read",wintypes.DWORD),("write",wintypes.DWORD),("execute",wintypes.DWORD),("all",wintypes.DWORD)]
class Luid(ctypes.Structure):_fields_=[("low",wintypes.DWORD),("high",wintypes.LONG)]
class LuidAttrs(ctypes.Structure):_fields_=[("luid",Luid),("attrs",wintypes.DWORD)]
class PrivSet(ctypes.Structure):_fields_=[("count",wintypes.DWORD),("control",wintypes.DWORD),("privileges",LuidAttrs*1)]
a.AccessCheck.argtypes=[ctypes.c_void_p,wintypes.HANDLE,wintypes.DWORD,ctypes.POINTER(Mapping),ctypes.c_void_p,ctypes.POINTER(wintypes.DWORD),ctypes.POINTER(wintypes.DWORD),ctypes.POINTER(wintypes.BOOL)];a.AccessCheck.restype=wintypes.BOOL
assert ctypes.sizeof(PrivSet)==20
file=HERE/"synthetic.raw"
with file.open("xb") as h:h.write(b"fixture8");h.flush()
paths=[("synthetic",file),("protected_guard",pathlib.Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_NATIVE_GUARD_V17_IDFIX_V1\guard_fixture.exe"))]
primary=wintypes.HANDLE();token=wintypes.HANDLE();held=[];cases=[];closes=[]
try:
 assert a.OpenProcessToken(k.GetCurrentProcess(),0x0a,ctypes.byref(primary));held.append(("primary",primary.value));assert a.DuplicateTokenEx(primary,8,None,1,2,ctypes.byref(token));held.append(("identification_token",token.value))
 for name,path in paths:
  h=k.CreateFileW(str(path),0x80020080,1,None,3,0x00200000,None);assert h and h!=ctypes.c_void_p(-1).value;held.append((name,h))
  descriptor=ctypes.create_string_buffer(4096);needed=wintypes.DWORD();assert a.GetKernelObjectSecurity(h,7,descriptor,4096,ctypes.byref(needed)) and 20<=needed.value<=4096
  def check(capacity):
   buf=ctypes.create_string_buffer(max(capacity,1));size=wintypes.DWORD(capacity);granted=wintypes.DWORD();status=wintypes.BOOL();mapping=Mapping(0x120089,0x120116,0x1200a0,0x1f01ff);ctypes.set_last_error(0);ok=bool(a.AccessCheck(descriptor,token,0x02000000,ctypes.byref(mapping),buf if capacity else None,ctypes.byref(size),ctypes.byref(granted),ctypes.byref(status)));error=ctypes.get_last_error();out={"capacity":capacity,"returned":ok,"error":None if ok else error,"size_out":size.value,"granted":granted.value,"status":bool(status.value)}
   if ok:
    count=int.from_bytes(buf.raw[:4],"little");used=8+12*count;assert used<=capacity;out.update(privilege_count=count,privilege_used_bytes=used,privilege_sha256=hashlib.sha256(buf.raw[:used]).hexdigest())
   return out
  wide=check(1024);small=check(ctypes.sizeof(PrivSet));zero=check(0)
  if not zero["returned"] and zero["error"]==122 and 0<zero["size_out"]<=1024:exact=check(zero["size_out"])
  else:exact=None
  assert wide["returned"] and small["returned"] and exact and exact["returned"] and all(small[x]==wide[x]==exact[x] for x in ("granted","status","privilege_count","privilege_used_bytes","privilege_sha256"))
  cases.append({"name":name,"descriptor_bytes":needed.value,"descriptor_sha256":hashlib.sha256(descriptor.raw[:needed.value]).hexdigest(),"wide":wide,"small":small,"zero":zero,"fallback_exact":exact,"equivalent":True})
  kind,value=held.pop();assert kind==name;ok=bool(k.CloseHandle(value));closes.append({"kind":kind,"returned":ok});assert ok
finally:
 while held:
  kind,value=held.pop();ok=bool(k.CloseHandle(value));closes.append({"kind":kind,"returned":ok})
result={"schema":"r56-accesscheck-small-buffer-control/1","state":"PASS_SCOPED_WINDOWS_ACCESSCHECK","privilege_set_struct_bytes":ctypes.sizeof(PrivSet),"cases":cases,"closes":closes,"formal_native_starts":0,"limitations":"same token and descriptor on one synthetic and one protected guard file; no per-source proof for 108, fallback branch cost and full R1-R8 remain open"}
with (HERE/"actual.json").open("x",encoding="utf-8",newline="\n") as h:json.dump(result,h,ensure_ascii=True,indent=2);h.write("\n")
print(json.dumps({"state":result["state"],"cases":len(cases)}),flush=True)
