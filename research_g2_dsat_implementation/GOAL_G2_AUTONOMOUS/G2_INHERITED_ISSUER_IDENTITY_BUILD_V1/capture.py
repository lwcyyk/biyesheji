from pathlib import Path
from ctypes import wintypes as w
import ctypes,hashlib,json,os,subprocess,sys,traceback
r=Path(__file__).resolve().parent;cfg=json.loads((r/'build_v2.json').read_bytes());exe=r/'fixture_v2.exe';assert exe.stat().st_size==cfg['exe_bytes'] and hashlib.sha256(exe.read_bytes()).hexdigest()==cfg['exe_sha256']
k=ctypes.WinDLL('kernel32',use_last_error=True)
k.OpenProcess.argtypes=[w.DWORD,w.BOOL,w.DWORD];k.OpenProcess.restype=w.HANDLE;k.CloseHandle.argtypes=[w.HANDLE];k.CloseHandle.restype=w.BOOL;k.GetProcessTimes.argtypes=[w.HANDLE]+[ctypes.POINTER(w.FILETIME)]*4;k.GetProcessTimes.restype=w.BOOL;k.IsProcessInJob.argtypes=[w.HANDLE,w.HANDLE,ctypes.POINTER(w.BOOL)];k.IsProcessInJob.restype=w.BOOL;k.WaitForSingleObject.argtypes=[w.HANDLE,w.DWORD];k.WaitForSingleObject.restype=w.DWORD
def fresh(p,b):
 with p.open('xb') as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
def note(x):
 with (r/'capture.jsonl').open('ab',buffering=0) as f:f.write((json.dumps(x)+'\n').encode());os.fsync(f.fileno())
def times(h):
 v=[w.FILETIME() for _ in range(4)];assert k.GetProcessTimes(h,*(ctypes.byref(x) for x in v));return tuple(x.dwLowDateTime+(x.dwHighDateTime<<32) for x in v[:2])
assert not (r/'capture.jsonl').exists() and not (r/'terminal.json').exists();hs=[];res={'state':'UNKNOWN','formal_Native_starts':0,'fixture_starts':0,'target_pid':14132,'target_created':'134401493420937842'}
try:
 for access in (0x100000,0x101000,0x101000):
  h=k.OpenProcess(access,True,14132)
  if not h:raise ctypes.WinError(ctypes.get_last_error())
  hs.append(int(h))
 assert len(set(hs))==3
 born,end=times(hs[2]);assert str(born)==res['target_created'] and end==0 and k.WaitForSingleObject(hs[2],0)==258
 member=w.BOOL();assert k.IsProcessInJob(hs[2],None,ctypes.byref(member)) and not member.value
 startup=subprocess.STARTUPINFO();startup.lpAttributeList={'handle_list':hs}
 args=[str(exe),'14132',str(born),*(str(x) for x in hs),r'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe']
 note({'state':'CREATE_ABOUT_TO_BEGIN','exe_sha256':cfg['exe_sha256'],'target_pid':14132,'target_created':str(born),'inherited_count':3})
 proc=subprocess.Popen(args,cwd=r,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,startupinfo=startup,close_fds=True,creationflags=subprocess.CREATE_NO_WINDOW);res['fixture_starts']=1
 cborn,_=times(proc._handle);note({'state':'ORIGINAL_CREATED','pid':proc.pid,'created':str(cborn)})
 try:out,err=proc.communicate(timeout=30)
 except subprocess.TimeoutExpired:
  note({'state':'UNKNOWN_ORIGINAL_HANDLE_RETAINED','pid':proc.pid});print('UNKNOWN_ORIGINAL_HANDLE_RETAINED',flush=True);out,err=proc.communicate()
 cborn2,cend=times(proc._handle);assert cborn==cborn2 and cend>=cborn>0
 after_born,after_end=times(hs[2]);target_live=k.WaitForSingleObject(hs[2],0)==258 and after_born==born and after_end==0
 fresh(r/'stdout.raw',out);fresh(r/'stderr.raw',err);actual=json.loads(out);res.update(actual=actual,target_live_after=target_live,terminal={'pid':proc.pid,'created':str(cborn),'exited':str(cend),'exit':proc.returncode,'same_original_handle':True,'stdout_eof':proc.stdout.closed,'stderr_eof':proc.stderr.closed})
 assert proc.returncode==0 and not err and actual['state']=='PASS' and target_live and actual['weak_rejected'] and actual['wrong_birth_rejected'] and actual['actual_accepted'] and actual['inherit_cleared'] and actual['still_live'] and actual['no_job'] and actual['known_handles']==0 and actual['formal_starts']==0
 res['state']='PASS_INHERITED_PROCESS_HANDLE_IDENTITY_ONLY'
except BaseException as e:res['issue']={'type':type(e).__name__,'args':repr(e.args),'traceback':traceback.format_exc()}
finally:
 closes=[bool(k.CloseHandle(h)) for h in hs];res['parent_handle_closes']=closes
 if not all(closes):res['state']='UNKNOWN_PARENT_CLOSE'
 note({'state':'FINAL','result':res['state']});fresh(r/'terminal.json',(json.dumps(res,indent=2)+'\n').encode())
print(json.dumps({'state':res['state'],'actual':res.get('actual'),'issue':res.get('issue')}));sys.exit(0 if res['state']=='PASS_INHERITED_PROCESS_HANDLE_IDENTITY_ONLY' else 2)
