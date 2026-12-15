import ctypes,hashlib,json,pathlib,sys,types
from ctypes import wintypes
if sys.stdin.buffer.read(1)!=b"G":raise RuntimeError("HANDSHAKE")
HERE=pathlib.Path(__file__).resolve().parent;GOAL=HERE.parent;mode=sys.argv[1];assert mode in ("normal","injected");CAND=GOAL/("R56_ABI_READONLY_SDK_SECTION_CANDIDATE_V2/build" if mode=="normal" else "R56_ABI_READONLY_SDK_SECTION_INJECTED_V1/build");expected=("880872f9474930d023f0d10a698a0a0c641a625a875f9fe99ce2dc8c093151b9" if mode=="normal" else "4f2089f7b30fbcb1c4eb3c185a45c5b6fb931afcae08cf816901db2851e2ccc5");assert hashlib.sha256((CAND/"g2_platform_abi.cp312-win_amd64.pyd").read_bytes()).hexdigest()==expected;sys.path.insert(0,str(CAND));import g2_platform_abi as abi
source=(GOAL/"R56_SDK_SECTION_READER_COMPONENT_V2/sdk_section_reader.py.txt").read_bytes();assert hashlib.sha256(source).hexdigest()=="280213910f71379b56f52a1223111443f22e0edbe3233b6b84b03951031ccc39";mod=types.ModuleType("_diagnostic_sdk_section_reader");exec(compile(source,"<reader-component>","exec"),mod.__dict__);assert mod.FORMAL_INTEGRATION_READY is False
k=ctypes.WinDLL("kernel32",use_last_error=True);k.CreateFileMappingW.argtypes=[wintypes.HANDLE,ctypes.c_void_p,wintypes.DWORD,wintypes.DWORD,wintypes.DWORD,wintypes.LPCWSTR];k.CreateFileMappingW.restype=wintypes.HANDLE;k.MapViewOfFile.argtypes=[wintypes.HANDLE,wintypes.DWORD,wintypes.DWORD,wintypes.DWORD,ctypes.c_size_t];k.MapViewOfFile.restype=ctypes.c_void_p;k.UnmapViewOfFile.argtypes=[ctypes.c_void_p];k.UnmapViewOfFile.restype=wintypes.BOOL;k.GetCurrentProcess.restype=wintypes.HANDLE;k.DuplicateHandle.argtypes=[wintypes.HANDLE,wintypes.HANDLE,wintypes.HANDLE,ctypes.POINTER(wintypes.HANDLE),wintypes.DWORD,wintypes.BOOL,wintypes.DWORD];k.DuplicateHandle.restype=wintypes.BOOL;k.CloseHandle.argtypes=[wintypes.HANDLE];k.CloseHandle.restype=wintypes.BOOL
class Meter:
 def __init__(self,deny=False):self.events=[];self.deny=deny
 def reserve(self,**kw):self.events.append(kw);(self.deny and (_ for _ in ()).throw(RuntimeError("BUDGET_REFUSED")))
owned=[];closed=[]
def own(name,h):
 assert h;owned.append((name,h));return h
def finish(name,h):
 owned.remove((name,h));ok=bool(k.CloseHandle(h));closed.append({"name":name,"returned":ok});assert ok
def section(data):
 mapping=own("writer",k.CreateFileMappingW(wintypes.HANDLE(-1),None,4,0,mod.SDK_BYTES,None));view=k.MapViewOfFile(mapping,2,0,0,mod.SDK_BYTES);assert view
 try:ctypes.memmove(view,data,len(data))
 finally:assert k.UnmapViewOfFile(view)
 ro=wintypes.HANDLE();cur=k.GetCurrentProcess();assert k.DuplicateHandle(cur,mapping,cur,ctypes.byref(ro),4,False,0);own("readonly",ro.value);finish("writer",mapping);return ro.value
