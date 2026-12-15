import ctypes,hashlib,json,os,pathlib,sys,datetime
from ctypes import wintypes
if sys.stdin.buffer.read(1)!=b"G":raise RuntimeError("HANDSHAKE")
HERE=pathlib.Path(__file__).resolve().parent;k=ctypes.WinDLL("kernel32",use_last_error=True);k.CreateFileW.argtypes=[wintypes.LPCWSTR,wintypes.DWORD,wintypes.DWORD,ctypes.c_void_p,wintypes.DWORD,wintypes.DWORD,wintypes.HANDLE];k.CreateFileW.restype=wintypes.HANDLE;k.MoveFileExW.argtypes=[wintypes.LPCWSTR,wintypes.LPCWSTR,wintypes.DWORD];k.MoveFileExW.restype=wintypes.BOOL;k.GetFileInformationByHandleEx.argtypes=[wintypes.HANDLE,ctypes.c_int,ctypes.c_void_p,wintypes.DWORD];k.GetFileInformationByHandleEx.restype=wintypes.BOOL;k.GetFinalPathNameByHandleW.argtypes=[wintypes.HANDLE,wintypes.LPWSTR,wintypes.DWORD,wintypes.DWORD];k.GetFinalPathNameByHandleW.restype=wintypes.DWORD;k.CloseHandle.argtypes=[wintypes.HANDLE];k.CloseHandle.restype=wintypes.BOOL
class FID(ctypes.Structure):_fields_=[("volume",ctypes.c_uint64),("id",ctypes.c_ubyte*16)]
owned=[];events=[];result={"schema":"r56-share-and-ancestor-rename-synthetic/1","at":datetime.datetime.now().astimezone().isoformat(),"state":"UNKNOWN","cases":[],"formal_native_starts":0,"credential_reads":0,"old_unknown_retried":False}
def create_sample(label):
 folder=HERE/label;folder.mkdir(exist_ok=False);path=folder/"input.raw"
 with path.open("xb") as h:h.write(b"FIXTURE8");h.flush()
 return folder,path
def opened(path,access,share,directory=False):
 ctypes.set_last_error(0);h=k.CreateFileW(str(path),access,share,None,3,0x00200000|(0x02000000 if directory else 0),None);error=ctypes.get_last_error();valid=bool(h and h!=ctypes.c_void_p(-1).value);events.append({"op":"open","path":str(path),"access":access,"share":share,"returned":valid,"error":None if valid else error})
 if valid:owned.append(h);return h
 return None
def close(h):
 owned.remove(h)
 ok=bool(k.CloseHandle(h));events.append({"op":"close","returned":ok,"error":None if ok else ctypes.get_last_error()})
 if not ok:raise OSError(ctypes.get_last_error(),"CLOSE_UNKNOWN_NO_RETRY")
def identity(h):
 x=FID();assert k.GetFileInformationByHandleEx(h,18,ctypes.byref(x),ctypes.sizeof(x));return f"{x.volume:016x}"+bytes(x.id).hex()
def finalpath(h):
 b=ctypes.create_unicode_buffer(512);n=k.GetFinalPathNameByHandleW(h,b,512,0);assert 0<n<512;return b.value
def move(src,dst):
 assert not dst.exists();ctypes.set_last_error(0);ok=bool(k.MoveFileExW(str(src),str(dst),0));error=ctypes.get_last_error();events.append({"op":"move","source":str(src),"target":str(dst),"returned":ok,"error":None if ok else error});return ok,None if ok else error
try:
 folder,path=create_sample("writer_before");writer=opened(path,0x40000000,1);assert writer;guard=opened(path,0x80020080,1);result["cases"].append({"name":"existing_writer_then_guard","guard_opened":bool(guard),"guard_error":events[-1]["error"]});
 if guard:close(guard)
 close(writer)
 folder,path=create_sample("guard_before");guard=opened(path,0x80020080,1);assert guard;writer=opened(path,0x40000000,7);result["cases"].append({"name":"guard_then_writer","writer_opened":bool(writer),"writer_error":events[-1]["error"]});
 if writer:close(writer)
 before=identity(guard);ok,err=move(path,folder/"renamed.raw");after=identity(guard);result["cases"].append({"name":"guard_then_file_rename","renamed":ok,"error":err,"same_file_id":before==after});close(guard)
 folder,path=create_sample("parent_unpinned");guard=opened(path,0x80020080,1);assert guard;before_id=identity(guard);before_path=finalpath(guard);ok,err=move(folder,HERE/"parent_unpinned_moved");after_id=identity(guard);after_path=finalpath(guard);result["cases"].append({"name":"guard_then_unpinned_parent_rename","renamed":ok,"error":err,"same_file_id":before_id==after_id,"path_before":before_path,"path_after":after_path});close(guard)
 folder,path=create_sample("parent_pinned");parent=opened(folder,0x120081,3,True);assert parent;guard=opened(path,0x80020080,1);assert guard;before=identity(guard);ok,err=move(folder,HERE/"parent_pinned_moved");after=identity(guard);result["cases"].append({"name":"guard_and_parent_pin_then_parent_rename","renamed":ok,"error":err,"same_file_id":before==after});close(guard);close(parent)
 c={x["name"]:x for x in result["cases"]};result["state"]="PASS_SCOPED_CONTROLS" if not c["existing_writer_then_guard"]["guard_opened"] and not c["guard_then_writer"]["writer_opened"] and not c["guard_then_file_rename"]["renamed"] and not c["guard_and_parent_pin_then_parent_rename"]["renamed"] and all(x.get("same_file_id",True) for x in result["cases"]) else "UNKNOWN_OR_FAIL"
except BaseException as ex:result.update(state="UNKNOWN_OR_FAIL",error_type=type(ex).__name__,error=str(ex)[:500])
finally:
 while owned:
  h=owned.pop();ok=bool(k.CloseHandle(h));events.append({"op":"finally_close","returned":ok,"error":None if ok else ctypes.get_last_error()});
  if not ok:result["state"]="UNKNOWN_CLEANUP"
 result["events"]=events;result["outstanding_handles"]=len(owned);result["scope"]="ordinary local synthetic files only, same process separate handles; no formal workload, protected source or complete namespace proof"
 with (HERE/"actual.json").open("x",encoding="utf-8",newline="\n") as h:json.dump(result,h,ensure_ascii=True,indent=2);h.write("\n")
print(json.dumps({"state":result["state"],"cases":len(result["cases"]),"error":result.get("error")}),flush=True)
