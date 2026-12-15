from pathlib import Path
from ctypes import wintypes as w
import ctypes, hashlib, json, os, re, subprocess, sys, threading

r=Path(__file__).resolve().parent;old=r.parent/'G2_ROOT_PENDING_PROVIDER_HANDOFF_COMPONENT_V1'
cfg=json.loads((old/'build.json').read_bytes());exe=old/'receiver.exe'
assert cfg['compile_exit']==0 and hashlib.sha256(exe.read_bytes()).hexdigest()==cfg['exe_sha256']
catalog=r.parent/'G2_ELEVEN_PROVIDER_CANDIDATES_BUILD_V1'/'g2_formal_provider_catalog_v1.h'
items=re.findall(r'\{L"((?:\\.|[^"\\])*)",\s*"([0-9a-f]{48})",\s*(\d+),\s*"([0-9a-f]{64})"',catalog.read_text(encoding='utf8'))
entries=[{'path':json.loads('"'+p+'"'),'identity':i,'bytes':int(n),'sha256':s} for p,i,n,s in items]
assert len(entries)==11
k=ctypes.WinDLL('kernel32',use_last_error=True)

class SA(ctypes.Structure):
    _fields_=[('length',w.DWORD),('descriptor',ctypes.c_void_p),('inherit',w.BOOL)]
class FileId(ctypes.Structure):
    _fields_=[('volume',ctypes.c_ulonglong),('fileid',ctypes.c_ubyte*16)]
class FileStandard(ctypes.Structure):
    _fields_=[('allocation',ctypes.c_longlong),('end',ctypes.c_longlong),('links',w.DWORD),('delete_pending',ctypes.c_ubyte),('directory',ctypes.c_ubyte)]
assert ctypes.sizeof(FileId)==24 and ctypes.sizeof(FileStandard)==24

k.CreateEventW.argtypes=[ctypes.POINTER(SA),w.BOOL,w.BOOL,w.LPCWSTR];k.CreateEventW.restype=w.HANDLE
k.CreateFileW.argtypes=[w.LPCWSTR,w.DWORD,w.DWORD,ctypes.POINTER(SA),w.DWORD,w.DWORD,w.HANDLE];k.CreateFileW.restype=w.HANDLE
k.CreateFileMappingW.argtypes=[w.HANDLE,ctypes.POINTER(SA),w.DWORD,w.DWORD,w.DWORD,w.LPCWSTR];k.CreateFileMappingW.restype=w.HANDLE
k.DuplicateHandle.argtypes=[w.HANDLE,w.HANDLE,w.HANDLE,ctypes.POINTER(w.HANDLE),w.DWORD,w.BOOL,w.DWORD];k.DuplicateHandle.restype=w.BOOL
k.GetCurrentProcess.argtypes=[];k.GetCurrentProcess.restype=w.HANDLE
k.CloseHandle.argtypes=[w.HANDLE];k.CloseHandle.restype=w.BOOL
k.GetFileInformationByHandleEx.argtypes=[w.HANDLE,ctypes.c_int,ctypes.c_void_p,w.DWORD];k.GetFileInformationByHandleEx.restype=w.BOOL
k.ReadFile.argtypes=[w.HANDLE,ctypes.c_void_p,w.DWORD,ctypes.POINTER(w.DWORD),ctypes.c_void_p];k.ReadFile.restype=w.BOOL
k.GetProcessTimes.argtypes=[w.HANDLE]+[ctypes.POINTER(w.FILETIME)]*4;k.GetProcessTimes.restype=w.BOOL
INVALID=ctypes.c_void_p(-1).value
unknown_closes=set()

def fresh(path,data):
    with path.open('xb') as f:assert f.write(data)==len(data);f.flush();os.fsync(f.fileno())
def journal(row):
    with (r/'holder.journal.jsonl').open('ab',buffering=0) as f:
        b=(json.dumps(row,ensure_ascii=True,separators=(',',':'))+'\n').encode();assert f.write(b)==len(b);os.fsync(f.fileno())
def close_one(h):
    if not k.CloseHandle(h):
        unknown_closes.add(h)
        raise ctypes.WinError(ctypes.get_last_error())
