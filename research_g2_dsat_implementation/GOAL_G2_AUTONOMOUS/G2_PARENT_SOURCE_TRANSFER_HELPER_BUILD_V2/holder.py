from pathlib import Path
from ctypes import wintypes as w
import ctypes,hashlib,json,os,subprocess,sys,traceback
r=Path(__file__).resolve().parent;builds=json.loads((r/'builds.json').read_bytes());source=Path(sys.executable);assert str(source).casefold()==r'c:\program files\python314\python.exe'
k=ctypes.WinDLL('kernel32',use_last_error=True);nt=ctypes.WinDLL('ntdll',use_last_error=True)
class FI(ctypes.Structure):_fields_=[('volume',ctypes.c_ulonglong),('file',ctypes.c_ubyte*16)]
class FS(ctypes.Structure):_fields_=[('allocation',ctypes.c_longlong),('eof',ctypes.c_longlong),('links',w.DWORD),('delete',ctypes.c_ubyte),('directory',ctypes.c_ubyte)]
assert ctypes.sizeof(FI)==ctypes.sizeof(FS)==24
k.CreateFileW.argtypes=[w.LPCWSTR,w.DWORD,w.DWORD,ctypes.c_void_p,w.DWORD,w.DWORD,w.HANDLE];k.CreateFileW.restype=w.HANDLE;k.GetFileInformationByHandleEx.argtypes=[w.HANDLE,ctypes.c_int,ctypes.c_void_p,w.DWORD];k.GetFileInformationByHandleEx.restype=w.BOOL;k.ReadFile.argtypes=[w.HANDLE,ctypes.c_void_p,w.DWORD,ctypes.POINTER(w.DWORD),ctypes.c_void_p];k.ReadFile.restype=w.BOOL
k.CreateFileMappingW.argtypes=[w.HANDLE,ctypes.c_void_p,w.DWORD,w.DWORD,w.DWORD,w.LPCWSTR];k.CreateFileMappingW.restype=w.HANDLE;k.MapViewOfFile.argtypes=[w.HANDLE,w.DWORD,w.DWORD,w.DWORD,ctypes.c_size_t];k.MapViewOfFile.restype=ctypes.c_void_p;k.UnmapViewOfFile.argtypes=[ctypes.c_void_p];k.UnmapViewOfFile.restype=w.BOOL
k.GetCurrentProcess.restype=w.HANDLE;k.GetCurrentProcessId.restype=w.DWORD;k.GetModuleHandleW.argtypes=[w.LPCWSTR];k.GetModuleHandleW.restype=w.HMODULE;k.OpenProcess.argtypes=[w.DWORD,w.BOOL,w.DWORD];k.OpenProcess.restype=w.HANDLE;k.DuplicateHandle.argtypes=[w.HANDLE,w.HANDLE,w.HANDLE,ctypes.POINTER(w.HANDLE),w.DWORD,w.BOOL,w.DWORD];k.DuplicateHandle.restype=w.BOOL;k.CloseHandle.argtypes=[w.HANDLE];k.CloseHandle.restype=w.BOOL;k.GetProcessTimes.argtypes=[w.HANDLE]+[ctypes.POINTER(w.FILETIME)]*4;k.GetProcessTimes.restype=w.BOOL
nt.NtAreMappedFilesTheSame.argtypes=[ctypes.c_void_p,ctypes.c_void_p];nt.NtAreMappedFilesTheSame.restype=ctypes.c_long
invalid=ctypes.c_void_p(-1).value;owned=[];views=[];results=[];res={'schema':'g2-parent-source-helper-holder/2','state':'UNKNOWN','formal_Native_starts':0,'job_creations':0,'credentials_read':0,'fixture_children':0,'cleanup':[],'explicit_reads':[],'cases':results}
def check(v,label):
 if not v:raise OSError(ctypes.get_last_error(),label)
def fresh(p,b):
 with p.open('xb') as f:check(f.write(b)==len(b),'write');f.flush();os.fsync(f.fileno())
def note(x):
 with (r/'holder.journal.jsonl').open('ab',buffering=0) as f:f.write((json.dumps(x)+'\n').encode());os.fsync(f.fileno())
def own(label,h):check(h and h!=invalid,label);owned.append({'label':label,'handle':int(h),'closed':False});return int(h)
def close(h):
 row=next(x for x in reversed(owned) if x['handle']==h and not x['closed']);ok=bool(k.CloseHandle(h));row['closed']=True;res['cleanup'].append({'kind':row['label'],'returned':ok,'error':0 if ok else ctypes.get_last_error()});check(ok,'CloseHandle')
