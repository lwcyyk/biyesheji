from pathlib import Path
from hashlib import sha256
from ctypes import wintypes
import ctypes,json,os,subprocess,sys,traceback
r=Path(__file__).resolve().parent
build=json.loads((r/'build.json').read_bytes()); assert len(build)==4
for row in build:
 p=Path(row['exe']);assert p.stat().st_size==row['bytes'] and sha256(p.read_bytes()).hexdigest()==row['sha256']
def fresh(p,b):
 with p.open('xb') as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
def journal(o):
 b=(json.dumps(o,separators=(',',':'))+'\n').encode()
 with (r/'capture.jsonl').open('ab',buffering=0) as f:assert f.write(b)==len(b);os.fsync(f.fileno())
assert not (r/'capture.jsonl').exists() and not (r/'terminal.json').exists()
result={'schema':'g2-entry-root-supervisor-ten-provider-chain-component/1','state':'UNKNOWN','component_starts':0,'formal_starts':0,'native_probe_starts':0,'new_jobs':0}
try:
 journal({'state':'CREATE_ABOUT_TO_BEGIN','exe_sha256':build[3]['sha256']})
 p=subprocess.Popen([build[3]['exe'],build[0]['sha256'],build[1]['sha256'],build[2]['sha256']],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW,cwd=r);result['component_starts']=1
 get=ctypes.WinDLL('kernel32',use_last_error=True).GetProcessTimes;get.argtypes=[wintypes.HANDLE]+[ctypes.POINTER(wintypes.FILETIME)]*4;get.restype=wintypes.BOOL
 def times():
  x=[wintypes.FILETIME() for _ in range(4)]
  if not get(int(p._handle),*(ctypes.byref(v) for v in x)):raise ctypes.WinError(ctypes.get_last_error())
  return tuple(v.dwLowDateTime|(v.dwHighDateTime<<32) for v in x[:2])
 born,_=times();journal({'state':'ORIGINAL_CREATED','pid':p.pid,'created':str(born)})
 out,err=p.communicate(timeout=30);born2,ended=times();assert born==born2 and ended>=born>0
 fresh(r/'stdout.raw',out);fresh(r/'stderr.raw',err);actual=json.loads(out)
 result.update(observer_terminal={'pid':p.pid,'created':str(born),'exited':str(ended),'exit':p.returncode,'same_original_handle':True,'stdout_eof':p.stdout.closed,'stderr_eof':p.stderr.closed},actual=actual)
 assert p.returncode==0 and not err and actual['passed'] and actual['formal_starts']==0 and actual['live_handles']==0
 result['state']='PASS_FIVE_THREE_ROLE_CASES'
except BaseException as e:result['issue']={'type':type(e).__name__,'args':repr(e.args),'traceback':traceback.format_exc()}
finally:
 journal({'state':'FINAL','result':result['state']});fresh(r/'terminal.json',(json.dumps(result,indent=2)+'\n').encode())
print(json.dumps({'state':result['state'],'issue':result.get('issue'),'actual':result.get('actual')}));sys.exit(0 if result['state']=='PASS_FIVE_THREE_ROLE_CASES' else 2)
