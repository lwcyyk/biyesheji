from pathlib import Path
from hashlib import sha256
from ctypes import wintypes
import ctypes,json,os,subprocess,traceback,sys
r=Path(__file__).resolve().parent;cfg=json.loads((r/'build.json').read_bytes())[0];p=Path(cfg['exe']);assert p.stat().st_size==cfg['bytes'] and sha256(p.read_bytes()).hexdigest()==cfg['sha256']
def fresh(p,b):
 with p.open('xb') as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
def journal(x):
 b=(json.dumps(x,separators=(',',':'))+'\n').encode()
 with (r/'capture.jsonl').open('ab',buffering=0) as f:assert f.write(b)==len(b);os.fsync(f.fileno())
assert not (r/'capture.jsonl').exists() and not (r/'terminal.json').exists();res={'schema':'g2-entry-issuer-process-identity-component/1','state':'UNKNOWN','formal_Native_starts':0,'component_starts':0,'target_pid':14132}
try:
 assert ctypes.windll.shell32.IsUserAnAdmin()!=0
 journal({'state':'CREATE_ABOUT_TO_BEGIN','source_sha256':cfg['sha256']})
 proc=subprocess.Popen([str(p),'--issuer-identity-component','14132','134401493420937842',r'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe'],cwd=r,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW);res['component_starts']=1
 get=ctypes.WinDLL('kernel32',use_last_error=True).GetProcessTimes;get.argtypes=[wintypes.HANDLE]+[ctypes.POINTER(wintypes.FILETIME)]*4;get.restype=wintypes.BOOL
 def times():
  f=[wintypes.FILETIME() for _ in range(4)]
  if not get(int(proc._handle),*(ctypes.byref(x) for x in f)):raise ctypes.WinError(ctypes.get_last_error())
  return tuple(x.dwLowDateTime|(x.dwHighDateTime<<32) for x in f[:2])
 born,_=times();journal({'state':'ORIGINAL_CREATED','pid':proc.pid,'created':str(born)})
 out,err=proc.communicate(timeout=30);born2,end=times();assert born==born2 and end>=born>0
 fresh(r/'stdout.raw',out);fresh(r/'stderr.raw',err);actual=json.loads(out);res.update(component_terminal={'pid':proc.pid,'created':str(born),'exited':str(end),'exit':proc.returncode,'same_original_handle':True,'stdout_eof':proc.stdout.closed,'stderr_eof':proc.stderr.closed},actual=actual)
 assert proc.returncode==0 and not err and actual['state']=='PASS' and actual['wrong_birth_rejected'] and actual['actual_instance_accepted'] and actual['no_job'] and actual['known_handles']==0 and actual['formal_starts']==0
 res['state']='PASS_EXISTING_CONSOLE_PROCESS_IDENTITY_ONLY'
except BaseException as e:res['issue']={'type':type(e).__name__,'args':repr(e.args),'traceback':traceback.format_exc()}
finally:
 journal({'state':'FINAL','result':res['state']});fresh(r/'terminal.json',(json.dumps(res,indent=2)+'\n').encode())
print(json.dumps({'state':res['state'],'issue':res.get('issue'),'actual':res.get('actual')}));sys.exit(0 if res['state']=='PASS_EXISTING_CONSOLE_PROCESS_IDENTITY_ONLY' else 2)
