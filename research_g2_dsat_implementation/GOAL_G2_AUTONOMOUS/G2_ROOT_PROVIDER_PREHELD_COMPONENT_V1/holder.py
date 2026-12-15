from pathlib import Path
from ctypes import wintypes as w
import ctypes,hashlib,json,os,re,subprocess,sys

r=Path(__file__).resolve().parent
cfg=json.loads((r/'build.json').read_bytes());exe=r/'root_provider_preheld_diagnostic.exe'
assert hashlib.sha256(exe.read_bytes()).hexdigest()==cfg['exe_sha256']
catalog=(r.parent/'G2_ELEVEN_PROVIDER_CANDIDATES_BUILD_V1'/'g2_formal_provider_catalog_v1.h').read_text(encoding='utf8')
items=re.findall(r'\{L"([^"]+)",\s*"([0-9a-f]{48})",\s*(\d+),\s*"([0-9a-f]{64})"\}',catalog)
assert len(items)==11
paths=[x[0].replace('\\\\','\\') for x in items]
k=ctypes.WinDLL('kernel32',use_last_error=True)


class SecurityAttributes(ctypes.Structure):
    _fields_=[('length',w.DWORD),('descriptor',ctypes.c_void_p),('inherit',w.BOOL)]


k.CreateEventW.argtypes=[ctypes.POINTER(SecurityAttributes),w.BOOL,w.BOOL,w.LPCWSTR];k.CreateEventW.restype=w.HANDLE
k.CreateFileW.argtypes=[w.LPCWSTR,w.DWORD,w.DWORD,ctypes.c_void_p,w.DWORD,w.DWORD,w.HANDLE];k.CreateFileW.restype=w.HANDLE
k.CreateFileMappingW.argtypes=[w.HANDLE,ctypes.c_void_p,w.DWORD,w.DWORD,w.DWORD,w.LPCWSTR];k.CreateFileMappingW.restype=w.HANDLE
k.GetCurrentProcess.restype=w.HANDLE
k.DuplicateHandle.argtypes=[w.HANDLE,w.HANDLE,w.HANDLE,ctypes.POINTER(w.HANDLE),w.DWORD,w.BOOL,w.DWORD];k.DuplicateHandle.restype=w.BOOL
k.CloseHandle.argtypes=[w.HANDLE];k.CloseHandle.restype=w.BOOL
k.GetProcessTimes.argtypes=[w.HANDLE]+[ctypes.POINTER(w.FILETIME)]*4;k.GetProcessTimes.restype=w.BOOL
invalid=ctypes.c_void_p(-1).value


def fresh(path,data):
    with path.open('xb') as f:f.write(data);f.flush();os.fsync(f.fileno())


def journal(row):
    with (r/'holder.journal.jsonl').open('ab',buffering=0) as f:f.write((json.dumps(row)+'\n').encode());os.fsync(f.fileno())


def times(h):
    x=[w.FILETIME() for _ in range(4)]
    if not k.GetProcessTimes(h,*(ctypes.byref(v) for v in x)):raise ctypes.WinError(ctypes.get_last_error())
    return [v.dwLowDateTime+(v.dwHighDateTime<<32) for v in x[:2]]


