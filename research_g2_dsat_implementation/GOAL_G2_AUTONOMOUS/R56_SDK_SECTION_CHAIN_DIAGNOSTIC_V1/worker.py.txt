import base64,ctypes,hashlib,json,os,pathlib,subprocess,sys,types
from ctypes import wintypes
if sys.stdin.buffer.read(1)!=b"G":raise RuntimeError("HANDSHAKE")
HERE=pathlib.Path(__file__).resolve().parent;GOAL=HERE.parent;role=sys.argv[1];handle=int(sys.argv[2]);assert role in ("ROOT","H","L")
ABI=GOAL/"R56_ABI_READONLY_SDK_SECTION_CANDIDATE_V2/build";COMP=GOAL/"R56_SDK_SECTION_READER_COMPONENT_V2/sdk_section_reader.py.txt";PYTHON=pathlib.Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V2\python.exe");sha=lambda b:hashlib.sha256(b).hexdigest();assert sha((ABI/"g2_platform_abi.cp312-win_amd64.pyd").read_bytes())=="880872f9474930d023f0d10a698a0a0c641a625a875f9fe99ce2dc8c093151b9" and sha(COMP.read_bytes())=="280213910f71379b56f52a1223111443f22e0edbe3233b6b84b03951031ccc39" and sha(PYTHON.read_bytes())=="50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869";sys.path.insert(0,str(ABI));import g2_platform_abi as abi
module=types.ModuleType("_sdk_section_chain_reader");exec(compile(COMP.read_bytes(),str(COMP),"exec"),module.__dict__);assert module.FORMAL_INTEGRATION_READY is False
k=ctypes.WinDLL("kernel32",use_last_error=True);k.GetCurrentProcess.restype=wintypes.HANDLE;k.GetHandleInformation.argtypes=[wintypes.HANDLE,ctypes.POINTER(wintypes.DWORD)];k.GetHandleInformation.restype=wintypes.BOOL;k.SetHandleInformation.argtypes=[wintypes.HANDLE,wintypes.DWORD,wintypes.DWORD];k.SetHandleInformation.restype=wintypes.BOOL;k.DuplicateHandle.argtypes=[wintypes.HANDLE,wintypes.HANDLE,wintypes.HANDLE,ctypes.POINTER(wintypes.HANDLE),wintypes.DWORD,wintypes.BOOL,wintypes.DWORD];k.DuplicateHandle.restype=wintypes.BOOL;k.CloseHandle.argtypes=[wintypes.HANDLE];k.CloseHandle.restype=wintypes.BOOL;k.GetProcessTimes.argtypes=[wintypes.HANDLE]+[ctypes.POINTER(wintypes.FILETIME)]*4;k.GetProcessTimes.restype=wintypes.BOOL;k.QueryFullProcessImageNameW.argtypes=[wintypes.HANDLE,wintypes.DWORD,wintypes.LPWSTR,ctypes.POINTER(wintypes.DWORD)];k.QueryFullProcessImageNameW.restype=wintypes.BOOL
def times(h):
 c,e,x,y=(wintypes.FILETIME() for _ in range(4));ok=k.GetProcessTimes(int(h),ctypes.byref(c),ctypes.byref(e),ctypes.byref(x),ctypes.byref(y));f=lambda v:(v.dwHighDateTime<<32)|v.dwLowDateTime;return {"ok":bool(ok),"created":str(f(c)) if ok else None,"exited":str(f(e)) if ok else None}
def image(h):
 b=ctypes.create_unicode_buffer(32768);n=wintypes.DWORD(len(b));return b.value if k.QueryFullProcessImageNameW(int(h),0,b,ctypes.byref(n)) else None
class Meter:
 def __init__(self):self.events=[]
 def reserve(self,**kw):self.events.append(kw)
