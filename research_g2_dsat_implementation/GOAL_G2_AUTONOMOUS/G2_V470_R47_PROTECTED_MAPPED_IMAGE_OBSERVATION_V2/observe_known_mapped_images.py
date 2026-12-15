
import ctypes as c
from ctypes import wintypes as w
from pathlib import Path
import json
import os
import sys
import hashlib

scope_path = Path(sys.argv[1])
with scope_path.open("rb", buffering=0) as f:
    raw_scope = f.read(131073)
if len(raw_scope) > 131072 or hashlib.sha256(raw_scope).hexdigest() != sys.argv[2]:
    raise RuntimeError("R47_OBSERVATION_SCOPE")
scope = json.loads(raw_scope)
src = scope["imports_probe"]
with Path(src["path"]).open("rb", buffering=0) as f:
    probe = f.read(src["bytes"] + 1)
if len(probe) != src["bytes"] or hashlib.sha256(probe).hexdigest() != src["sha256"]:
    raise RuntimeError("R47_PRIOR_PROBE_CHANGED")
exec(compile(probe,src["path"],"exec"),{"__name__":"__main__","__file__":src["path"]})

k = c.WinDLL("kernel32", use_last_error=True)
nt = c.WinDLL("ntdll", use_last_error=True)
def dll(lib,name,ret,*args):
    f=getattr(lib,name)
    f.restype=ret
    f.argtypes=args
    return f
ptr=c.c_void_p
current=dll(k,"GetCurrentProcess",w.HANDLE)
enum=dll(k,"K32EnumProcessModulesEx",w.BOOL,w.HANDLE,c.POINTER(w.HMODULE),w.DWORD,c.POINTER(w.DWORD),w.DWORD)
name_of=dll(k,"K32GetModuleFileNameExW",w.DWORD,w.HANDLE,w.HMODULE,w.LPWSTR,w.DWORD)
open_file=dll(k,"CreateFileW",w.HANDLE,w.LPCWSTR,w.DWORD,w.DWORD,ptr,w.DWORD,w.DWORD,w.HANDLE)
file_id=dll(k,"GetFileInformationByHandleEx",w.BOOL,w.HANDLE,c.c_int,ptr,w.DWORD)
create_map=dll(k,"CreateFileMappingW",w.HANDLE,w.HANDLE,ptr,w.DWORD,w.DWORD,w.DWORD,w.LPCWSTR)
view_of=dll(k,"MapViewOfFile",ptr,w.HANDLE,w.DWORD,w.DWORD,w.DWORD,c.c_size_t)
compare=dll(nt,"NtAreMappedFilesTheSame",c.c_long,ptr,ptr)
unmap=dll(k,"UnmapViewOfFile",w.BOOL,ptr)
close=dll(k,"CloseHandle",w.BOOL,w.HANDLE)
mods=(w.HMODULE*128)()
returned=w.DWORD()
process=current()
if not enum(process,mods,c.sizeof(mods),c.byref(returned),3) or not 0<returned.value<=c.sizeof(mods) or returned.value%c.sizeof(w.HMODULE):
    raise RuntimeError("R47_MODULE_CENSUS")
expected={os.path.normcase(row["path"]):row for row in scope["held_sources"]}
images=[]
for m in mods[:returned.value//c.sizeof(w.HMODULE)]:
    buffer=c.create_unicode_buffer(1024)
    width=name_of(process,m,buffer,len(buffer))
    if not 0<width<len(buffer):
        raise RuntimeError("R47_MODULE_PATH")
    path=buffer.value
    row=expected.get(os.path.normcase(path))
    if not row:
        images.append({"path":path,"state":"UNKNOWN_UNPINNED"})
        continue
    handle=open_file(path,0x80000000,1,None,3,0x200000,None)
    if handle in (None,ptr(-1).value):
        raise c.WinError(c.get_last_error())
    section=None
    view=None
    try:
        ident=(c.c_ubyte*24)()
        if not file_id(handle,18,ident,24):
            raise c.WinError(c.get_last_error())
        data=bytes(ident)
        val=f"{int.from_bytes(data[:8],'little'):016x}"+data[8:].hex()
        if val!=row["identity"]:
            raise RuntimeError("R47_MAPPED_IMAGE_FILE_ID")
        section=create_map(handle,None,2,0,0,None)
        if not section:
            raise c.WinError(c.get_last_error())
        view=view_of(section,4,0,0,1)
        if not view:
            raise c.WinError(c.get_last_error())
        status=compare(m,view)
        images.append({"path":path,"identity":val,"role":row["role"],"status":status,
                       "state":"SAME_MAPPED_OBJECT" if status==0 else "UNKNOWN_SECTION_COMPARE"})
    finally:
        if view and not unmap(view):
            raise c.WinError(c.get_last_error())
        if section and not close(section):
            raise c.WinError(c.get_last_error())
        if not close(handle):
            raise c.WinError(c.get_last_error())
print(json.dumps({"schema":"r47-known-mapped-images-v1","pid":os.getpid(),"images":images},
                 ensure_ascii=True,separators=(",",":")),flush=True)
