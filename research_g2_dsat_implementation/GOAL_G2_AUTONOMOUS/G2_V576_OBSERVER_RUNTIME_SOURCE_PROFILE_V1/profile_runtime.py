"""One read-only, bounded source window for the current observer definitions."""
from contextlib import ExitStack
import ctypes as c
from ctypes import wintypes as w
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
import threading
import types

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
SDK=Path(r'D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py')
OBSERVER=BASE/'G2_V574_LIVE_ISSUER_CONTROLLER_V1/FROZEN_V5/independent_observer.py'
OUTPUT=HERE/'runtime_source.actual.json'
OWNERS=('S-1-5-18','S-1-5-32-544','S-1-5-80-956008885-3418522649-1831038044-1853292631-2271478464')
def check(value,label):
    if not value:raise ValueError(label)
def frozen_module(name,path,count,digest):
    with path.open('rb',buffering=0) as source:body=source.read(count+1)
    check(len(body)==count and sha256(body).hexdigest()==digest,'PROFILE_CODE_BINDING')
    module=types.ModuleType(name);module.__file__=str(path);sys.modules[name]=module
    exec(compile(body,str(path),'exec'),module.__dict__)
    return module
sdk=frozen_module('_v576_bound_sdk',SDK,187148,'1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d')
observer=frozen_module('_v576_bound_observer',OBSERVER,22316,'54fd7e07643fc2fb87871c88f14b9bbd037c7538b371761d34c7dadda6f5f510')
limits=sdk.default_limits()
limits['R2'].update(work_calls=10000,tail_calls=2048,work_read_bytes=64*1024*1024,tail_read_bytes=4*1024*1024)
limits['R3'].update(handles=512,named_bytes=32*1024*1024)
limits['R4'].update(files=1,directories=0)
limits['R6']['write_bytes']=512*1024
limits['R7']['retained_bytes']=512*1024
api=sdk.Win32(sdk.new_budget(limits))
kernel=c.WinDLL(r'C:\Windows\System32\kernel32.dll',use_last_error=True)
psapi=c.WinDLL(r'C:\Windows\System32\psapi.dll',use_last_error=True)
nt=c.WinDLL(r'C:\Windows\System32\ntdll.dll')
psapi.EnumProcessModulesEx.argtypes=[w.HANDLE,c.c_void_p,w.DWORD,c.POINTER(w.DWORD),w.DWORD]
psapi.EnumProcessModulesEx.restype=w.BOOL
psapi.GetModuleFileNameExW.argtypes=[w.HANDLE,w.HMODULE,w.LPWSTR,w.DWORD]
psapi.GetModuleFileNameExW.restype=w.DWORD
kernel.CreateFileMappingW.argtypes=[w.HANDLE,c.c_void_p,w.DWORD,w.DWORD,w.DWORD,w.LPCWSTR]
kernel.CreateFileMappingW.restype=w.HANDLE
kernel.MapViewOfFile.argtypes=[w.HANDLE,w.DWORD,w.DWORD,w.DWORD,c.c_size_t]
kernel.MapViewOfFile.restype=c.c_void_p
kernel.UnmapViewOfFile.argtypes=[c.c_void_p];kernel.UnmapViewOfFile.restype=w.BOOL
nt.NtAreMappedFilesTheSame.argtypes=[c.c_void_p,c.c_void_p]
nt.NtAreMappedFilesTheSame.restype=c.c_long
psapi.GetProcessMemoryInfo.argtypes=[w.HANDLE,c.c_void_p,w.DWORD]
psapi.GetProcessMemoryInfo.restype=w.BOOL
current=types.SimpleNamespace(value=api.GetCurrentProcess())
probe_count=0
def key(path):return os.path.normcase(os.path.abspath(str(path)))
def python_census():
    global probe_count
    files={};embedded=[]
    for name,module in sorted(list(sys.modules.items())):
        if not isinstance(module,types.ModuleType):continue
        namespace=vars(module);spec=namespace.get('__spec__');origin=getattr(spec,'origin',None)
        if origin in ('built-in','frozen'):
            embedded.append({'module':name,'origin':origin});continue
        path=namespace.get('__file__')
        if not isinstance(path,str) or path.startswith('<'):continue
        files.setdefault(key(path),{'path':str(Path(path)),'modules':[],'kinds':[]})
        files[key(path)]['modules'].append(name);files[key(path)]['kinds'].append('python_module_origin')
        cached=namespace.get('__cached__')
        if isinstance(cached,str):
            probe_count+=1
            if Path(cached).is_file():
                row=files.setdefault(key(cached),{'path':str(Path(cached)),'modules':[],'kinds':[]})
                row['modules'].append(name);row['kinds'].append('existing_bytecode_cache')
    check(len(files)<=512,'PROFILE_MODULE_COUNT')
    return files,embedded