result={"schema":"r56-sdk-section-chain-role/1","state":"UNKNOWN","role":role,"pid":os.getpid(),"formal_native_starts":0,"formal_admission_calls":0,"driver_main_calls":0};dup=None;child=None;closed=False
try:
 flags=wintypes.DWORD();assert k.GetHandleInformation(handle,ctypes.byref(flags)) and flags.value&1;assert k.SetHandleInformation(handle,1,0);assert k.GetHandleInformation(handle,ctypes.byref(flags)) and not flags.value&1;result["inherited_then_cleared"]=True
 meter=Meter();reader=module.SDKSectionReader(abi,handle,meter);raw=reader.read_diagnostic(module.SDK_PATH,module.SDK_BYTES);assert hashlib.sha256(raw).hexdigest()==module.SDK_SHA and reader.state=="CONSUMED" and reader.pending is None and len(meter.events)==1;result.update(sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),reservation=meter.events[0],formal_ready=module.FORMAL_INTEGRATION_READY)
 if role!="L":
  nextrole="H" if role=="ROOT" else "L";value=wintypes.HANDLE();cur=k.GetCurrentProcess();assert k.DuplicateHandle(cur,handle,cur,ctypes.byref(value),4,True,0);dup=value.value;si=subprocess.STARTUPINFO();si.dwFlags|=subprocess.STARTF_USESHOWWINDOW;si.wShowWindow=0;si.lpAttributeList={"handle_list":[dup]};child=subprocess.Popen([str(PYTHON),"-I","-S","-B","-X","utf8",str(HERE/"chain_worker.py"),nextrole,str(dup)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,close_fds=True,startupinfo=si,creationflags=subprocess.CREATE_NO_WINDOW);row={"role":nextrole,"pid":child.pid,"initial":times(child._handle),"image":image(child._handle),"timeout_observed":False};to_close=dup;dup=None;row["parent_duplicate_close_returned"]=bool(k.CloseHandle(to_close));assert row["parent_duplicate_close_returned"]
  try:out,err=child.communicate(b"G",timeout=30)
  except subprocess.TimeoutExpired:row["timeout_observed"]=True;out,err=child.communicate()
  row.update(terminal=times(child._handle),exit_code=child.returncode,stdout_bytes=len(out),stdout_sha256=sha(out),stdout_b64=base64.b64encode(out).decode(),stderr_bytes=len(err),stderr_sha256=sha(err),stderr_b64=base64.b64encode(err).decode(),both_streams_eof_via_communicate=True);child._handle.Close();row["original_handle_close_returned"]=True;child=None;x,y=row["initial"],row["terminal"];row["same_original_identity"]=bool(x["ok"] and y["ok"] and x["created"]==y["created"] and x["exited"]=="0" and y["exited"] not in ("0",None));result["child"]=row
  if row["timeout_observed"] or row["exit_code"]!=0 or err or not row["same_original_identity"] or not row["image"] or row["image"].casefold()!=str(PYTHON).casefold():raise RuntimeError("CHILD_TERMINAL_UNCONFIRMED")
  decoded=json.loads(out);assert decoded["state"]=="PASS_SCOPED_CHAIN" and decoded["role"]==nextrole
 result["state"]="PASS_SCOPED_CHAIN"
except BaseException as ex:result.update(state="UNKNOWN_OR_FAIL",error_type=type(ex).__name__,error=str(ex)[:500])
finally:
 if child is not None:
  try:
   if child.poll() is None and child.stdin is not None:child.stdin.close();child.stdin=None
   out,err=child.communicate();result["cleanup_child"]={"exit_code":child.returncode,"stdout_b64":base64.b64encode(out).decode(),"stderr_b64":base64.b64encode(err).decode(),"terminal":times(child._handle)};child._handle.Close();result["cleanup_child"]["handle_closed"]=True
  except BaseException as ex:result["cleanup_child_error"]=type(ex).__name__;result["state"]="UNKNOWN_CLEANUP"
 if dup is not None:
  ok=bool(k.CloseHandle(dup));result["cleanup_duplicate_closed"]=ok
  if not ok:result["state"]="UNKNOWN_CLEANUP"
 result["section_handle_closed"]=bool(k.CloseHandle(handle));closed=result["section_handle_closed"]
 if not closed:result["state"]="UNKNOWN_CLEANUP"
 result["scope"]="diagnostic role name only; unprotected Python code, no SDK execution, no real ROOT/H/L or formal admission"
print(json.dumps(result,separators=(",",":"),ensure_ascii=True),flush=True)
raise SystemExit(0 if result["state"]=="PASS_SCOPED_CHAIN" else 1)
