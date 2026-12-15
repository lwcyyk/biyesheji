from pathlib import Path
from ctypes import wintypes as w
import ctypes,hashlib,json,os,threading,time
r=Path(__file__).resolve().parent;prior=r.parent/'R56_ROOT_MANIFEST_BOOTSTRAP_COMPONENT_V1';j=r/'disposition.journal.jsonl';assert not j.exists()
def log(x):
 with j.open('ab',buffering=0) as f:f.write((json.dumps(x,separators=(',',':'))+'\n').encode());os.fsync(f.fileno())
k=ctypes.WinDLL('kernel32',use_last_error=True);k.OpenProcess.argtypes=[w.DWORD,w.BOOL,w.DWORD];k.OpenProcess.restype=w.HANDLE;k.GetProcessTimes.argtypes=[w.HANDLE]+[ctypes.POINTER(w.FILETIME)]*4;k.GetProcessTimes.restype=w.BOOL;k.GetProcessId.argtypes=[w.HANDLE];k.GetProcessId.restype=w.DWORD;k.GetExitCodeProcess.argtypes=[w.HANDLE,ctypes.POINTER(w.DWORD)];k.GetExitCodeProcess.restype=w.BOOL;k.WaitForSingleObject.argtypes=[w.HANDLE,w.DWORD];k.WaitForSingleObject.restype=w.DWORD;k.GetCurrentProcess.argtypes=[];k.GetCurrentProcess.restype=w.HANDLE;k.DuplicateHandle.argtypes=[w.HANDLE,w.HANDLE,w.HANDLE,ctypes.POINTER(w.HANDLE),w.DWORD,w.BOOL,w.DWORD];k.DuplicateHandle.restype=w.BOOL;k.PeekNamedPipe.argtypes=[w.HANDLE,ctypes.c_void_p,w.DWORD,ctypes.POINTER(w.DWORD),ctypes.POINTER(w.DWORD),ctypes.c_void_p];k.PeekNamedPipe.restype=w.BOOL;k.ReadFile.argtypes=[w.HANDLE,ctypes.c_void_p,w.DWORD,ctypes.POINTER(w.DWORD),ctypes.c_void_p];k.ReadFile.restype=w.BOOL;k.CreateFileW.argtypes=[w.LPCWSTR,w.DWORD,w.DWORD,ctypes.c_void_p,w.DWORD,w.DWORD,w.HANDLE];k.CreateFileW.restype=w.HANDLE;k.GetFileInformationByHandleEx.argtypes=[w.HANDLE,ctypes.c_int32,ctypes.c_void_p,w.DWORD];k.GetFileInformationByHandleEx.restype=w.BOOL;k.TerminateProcess.argtypes=[w.HANDLE,w.UINT];k.TerminateProcess.restype=w.BOOL;k.CloseHandle.argtypes=[w.HANDLE];k.CloseHandle.restype=w.BOOL
INVALID=ctypes.c_void_p(-1).value;owned=[];mutated=False;terminal=False

def ck(ok):
 if not ok:raise ctypes.WinError(ctypes.get_last_error())
def birth(h):
 t=[w.FILETIME() for _ in range(4)];ck(k.GetProcessTimes(h,*(ctypes.byref(x) for x in t)));return str(t[0].dwLowDateTime|(t[0].dwHighDateTime<<32))
def open_owner(pid,expected):
 h=k.OpenProcess(0x101440,False,pid)
 if not h:raise ctypes.WinError(ctypes.get_last_error())
 owned.append(int(h));assert birth(h)==expected;return h
def duplicate(owner,value):
 out=w.HANDLE();ck(k.DuplicateHandle(owner,value,k.GetCurrentProcess(),ctypes.byref(out),0,False,2));owned.append(int(out.value));return out.value
def status(h,pid,expected,wait_expected,code_expected):
 assert k.GetProcessId(h)==pid and birth(h)==expected and k.WaitForSingleObject(h,0)==wait_expected
 code=w.DWORD();ck(k.GetExitCodeProcess(h,ctypes.byref(code)));assert code.value==code_expected

def actual_read(h,amount):
 buf=ctypes.create_string_buffer(amount);got=w.DWORD();ctypes.set_last_error(0);ok=k.ReadFile(h,buf,amount,ctypes.byref(got),None);return bool(ok),ctypes.get_last_error() if not ok else 0,buf.raw[:got.value]
