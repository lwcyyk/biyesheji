from pathlib import Path
from hashlib import sha256
from ctypes import wintypes
import ctypes,json,os,subprocess,traceback,sys
r=Path(__file__).resolve().parent;mode=sys.argv[1] if len(sys.argv)==2 else '';assert mode in ('selected','default');cfg=json.loads((r/'build.json').read_bytes())[1];p=Path(cfg['exe']);assert p.stat().st_size==cfg['bytes'] and sha256(p.read_bytes()).hexdigest()==cfg['sha256']
def fresh(path,b):
 with path.open('xb') as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
def journal(x):
 b=(json.dumps(x,separators=(',',':'))+'\n').encode()
 with (r/(mode+'.capture.jsonl')).open('ab',buffering=0) as f:assert f.write(b)==len(b);os.fsync(f.fileno())
assert not (r/(mode+'.capture.jsonl')).exists() and not (r/(mode+'.terminal.json')).exists();res={'schema':'g2-keeper-runtime-search-component/1','state':'UNKNOWN','mode':mode,'formal_Native_starts':0,'fixture_starts':0};k=ctypes.WinDLL('kernel32',use_last_error=True);setdir=k.SetDllDirectoryW;setdir.argtypes=[wintypes.LPCWSTR];setdir.restype=wintypes.BOOL;getdir=k.GetDllDirectoryW;getdir.argtypes=[wintypes.DWORD,wintypes.LPWSTR];getdir.restype=wintypes.DWORD
try:
 buf=ctypes.create_unicode_buffer(1024);ctypes.set_last_error(0);assert getdir(len(buf),buf)==0 and ctypes.get_last_error()==0
 if mode=='selected':
  target=r'D:\G2-CC02-FormalHostCode-V1\G2_PY312_MINZIP_V1';assert setdir(target);assert getdir(len(buf),buf)==len(target) and buf.value.casefold()==target.casefold();res['launcher_directory_set']=True
 journal({'state':'CREATE_ABOUT_TO_BEGIN','source_sha256':cfg['sha256']})
 try:
  proc=subprocess.Popen([str(p),'--source-keeper-component'],cwd=r,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW);res['fixture_starts']=1
 finally:
  if mode=='selected':
   assert setdir(None);ctypes.set_last_error(0);assert getdir(len(buf),buf)==0 and ctypes.get_last_error()==0;res['launcher_directory_restored']=True
 get=k.GetProcessTimes;get.argtypes=[wintypes.HANDLE]+[ctypes.POINTER(wintypes.FILETIME)]*4;get.restype=wintypes.BOOL
 def times():
  f=[wintypes.FILETIME() for _ in range(4)]
  if not get(int(proc._handle),*(ctypes.byref(x) for x in f)):raise ctypes.WinError(ctypes.get_last_error())
  return tuple(x.dwLowDateTime|(x.dwHighDateTime<<32) for x in f[:2])
 born,_=times();journal({'state':'ORIGINAL_CREATED','pid':proc.pid,'created':str(born)})
 out,err=proc.communicate(timeout=30);born2,end=times();assert born==born2 and end>=born>0;fresh(r/(mode+'.stdout.raw'),out);fresh(r/(mode+'.stderr.raw'),err);actual=json.loads(out);res.update(terminal={'pid':proc.pid,'created':str(born),'exited':str(end),'exit':proc.returncode,'same_original_handle':True,'stdout_eof':proc.stdout.closed,'stderr_eof':proc.stderr.closed},actual=actual)
 assert not err and actual['entry_starts']==actual['formal_starts']==0 and actual['known_handles']==0 and actual['search_reset']
 if mode=='selected':
  assert proc.returncode==0 and actual['state']=='PASS_COMPONENT' and actual['runtime_backing'] and actual['search_known'] and actual['search_expected'] and actual['provider_count']==11
  res['state']='PASS_SELECTED_RUNTIME_AND_RESET'
 else:
  assert proc.returncode==2 and actual['state']=='INCOMPLETE' and actual['issue']=='KEEPER_RUNTIME_BACKING' and not actual['runtime_backing']
  res['state']='PASS_DEFAULT_RUNTIME_MISMATCH_REJECTED'
except BaseException as e:res['issue']={'type':type(e).__name__,'args':repr(e.args),'traceback':traceback.format_exc()}
finally:
 journal({'state':'FINAL','result':res['state']});fresh(r/(mode+'.terminal.json'),(json.dumps(res,indent=2)+'\n').encode())
print(json.dumps({'state':res['state'],'issue':res.get('issue'),'actual':res.get('actual')}));sys.exit(0 if res['state'].startswith('PASS_') else 2)
