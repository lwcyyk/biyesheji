from pathlib import Path
from ctypes import wintypes as w
import ctypes,hashlib,json,msvcrt,os,subprocess,sys,threading
r=Path(__file__).resolve().parent;j=r/'postbirth.parent.journal.jsonl';assert not j.exists();assert not (r/'postbirth_bootstrap.raw').exists() and not (r/'postbirth_manifest.json').exists()
def log(x):
 with j.open('ab',buffering=0) as f:f.write((json.dumps(x,separators=(',',':'))+'\n').encode());os.fsync(f.fileno())
k=ctypes.WinDLL('kernel32',use_last_error=True)
class SA(ctypes.Structure):_fields_=[('length',w.DWORD),('sd',ctypes.c_void_p),('inherit',w.BOOL)]
k.CreateFileW.argtypes=[w.LPCWSTR,w.DWORD,w.DWORD,ctypes.c_void_p,w.DWORD,w.DWORD,w.HANDLE];k.CreateFileW.restype=w.HANDLE;k.CreateEventW.argtypes=[ctypes.POINTER(SA),w.BOOL,w.BOOL,w.LPCWSTR];k.CreateEventW.restype=w.HANDLE;k.SetEvent.argtypes=[w.HANDLE];k.SetEvent.restype=w.BOOL;k.GetCurrentProcess.argtypes=[];k.GetCurrentProcess.restype=w.HANDLE;k.DuplicateHandle.argtypes=[w.HANDLE,w.HANDLE,w.HANDLE,ctypes.POINTER(w.HANDLE),w.DWORD,w.BOOL,w.DWORD];k.DuplicateHandle.restype=w.BOOL;k.GetFileInformationByHandleEx.argtypes=[w.HANDLE,ctypes.c_int32,ctypes.c_void_p,w.DWORD];k.GetFileInformationByHandleEx.restype=w.BOOL;k.GetProcessTimes.argtypes=[w.HANDLE]+[ctypes.POINTER(w.FILETIME)]*4;k.GetProcessTimes.restype=w.BOOL;k.WriteFile.argtypes=[w.HANDLE,ctypes.c_void_p,w.DWORD,ctypes.POINTER(w.DWORD),ctypes.c_void_p];k.WriteFile.restype=w.BOOL;k.FlushFileBuffers.argtypes=[w.HANDLE];k.FlushFileBuffers.restype=w.BOOL;k.SetFilePointerEx.argtypes=[w.HANDLE,ctypes.c_int64,ctypes.c_void_p,w.DWORD];k.SetFilePointerEx.restype=w.BOOL;k.CloseHandle.argtypes=[w.HANDLE];k.CloseHandle.restype=w.BOOL
INVALID=ctypes.c_void_p(-1).value
def ck(ok):
 if not ok:raise ctypes.WinError(ctypes.get_last_error())
def close(h):ck(k.CloseHandle(h))
def times(h):
 v=[w.FILETIME() for _ in range(4)];ck(k.GetProcessTimes(h,*(ctypes.byref(x) for x in v)));return tuple(a.dwLowDateTime|(a.dwHighDateTime<<32) for a in v[:2])
def identity(h):
 b=ctypes.create_string_buffer(24);ck(k.GetFileInformationByHandleEx(h,18,b,24));return f"{int.from_bytes(b.raw[:8],'little'):016x}"+b.raw[8:].hex()