def info(h):
 a=FI();b=FS();check(k.GetFileInformationByHandleEx(h,18,ctypes.byref(a),24),'FileIdInfo');check(k.GetFileInformationByHandleEx(h,1,ctypes.byref(b),24),'FileStandardInfo');return {'volume':f'{a.volume:016x}','file_id':bytes(a.file).hex(),'bytes':b.eof,'links':b.links,'delete_pending':bool(b.delete),'directory':bool(b.directory)}
def times(h):
 fs=[w.FILETIME() for _ in range(4)];check(k.GetProcessTimes(h,*(ctypes.byref(x) for x in fs)),'GetProcessTimes');return tuple(x.dwLowDateTime+(x.dwHighDateTime<<32) for x in fs[:2])
def guard(p,label):return own(label,k.CreateFileW(str(p),0x80000000|0x20000,1,None,3,0x00200000,None))
def digest(h,label,length):
 sha=hashlib.sha256();req=[];returned=[];left=length
 while left:
  n=min(131072,left);buf=(ctypes.c_ubyte*n)();got=w.DWORD();check(k.ReadFile(h,buf,n,ctypes.byref(got),None) and got.value==n,'ReadFile body');sha.update(bytes(buf));req.append(n);returned.append(got.value);left-=n
 eof=(ctypes.c_ubyte*1)();got=w.DWORD();check(k.ReadFile(h,eof,1,ctypes.byref(got),None) and got.value==0,'ReadFile EOF');req.append(1);returned.append(0);res['explicit_reads'].append({'owner':label,'requests':req,'returned':returned});return sha.hexdigest()
def section(h,label):return own(label,k.CreateFileMappingW(h,None,2,0,4096,None))
def dup(h,access,label):
 out=w.HANDLE();check(k.DuplicateHandle(k.GetCurrentProcess(),h,k.GetCurrentProcess(),ctypes.byref(out),access,True,0) and out.value,'DuplicateHandle');return own(label,out.value)
def launch(mode,parent_guard,chosen_guard,ident,sha,born):
 selected='production_acl' if mode=='acl_denied' else 'diagnostic';cfg=next(z for z in builds if z['label']==selected);child=r/(selected+'.exe');assert hashlib.sha256(child.read_bytes()).hexdigest()==cfg['sha256']
 pid=os.getpid();proc=own(mode+'_parent_process',k.OpenProcess(0x101000,True,pid));meta=dup(parent_guard,0x120080,mode+'_metadata');full=section(chosen_guard,mode+'_full_section');mapping=dup(full,4,mode+'_read_section');close(full)
 flag='--issuer-deny' if mode=='issuer_denied' else '--memory-deny' if mode=='memory_denied' else '--extent-deny' if mode=='extent_denied' else '--alias' if mode=='alias' else '--synthetic-permit'
 startup=subprocess.STARTUPINFO();startup.lpAttributeList={'handle_list':[proc,meta,mapping]};args=[str(child),'--observe',str(pid),str(born),str(proc),str(meta),str(meta if mode=='alias' else mapping),str(ident['bytes']),ident['volume']+ident['file_id'],sha,flag];assert len(args)==11
 note({'state':'CHILD_CREATE_ABOUT_TO_BEGIN','mode':mode,'parent_pid':pid,'parent_created':str(born)});p=subprocess.Popen(args,cwd=r,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,startupinfo=startup,close_fds=True,creationflags=subprocess.CREATE_NO_WINDOW);res['fixture_children']+=1;cborn,_=times(p._handle);note({'state':'CHILD_ORIGINAL_CREATED','mode':mode,'pid':p.pid,'created':str(cborn)})
 for x in [proc,meta,mapping]:close(x)
 try:out,err=p.communicate(timeout=30)
 except subprocess.TimeoutExpired:
  note({'state':'UNKNOWN_ORIGINAL_HANDLE_RETAINED','mode':mode,'pid':p.pid});print('UNKNOWN_ORIGINAL_HANDLE_RETAINED',flush=True);out,err=p.communicate()
 again,end=times(p._handle);check(again==cborn and end>=cborn,'CHILD_ORIGINAL_TERMINAL');fresh(r/(mode+'.child.stdout.raw'),out);fresh(r/(mode+'.child.stderr.raw'),err);data=json.loads(out);v={'mode':mode,'pid':p.pid,'created':str(cborn),'exited':str(end),'exit':p.returncode,'stdout_eof':p.stdout.closed,'stderr_eof':p.stderr.closed,'same_original_handle':True,'child':data};results.append(v);p._handle.Close();v['original_handle_close_returned']=True
 check(not err and data['parent_pid']==pid and data['parent_created']==str(born) and data['parent_live_after'] and data['explicit_source_requests']==0 and data['known_handles']==0 and data['no_views'] and not data['issuer_qualified'] and data['formal_starts']==0,'CHILD_EVIDENCE')
 if mode in ('issuer_denied','memory_denied'):check(p.returncode==4 and data['state']=='DENIED' and not data['compared'] and data['issue']=='PARENT_SOURCE_AUTHORITY_OR_MEMORY_UNQUALIFIED','CHILD_DENIAL')
 elif mode=='extent_denied':check(p.returncode==5 and data['state']=='DENIED_EXTENT' and not data['compared'] and not data['uncertain'] and data['issue']=='PARENT_SOURCE_ARGUMENTS','CHILD_EXTENT_DENIAL')
 elif mode=='alias':check(p.returncode==6 and data['state']=='UNKNOWN_VECTOR' and not data['compared'] and data['uncertain'] and data['issue']=='PARENT_SOURCE_VECTOR_UNKNOWN','CHILD_ALIAS_UNKNOWN')
 elif mode=='acl_denied':check(p.returncode==2 and data['state']=='INCOMPLETE' and not data['compared'] and not data['uncertain'] and data['issue']=='PARENT_SOURCE_GUARD_ACL','CHILD_ACL_DENIAL')
 elif mode=='good':check(p.returncode==0 and data['state']=='MATCH' and data['status']=='00000000' and data['compared'] and data['views_released'] and data['image_extent']==106496,'CHILD_MATCH')
 else:check(p.returncode==3 and data['state']=='MISMATCH' and data['status']=='c00000d4' and data['compared'] and data['views_released'] and data['image_extent']==106496,'CHILD_MISMATCH')
 return v