def times(h):
    x=[w.FILETIME() for _ in range(4)]
    if not k.GetProcessTimes(h,*(ctypes.byref(y) for y in x)):raise ctypes.WinError(ctypes.get_last_error())
    return tuple(y.dwLowDateTime|(y.dwHighDateTime<<32) for y in x[:2])
def identity(h):
    a=FileId();b=FileStandard()
    if not k.GetFileInformationByHandleEx(h,18,ctypes.byref(a),ctypes.sizeof(a)):raise ctypes.WinError(ctypes.get_last_error())
    if not k.GetFileInformationByHandleEx(h,1,ctypes.byref(b),ctypes.sizeof(b)):raise ctypes.WinError(ctypes.get_last_error())
    return {'identity':f'{a.volume:016x}'+bytes(a.fileid).hex(),'bytes':b.end,'links':b.links,
            'delete_pending':bool(b.delete_pending),'directory':bool(b.directory)}
def hash_original(h,expected):
    dig=hashlib.sha256();left=expected;requested=0;returned=0;calls=0;buf=ctypes.create_string_buffer(131072)
    while left:
        n=min(left,len(buf));got=w.DWORD();requested+=n;calls+=1
        if not k.ReadFile(h,buf,n,ctypes.byref(got),None):raise ctypes.WinError(ctypes.get_last_error())
        if got.value!=n:raise RuntimeError('SHORT_SOURCE_READ')
        dig.update(buf.raw[:got.value]);returned+=got.value;left-=got.value
    got=w.DWORD();requested+=1;calls+=1
    if not k.ReadFile(h,buf,1,ctypes.byref(got),None):raise ctypes.WinError(ctypes.get_last_error())
    if got.value!=0:raise RuntimeError('SOURCE_EOF_MISMATCH')
    return {'sha256':dig.hexdigest(),'requested':requested,'returned':returned,'read_calls':calls,'eof':True}

