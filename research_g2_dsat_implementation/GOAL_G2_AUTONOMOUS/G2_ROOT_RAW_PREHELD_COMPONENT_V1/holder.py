from pathlib import Path
from ctypes import wintypes as w
import ctypes,hashlib,json,os,subprocess,sys

r=Path(__file__).resolve().parent
cfg=json.loads((r/'build.json').read_bytes());exe=r/'root_raw_preheld_diagnostic.exe'
assert hashlib.sha256(exe.read_bytes()).hexdigest()==cfg['exe_sha256']
k=ctypes.WinDLL('kernel32',use_last_error=True)


class SecurityAttributes(ctypes.Structure):
    _fields_=[('length',w.DWORD),('descriptor',ctypes.c_void_p),('inherit',w.BOOL)]


class FileId(ctypes.Structure):
    _fields_=[('volume',ctypes.c_ulonglong),('file',ctypes.c_ubyte*16)]


class FileStandard(ctypes.Structure):
    _fields_=[('allocation',ctypes.c_longlong),('eof',ctypes.c_longlong),('links',w.DWORD),
              ('deleted',ctypes.c_ubyte),('directory',ctypes.c_ubyte)]


k.CreateEventW.argtypes=[ctypes.POINTER(SecurityAttributes),w.BOOL,w.BOOL,w.LPCWSTR];k.CreateEventW.restype=w.HANDLE
k.CreateFileW.argtypes=[w.LPCWSTR,w.DWORD,w.DWORD,ctypes.c_void_p,w.DWORD,w.DWORD,w.HANDLE];k.CreateFileW.restype=w.HANDLE
k.GetFileInformationByHandleEx.argtypes=[w.HANDLE,ctypes.c_int,ctypes.c_void_p,w.DWORD];k.GetFileInformationByHandleEx.restype=w.BOOL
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


def identity(h):
    fid=FileId();info=FileStandard()
    if not k.GetFileInformationByHandleEx(h,18,ctypes.byref(fid),ctypes.sizeof(fid)):raise ctypes.WinError(ctypes.get_last_error())
    if not k.GetFileInformationByHandleEx(h,1,ctypes.byref(info),ctypes.sizeof(info)):raise ctypes.WinError(ctypes.get_last_error())
    return {'id':f'{fid.volume:016x}'+bytes(fid.file).hex(),'bytes':info.eof,'links':info.links,
            'deleted':bool(info.deleted),'directory':bool(info.directory)}


def run(mode):
    owned=[];guards=[];closes=[]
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
        case=r/('fixtures_'+mode);case.mkdir(exist_ok=False)
        sa=SecurityAttributes(ctypes.sizeof(SecurityAttributes),None,True)
        events=[own(k.CreateEventW(ctypes.byref(sa),True,False,None),'event') for _ in range(31)]
        paths=[case/('lane%d.raw'%i) for i in range(4)];rows=[];grant=[]
        for path in paths:
            guard=own(k.CreateFileW(str(path),0xC0020000,3,None,1,0x00200080,None),'create_new_raw')
            guards.append(guard);info=identity(guard)
            assert info['bytes']==0 and info['links']==1 and not info['deleted'] and not info['directory']
            rows.append(info);grant.extend((dup(guard,0x120084),dup(guard,0x120080)))
        if mode=='wrong_access':grant[0]=own(k.CreateEventW(ctypes.byref(sa),True,False,None),'wrong_access_event')
        vector=events[:5]+grant+events[5:]
        assert len(vector)==39 and len(set(vector))==39
        args=['x']*54
        for index,flag in {1:'--observe',4:'--root-parent',6:'--root-job',8:'--root-pid',10:'--root-created',
                           12:'--external-raw',25:'--root-source',28:'--formal-providers',51:'--parent-source'}.items():args[index]=flag
        positions=[5,7,13,14,16,17,19,20,22,23,26,27]+list(range(29,51))+[52,53]
        for index,h in zip(positions,vector[3:]):args[index]=str(h)
        for i in range(4):args[15+3*i]=rows[i]['id']
        if mode=='wrong_id':args[15]=rows[1]['id']
        args[9]='123';args[11]='456'
        startup=subprocess.STARTUPINFO();startup.lpAttributeList={'handle_list':vector}
        journal({'state':'ABOUT_TO_CREATE','mode':mode,'fixture_paths':[str(x) for x in paths],
                 'initial_identities':rows,'inherited_count':len(vector)})
        p=subprocess.Popen([str(exe),'--raw-pending-component',mode]+[str(x) for x in vector[:3]]+args+[str(x) for x in paths],
            stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,startupinfo=startup,
            close_fds=True,creationflags=subprocess.CREATE_NO_WINDOW)
        born,_=times(p._handle);journal({'state':'CREATED','mode':mode,'pid':p.pid,'created':str(born)})
        for h in list(owned):
            if h not in guards:close(h)
        try:out,err=p.communicate(timeout=30)
        except subprocess.TimeoutExpired:
            journal({'state':'ORIGINAL_RETAINED_UNKNOWN','mode':mode,'pid':p.pid});out,err=p.communicate()
        again,end=times(p._handle);same=again==born and end>=born and end!=0
        final=[identity(h) for h in guards]
        fresh(r/(mode+'.stdout.raw'),out);fresh(r/(mode+'.stderr.raw'),err)
        data=json.loads(out)
        row={'mode':mode,'pid':p.pid,'created':str(born),'exited':str(end),'exit':p.returncode,
             'same_original_handle':same,'stdout_eof':p.stdout.closed,'stderr_eof':p.stderr.closed,
             'fixtures_initial':rows,'fixtures_final':final,'child':data}
        p._handle.Close();row['original_handle_close_returned']=True
        for h in list(guards):close(h);guards.remove(h)
        row['parent_close_returns']=len(closes);journal({'state':'TERMINAL','row':row})
        assert same and p.returncode==0 and not err and data['state']=='PASS' and rows==final
        assert data['slots']==39 and data['closed_slots']==39 and data['live']==0
        assert data['source_requests']==0 and data['write_requests']==0
        if mode=='good':assert data['accepted'] and data['attached']==4 and data['closed_return']
        elif mode=='wrong_binding':assert not data['accepted'] and data['uncertain'] and not data['closed_return']
        else:assert not data['accepted'] and data['closed_return']
        return row
    finally:
        for h in owned:k.CloseHandle(h)


if (r/'holder.journal.jsonl').exists() or (r/'terminal.json').exists():raise SystemExit('ALREADY_ATTEMPTED')
rows=[]
try:
    for mode in ('good','wrong_access','wrong_id','wrong_binding'):rows.append(run(mode))
    result={'state':'PASS_COMPONENT','rows':rows,'formal_starts':0,'formal_issuer_qualified':False,'raw_body_writes':0}
except BaseException as e:result={'state':'UNKNOWN','issue':repr(e),'rows':rows,'formal_starts':0}
journal({'state':'FINAL','result':result['state']});fresh(r/'terminal.json',(json.dumps(result,indent=2)+'\n').encode())
print(json.dumps(result));sys.exit(0 if result['state']=='PASS_COMPONENT' else 2)
