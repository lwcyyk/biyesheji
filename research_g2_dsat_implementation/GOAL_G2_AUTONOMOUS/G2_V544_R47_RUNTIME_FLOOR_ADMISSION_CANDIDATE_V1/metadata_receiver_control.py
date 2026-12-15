"""Ordinary receipt of a restricted test file handle."""
import ctypes as c
from ctypes import wintypes as w
import json
import struct
import sys

def binding(lib,name,result,args):
    f=getattr(lib,name); f.argtypes=args; f.restype=result
    return f

def need(ok):
    if not ok:raise ValueError("METADATA_HANDLE_SCOPE")

def main():
    handle=int(sys.argv[1])
    need(sys.stdin.buffer.read(1)==b"R")
    k=c.WinDLL("kernel32",use_last_error=True)
    n=c.WinDLL("ntdll",use_last_error=True)
    query=binding(n,"NtQueryObject",c.c_long,[w.HANDLE,w.DWORD,c.c_void_p,w.DWORD,c.POINTER(w.DWORD)])
    info=binding(k,"GetFileInformationByHandleEx",w.BOOL,[w.HANDLE,w.DWORD,c.c_void_p,w.DWORD])
    read=binding(k,"ReadFile",w.BOOL,[w.HANDLE,c.c_void_p,w.DWORD,c.POINTER(w.DWORD),c.c_void_p])
    close=binding(k,"CloseHandle",w.BOOL,[w.HANDLE])
    facts={}
    try:
        tag=c.create_string_buffer(24);std=c.create_string_buffer(24);access=c.create_string_buffer(56)
        done=w.DWORD()
        need(query(handle,0,access,len(access),c.byref(done))==0 and done.value==56)
        allowed=struct.unpack_from("<I",access.raw,4)[0]
        need(allowed==0x120080 and info(handle,18,tag,24) and info(handle,1,std,24))
        identity=f"{int.from_bytes(tag.raw[:8],'little'):016x}"+tag.raw[8:].hex()
        _,length,links,pending,directory=struct.unpack("<qqIBBxx",std.raw)
        need(links==1 and not pending and not directory)
        transferred=w.DWORD()
        buf=c.create_string_buffer(1)
        c.set_last_error(0)
        ok=bool(read(handle,buf,1,c.byref(transferred),None))
        error=c.get_last_error()
        need(not ok and error==5 and transferred.value==0)
        facts={"identity":identity,"bytes":length,"granted_access":allowed,
               "read_attempt_bytes":1,"read_returned_bytes":transferred.value,"read_win32_error":error}
    finally:
        closed=bool(close(handle))
    need(closed)
    print(json.dumps({**facts,"closed":closed}))

if __name__=="__main__":
    main()
