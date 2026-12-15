from pathlib import Path
from hashlib import sha256
from ctypes import wintypes
import ctypes,json,os,subprocess,traceback,sys
r=Path(__file__).resolve().parent;mode=sys.argv[1] if len(sys.argv)==2 else '';assert mode in ('good','bad');cfg=json.loads((r/'build.json').read_bytes());p=r/'keeper_component.exe';assert p.stat().st_size==cfg['exe_bytes'] and sha256(p.read_bytes()).hexdigest()==cfg['exe_sha256'];entry_sha='2e2fb93c1b3924d5f049b59f89249d8ae0d86c38f5900e5096d76b61d2e367ce'
def fresh(path,b):
 with path.open('xb') as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
def journal(x):
 b=(json.dumps(x,separators=(',',':'))+'\n').encode()
 with (r/(mode+'.capture.jsonl')).open('ab',buffering=0) as f:assert f.write(b)==len(b);os.fsync(f.fileno())
assert not (r/(mode+'.capture.jsonl')).exists() and not (r/(mode+'.terminal.json')).exists();res={'schema':'g2-keeper-to-entry-fixed-component/1','state':'UNKNOWN','mode':mode,'formal_Native_starts':0,'fixture_starts':0};k=ctypes.WinDLL('kernel32',use_last_error=True);setdir=k.SetDllDirectoryW;setdir.argtypes=[wintypes.LPCWSTR];setdir.restype=wintypes.BOOL;getdir=k.GetDllDirectoryW;getdir.argtypes=[wintypes.DWORD,wintypes.LPWSTR];getdir.restype=wintypes.DWORD
try:
 buf=ctypes.create_unicode_buffer(1024);ctypes.set_last_error(0);assert getdir(len(buf),buf)==0 and ctypes.get_last_error()==0;target=r'D:\G2-CC02-FormalHostCode-V1\G2_PY312_MINZIP_V1';assert setdir(target);assert getdir(len(buf),buf)==len(target) and buf.value.casefold()==target.casefold();res['launcher_directory_set']=True
 journal({'state':'CREATE_ABOUT_TO_BEGIN','source_sha256':cfg['exe_sha256'],'entry_sha256':entry_sha})
 try:
  proc=subprocess.Popen([str(p),'--keeper-entry-'+mode,entry_sha],cwd=r,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW);res['fixture_starts']=1
 finally:
  assert setdir(None);ctypes.set_last_error(0);assert getdir(len(buf),buf)==0 and ctypes.get_last_error()==0;res['launcher_directory_restored']=True
 get=k.GetProcessTimes;get.argtypes=[wintypes.HANDLE]+[ctypes.POINTER(wintypes.FILETIME)]*4;get.restype=wintypes.BOOL
 def times():
  f=[wintypes.FILETIME() for _ in range(4)]
  if not get(int(proc._handle),*(ctypes.byref(x) for x in f)):raise ctypes.WinError(ctypes.get_last_error())
  return tuple(x.dwLowDateTime|(x.dwHighDateTime<<32) for x in f[:2])
 born,_=times();journal({'state':'ORIGINAL_CREATED','pid':proc.pid,'created':str(born)})
 
 try:out,err=proc.communicate(timeout=30)
 except subprocess.TimeoutExpired:
  journal({'state':'UNKNOWN_ORIGINAL_HANDLE_RETAINED','pid':proc.pid});print('UNKNOWN_ORIGINAL_HANDLE_RETAINED',flush=True);out,err=proc.communicate()
 born2,end=times();assert born==born2 and end>=born>0;fresh(r/(mode+'.stdout.raw'),out);fresh(r/(mode+'.stderr.raw'),err);actual=json.loads(out);res.update(terminal={'pid':proc.pid,'created':str(born),'exited':str(end),'exit':proc.returncode,'same_original_handle':True,'stdout_eof':proc.stdout.closed,'stderr_eof':proc.stderr.closed},actual=actual)
 assert actual['stdout_eof'] and actual['stderr_eof'] and actual['stdout_bytes']==(r/(mode+'-entry-stdout.raw')).stat().st_size and actual['stderr_bytes']==(r/(mode+'-entry-stderr.raw')).stat().st_size and actual['stdout_sha']==sha256((r/(mode+'-entry-stdout.raw')).read_bytes()).hexdigest() and actual['stderr_sha']==sha256((r/(mode+'-entry-stderr.raw')).read_bytes()).hexdigest()
 assert proc.returncode==0 and not err and actual['state']=='PASS_COMPONENT' and actual['provider_count']==11 and actual['runtime_backing'] and actual['search_reset'] and actual['entry_starts']==1 and actual['entry_terminal'] and actual['entry_launch_copies_closed'] and actual['known_handles']==0 and actual['formal_starts']==0
 child=json.loads((r/(mode+'-entry-stdout.raw')).read_bytes());res['entry_child']=child
 assert actual['entry_pe_extent']==1466368 and actual['plan_peers_matched'] and actual['plan_sender_closed'] and actual['plan_writes']==1 and actual['plan_bytes']>0 and not (r.parent/'G2_KEEPER_PLAN_HANDOFF_BUILD_V1'/'fixture-plan.json').exists()
 assert child['issuer_pid']==proc.pid and child['issuer_created']==str(born) and child['frame_received'] and not child['issuer_authority_qualified'] and child['source_requests']==4096 and child['known_handles']==0 and child['formal_starts']==0
 if mode=='bad':assert actual['entry_exit']==4 and child['issue']=='JOINT_SYNTHETIC_BIRTH_DIGEST_MISMATCH' and child['state']=='INCOMPLETE' and not child['frame_bound'] and not child['parent_checked'] and child['unadopted_by_provider']==25 and child['pending_count']==25 and child['pending_closed']==25 and child['pending_unresolved']==0
 else:assert actual['entry_exit'] & 0xff000000 == 0x47000000 and actual['entry_exit'] & (1<<11) and child['state']=='PASS' and child['provider_mask'] & (1<<11) and child['frame_bound'] and child['parent_checked'] and int(child['observed_parent_pid'])==proc.pid and child['issuer_live_after'] and child['unadopted_by_provider']==0 and child['pending_count']==25 and child['pending_closed']==25 and child['pending_unresolved']==0
 proc._handle.Close();res['original_handle_close_returned']=True
 res['state']='PASS_KEEPER_ENTRY_'+mode.upper()
except BaseException as e:res['issue']={'type':type(e).__name__,'args':repr(e.args),'traceback':traceback.format_exc()}
finally:
 journal({'state':'FINAL','result':res['state']});fresh(r/(mode+'.terminal.json'),(json.dumps(res,indent=2)+'\n').encode())
print(json.dumps({'state':res['state'],'issue':res.get('issue'),'actual':res.get('actual')}));sys.exit(0 if res['state'].startswith('PASS_') else 2)
