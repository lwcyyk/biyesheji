from pathlib import Path
from ctypes import wintypes as w
import ctypes,hashlib,json,os,subprocess,sys,traceback
r=Path(__file__).resolve().parent;cfg=json.loads((r/'build.json').read_bytes());setup=json.loads((r/'setup.json').read_bytes());exe=r/'fixture.exe';assert hashlib.sha256(exe.read_bytes()).hexdigest()==cfg['sha256'];k=ctypes.WinDLL('kernel32',use_last_error=True);k.GetProcessTimes.argtypes=[w.HANDLE]+[ctypes.POINTER(w.FILETIME)]*4;k.GetProcessTimes.restype=w.BOOL
def times(h):
 fs=[w.FILETIME() for _ in range(4)];assert k.GetProcessTimes(h,*(ctypes.byref(x) for x in fs));return tuple(x.dwLowDateTime+(x.dwHighDateTime<<32) for x in fs[:2])
def fresh(p,b):
 with p.open('xb') as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
def note(x):
 with (r/'capture.jsonl').open('ab',buffering=0) as f:f.write((json.dumps(x)+'\n').encode());os.fsync(f.fileno())
assert not (r/'capture.jsonl').exists();res={'state':'UNKNOWN','formal_Native_starts':0,'fixture_starts':0}
try:
 for v in [setup['source']]+setup['variants']:
  p=Path(v['path']);assert p.stat().st_size==v['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==v['sha256']
 args=[str(exe),setup['source']['sha256'],setup['variants'][0]['sha256'],setup['variants'][1]['sha256']];note({'state':'CREATE_ABOUT_TO_BEGIN','exe_sha256':cfg['sha256']});p=subprocess.Popen(args,cwd=r,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW);res['fixture_starts']=1;born,_=times(p._handle);note({'state':'ORIGINAL_CREATED','pid':p.pid,'created':str(born)})
 try:out,err=p.communicate(timeout=30)
 except subprocess.TimeoutExpired:
  note({'state':'UNKNOWN_ORIGINAL_HANDLE_RETAINED','pid':p.pid});print('UNKNOWN_ORIGINAL_HANDLE_RETAINED',flush=True);out,err=p.communicate()
 again,end=times(p._handle);assert again==born and end>=born;fresh(r/'stdout.raw',out);fresh(r/'stderr.raw',err);d=json.loads(out);res.update(actual=d,terminal={'pid':p.pid,'created':str(born),'exited':str(end),'exit':p.returncode,'stdout_eof':p.stdout.closed,'stderr_eof':p.stderr.closed,'same_original_handle':True});assert p.returncode==0 and not err and d['state']=='PASS' and d['total_source_requests']==1468422 and d['known_handles']==d['formal_starts']==0 and len(d['cases'])==6 and all(x['expected'] and x['source_requests']==244737 for x in d['cases']) and d['cases'][0]['work_calls']==5 and d['cases'][1]['work_calls']==6 and d['cases'][1]['verified_extent']==1449984 and all(x['verified_extent']==0 for x in d['cases'][2:]);res['state']='PASS_SINGLE_READ_PE_BOUND_COMPONENT_ONLY'
except BaseException as e:res['issue']={'type':type(e).__name__,'args':repr(e.args),'traceback':traceback.format_exc()}
finally:note({'state':'FINAL','result':res['state']});fresh(r/'terminal.json',(json.dumps(res,indent=2)+'\n').encode())
print(json.dumps({'state':res['state'],'actual':res.get('actual'),'issue':res.get('issue')}));sys.exit(0 if res['state']=='PASS_SINGLE_READ_PE_BOUND_COMPONENT_ONLY' else 2)
