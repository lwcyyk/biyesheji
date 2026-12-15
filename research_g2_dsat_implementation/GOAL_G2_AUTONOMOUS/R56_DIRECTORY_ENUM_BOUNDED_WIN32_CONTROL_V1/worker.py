import ctypes,json,os,pathlib,sys
from ctypes import wintypes
if sys.stdin.buffer.read(1)!=b"G":raise RuntimeError("HANDSHAKE")
HERE=pathlib.Path(__file__).resolve().parent
k=ctypes.WinDLL("kernel32",use_last_error=True);k.CreateFileW.argtypes=[wintypes.LPCWSTR,wintypes.DWORD,wintypes.DWORD,ctypes.c_void_p,wintypes.DWORD,wintypes.DWORD,wintypes.HANDLE];k.CreateFileW.restype=wintypes.HANDLE;k.GetFileInformationByHandleEx.argtypes=[wintypes.HANDLE,ctypes.c_int,ctypes.c_void_p,wintypes.DWORD];k.GetFileInformationByHandleEx.restype=wintypes.BOOL;k.CloseHandle.argtypes=[wintypes.HANDLE];k.CloseHandle.restype=wintypes.BOOL
class FID(ctypes.Structure):_fields_=[("volume",ctypes.c_uint64),("id",ctypes.c_ubyte*16)]
class ENTRY(ctypes.Structure):_fields_=[("next",wintypes.DWORD),("index",wintypes.DWORD),("creation",ctypes.c_int64),("access",ctypes.c_int64),("write",ctypes.c_int64),("change",ctypes.c_int64),("eof",ctypes.c_int64),("allocation",ctypes.c_int64),("attributes",wintypes.DWORD),("name_length",wintypes.DWORD),("ea_size",wintypes.DWORD),("short_length",ctypes.c_byte),("short_name",ctypes.c_wchar*12),("file_id",ctypes.c_int64),("name",ctypes.c_wchar*1)]
assert ENTRY.name.offset==104 and ENTRY.name_length.offset==60 and ctypes.sizeof(FID)==24
names=["STATE_WITNESS.json","TEST_MANIFEST.json","SOURCE_LOCK.json","EARLY_FAILURE.json","RESOURCE_LEDGER.json","stdout.log","stderr.log","RESULTS.json"]
cases=[("empty",[]),("four",names[:4]),("five",names[3:]),("seven",names[:3]+names[4:]),("eight",names),("extra",names+["unexpected.extra"]),("unicode",["样本😀.raw","normal.txt"])]
def identity(h):
 x=FID();assert k.GetFileInformationByHandleEx(h,18,ctypes.byref(x),ctypes.sizeof(x));return f"{x.volume:016x}"+bytes(x.id).hex()
def enumerate_raw(h):
 entries=[];calls=0;dot=0
 while True:
  if calls>=32:raise RuntimeError("ENUM_CALL_LIMIT")
  info=11 if calls==0 else 10;buf=ctypes.create_string_buffer(1024);assert ctypes.addressof(buf)%8==0;calls+=1;ctypes.set_last_error(0);ok=k.GetFileInformationByHandleEx(h,info,buf,1024);error=ctypes.get_last_error()
  if not ok:
   if error==18:return entries,calls,dot
   raise OSError(error,"DIRECTORY_ENUM")
  pos=0
  for _ in range(16):
   if pos+104>1024:raise RuntimeError("ENUM_HEADER_BOUNDS")
   offset=int.from_bytes(buf.raw[pos:pos+4],"little");length=int.from_bytes(buf.raw[pos+60:pos+64],"little")
   if length%2 or pos+104+length>1024:raise RuntimeError("ENUM_NAME_BOUNDS")
   name=buf.raw[pos+104:pos+104+length].decode("utf-16-le","surrogatepass")
   if not name or "\x00" in name:raise RuntimeError("ENUM_NAME_INVALID")
   if name in (".",".."):dot+=1
   else:entries.append(name)
   if offset==0:break
   if offset%8 or offset<104+length or pos+offset>=1024:raise RuntimeError("ENUM_OFFSET_INVALID")
   pos+=offset
  else:raise RuntimeError("ENUM_CHAIN_LIMIT")
results=[]
for label,values in cases:
 folder=HERE/label;folder.mkdir(exist_ok=False)
 for name in values:
  with (folder/name).open("xb"):pass
 h=k.CreateFileW(str(folder),0x120081,3,None,3,0x02200000,None)
 assert h and h!=ctypes.c_void_p(-1).value
 try:
  first=identity(h);found,calls,dot=enumerate_raw(h);second=identity(h)
  with os.scandir(folder) as iterator:independent={x.name for x in iterator}
  assert first==second and len(found)==len(set(found)) and set(found)==independent==set(values)
  negative_extra_rejected=(set(found)!=set(names)) if label=="extra" else None
  if label=="extra":assert negative_extra_rejected
  results.append({"case":label,"entries":len(found),"calls":calls,"requested_bytes":calls*1024,"dot_entries":dot,"same_handle_identity":first==second,"same_as_scandir":True,"negative_extra_rejected":negative_extra_rejected})
 finally:assert k.CloseHandle(h)
result={"schema":"r56-directory-enum-bounded-win32/1","state":"PASS_SCOPED_SYNTHETIC","results":results,"entry_name_offset":ENTRY.name.offset,"buffer_bytes":1024,"formal_native_starts":0,"limitations":"ordinary static synthetic dirs, independent scans occur sequentially; no ABI integration, protected ancestry, mutation-race or full resource proof"}
with (HERE/"actual.json").open("x",encoding="utf-8",newline="\n") as h:json.dump(result,h,ensure_ascii=True,indent=2);h.write("\n")
print(json.dumps({"state":result["state"],"cases":len(results)}),flush=True)