assert not (r/'holder.journal.jsonl').exists() and not (r/'shadow.exe').exists()
try:
 payload=source.read_bytes();fresh(r/'shadow.exe',payload);res['setup_source_returned_bytes']=len(payload);res['setup_write_bytes']=len(payload);orig=guard(source,'original_guard');shadow=guard(r/'shadow.exe','shadow_guard');a=info(orig);b=info(shadow);check(a['bytes']==b['bytes']==len(payload) and a['links']==b['links']==1 and (a['volume'],a['file_id'])!=(b['volume'],b['file_id']),'DISTINCT_SOURCE_OBJECTS');sha=digest(orig,'parent_original',a['bytes']);shadow_sha=digest(shadow,'shadow',b['bytes']);check(sha==shadow_sha==hashlib.sha256(payload).hexdigest(),'SAME_BYTES')
 full=section(orig,'self_attestation_section');view=k.MapViewOfFile(full,4,0,0,4096);check(view,'self MapView');views.append(int(view));module=k.GetModuleHandleW(None);check(module,'GetModuleHandle');status=nt.NtAreMappedFilesTheSame(module,view)&0xffffffff;res['parent_self_image_status']=f'{status:08x}';check(status==0,'PARENT_SELF_BACKING');check(k.UnmapViewOfFile(view),'self Unmap');views.pop();close(full)
 born,end=times(k.GetCurrentProcess());check(not end and born,'PARENT_TIME');res.update(parent={'pid':os.getpid(),'created':str(born),'original':a,'shadow':b,'sha256':sha});launch('issuer_denied',orig,orig,a,sha,born);launch('memory_denied',orig,orig,a,sha,born);launch('extent_denied',orig,orig,a,sha,born);launch('acl_denied',orig,orig,a,sha,born);launch('alias',orig,orig,a,sha,born);launch('good',orig,orig,a,sha,born);launch('bad',orig,shadow,a,sha,born);check(info(orig)==a and info(shadow)==b,'ORIGINALS_FINAL_IDENTITY');res['originals_final_verified']=True;res['state']='PASS_PARENT_SOURCE_HELPER_COMPONENTS'
except BaseException as e:res['issue']={'type':type(e).__name__,'args':repr(e.args),'traceback':traceback.format_exc()}
finally:
 for v in reversed(views):
  ok=bool(k.UnmapViewOfFile(v));res['cleanup'].append({'kind':'leftover_view','returned':ok,'error':0 if ok else ctypes.get_last_error()})
 for row in reversed(owned):
  if not row['closed']:
   ok=bool(k.CloseHandle(row['handle']));row['closed']=True;res['cleanup'].append({'kind':row['label'],'returned':ok,'error':0 if ok else ctypes.get_last_error()})
 if any(not z['returned'] for z in res['cleanup']):res['state']='UNKNOWN_CLEANUP'
 note({'state':'FINAL','result':res['state']});fresh(r/'holder.terminal.json',(json.dumps(res,indent=2)+'\n').encode())
print(json.dumps({'state':res['state'],'actual':res},separators=(',',':')));sys.exit(0 if res['state']=='PASS_PARENT_SOURCE_HELPER_COMPONENTS' else 2)