writer=reader=guard=event=None;fd=None;proc=None;terminal=False;stage="BEFORE_CREATE"
try:
 stage='CREATE_WRITER';path=r/'postbirth_bootstrap.raw';writer=k.CreateFileW(str(path),0xc0020080,3,None,1,0x80,None)
 if writer==INVALID:raise ctypes.WinError(ctypes.get_last_error())
 fid=identity(writer);log({'state':'WRITER_OPEN','identity':fid})
 stage='OPEN_SEPARATE_READER';reader=k.CreateFileW(str(path),0x80020080,3,None,3,0x00200000,None)
 if reader==INVALID:raise ctypes.WinError(ctypes.get_last_error())
 assert identity(reader)==fid;log({'state':'SEPARATE_READER_OPEN','identity':fid})
 stage='DUPLICATE_SEPARATE_READER';dup=w.HANDLE();cur=k.GetCurrentProcess();ck(k.DuplicateHandle(cur,reader,cur,ctypes.byref(dup),0x120089,True,0));fd=msvcrt.open_osfhandle(int(dup.value),os.O_RDONLY|os.O_BINARY)
 sa=SA(ctypes.sizeof(SA),None,True);event=k.CreateEventW(ctypes.byref(sa),True,False,None)
 if not event:raise ctypes.WinError(ctypes.get_last_error())
 startup=subprocess.STARTUPINFO();startup.lpAttributeList={'handle_list':[event]};manifest=r/'postbirth_manifest.json';log({'state':'ABOUT_TO_CREATE','bootstrap_identity':fid})
 stage='CREATE_CHILD';proc=subprocess.Popen([sys.executable,'-I','-S','-B','-X','utf8',str(r/'postbirth_child.py'),str(event),str(manifest)],stdin=fd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,startupinfo=startup,close_fds=True,cwd=r,creationflags=subprocess.CREATE_NO_WINDOW);born,_=times(proc._handle);log({'state':'CHILD_CREATED','pid':proc.pid,'created':str(born)})
 os.close(fd);fd=None
 body=(json.dumps({'schema':'synthetic-postbirth-manifest/1','child':{'pid':proc.pid,'created':str(born)},'bootstrap_identity':fid},sort_keys=True,separators=(',',':'))+'\n').encode()
 stage='PUBLISH_SYNTHETIC_MANIFEST'
 with manifest.open('xb') as f:f.write(body);f.flush();os.fsync(f.fileno())
 log({'state':'MANIFEST_WRITTEN','bytes':len(body)})
 digest=hashlib.sha256(body).hexdigest();buffer=ctypes.create_string_buffer(digest.encode());done=w.DWORD()
 stage='WRITE_DIGEST';ck(k.WriteFile(writer,buffer,64,ctypes.byref(done),None));assert done.value==64;log({'state':'DIGEST_WRITE_RETURNED','bytes':done.value})
 stage='FLUSH_WRITER';ck(k.FlushFileBuffers(writer));log({'state':'WRITER_FLUSH_RETURNED'})
 stage='CLOSE_WRITER';close(writer);writer=None;log({'state':'WRITER_CLOSE_RETURNED'})
 stage='OPEN_NO_WRITE_GUARD';guard=k.CreateFileW(str(path),0x80020080,1,None,3,0x00200000,None)
 if guard==INVALID:raise ctypes.WinError(ctypes.get_last_error())
 assert identity(guard)==fid;log({'state':'PUBLISHED_BEFORE_RELEASE','manifest_sha256':digest,'writer_close_returned':True,'guard_identity':fid,'separate_reader_identity':identity(reader)})
 stage='RELEASE_ONCE';ck(k.SetEvent(event));log({'state':'RELEASED_ONCE'})
 try:out,err=proc.communicate(timeout=30)
 except subprocess.TimeoutExpired:log({'state':'ORIGINAL_RETAINED_UNKNOWN','pid':proc.pid});out,err=proc.communicate()
 again,end=times(proc._handle);assert born==again and end>=born>0;terminal=True
 for suffix,data in [('stdout',out),('stderr',err)]:
  with (r/('postbirth.child.'+suffix+'.raw')).open('xb') as f:f.write(data);f.flush();os.fsync(f.fileno())
 actual=json.loads(out);assert proc.returncode==0 and not err and actual['state']=='PASS_POST_BIRTH_DIGEST_AND_IDENTITY' and actual['pid']==proc.pid and actual['created']==str(born) and actual['digest']==digest and actual['counter']=={'calls':7,'read_bytes':121}
 row={'state':'PASS_POST_BIRTH_SYNTHETIC_DELIVERY','child_pid':proc.pid,'child_created':str(born),'child_exited':str(end),'child_exit':proc.returncode,'same_original_handle':True,'stdout_eof':proc.stdout.closed,'stderr_eof':proc.stderr.closed,'bootstrap_identity':fid,'manifest_sha256':digest,'manifest_bytes':len(body),'last_writer_close_returned':True,'independent_reader_object':True,'guard_held_until_child_terminal':True,'child':actual,'preinitialization_qualified':False,'formal_starts':0}
 proc._handle.Close();proc=None;row['child_original_handle_close_returned']=True;close(guard);guard=None;row['guard_close_returned']=True;close(reader);reader=None;row['reader_close_returned']=True;close(event);event=None;row['event_close_returned']=True;log({'state':'CHILD_TERMINAL','row':row});print(json.dumps(row,separators=(',',':')))
except BaseException as e:
 if proc is not None and not terminal:
  log({'state':'ORIGINAL_RETAINED_UNKNOWN','pid':proc.pid,'stage':stage,'issue':repr(e)});print('ORIGINAL_RETAINED_UNKNOWN',flush=True);threading.Event().wait()
 raise
finally:
 if proc is None or terminal:
  if fd is not None:os.close(fd)
  for h in (writer,reader,guard,event):
   if h and h!=INVALID:k.CloseHandle(h)
