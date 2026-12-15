from pathlib import Path
from ctypes import wintypes as w
import ctypes,hashlib,json,os,subprocess,sys,traceback
mode=sys.argv[1] if len(sys.argv)==2 else '';assert mode in ('call','direct','hard')
r=Path(__file__).resolve().parent;cfg=json.loads((r/'time_window_build.json').read_bytes());exe=r/'time_window.exe';assert hashlib.sha256(exe.read_bytes()).hexdigest()==cfg['sha256']
k=ctypes.WinDLL('kernel32',use_last_error=True)
class SA(ctypes.Structure):_fields_=[('nLength',w.DWORD),('lpSecurityDescriptor',ctypes.c_void_p),('bInheritHandle',w.BOOL)]
k.OpenProcess.argtypes=[w.DWORD,w.BOOL,w.DWORD];k.OpenProcess.restype=w.HANDLE;k.CreateEventW.argtypes=[ctypes.POINTER(SA),w.BOOL,w.BOOL,w.LPCWSTR];k.CreateEventW.restype=w.HANDLE;k.CloseHandle.argtypes=[w.HANDLE];k.CloseHandle.restype=w.BOOL;k.GetCurrentProcess.restype=w.HANDLE;k.GetProcessTimes.argtypes=[w.HANDLE]+[ctypes.POINTER(w.FILETIME)]*4;k.GetProcessTimes.restype=w.BOOL
def times(h):
 fs=[w.FILETIME() for _ in range(4)];assert k.GetProcessTimes(h,*(ctypes.byref(x) for x in fs));return tuple(x.dwLowDateTime+(x.dwHighDateTime<<32) for x in fs[:2])
def fresh(p,b):
 with p.open('xb') as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
def note(x):
 with (r/(mode+'.capture.jsonl')).open('ab',buffering=0) as f:f.write((json.dumps(x)+'\n').encode());os.fsync(f.fileno())
assert not (r/(mode+'.capture.jsonl')).exists();handles=[];res={'state':'UNKNOWN','formal_Native_starts':0,'fixture_starts':0}
try:
 born,end=times(k.GetCurrentProcess());assert born and not end;pid=os.getpid();h=k.OpenProcess(0x101000,True,pid)
 if not h:raise ctypes.WinError(ctypes.get_last_error())
 handles.append(int(h));attrs=SA(ctypes.sizeof(SA),None,True)
 for _ in range(22):
  h=k.CreateEventW(ctypes.byref(attrs),False,False,None)
  if not h:raise ctypes.WinError(ctypes.get_last_error())
  handles.append(int(h))
 assert len(handles)==len(set(handles))==23
 startup=subprocess.STARTUPINFO();startup.lpAttributeList={'handle_list':handles}
 args=[str(exe),('--work-direct' if mode=='direct' else '--hard' if mode=='hard' else '--work-call'),'--source-issuer',str(pid),str(born),str(handles[0]),'--formal-providers',*(str(x) for x in handles[1:])];assert len(args)==29
 note({'state':'CREATE_ABOUT_TO_BEGIN','parent_pid':pid,'parent_created':str(born),'inherited_count':23,'source_sha256':cfg['sha256']});p=subprocess.Popen(args,cwd=r,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,startupinfo=startup,close_fds=True,creationflags=subprocess.CREATE_NO_WINDOW);res['fixture_starts']=1;cborn,_=times(p._handle);note({'state':'ORIGINAL_CREATED','pid':p.pid,'created':str(cborn)})
 try:out,err=p.communicate(timeout=30)
 except subprocess.TimeoutExpired:
  note({'state':'UNKNOWN_ORIGINAL_HANDLE_RETAINED','pid':p.pid});print('UNKNOWN_ORIGINAL_HANDLE_RETAINED',flush=True);out,err=p.communicate()
 again,end=times(p._handle);assert again==cborn and end>=cborn and p.returncode==0 and not err;d=json.loads(out);res.update(actual=d,terminal={'pid':p.pid,'created':str(cborn),'exited':str(end),'exit':p.returncode,'stdout_eof':p.stdout.closed,'stderr_eof':p.stderr.closed});fresh(r/(mode+'.stdout.raw'),out);fresh(r/(mode+'.stderr.raw'),err);assert d['state']=='PASS' and d['count']==23 and d['formal_starts']==0;assert (d['mode']=='HARD_EXPIRED' and d['closed']==0 and d['unresolved']==23 and d['uncertain']) if mode=='hard' else (d['mode']==('WORK_DIRECT' if mode=='direct' else 'WORK_CALL') and d['closed']==23 and d['unresolved']==0 and d['cutoff_rejected'] and d['no_counted_work_call'] and d['window_expired'] and int(d['cutoff_qpc'])>0 and not d['uncertain'] and d['tail_calls']==23);res['state']='PASS_TIME_WINDOW_BOUNDARY'
except BaseException as e:res['issue']={'type':type(e).__name__,'args':repr(e.args),'traceback':traceback.format_exc()}
finally:
 res['parent_handle_closes']=[bool(k.CloseHandle(h)) for h in handles]
 if not all(res['parent_handle_closes']):res['state']='UNKNOWN_PARENT_CLOSE'
 note({'state':'FINAL','result':res['state']});fresh(r/(mode+'.terminal.json'),(json.dumps(res,indent=2)+'\n').encode())
print(json.dumps({'state':res['state'],'actual':res.get('actual'),'issue':res.get('issue')}));sys.exit(0 if res['state']=='PASS_TIME_WINDOW_BOUNDARY' else 2)