result={"schema":"r56-sdk-section-reader-local-control/1","state":"UNKNOWN","mode":mode,"formal_native_starts":0,"credential_reads":0}
try:
 if mode=="normal":
  raw=pathlib.Path(mod.SDK_PATH).read_bytes();assert len(raw)==mod.SDK_BYTES and hashlib.sha256(raw).hexdigest()==mod.SDK_SHA
  handle=section(raw);meter=Meter();reader=mod.SDKSectionReader(abi,handle,meter);out=reader.read_diagnostic(mod.SDK_PATH,mod.SDK_BYTES);assert out==raw and reader.state=="CONSUMED" and reader.pending is None and len(meter.events)==1
  try:reader.read_diagnostic(mod.SDK_PATH,mod.SDK_BYTES);raise AssertionError("repeat accepted")
  except mod.SectionReadError as ex:assert ex.reason=="SECTION_ATTEMPT_ALREADY_USED"
  scoped=mod.SDKSectionReader(abi,handle,Meter())
  try:scoped.read_diagnostic(mod.SDK_PATH,mod.SDK_BYTES-1);raise AssertionError("scope accepted")
  except mod.SectionReadError as ex:assert ex.reason=="SDK_SECTION_SCOPE" and not scoped.attempted
  denied=mod.SDKSectionReader(abi,handle,Meter(True))
  try:denied.read_diagnostic(mod.SDK_PATH,mod.SDK_BYTES);raise AssertionError("budget accepted")
  except RuntimeError as ex:assert str(ex)=="BUDGET_REFUSED" and denied.state=="RESERVATION_REJECTED" and denied.pending is None
  invalid=mod.SDKSectionReader(abi,0x1234,Meter())
  try:invalid.read_diagnostic(mod.SDK_PATH,mod.SDK_BYTES);raise AssertionError("invalid accepted")
  except mod.SectionReadError as ex:assert ex.reason=="SECTION_RETURN_UNCONFIRMED" and ex.record["snapshot"]["effect"]==0;invalid.pending["frame"].ack();invalid.pending=None
  finish("readonly",handle)
  changed=bytearray(raw);changed[0]^=1;badhandle=section(changed);bad=mod.SDKSectionReader(abi,badhandle,Meter())
  try:bad.read_diagnostic(mod.SDK_PATH,mod.SDK_BYTES);raise AssertionError("digest accepted")
  except mod.SectionReadError as ex:assert ex.reason=="SDK_SECTION_DIGEST" and ex.record["snapshot"]["effect"]==0;bad.pending["frame"].ack();bad.pending=None
  finish("readonly",badhandle);result.update(state="PASS_SCOPED_READER_NORMAL",bytes=len(out),sha256=hashlib.sha256(out).hexdigest(),meter=meter.events[0],one_shot_rejected=True,scope_rejected=True,reservation_rejected=True,invalid_handle_preserved=True,bad_digest_rejected=True)
 else:
  handle=section(bytes(mod.SDK_BYTES));meter=Meter();reader=mod.SDKSectionReader(abi,handle,meter)
  try:reader.read_diagnostic(mod.SDK_PATH,mod.SDK_BYTES);raise AssertionError("injected accepted")
  except mod.SectionReadError as ex:
   assert ex.reason=="SECTION_RETURN_UNCONFIRMED" and reader.pending is ex.record;sv=ex.record["snapshot"];assert sv["effect"]==4 and sv["copy_fault"]==0xc0000006 and sv["unmap_error"]==5 and sv["view_address"]
   try:reader.read_diagnostic(mod.SDK_PATH,mod.SDK_BYTES);raise AssertionError("repeat accepted")
   except mod.SectionReadError as again:assert again.reason=="SECTION_ATTEMPT_ALREADY_USED"
   cleanup=abi.Frame();abi.invoke(cleanup,50,(sv["view_address"],));saved=cleanup.snapshot();assert saved["raw_return"]==1;cleanup.ack();reader.pending["frame"].ack();reader.pending=None
  finish("readonly",handle);result.update(state="PASS_SCOPED_READER_INJECTED",copy_fault=0xc0000006,unmap_error=5,view_retained_before_cleanup=True,explicit_unmap_attempts=1,explicit_unmap_succeeded=True,repeat_rejected=True,meter=meter.events[0])
except BaseException as ex:result.update(state="UNKNOWN_OR_FAIL",error_type=type(ex).__name__,error=str(ex)[:500])
finally:
 while owned:
  name,h=owned.pop();ok=bool(k.CloseHandle(h));closed.append({"name":name,"returned":ok})
  if not ok:result["state"]="UNKNOWN_CLEANUP"
 result["closes"]=closed;result["limitations"]="diagnostic-only component and sections; normal source read in this fixture is not guarded; injected fault is simulated; no issuer, formal roles or full R1-R8"
 with (HERE/(mode+".actual.json")).open("x",encoding="utf-8",newline="\n") as h:json.dump(result,h,ensure_ascii=True,indent=2);h.write("\n")
print(json.dumps({"mode":mode,"state":result["state"],"error":result.get("error")}),flush=True)
