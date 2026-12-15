from pathlib import Path
import ast,ctypes,json,os,sys
from ctypes import wintypes as w
r=Path(__file__).resolve().parent;src=Path(r"D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\R56_ROOT_MANIFEST_BOOTSTRAP_CANDIDATE_V1\root_provider.py");m=ast.parse(src.read_bytes());need=next(x for x in m.body if isinstance(x,ast.FunctionDef) and x.name=="need");original=next(x for x in m.body if isinstance(x,ast.ClassDef) and x.name=="Protection");method=next(x for x in original.body if isinstance(x,ast.FunctionDef) and x.name=="pin_manifest_bootstrap");cls=ast.ClassDef(name='Protection',bases=[],keywords=[],body=[method],decorator_list=[]);env={'Path':Path};exec(compile(ast.fix_missing_locations(ast.Module(body=[need,cls],type_ignores=[])),str(src),'exec'),env)
k=ctypes.WinDLL('kernel32',use_last_error=True);k.CreateFileW.argtypes=[w.LPCWSTR,w.DWORD,w.DWORD,ctypes.c_void_p,w.DWORD,w.DWORD,w.HANDLE];k.CreateFileW.restype=w.HANDLE;k.CloseHandle.argtypes=[w.HANDLE];k.CloseHandle.restype=w.BOOL;k.GetFileInformationByHandleEx.argtypes=[w.HANDLE,ctypes.c_int32,ctypes.c_void_p,w.DWORD];k.GetFileInformationByHandleEx.restype=w.BOOL;k.ReadFile.argtypes=[w.HANDLE,ctypes.c_void_p,w.DWORD,ctypes.POINTER(w.DWORD),ctypes.c_void_p];k.ReadFile.restype=w.BOOL
INVALID=ctypes.c_void_p(-1).value
class Standard(ctypes.Structure):_fields_=[('alloc',ctypes.c_int64),('length',ctypes.c_int64),('links',w.DWORD),('pending',ctypes.c_ubyte),('directory',ctypes.c_ubyte)]
class Handle:
 def __init__(self,value):self.value=value;self.closed=False
 def close(self):
  if not k.CloseHandle(self.value):raise ctypes.WinError(ctypes.get_last_error())
  self.closed=True
class API:
 def __init__(self):self.calls=[]
 def open(self,path,access,share=1):
  self.calls.append(['CreateFileW',int(access),int(share)]);h=k.CreateFileW(str(path),access,share,None,3,0x00200000,None)
  if h==INVALID:raise ctypes.WinError(ctypes.get_last_error())
  return Handle(h)
 def identity(self,h,path):
  info=ctypes.create_string_buffer(24);std=Standard();self.calls.append(['FileIdInfo',24]);self.calls.append(['FileStandardInfo',ctypes.sizeof(std)])
  if not k.GetFileInformationByHandleEx(h.value,18,info,24) or not k.GetFileInformationByHandleEx(h.value,1,ctypes.byref(std),ctypes.sizeof(std)):raise ctypes.WinError(ctypes.get_last_error())
  raw=info.raw;return {'identity':f"{int.from_bytes(raw[:8],'little'):016x}"+raw[8:].hex(),'bytes':int(std.length),'directory':bool(std.directory)}
 def read(self,h,size):
  b=ctypes.create_string_buffer(size);n=w.DWORD();self.calls.append(['ReadFile',size])
  if not k.ReadFile(h.value,b,size,ctypes.byref(n),None):raise ctypes.WinError(ctypes.get_last_error())
  return b.raw[:n.value]
def obj():
 o=object.__new__(env['Protection']);o.api=API();o.pins=[];o.protected=lambda h,p:o.api.identity(h,p);return o
p=r/'lower.raw';prep=API();x=prep.open(p,0x80020080);facts=prep.identity(x,p);x.close();expected=facts['identity'];rows=[]
for mode in ('good','writer_open','wrong_identity','wrong_digest'):
 o=obj();writer=None;error=None;after_open=None;guard=None;test_bytes=[]
 try:
  if mode=='writer_open':writer=o.api.open(p,0x40000000,share=3)
  try:guard=o.pin_manifest_bootstrap(p,('0'*48 if mode=='wrong_identity' else expected),('b'*64 if mode=='wrong_digest' else 'a'*64))
  except BaseException as e:error={'type':type(e).__name__,'message':str(e),'winerror':getattr(e,'winerror',None)}
  if mode=='good' and guard:
   try:
    extra=o.api.open(p,0x40000000,share=3);after_open={'opened':True};extra.close()
   except OSError as e:after_open={'opened':False,'winerror':e.winerror}
  test_bytes=[x[1] for x in o.api.calls if x[0]=='ReadFile'];count=len(o.pins)
 finally:
  for h in reversed(o.pins):
   if not h.closed:h.close()
  if writer is not None and not writer.closed:writer.close()
 row={'case':mode,'guard_identity':guard['identity'] if guard else None,'error':error,'later_writer':after_open,'read_requests':test_bytes,'pins_created':count,'pins_all_closed':all(h.closed for h in o.pins),'api_calls':o.api.calls};rows.append(row)
assert rows[0]['guard_identity']==expected and rows[0]['later_writer']=={'opened':False,'winerror':32} and rows[0]['read_requests']==[64,1]
assert rows[1]['error'] and rows[1]['error']['winerror']==32 and rows[1]['pins_created']==0
assert rows[2]['error']['message']=='ROOT_BOOTSTRAP_GUARD_ID' and rows[2]['pins_all_closed']
assert rows[3]['error']['message']=='ROOT_BOOTSTRAP_GUARD_READBACK' and rows[3]['pins_all_closed'] and rows[3]['read_requests']==[64]
print(json.dumps({'state':'PASS_ACTUAL_SHARE_AND_ID_WITH_ACL_STUB','expected_identity':expected,'rows':rows,'acl_qualified':False,'formal_starts':0},separators=(',',':')))
