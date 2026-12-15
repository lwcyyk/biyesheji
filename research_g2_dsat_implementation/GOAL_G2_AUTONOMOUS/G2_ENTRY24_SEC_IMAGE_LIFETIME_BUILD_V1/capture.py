from pathlib import Path
from ctypes import wintypes as w
import ctypes,hashlib,json,os,subprocess,sys,traceback
r=Path(__file__).resolve().parent;probe=r/'probe.py';assert not any((r/x).exists() for x in ['capture.jsonl','terminal.json']);k=ctypes.WinDLL('kernel32',use_last_error=True);k.GetProcessTimes.argtypes=[w.HANDLE]+[ctypes.POINTER(w.FILETIME)]*4;k.GetProcessTimes.restype=w.BOOL
def times(h):
 fs=[w.FILETIME() for _ in range(4)];assert k.GetProcessTimes(h,*(ctypes.byref(x) for x in fs));return tuple(x.dwLowDateTime+(x.dwHighDateTime<<32) for x in fs[:2])
def fresh(p,b):
 with p.open('xb') as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
def note(x):
 with (r/'capture.jsonl').open('ab',buffering=0) as f:f.write((json.dumps(x)+'\n').encode());os.fsync(f.fileno())
res={'state':'UNKNOWN','formal_Native_starts':0,'fixture_starts':0,'probe_sha256':hashlib.sha256(probe.read_bytes()).hexdigest(),'python_path':sys.executable}
try:
 note({'state':'CREATE_ABOUT_TO_BEGIN','probe_sha256':res['probe_sha256']});p=subprocess.Popen([sys.executable,'-I','-S','-B','-X','utf8',str(probe)],cwd=r,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW);res['fixture_starts']=1;born,_=times(p._handle);note({'state':'ORIGINAL_CREATED','pid':p.pid,'created':str(born)})
 try:out,err=p.communicate(timeout=30)
 except subprocess.TimeoutExpired:
  note({'state':'UNKNOWN_ORIGINAL_HANDLE_RETAINED','pid':p.pid});print('UNKNOWN_ORIGINAL_HANDLE_RETAINED',flush=True);out,err=p.communicate()
 again,end=times(p._handle);assert again==born and end>=born;fresh(r/'stdout.raw',out);fresh(r/'stderr.raw',err);res['terminal']={'pid':p.pid,'created':str(born),'exited':str(end),'exit':p.returncode,'stdout_eof':p.stdout.closed,'stderr_eof':p.stderr.closed,'same_original_handle':True};data=json.loads(out);res['actual']=data
 assert p.returncode==0 and not err and data['state']=='PASS_ENTRY24_IMAGE_LIFETIME_COMPONENT' and data['compare_status']=='00000000' and data['source']==data['source_final'] and sum(x['bytes'] for x in data['regions'])==data['pe_size_of_image'] and len(data['snapshots'])==5 and all(x['returned'] for x in data['cleanup']) and data['formal_Native_starts']==data['job_creations']==data['credentials_read']==0
 res['state']='PASS_ENTRY24_SEC_IMAGE_LIFETIME_ONLY'
except BaseException as e:res['issue']={'type':type(e).__name__,'args':repr(e.args),'traceback':traceback.format_exc()}
finally:note({'state':'FINAL','result':res['state']});fresh(r/'terminal.json',(json.dumps(res,indent=2)+'\n').encode())
print(json.dumps({'state':res['state'],'actual':res.get('actual'),'issue':res.get('issue')}));sys.exit(0 if res['state']=='PASS_ENTRY24_SEC_IMAGE_LIFETIME_ONLY' else 2)
