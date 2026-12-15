from pathlib import Path
from ctypes import wintypes as w
import ctypes,hashlib,json,os,re,struct,subprocess,sys

r=Path(__file__).resolve().parent
cfg=json.loads((r.parent/'G2_ROOT_BACKING_STATUS_REPORT_COMPONENT_V1'/'build.json').read_bytes());exe=r.parent/'G2_ROOT_BACKING_STATUS_REPORT_COMPONENT_V1'/'root_backing_status_diagnostic.exe';exe_bytes=exe.read_bytes()
assert hashlib.sha256(exe_bytes).hexdigest()==cfg['exe_sha256']
catalog=(r.parent/'G2_ELEVEN_PROVIDER_CANDIDATES_BUILD_V1'/'g2_formal_provider_catalog_v1.h').read_text(encoding='utf8')
items=re.findall(r'\{L"([^"]+)",\s*"([0-9a-f]{48})",\s*(\d+),\s*"([0-9a-f]{64})"\}',catalog)
assert len(items)==11
paths=[x[0].replace('\\\\','\\') for x in items]
k=ctypes.WinDLL('kernel32',use_last_error=True);nt=ctypes.WinDLL('ntdll',use_last_error=True)


class SecurityAttributes(ctypes.Structure):
    _fields_=[('length',w.DWORD),('descriptor',ctypes.c_void_p),('inherit',w.BOOL)]


class FileId(ctypes.Structure):
    _fields_=[('volume',ctypes.c_ulonglong),('file',ctypes.c_ubyte*16)]


class FileStandard(ctypes.Structure):
    _fields_=[('allocation',ctypes.c_longlong),('eof',ctypes.c_longlong),('links',w.DWORD),
              ('deleted',ctypes.c_ubyte),('directory',ctypes.c_ubyte)]


k.CreateEventW.argtypes=[ctypes.POINTER(SecurityAttributes),w.BOOL,w.BOOL,w.LPCWSTR];k.CreateEventW.restype=w.HANDLE
k.CreateFileW.argtypes=[w.LPCWSTR,w.DWORD,w.DWORD,ctypes.c_void_p,w.DWORD,w.DWORD,w.HANDLE];k.CreateFileW.restype=w.HANDLE
k.CreateFileMappingW.argtypes=[w.HANDLE,ctypes.c_void_p,w.DWORD,w.DWORD,w.DWORD,w.LPCWSTR];k.CreateFileMappingW.restype=w.HANDLE
k.MapViewOfFile.argtypes=[w.HANDLE,w.DWORD,w.DWORD,w.DWORD,ctypes.c_size_t];k.MapViewOfFile.restype=ctypes.c_void_p
k.UnmapViewOfFile.argtypes=[ctypes.c_void_p];k.UnmapViewOfFile.restype=w.BOOL
k.GetModuleHandleW.argtypes=[w.LPCWSTR];k.GetModuleHandleW.restype=w.HMODULE
nt.NtAreMappedFilesTheSame.argtypes=[ctypes.c_void_p,ctypes.c_void_p];nt.NtAreMappedFilesTheSame.restype=ctypes.c_long
k.GetFileInformationByHandleEx.argtypes=[w.HANDLE,ctypes.c_int,ctypes.c_void_p,w.DWORD];k.GetFileInformationByHandleEx.restype=w.BOOL
k.ReadFile.argtypes=[w.HANDLE,ctypes.c_void_p,w.DWORD,ctypes.POINTER(w.DWORD),ctypes.c_void_p];k.ReadFile.restype=w.BOOL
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


def digest_and_extent(h,length):
    digest=hashlib.sha256();head=b'';requests=[];remaining=length
    while remaining:
        count=min(131072,remaining);buf=(ctypes.c_ubyte*count)();got=w.DWORD()
        if not k.ReadFile(h,buf,count,ctypes.byref(got),None) or got.value!=count:raise OSError(ctypes.get_last_error(),'source ReadFile')
        data=bytes(buf);digest.update(data);head=(head+data)[:4096];requests.append(count);remaining-=count
    b=(ctypes.c_ubyte*1)();got=w.DWORD()
    if not k.ReadFile(h,b,1,ctypes.byref(got),None) or got.value:raise OSError(ctypes.get_last_error(),'source EOF')
    requests.append(1)
    assert head[:2]==b'MZ';offset=struct.unpack_from('<I',head,0x3c)[0]
    assert offset+84<=len(head) and head[offset:offset+4]==b'PE\0\0'
    assert struct.unpack_from('<H',head,offset+4)[0]==0x8664 and struct.unpack_from('<H',head,offset+24)[0]==0x20b
    extent=struct.unpack_from('<I',head,offset+24+56)[0]
    assert extent and extent%4096==0
    return digest.hexdigest(),extent,requests