def run(mode):
    owned=[];guards=[];launch=[];closes=[]
    def own(h,label):
        if not h or h==invalid:raise OSError(ctypes.get_last_error(),label)
        owned.append(int(h));return int(h)
    def close(h):
        if not k.CloseHandle(h):raise OSError(ctypes.get_last_error(),'CloseHandle')
        owned.remove(h);closes.append(True)
    def dup(h,access):
        out=w.HANDLE()
        if not k.DuplicateHandle(k.GetCurrentProcess(),h,k.GetCurrentProcess(),ctypes.byref(out),access,True,0):
            raise OSError(ctypes.get_last_error(),'DuplicateHandle')
        return own(out.value,'duplicate')
    try:
        sa=SecurityAttributes(ctypes.sizeof(SecurityAttributes),None,True)
        events=[own(k.CreateEventW(ctypes.byref(sa),True,False,None),'event') for _ in range(17)]
        providers=[]
        for path in paths:
            guard=own(k.CreateFileW(path,0x80000000|0x20000,1,None,3,0x00200000,None),'source')
            guards.append(guard);meta=dup(guard,0x120080)
            section=own(k.CreateFileMappingW(guard,None,2,0,4096,None),'section')
            narrowed=dup(section,4);close(section);providers.extend((meta,narrowed))
        if mode=='wrong_file':providers[0],providers[2]=providers[2],providers[0]
        if mode=='wrong_access':
            extra=own(k.CreateEventW(ctypes.byref(sa),True,False,None),'wrong_access_event')
            providers[0]=extra
        vector=events[:15]+providers+events[15:]
        assert len(vector)==39 and len(set(vector))==39
        args=['x']*54
        for index,flag in {1:'--observe',4:'--root-parent',6:'--root-job',8:'--root-pid',10:'--root-created',
                           12:'--external-raw',25:'--root-source',28:'--formal-providers',51:'--parent-source'}.items():args[index]=flag
        positions=[5,7,13,14,16,17,19,20,22,23,26,27]+list(range(29,51))+[52,53]
        for index,h in zip(positions,vector[3:]):args[index]=str(h)
        args[9]='123';args[11]='456'
        startup=subprocess.STARTUPINFO();startup.lpAttributeList={'handle_list':vector}
        journal({'state':'ABOUT_TO_CREATE','mode':mode,'source_guards':len(guards),'inherited_count':len(vector)})
        p=subprocess.Popen([str(exe),'--provider-pending-component',mode]+[str(x) for x in vector[:3]]+args,
            stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,startupinfo=startup,
            close_fds=True,creationflags=subprocess.CREATE_NO_WINDOW)
        born,_=times(p._handle);journal({'state':'CREATED','mode':mode,'pid':p.pid,'created':str(born)})
        # Original file guards stay held across the child's complete lifetime.
        for h in list(owned):
            if h not in guards:close(h)
        try:out,err=p.communicate(timeout=30)
        except subprocess.TimeoutExpired:
            journal({'state':'ORIGINAL_RETAINED_UNKNOWN','mode':mode,'pid':p.pid});out,err=p.communicate()
        again,end=times(p._handle);same=again==born and end>=born and end!=0
        fresh(r/(mode+'.stdout.raw'),out);fresh(r/(mode+'.stderr.raw'),err)
        data=json.loads(out)
        row={'mode':mode,'pid':p.pid,'created':str(born),'exited':str(end),'exit':p.returncode,
             'same_original_handle':same,'stdout_eof':p.stdout.closed,'stderr_eof':p.stderr.closed,
             'source_guards_held_at_terminal':len(guards),'child':data}
        p._handle.Close();row['original_handle_close_returned']=True
        for h in list(guards):close(h);guards.remove(h)
        row['parent_close_returns']=len(closes);journal({'state':'TERMINAL','row':row})
        assert same and p.returncode==0 and not err and data['state']=='PASS'
        assert data['claimed']==22 and data['slots']==39 and data['live']==0 and data['closed']
        assert data['source_requests']==0 and data['accepted']==(mode=='good')
        if mode=='wrong_access':assert data['issue']=='ROOT_HANDLE_NOT_QUERY_ONLY'
        if mode=='wrong_file':assert data['issue'] in ('PHYSICAL_PATH_SHAPE','FORMAL_PROVIDER_METADATA_ID')
        return row
    finally:
        for h in owned:k.CloseHandle(h)


if (r/'holder.journal.jsonl').exists() or (r/'terminal.json').exists():raise SystemExit('ALREADY_ATTEMPTED')
rows=[]
try:
    for mode in ('good','wrong_access','wrong_file'):rows.append(run(mode))
    result={'state':'PASS_COMPONENT','rows':rows,'formal_starts':0,'formal_issuer_qualified':False,'provider_bodies_read':False}
except BaseException as e:result={'state':'UNKNOWN','issue':repr(e),'rows':rows,'formal_starts':0}
journal({'state':'FINAL','result':result['state']});fresh(r/'terminal.json',(json.dumps(result,indent=2)+'\n').encode())
print(json.dumps(result));sys.exit(0 if result['state']=='PASS_COMPONENT' else 2)
