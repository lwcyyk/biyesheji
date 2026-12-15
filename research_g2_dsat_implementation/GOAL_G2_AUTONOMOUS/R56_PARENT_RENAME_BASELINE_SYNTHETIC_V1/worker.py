import ctypes,json,os,pathlib,sys
from ctypes import wintypes
if sys.stdin.buffer.read(1)!=b"G":raise RuntimeError("HANDSHAKE")
HERE=pathlib.Path(__file__).resolve().parent;k=ctypes.WinDLL("kernel32",use_last_error=True);k.CreateFileW.argtypes=[wintypes.LPCWSTR,wintypes.DWORD,wintypes.DWORD,ctypes.c_void_p,wintypes.DWORD,wintypes.DWORD,wintypes.HANDLE];k.CreateFileW.restype=wintypes.HANDLE;k.MoveFileExW.argtypes=[wintypes.LPCWSTR,wintypes.LPCWSTR,wintypes.DWORD];k.MoveFileExW.restype=wintypes.BOOL;k.GetFinalPathNameByHandleW.argtypes=[wintypes.HANDLE,wintypes.LPWSTR,wintypes.DWORD,wintypes.DWORD];k.GetFinalPathNameByHandleW.restype=wintypes.DWORD;k.GetFileInformationByHandleEx.argtypes=[wintypes.HANDLE,ctypes.c_int,ctypes.c_void_p,wintypes.DWORD];k.GetFileInformationByHandleEx.restype=wintypes.BOOL;k.CloseHandle.argtypes=[wintypes.HANDLE];k.CloseHandle.restype=wintypes.BOOL
class FID(ctypes.Structure):_fields_=[("volume",ctypes.c_uint64),("id",ctypes.c_ubyte*16)]
def identity(h):
 x=FID();assert k.GetFileInformationByHandleEx(h,18,ctypes.byref(x),ctypes.sizeof(x));return f"{x.volume:016x}"+bytes(x.id).hex()
def finalpath(h):
 b=ctypes.create_unicode_buffer(512);n=k.GetFinalPathNameByHandleW(h,b,512,0);assert 0<n<512;return b.value
cases=[]
for name,share in (("unopened",None),("read_share_all",7)):
 src=HERE/name;dst=HERE/(name+"_moved");src.mkdir(exist_ok=False);file=src/"input.raw"
 with file.open("xb") as h:h.write(b"FIXTURE8");h.flush()
 handle=None;row={"case":name,"share":share}
 try:
  if share is not None:
   handle=k.CreateFileW(str(file),0x80020080,share,None,3,0x00200000,None);assert handle and handle!=ctypes.c_void_p(-1).value;row["identity_before"]=identity(handle);row["path_before"]=finalpath(handle)
  assert not dst.exists();ctypes.set_last_error(0);ok=bool(k.MoveFileExW(str(src),str(dst),0));row.update(renamed=ok,error=None if ok else ctypes.get_last_error())
  if handle is not None:row["identity_after"]=identity(handle);row["path_after"]=finalpath(handle);row["same_file_id"]=row["identity_before"]==row["identity_after"]
 finally:
  if handle is not None:row["close_returned"]=bool(k.CloseHandle(handle));assert row["close_returned"]
 cases.append(row)
result={"schema":"r56-parent-rename-baseline/1","state":"OBSERVED_SCOPED_BASELINE","cases":cases,"formal_native_starts":0,"old_unknown_retried":False,"limitations":"two new ordinary synthetic directories; same process; no protected namespace, other filesystems or formal role proof"}
with (HERE/"actual.json").open("x",encoding="utf-8",newline="\n") as h:json.dump(result,h,ensure_ascii=True,indent=2);h.write("\n")
print(json.dumps({"state":result["state"],"cases":len(cases)}),flush=True)
