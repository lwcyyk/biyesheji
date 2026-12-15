from pathlib import Path
from ctypes import wintypes as w
import ctypes,hashlib,json,os,subprocess,sys,traceback
r=Path(__file__).resolve().parent;cfg=json.loads((r/'fixture_builds.json').read_bytes())[0];exe=r/'parent_witness_fixture.exe';assert exe.stat().st_size==cfg['bytes'] and hashlib.sha256(exe.read_bytes()).hexdigest()==cfg['sha256']
k=ctypes.WinDLL('kernel32',use_last_error=True);k.GetCurrentProcess.restype=w.HANDLE;k.GetProcessTimes.argtypes=[w.HANDLE]+[ctypes.POINTER(w.FILETIME)]*4;k.GetProcessTimes.restype=w.BOOL
def times(h):
 t=[w.FILETIME() for _ in range(4)];assert k.GetProcessTimes(h,*(ctypes.byref(x) for x in t));return tuple(x.dwLowDateTime+(x.dwHighDateTime<<32) for x in t[:2])
def fresh(p,b):
 with p.open('xb') as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
def note(x):
 with (r/'capture.jsonl').open('ab',buffering=0) as f:f.write((json.dumps(x)+'\n').encode());os.fsync(f.fileno())
assert not (r/'capture.jsonl').exists();res={'state':'UNKNOWN','formal_Native_starts':0,'fixture_starts':0}
try:
 born,end=times(k.GetCurrentProcess());assert end==0 and born>0;pid=os.getpid();note({'state':'CREATE_ABOUT_TO_BEGIN','parent_pid':pid,'parent_created':str(born),'exe_sha256':cfg['sha256']});proc=subprocess.Popen([str(exe),str(pid),str(born)],cwd=r,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW);res['fixture_starts']=1
 cborn,_=times(proc._handle);note({'state':'ORIGINAL_CREATED','pid':proc.pid,'created':str(cborn)})
 try:out,err=proc.communicate(timeout=30)
 except subprocess.TimeoutExpired:
  note({'state':'UNKNOWN_ORIGINAL_HANDLE_RETAINED','pid':proc.pid});print('UNKNOWN_ORIGINAL_HANDLE_RETAINED',flush=True);out,err=proc.communicate()
 cborn2,cend=times(proc._handle);assert cborn==cborn2 and cend>=cborn>0;fresh(r/'stdout.raw',out);fresh(r/'stderr.raw',err);a=json.loads(out);res.update(actual=a,parent_pid=pid,parent_created=str(born),terminal={'pid':proc.pid,'created':str(cborn),'exited':str(cend),'exit':proc.returncode,'same_original_handle':True,'stdout_eof':proc.stdout.closed,'stderr_eof':proc.stderr.closed})
 assert proc.returncode==0 and not err and a['state']=='PASS' and a['actual_parent_accepted'] and a['other_parent_rejected'] and a['future_birth_rejected'] and int(a['parent_pid'])==pid and int(a['self_pid'])==proc.pid and int(a['self_created'])==cborn and a['query_returned'] and a['parent_checked'] and a['formal_starts']==0
 res['state']='PASS_PARENT_CHECK_COMPONENT_ONLY'
except BaseException as e:res['issue']={'type':type(e).__name__,'args':repr(e.args),'traceback':traceback.format_exc()}
finally:note({'state':'FINAL','result':res['state']});fresh(r/'terminal.json',(json.dumps(res,indent=2)+'\n').encode())
print(json.dumps({'state':res['state'],'actual':res.get('actual'),'issue':res.get('issue')}));sys.exit(0 if res['state']=='PASS_PARENT_CHECK_COMPONENT_ONLY' else 2)