def image_census():
    modules=(w.HMODULE*128)();needed=w.DWORD()
    api.budget.charge('EnumProcessModulesEx_source_profile',read=c.sizeof(modules)+4)
    api.win(psapi.EnumProcessModulesEx(current.value,modules,c.sizeof(modules),c.byref(needed),3),'module census')
    check(needed.value%8==0 and needed.value<=c.sizeof(modules),'PROFILE_IMAGE_COUNT')
    rows={}
    for index in range(needed.value//8):
        path=c.create_unicode_buffer(2048)
        api.budget.charge('GetModuleFileNameExW_source_profile',read=c.sizeof(path))
        length=psapi.GetModuleFileNameExW(current.value,modules[index],path,len(path))
        check(0<length<len(path)-1,'PROFILE_IMAGE_PATH')
        check(key(path.value) not in rows,'PROFILE_IMAGE_ALIAS')
        rows[key(path.value)]={'path':path.value,'base':int(modules[index])}
    return rows
def snapshot_file(handle,path,ordinary,kind):
    identity=api.identity(handle,path,require_unique_link=False)
    descriptor=api.descriptor(handle);access=api.allowed_mask(descriptor['raw'],ordinary)
    hasher=sha256();left=identity['bytes'];requested=0;body_bytes=0
    check(0<=left<=64*1024*1024,'PROFILE_SOURCE_LENGTH')
    while left:
        width=min(left,65536);requested+=width
        body=api.read(handle,width);check(len(body)==width,'PROFILE_SOURCE_SHORT_READ')
        hasher.update(body);left-=width;body_bytes+=width
    requested+=1;check(not api.read(handle,1),'PROFILE_SOURCE_EOF')
    api.source_end_identity(handle,identity)
    return {'path':str(path),**identity,'sha256':hasher.hexdigest(),'owner':descriptor['owner'],
            'descriptor_protected':descriptor['protected'],'descriptor_sha256':descriptor['sha256'],
            'ordinary_maximum':access,'ordinary_write_bits':access&0xD0156,
            'trusted_owner':descriptor['owner'] in OWNERS,'kind':kind,
            'body_read_bytes':body_bytes,'ReadFile_requested':requested,'hash_chunk_cap':65536}

result={'schema':'g2-v576-observer-runtime-source-window/1','state':'UNKNOWN',
        'formal_native_starts':0,'role_starts':0,'credential_reads':0,'ACL_changes':0,
        'source_scope':'post-import ordinary source window; excludes before-first-instruction custody',
        'whole_G4_qualified':False,'source_rows':[],'mapping_rows':[]}
try:
    with ExitStack() as held:
        actor=api.fingerprint(current,expected_pid=os.getpid());token=api.token(current)
        check(token['elevated']==0 and token['type']==1 and not token['appcontainer'],'PROFILE_ORDINARY_SUBJECT')
        result['actor']=actor
        first=w.HANDLE();second=w.HANDLE()
        api.budget.charge('own_readonly_token_open')
        api.win(api.OpenProcessToken(current.value,10,c.byref(first)),'own source token')
        primary=held.enter_context(sdk.OwnedHandle(api,first.value,'source-profile-primary'))
        api.budget.charge('own_readonly_identification_duplicate')
        api.win(api.DuplicateTokenEx(primary.value,8,None,1,2,c.byref(second)),'ordinary source identification')
        ordinary=held.enter_context(sdk.OwnedHandle(api,second.value,'source-profile-identification'))
        # Resolve lazy access-check providers before the source census.
        probe=held.enter_context(api.open(SDK,0x80020080,share=1))
        api.allowed_mask(api.descriptor(probe)['raw'],ordinary)
        probe.close()
        python_before,embedded=python_census();images_before=image_census()
        all_files=dict(python_before)
        for canonical,row in images_before.items():
            previous=all_files.setdefault(canonical,{'path':row['path'],'modules':[],'kinds':[]})
            previous['kinds'].append('native_image')
        result['embedded_modules']=embedded
        result['source_object_count']=len(all_files)
        check(len(all_files)<=512,'PROFILE_COMBINED_SOURCE_COUNT')
        source_guards={};sections={};directory_guards={}
        for canonical,item in sorted(all_files.items()):
            path=Path(item['path'])
            handle=held.enter_context(api.open(path,0x80020080,share=1))
            row=snapshot_file(handle,path,ordinary,sorted(set(item['kinds'])))
            row['modules']=item['modules'];result['source_rows'].append(row)
            source_guards[canonical]=(handle,row)
            for parent in path.parents:
                identity_key=key(parent)
                if identity_key in directory_guards:continue
                check(len(directory_guards)<256,'PROFILE_DIRECTORY_COUNT')
                directory=held.enter_context(api.open(parent,0x120081,directory=True,share=3))
                identity=api.identity(directory,parent,directory=True)
                directory_guards[identity_key]=(directory,parent,identity)
            if canonical in images_before:
                api.budget.charge('CreateFileMappingW_readonly_noexecute_source_image')
                section=kernel.CreateFileMappingW(handle.value,None,0x11000002,0,0,None)
                api.win(section,'readonly source image section')
                section=held.enter_context(sdk.OwnedHandle(api,section,'source-profile-image-section'))
                sections[canonical]=section
                api.budget.charge('MapViewOfFile_readonly_source_image')
                view=kernel.MapViewOfFile(section.value,4,0,0,0)
                api.win(view,'readonly source image view')
                try:
                    api.budget.charge('NtAreMappedFilesTheSame_loaded_source')
                    status=nt.NtAreMappedFilesTheSame(images_before[canonical]['base'],view)&0xffffffff
                    check(status==0,'PROFILE_IMAGE_OBJECT_MISMATCH')
                    result['mapping_rows'].append({'path':str(path),'identity':row['identity'],'status':status,
                        'source_section_readonly':True,'source_section_noexecute':True})
                finally:
                    api.budget.charge('UnmapViewOfFile_source_image',tail=True)
                    api.win(kernel.UnmapViewOfFile(view),'source view release')
        python_after,embedded_after=python_census();images_after=image_census()
        check(set(python_before)==set(python_after) and embedded==embedded_after,'PROFILE_PYTHON_CENSUS_CHANGED')
        check(images_before==images_after,'PROFILE_IMAGE_CENSUS_CHANGED')
        for handle,row in source_guards.values():api.source_end_identity(handle,row)
        for directory,path,identity in directory_guards.values():
            after=api.identity(directory,path,directory=True)
            check(after['identity']==identity['identity'],'PROFILE_PARENT_ID_CHANGED')
        result['retained_directory_count']=len(directory_guards)
        result['ordinary_writable_sources']=[row['path'] for row in result['source_rows'] if row['ordinary_write_bits']]
        result['unrecognized_source_owners']=[row['path'] for row in result['source_rows'] if not row['trusted_owner']]
        result['body_read_bytes']=sum(row['body_read_bytes'] for row in result['source_rows'])
        result['ReadFile_requested']=sum(row['ReadFile_requested'] for row in result['source_rows'])
        result['native_image_count']=len(images_before)
        result['python_source_path_count']=len(python_before)
        result['in_process_source_window_verified']=True
    check(not api.budget.retained and api.budget.live_handles==0,'PROFILE_HANDLE_RELEASE')
    result['state']='PASS_SCOPED_OBSERVER_RUNTIME_SOURCE_WINDOW'
except Exception as error:
    result['issue']={'type':type(error).__name__,'message':str(error)[:256]}
result['python_cache_file_probes']=probe_count
result['meter_snapshot_before_final_record']=api.budget.snapshot()
result['counter_scope']='SDK explicit operations; Python import/discovery, loader and interpreter initialization remain separately priced.'
result['final_record_suffix']={'file_creations':1,'named_open_write_flush_close':4,'write_bytes':'actual final file length'}
if api.budget.retained or api.budget.live_handles:
    print(json.dumps({'state':'UNKNOWN_SOURCE_CUSTODY_RETAINED','issue':result.get('issue')}),flush=True)
    threading.Event().wait()
raw=(json.dumps(result,ensure_ascii=True,indent=2)+'\n').encode('ascii')
check(len(raw)<=512*1024,'PROFILE_RECORD_CAPACITY')
api.budget.creation('files');api.budget.charge('profile_final_open_write_flush_close',calls=4,write=len(raw),tail=True)
api.budget.hold();record=None;closed=False
try:
    record=OUTPUT.open('xb',buffering=0);check(record.write(raw)==len(raw),'PROFILE_RECORD_SHORT_WRITE');os.fsync(record.fileno())
finally:
    if record is not None:
        try:record.close();closed=True
        except Exception:
            api.budget.retained.append(record)
            threading.Event().wait()
    if record is None or closed:api.budget.released()
print(json.dumps({'state':result['state'],'source_objects':result.get('source_object_count'),
                  'ReadFile_requested':result.get('ReadFile_requested'),'issue':result.get('issue'),'path':str(OUTPUT)},ensure_ascii=True))
raise SystemExit(0 if result['state'].startswith('PASS_') else 2)