owned=[];guards=[];temporary=[];p=None;terminal_confirmed=False;rows=[]
result={'state':'UNKNOWN','formal_starts':0,'issuer_qualified':False,'sources':rows}
if (r/'holder.journal.jsonl').exists() or (r/'holder.terminal.json').exists():raise SystemExit('ALREADY_ATTEMPTED')
try:
    sa=SA(ctypes.sizeof(SA),None,True);events=[]
    for _ in range(17):
        h=k.CreateEventW(ctypes.byref(sa),False,False,None)
        if not h:raise ctypes.WinError(ctypes.get_last_error())
        events.append(int(h));owned.append(int(h))
    providers=[];current=k.GetCurrentProcess()
    for item in entries:
        guard=k.CreateFileW(item['path'],0x80020000,1,None,3,0x00200000,None)
        if not guard or guard==INVALID:raise ctypes.WinError(ctypes.get_last_error())
        guards.append(int(guard));before=identity(guard)
        if before['identity']!=item['identity'] or before['bytes']!=item['bytes'] or before['delete_pending'] or before['directory']:
            raise RuntimeError('SOURCE_IDENTITY_MISMATCH')
        measured=hash_original(guard,item['bytes'])
        if measured['sha256']!=item['sha256']:raise RuntimeError('SOURCE_SHA_MISMATCH')
        rows.append({'expected':item,'before':before,'hash':measured});journal({'state':'SOURCE_PINNED','index':len(rows)-1,'identity':before,'hash':measured})
        meta=k.CreateFileW(item['path'],0x00120080,1,ctypes.byref(sa),3,0x00200000,None)
        if not meta or meta==INVALID:raise ctypes.WinError(ctypes.get_last_error())
        owned.append(int(meta));providers.append(int(meta))
        section=k.CreateFileMappingW(guard,None,2,0,0,None)
        if not section:raise ctypes.WinError(ctypes.get_last_error())
        temporary.append(int(section));grant=w.HANDLE()
        if not k.DuplicateHandle(current,section,current,ctypes.byref(grant),4,True,0):raise ctypes.WinError(ctypes.get_last_error())
        owned.append(int(grant.value));providers.append(int(grant.value));close_one(temporary.pop())
    vector=events[:15]+providers+events[15:];assert len(vector)==39 and len(set(vector))==39
    args=['x']*54
    for index,flag in {1:'--observe',4:'--root-parent',6:'--root-job',8:'--root-pid',10:'--root-created',12:'--external-raw',25:'--root-source',28:'--formal-providers',51:'--parent-source'}.items():args[index]=flag
    positions=[5,7,13,14,16,17,19,20,22,23,26,27]+list(range(29,51))+[52,53]
    for index,handle in zip(positions,vector[3:]):args[index]=str(handle)
    args[9]='123';args[11]='456';startup=subprocess.STARTUPINFO();startup.lpAttributeList={'handle_list':owned}
    journal({'state':'ABOUT_TO_CREATE','inherited':len(owned),'guards':len(guards)})
    p=subprocess.Popen([str(exe),'good']+list(map(str,vector[:3]))+args,stdin=subprocess.DEVNULL,
                       stdout=subprocess.PIPE,stderr=subprocess.PIPE,startupinfo=startup,close_fds=True,
                       creationflags=subprocess.CREATE_NO_WINDOW)
    born,_=times(p._handle);journal({'state':'CREATED','pid':p.pid,'created':str(born)})
    closed_launch=0
    while owned:close_one(owned.pop());closed_launch+=1
    try:out,err=p.communicate(timeout=30)
    except subprocess.TimeoutExpired:
        journal({'state':'ORIGINAL_RETAINED_UNKNOWN','pid':p.pid});out,err=p.communicate()
    again,end=times(p._handle);same=again==born and end>=born>0
    if not same:raise RuntimeError('ORIGINAL_TERMINAL_UNKNOWN')
    terminal_confirmed=True;fresh(r/'child.stdout.raw',out);fresh(r/'child.stderr.raw',err);actual=json.loads(out)
    result.update(child={'pid':p.pid,'created':str(born),'exited':str(end),'exit':p.returncode,
                         'same_original_handle':same,'stdout_eof':p.stdout.closed,'stderr_eof':p.stderr.closed,
                         'parent_launch_handles_closed':closed_launch,'actual':actual})
    if p.returncode!=0 or err or actual['state']!='PASS_EXPECTED_HANDOFF' or actual['forwarded']!=22:raise RuntimeError('CHILD_NOT_QUALIFIED')
    for i,h in enumerate(guards):
        after=identity(h);rows[i]['after']=after;rows[i]['same_original_identity']=after==rows[i]['before']
        if after!=rows[i]['before']:raise RuntimeError('SOURCE_END_IDENTITY_MISMATCH')
    result.update(source_requested_bytes=sum(x['hash']['requested'] for x in rows),
                  source_returned_bytes=sum(x['hash']['returned'] for x in rows),
                  source_read_calls=sum(x['hash']['read_calls'] for x in rows),
                  source_metadata_queries=44,guards_held_until_terminal=len(guards))
    p._handle.Close();p=None;result['original_child_handle_close_returned']=True
    guard_closes=0
    while guards:close_one(guards.pop());guard_closes+=1
    result['guard_closes_returned']=guard_closes
    if closed_launch!=39 or guard_closes!=11:raise RuntimeError('CLOSE_COUNT_MISMATCH')
    result['state']='PASS_SAME_GUARD_HASH_AND_HANDOFF'
except BaseException as e:
    result['issue']=repr(e)
    if p is not None and not terminal_confirmed:
        journal({'state':'ORIGINAL_RETAINED_UNKNOWN','pid':p.pid,'issue':repr(e)})
        print(json.dumps({'state':'ORIGINAL_RETAINED_UNKNOWN','pid':p.pid}),flush=True)
        threading.Event().wait()
finally:
    if p is None or terminal_confirmed:
        for h in temporary+owned+guards:
            if h not in unknown_closes:k.CloseHandle(h)
journal({'state':'FINAL','result':result['state']});fresh(r/'holder.terminal.json',(json.dumps(result,ensure_ascii=True,indent=2)+'\n').encode())
print(json.dumps({'state':result['state'],'source_requested_bytes':result.get('source_requested_bytes'),
                  'source_read_calls':result.get('source_read_calls'),'child':result.get('child'),'issue':result.get('issue')}))
sys.exit(0 if result['state']=='PASS_SAME_GUARD_HASH_AND_HANDOFF' else 2)
