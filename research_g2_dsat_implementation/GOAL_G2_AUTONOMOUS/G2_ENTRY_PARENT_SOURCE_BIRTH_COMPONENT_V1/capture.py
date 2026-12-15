from pathlib import Path
from hashlib import sha256
from ctypes import wintypes
import ctypes,json,os,subprocess,traceback,sys
r=Path(__file__).resolve().parent;cfg=json.loads((r/'build.json').read_bytes());p=r/'birth_fixture.exe';assert sha256(p.read_bytes()).hexdigest()==cfg['exe_sha256']
def fresh(p,b):
 with p.open('xb') as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
def journal(x):
 b=(json.dumps(x,separators=(',',':'))+'\n').encode()
 with (r/'capture.jsonl').open('ab',buffering=0) as f:assert f.write(b)==len(b);os.fsync(f.fileno())
assert not (r/'capture.jsonl').exists() and not (r/'terminal.json').exists();res={'schema':'g2-root-birth-provider-move-component/1','state':'UNKNOWN','formal_Native_starts':0,'synthetic_component_starts':0}
try:
 journal({'state':'CREATE_ABOUT_TO_BEGIN','source_sha256':cfg['exe_sha256']})
 proc=subprocess.Popen([str(p),'--fixture'],cwd=r,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW);res['synthetic_component_starts']=1
 get=ctypes.WinDLL('kernel32',use_last_error=True).GetProcessTimes;get.argtypes=[wintypes.HANDLE]+[ctypes.POINTER(wintypes.FILETIME)]*4;get.restype=wintypes.BOOL
 def times():
  f=[wintypes.FILETIME() for _ in range(4)]
  if not get(int(proc._handle),*(ctypes.byref(x) for x in f)):raise ctypes.WinError(ctypes.get_last_error())
  return tuple(x.dwLowDateTime|(x.dwHighDateTime<<32) for x in f[:2])
 born,_=times();journal({'state':'ORIGINAL_CREATED','pid':proc.pid,'created':str(born)})
 try:out,err=proc.communicate(timeout=30)
 except subprocess.TimeoutExpired:
  journal({'state':'ORIGINAL_RETAINED_UNKNOWN','pid':proc.pid});out,err=proc.communicate()
 born2,end=times();assert born==born2 and end>=born>0
 fresh(r/'stdout.raw',out);fresh(r/'stderr.raw',err);actual=json.loads(out);res.update(holder_terminal={'pid':proc.pid,'created':str(born),'exited':str(end),'exit':proc.returncode,'same_original_handle':True,'stdout_eof':proc.stdout.closed,'stderr_eof':proc.stderr.closed},actual=actual)
 assert proc.returncode==0 and not err and actual['state']=='PASS' and actual['whitelist']==39 and actual['parent_alias_rejected'] and actual['parent_close_gate_rejected'] and actual['formal_starts']==0
 res['state']='PASS_SYNTHETIC_39_HANDLE_JOB_BIRTH'
except BaseException as e:res['issue']={'type':type(e).__name__,'args':repr(e.args),'traceback':traceback.format_exc()}
finally:
 journal({'state':'FINAL','result':res['state']});fresh(r/'terminal.json',(json.dumps(res,indent=2)+'\n').encode())
print(json.dumps({'state':res['state'],'issue':res.get('issue'),'actual':res.get('actual')}));sys.exit(0 if res['state']=='PASS_SYNTHETIC_39_HANDLE_JOB_BIRTH' else 2)