def run():
    owned=[];guards=[];views=[];closes=[]
    def own(h,label):
        if not h or h==invalid:raise OSError(ctypes.get_last_error(),label)
        owned.append(int(h));return int(h)
    def close(h):
        if not k.CloseHandle(h):raise OSError(ctypes.get_last_error(),'CloseHandle')
        owned.remove(h);closes.append(True)
    def dup(h,access):
        out=w.HANDLE()
        if not k.DuplicateHandle(k.GetCurrentProcess(),h,k.GetCurrentProcess(),ctypes.byref(out),access,True,0):raise ctypes.WinError(ctypes.get_last_error())
        return own(out.value,'duplicate')
    def section(h):return own(k.CreateFileMappingW(h,None,2,0,4096,None),'section')
    try:
        case=r/'fixtures_combined';case.mkdir(exist_ok=False)
        sa=SecurityAttributes(ctypes.sizeof(SecurityAttributes),None,True)
        events=[own(k.CreateEventW(ctypes.byref(sa),True,False,None),'event') for _ in range(7)]
        rawpaths=[case/('lane%d.raw'%i) for i in range(4)];rawinitial=[];raw=[]
        for path in rawpaths:
            g=own(k.CreateFileW(str(path),0xC0020000,3,None,1,0x00200080,None),'create_new_raw')
            guards.append(g);v=identity(g);assert v['bytes']==0 and v['links']==1;rawinitial.append(v)
            raw.extend((dup(g,0x120084),dup(g,0x120080)))
        providers=[]
        for path in paths:
            g=own(k.CreateFileW(path,0x80020000,1,None,3,0x00200000,None),'provider')
            guards.append(g);m=dup(g,0x120080);full=section(g);s=dup(full,4);close(full);providers.extend((m,s))
        parent_path=str(Path(sys.executable))
        pg=own(k.CreateFileW(parent_path,0x80020000,1,None,3,0x00200000,None),'parent_source')
        guards.append(pg);pinitial=identity(pg);parent_sha,extent,requests=digest_and_extent(pg,pinitial['bytes'])
        pm=dup(pg,0x120080);full=section(pg)
        view=k.MapViewOfFile(full,4,0,0,4096)
        if not view:raise ctypes.WinError(ctypes.get_last_error())
        views.append(view);status=nt.NtAreMappedFilesTheSame(k.GetModuleHandleW(None),view)&0xffffffff
        if status!=0:raise RuntimeError('PARENT_SELF_BACKING_%08x'%status)
        if not k.UnmapViewOfFile(view):raise ctypes.WinError(ctypes.get_last_error())
        views.pop();ps=dup(providers[1],4);close(full)
        vector=events[:5]+raw+events[5:]+providers+[pm,ps]
        assert len(vector)==39 and len(set(vector))==39
        args=['x']*54
        for index,flag in {1:'--observe',4:'--root-parent',6:'--root-job',8:'--root-pid',10:'--root-created',
                           12:'--external-raw',25:'--root-source',28:'--formal-providers',51:'--parent-source'}.items():args[index]=flag
        positions=[5,7,13,14,16,17,19,20,22,23,26,27]+list(range(29,51))+[52,53]
        for index,h in zip(positions,vector[3:]):args[index]=str(h)
        for i in range(4):args[15+3*i]=rawinitial[i]['id']
        args[9]='123';args[11]='456'
        startup=subprocess.STARTUPINFO();startup.lpAttributeList={'handle_list':vector}
        journal({'state':'ABOUT_TO_CREATE','source_guards':len(guards),'inherited_count':len(vector),
                 'parent_source':pinitial,'parent_sha256':parent_sha,'parent_extent':extent,'parent_read_requests':requests,
                 'fixture_paths':[str(x) for x in rawpaths],'fixture_initial':rawinitial})
        command=[str(exe),'--combined-component','combined']+[str(x) for x in vector[:3]]+args+[str(x) for x in rawpaths]
        command += [parent_path,pinitial['id'],parent_sha,str(pinitial['bytes']),str(extent)]
        p=subprocess.Popen(command,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,startupinfo=startup,
                           close_fds=True,creationflags=subprocess.CREATE_NO_WINDOW)
        born,_=times(p._handle);journal({'state':'CREATED','pid':p.pid,'created':str(born)})
        for h in list(owned):
            if h not in guards:close(h)
        try:out,err=p.communicate(timeout=30)
        except subprocess.TimeoutExpired:
            journal({'state':'ORIGINAL_RETAINED_UNKNOWN','pid':p.pid});out,err=p.communicate()
        again,end=times(p._handle);same=again==born and end>=born and end!=0
        final=[identity(h) for h in guards[:4]];parent_final=identity(pg)
        fresh(r/'child.stdout.raw',out);fresh(r/'child.stderr.raw',err)
        head,report_raw=out.split(b'\n',1);data=json.loads(head);report=json.loads(report_raw)
        fresh(r/'root_report.raw',report_raw)
        counts={x['api']:x for x in report['API_phase_counts']}
        assert len(counts)==81 and len(report['handle_ledger'])==41
        assert report['root_report_finalization_tariff']['own_report_bytes']==len(report_raw)
        assert counts['ParentSection']['work'][0]==1 and counts['ParentQuery']['work'][0]==7
        assert counts['ParentBackingCheck']['work'][0]==1 and counts['ParentUnmap']['tail'][0]==2
        native=report['native_backing_returns'];assert len(native['rows'])==1
        assert native['rows'][0][0]==native['parent_op'] and native['rows'][0][2]==2 and native['rows'][0][8]==0xC00000D4 and (int(native['rows'][0][3])&0xffffffff)==0xC00000D4
        row={'pid':p.pid,'created':str(born),'exited':str(end),'exit':p.returncode,'same_original_handle':same,
             'stdout_eof':p.stdout.closed,'stderr_eof':p.stderr.closed,'source_guards_held_at_terminal':len(guards),
             'fixture_initial':rawinitial,'fixture_final':final,'parent_source_initial':pinitial,'parent_source_final':parent_final,
             'parent_source_requests':requests,'parent_source_sha256':parent_sha,'parent_image_extent':extent,
             'parent_loaded_backing_status':status,'component_binary_hash_body_bytes':len(exe_bytes),'child':data,
             'report':{'bytes':len(report_raw),'sha256':hashlib.sha256(report_raw).hexdigest(),
                       'state':report['state'],'api_rows':len(counts),'held_slots':len(report['handle_ledger']),
                       'tariff':report['root_report_finalization_tariff'],'before':report['before_root_report'],
                       'native_backing_returns':native}}
        p._handle.Close();row['original_handle_close_returned']=True
        for h in list(guards):close(h);guards.remove(h)
        row['parent_close_returns']=len(closes);journal({'state':'TERMINAL','row':row})
        assert same and p.returncode==5 and not err and data['state']=='FAIL' and rawinitial==final and pinitial==parent_final
        assert not data['source_ok'] and data['attached']==4 and data['live']==0 and data['source_requests']==0 and data['write_requests']==0
        assert data['issue']=='PARENT_SOURCE_BACKING_OR_CLEANUP'
        assert not data['formal_issuer_qualified'] and data['formal_starts']==0
        return row
    finally:
        for view in views:k.UnmapViewOfFile(view)
        for h in owned:k.CloseHandle(h)


if (r/'holder.journal.jsonl').exists() or (r/'terminal.json').exists():raise SystemExit('ALREADY_ATTEMPTED')
try:result={'state':'PASS_COMPONENT','row':run(),'formal_starts':0,'formal_issuer_qualified':False}
except BaseException as e:result={'state':'UNKNOWN','issue':repr(e),'formal_starts':0}
journal({'state':'FINAL','result':result['state']});fresh(r/'terminal.json',(json.dumps(result,indent=2)+'\n').encode())
print(json.dumps(result));sys.exit(0 if result['state']=='PASS_COMPONENT' else 2)
