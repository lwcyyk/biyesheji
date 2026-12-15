from pathlib import Path
from ctypes import wintypes as w
import ctypes,hashlib,json,os,subprocess,sys,traceback
r=Path(__file__).resolve().parent;b=json.loads((r/'builds.json').read_bytes());k=ctypes.WinDLL('kernel32',use_last_error=True);k.GetProcessTimes.argtypes=[w.HANDLE]+[ctypes.POINTER(w.FILETIME)]*4;k.GetProcessTimes.restype=w.BOOL
def times(h):
 x=[w.FILETIME() for _ in range(4)];assert k.GetProcessTimes(h,*(ctypes.byref(y) for y in x));return tuple(y.dwLowDateTime+(y.dwHighDateTime<<32) for y in x[:2])
def fresh(p,data):
 with p.open('xb') as f:assert f.write(data)==len(data);f.flush();os.fsync(f.fileno())
def note(x):
 with (r/'verify.journal.jsonl').open('ab',buffering=0) as f:f.write((json.dumps(x)+'\n').encode());os.fsync(f.fileno())
assert not (r/'verify.journal.jsonl').exists();rows=[];result={'state':'UNKNOWN','formal_Native_starts':0,'cases':rows}
cases=[('S_selftest',b['supervisor'],'--selftest',0),('S_meter',b['supervisor'],'--meter-selftest',0),('S_missing',b['supervisor'],'--run',2),('Root_missing',b['root'],'--observe',2),('Entry_admission',b['entry'][0],'--admission-selftest',0),('Entry_allocation',b['entry'][0],'--dispatch-allocation-selftest',0),('Entry_release_component',b['entry'][1],'--component-shape',2),('Entry_release_missing',b['entry'][1],'--dispatch-protected-plan',2)]
try:
 for name,cfg,arg,expected in cases:
  exe=(r/('entry' if cfg['label'] in ('diagnostic','release') else cfg['label'])/(cfg['label']+'.exe'));assert hashlib.sha256(exe.read_bytes()).hexdigest()==cfg['sha256'];note({'state':'CREATE_ABOUT_TO_BEGIN','case':name,'exe_sha256':cfg['sha256']});p=subprocess.Popen([str(exe),arg],cwd=r,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW);born,_=times(p._handle);note({'state':'ORIGINAL_CREATED','case':name,'pid':p.pid,'created':str(born)})
  try:out,err=p.communicate(timeout=30)
  except subprocess.TimeoutExpired:
   note({'state':'UNKNOWN_ORIGINAL_HANDLE_RETAINED','case':name,'pid':p.pid});print('UNKNOWN_ORIGINAL_HANDLE_RETAINED',flush=True);out,err=p.communicate()
  again,end=times(p._handle);assert again==born and end>=born;fresh(r/(name+'.stdout.raw'),out);fresh(r/(name+'.stderr.raw'),err);row={'case':name,'pid':p.pid,'created':str(born),'exited':str(end),'exit':p.returncode,'stdout_eof':p.stdout.closed,'stderr_eof':p.stderr.closed,'same_original_handle':True,'stdout_bytes':len(out),'stderr_bytes':len(err)};rows.append(row);note({'state':'ORIGINAL_TERMINAL','case':name,'pid':p.pid,'exit':p.returncode})
  assert p.returncode==expected and not err
  if expected==0:
   d=json.loads(out);assert b'PASS' in out and (d.get('formal_starts')==0 or d.get('formal_P_create_issued') is False)
  else:assert not out
 result['state']='PASS_SELFTESTS_AND_DENIALS_ONLY'
except BaseException as e:result['issue']={'type':type(e).__name__,'args':repr(e.args),'traceback':traceback.format_exc()}
finally:note({'state':'FINAL','result':result['state']});fresh(r/'verify.terminal.json',(json.dumps(result,indent=2)+'\n').encode())
print(json.dumps({'state':result['state'],'cases':rows,'issue':result.get('issue')}));sys.exit(0 if result['state']=='PASS_SELFTESTS_AND_DENIALS_ONLY' else 2)
