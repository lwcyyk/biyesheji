from pathlib import Path
from ctypes import wintypes as w
import ctypes,json,os
r=Path(__file__).resolve().parent;k=ctypes.WinDLL('kernel32',use_last_error=True);n=ctypes.WinDLL('ntdll',use_last_error=True)
k.CreateFileW.argtypes=[w.LPCWSTR,w.DWORD,w.DWORD,ctypes.c_void_p,w.DWORD,w.DWORD,w.HANDLE];k.CreateFileW.restype=w.HANDLE;k.GetCurrentProcess.argtypes=[];k.GetCurrentProcess.restype=w.HANDLE;k.DuplicateHandle.argtypes=[w.HANDLE,w.HANDLE,w.HANDLE,ctypes.POINTER(w.HANDLE),w.DWORD,w.BOOL,w.DWORD];k.DuplicateHandle.restype=w.BOOL;k.GetFileInformationByHandleEx.argtypes=[w.HANDLE,ctypes.c_int32,ctypes.c_void_p,w.DWORD];k.GetFileInformationByHandleEx.restype=w.BOOL;k.CloseHandle.argtypes=[w.HANDLE];k.CloseHandle.restype=w.BOOL;n.NtQueryObject.argtypes=[w.HANDLE,ctypes.c_int32,ctypes.c_void_p,w.DWORD,ctypes.POINTER(w.DWORD)];n.NtQueryObject.restype=ctypes.c_int32
INVALID=ctypes.c_void_p(-1).value

def opened(path,access,share,create=False):
 ctypes.set_last_error(0);v=k.CreateFileW(str(path),access,share,None,1 if create else 3,0x00200000,None)
 return (None,ctypes.get_last_error()) if v==INVALID else (int(v),0)
def close(h):
 if not k.CloseHandle(h):raise ctypes.WinError(ctypes.get_last_error())
def fid(h):
 b=ctypes.create_string_buffer(24)
 if not k.GetFileInformationByHandleEx(h,18,b,24):raise ctypes.WinError(ctypes.get_last_error())
 return f"{int.from_bytes(b.raw[:8],'little'):016x}"+b.raw[8:].hex()
def access(h):
 b=ctypes.create_string_buffer(56);nret=w.DWORD();status=n.NtQueryObject(h,0,b,56,ctypes.byref(nret));assert status==0 and nret.value==56;return int.from_bytes(b.raw[4:8],'little')

def duplicate_case():
 path=r/'duplicate_case.raw';writer=reader=guard=None;closed=[]
 try:
  writer,e=opened(path,0xc0020080,3,True);assert writer and not e;initial=fid(writer);out=w.HANDLE();cur=k.GetCurrentProcess();assert k.DuplicateHandle(cur,writer,cur,ctypes.byref(out),0x120089,False,0);reader=out.value;assert fid(reader)==initial;rights=access(reader)
  close(writer);writer=None;closed.append('writer')
  guard,e=opened(path,0x80020080,1);assert guard is None and e==32
  close(reader);reader=None;closed.append('restricted_duplicate')
  guard,after=opened(path,0x80020080,1);assert guard and after==0 and fid(guard)==initial
  return {'case':'duplicate_writer_object','identity':initial,'duplicate_granted_access':rights,'while_duplicate_alive_guard_error':e,'after_duplicate_closed_guard_open':True}
 finally:
  for name,h in (('guard',guard),('restricted_duplicate',reader),('writer',writer)):
   if h is not None:close(h);closed.append(name)
  assert sorted(closed)==['guard','restricted_duplicate','writer']

def separate_case():
 path=r/'separate_case.raw';writer=reader=guard=None;closed=[]
 try:
  writer,e=opened(path,0xc0020080,3,True);assert writer and not e;initial=fid(writer)
  reader,e=opened(path,0x80020080,3);assert reader and not e and fid(reader)==initial;rights=access(reader)
  close(writer);writer=None;closed.append('writer')
  guard,e=opened(path,0x80020080,1);assert guard and not e and fid(guard)==initial
  denied,error=opened(path,0x40000000,3);assert denied is None and error==32
  return {'case':'independent_read_object','identity':initial,'reader_granted_access':rights,'guard_open_while_reader_alive':True,'later_writer_error':error}
 finally:
  for name,h in (('guard',guard),('independent_reader',reader),('writer',writer)):
   if h is not None:close(h);closed.append(name)
  assert sorted(closed)==['guard','independent_reader','writer']
rows=[duplicate_case(),separate_case()];print(json.dumps({'state':'PASS_TWO_REAL_SHARE_SEQUENCES','rows':rows,'all_handles_close_returned':True,'acl_qualified':False,'formal_starts':0},separators=(',',':')))