try:
 snapshot=(prior/'postbirth.peeked_error.raw').read_bytes();assert len(snapshot)==374 and hashlib.sha256(snapshot).hexdigest()=='37ceff0df052a02a9054291765150fd62f15259ec3c701c975e363e4701e4ccb'
 log({'state':'PREPARED','scope':'OWNED_SYNTHETIC_FIXTURE_ONLY','parent_pid':9504,'child_pid':8756,'snapshot_bytes':len(snapshot),'snapshot_sha256':hashlib.sha256(snapshot).hexdigest(),'no_formal_start':True})
 owner=open_owner(9504,'134404910021064765');outer=open_owner(17804,'134404910019339416');child=duplicate(owner,608);parent=duplicate(outer,452)
 status(child,8756,'134404910022469733',0,1);status(parent,9504,'134404910021064765',258,259)
 p0=duplicate(owner,580);p1=duplicate(owner,592);available=w.DWORD();ck(k.PeekNamedPipe(p1,None,0,None,ctypes.byref(available),None));assert available.value==374
 guard=k.CreateFileW(str(prior/'postbirth_bootstrap.raw'),0x80020080,1,None,3,0x00200000,None)
 if guard==INVALID:raise ctypes.WinError(ctypes.get_last_error())
 owned.append(int(guard));ident=ctypes.create_string_buffer(24);ck(k.GetFileInformationByHandleEx(guard,18,ident,24));fid=f"{int.from_bytes(ident.raw[:8],'little'):016x}"+ident.raw[8:].hex();assert fid=='ea66413a6641093125e21b00000001000000000000000000'
 ok,error,raw=actual_read(guard,64);assert ok and len(raw)==64 and raw==hashlib.sha256((prior/'postbirth_manifest.json').read_bytes()).hexdigest().encode();ok,error,tail=actual_read(guard,1);assert ok and not tail
 log({'state':'ORIGINAL_OBJECTS_ACQUIRED','parent_identity_verified':True,'child_terminal_verified':True,'bootstrap_identity':fid,'guard_held':True,'pipe_580_and_592_attribution':'CANDIDATE'})
 log({'state':'PIPE_580_READ_ABOUT_TO_BEGIN','requested':1});mutated=True;ok,error,raw0=actual_read(p0,1)
 with (r/'pipe_580.raw').open('xb') as f:f.write(raw0);f.flush();os.fsync(f.fileno())
 log({'state':'PIPE_580_READ_RETURNED','ok':ok,'error':error,'returned':len(raw0)});assert not ok and error==109 and not raw0
 log({'state':'PIPE_592_READ_ABOUT_TO_BEGIN','requested':374,'preserved_prepeek_sha256':hashlib.sha256(snapshot).hexdigest()});ok,error,raw1=actual_read(p1,374)
 with (r/'pipe_592.raw').open('xb') as f:f.write(raw1);f.flush();os.fsync(f.fileno())
 log({'state':'PIPE_592_READ_RETURNED','ok':ok,'error':error,'returned':len(raw1),'sha256':hashlib.sha256(raw1).hexdigest()});assert ok and raw1==snapshot
 log({'state':'PIPE_592_EOF_READ_ABOUT_TO_BEGIN','requested':1});ok,error,tail=actual_read(p1,1);log({'state':'PIPE_592_EOF_READ_RETURNED','ok':ok,'error':error,'returned':len(tail)});assert not ok and error==109 and not tail
 # Only this authenticated, parked fixture parent is stopped; no experiment is restarted.
 status(child,8756,'134404910022469733',0,1);status(parent,9504,'134404910021064765',258,259)
 log({'state':'FIXTURE_PARENT_STOP_ABOUT_TO_BEGIN','pid':9504,'reason':'streams_captured_child_terminal_original_object_retained','termination_code':1380929364})
 ck(k.TerminateProcess(parent,1380929364));log({'state':'FIXTURE_PARENT_STOP_RETURNED'});wait=k.WaitForSingleObject(parent,5000);assert wait==0
 code=w.DWORD();ck(k.GetExitCodeProcess(parent,ctypes.byref(code)));assert code.value==1380929364;status(child,8756,'134404910022469733',0,1);terminal=True
 log({'state':'FIXTURE_PARENT_TERMINAL','wait':int(wait),'exit_code':int(code.value),'child_original_object_still_held':True})
 while owned:
  h=owned.pop();ck(k.CloseHandle(h))
 result={'state':'DISPOSED_FIXTURE_WITH_UNKNOWN_HISTORY_PRESERVED','parent_pid':9504,'parent_exit':int(code.value),'child_pid':8756,'child_exit':1,'pipe_580_bytes':0,'pipe_580_eof_error':109,'pipe_592_bytes':len(raw1),'pipe_592_sha256':hashlib.sha256(raw1).hexdigest(),'pipe_592_eof_error':109,'pipe_attribution':'CANDIDATE_ONLY','bootstrap_identity':fid,'all_acquired_handles_close_returned':True,'historical_fixture_state':'UNKNOWN','automatic_reruns':0,'formal_starts':0}
 with (r/'disposition.terminal.json').open('xb') as f:f.write((json.dumps(result,indent=2)+'\n').encode());f.flush();os.fsync(f.fileno())
 print(json.dumps(result,separators=(',',':')))
except BaseException as e:
 log({'state':'DISPOSITION_UNKNOWN_RETAINED','issue':repr(e),'after_pipe_consumption':mutated,'parent_terminal':terminal});print('DISPOSITION_UNKNOWN_RETAINED',flush=True);threading.Event().wait()
