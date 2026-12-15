"""Read published V3 bytes/metadata and own-token effective rights; never load the candidate."""
import ctypes,hashlib,json,os
from ctypes import wintypes as w
from pathlib import Path
R=Path(__file__).resolve().parent
PUB=R/'R56_NAMED_RECEIPT_ISSUER_PUBLICATION_V2'
D=R/'R56_NAMED_RECEIPT_V3_ORDINARY_READBACK_V1';assert not D.exists()
published=json.loads((PUB/'publication.actual.json').read_bytes())
assert published['state']=='PREPARED_READONLY_RUNTIME_TREE'
source=published['files'][0];binary=Path(source['path'])
k=ctypes.WinDLL('kernel32',use_last_error=True);a=ctypes.WinDLL('advapi32',use_last_error=True)
def bind(lib,name,result,*args):
    f=getattr(lib,name);f.restype=result;f.argtypes=list(args);return f
open_file=bind(k,'CreateFileW',w.HANDLE,w.LPCWSTR,w.DWORD,w.DWORD,ctypes.c_void_p,w.DWORD,w.DWORD,w.HANDLE)
info=bind(k,'GetFileInformationByHandleEx',w.BOOL,w.HANDLE,ctypes.c_int,ctypes.c_void_p,w.DWORD)
read_file=bind(k,'ReadFile',w.BOOL,w.HANDLE,ctypes.c_void_p,w.DWORD,ctypes.POINTER(w.DWORD),ctypes.c_void_p)
close=bind(k,'CloseHandle',w.BOOL,w.HANDLE)
final_path=bind(k,'GetFinalPathNameByHandleW',w.DWORD,w.HANDLE,w.LPWSTR,w.DWORD,w.DWORD)
get_process=bind(k,'GetCurrentProcess',w.HANDLE)
in_job=bind(k,'IsProcessInJob',w.BOOL,w.HANDLE,w.HANDLE,ctypes.POINTER(w.BOOL))
open_token=bind(a,'OpenProcessToken',w.BOOL,w.HANDLE,w.DWORD,ctypes.POINTER(w.HANDLE))
token_info=bind(a,'GetTokenInformation',w.BOOL,w.HANDLE,ctypes.c_int,ctypes.c_void_p,w.DWORD,ctypes.POINTER(w.DWORD))
duplicate_token=bind(a,'DuplicateTokenEx',w.BOOL,w.HANDLE,w.DWORD,ctypes.c_void_p,ctypes.c_int,ctypes.c_int,ctypes.POINTER(w.HANDLE))
get_sd=bind(a,'GetKernelObjectSecurity',w.BOOL,w.HANDLE,w.DWORD,ctypes.c_void_p,w.DWORD,ctypes.POINTER(w.DWORD))
valid_sd=bind(a,'IsValidSecurityDescriptor',w.BOOL,ctypes.c_void_p)
sd_length=bind(a,'GetSecurityDescriptorLength',w.DWORD,ctypes.c_void_p)
sd_owner=bind(a,'GetSecurityDescriptorOwner',w.BOOL,ctypes.c_void_p,ctypes.POINTER(ctypes.c_void_p),ctypes.POINTER(w.BOOL))
sd_control=bind(a,'GetSecurityDescriptorControl',w.BOOL,ctypes.c_void_p,ctypes.POINTER(w.WORD),ctypes.POINTER(w.DWORD))
sid_string=bind(a,'ConvertSidToStringSidW',w.BOOL,ctypes.c_void_p,ctypes.POINTER(w.LPWSTR))
local_free=bind(k,'LocalFree',ctypes.c_void_p,ctypes.c_void_p)
class Mapping(ctypes.Structure):_fields_=[('read',w.DWORD),('write',w.DWORD),('execute',w.DWORD),('all',w.DWORD)]
access=bind(a,'AccessCheck',w.BOOL,ctypes.c_void_p,w.HANDLE,w.DWORD,ctypes.POINTER(Mapping),ctypes.c_void_p,ctypes.POINTER(w.DWORD),ctypes.POINTER(w.DWORD),ctypes.POINTER(w.BOOL))
handles=[];rows=[]
result={'schema':'r56-named-receipt-v3-ordinary-readback/1','state':'UNKNOWN','tool_helper_pid':os.getpid(),
 'candidate_binary_runs':0,'receiver_starts':0,'elevation_calls':0,'management_provider_calls':0,
 'protected_writes':0,'existing_ACL_changes':0,'credential_reads':0,'impersonation_calls':0,
 'scope':'ordinary read-only metadata/source review; own token only; candidate code never loaded'}
def require(value,stage):
    if not value:raise RuntimeError(stage+':'+str(ctypes.get_last_error()))
def metadata(h):
    values=[]
    for kind,width in ((18,24),(1,24),(9,8)):
        b=ctypes.create_string_buffer(width);require(info(h,kind,b,width),'FILE_INFO');values.append(b.raw)
    ident,standard,tag=values
    return {'identity':f"{int.from_bytes(ident[:8],'little'):016x}"+ident[8:].hex(),
      'bytes':int.from_bytes(standard[8:16],'little',signed=True),'links':int.from_bytes(standard[16:20],'little'),
      'delete_pending':bool(standard[20]),'directory':bool(standard[21]),'attributes':int.from_bytes(tag[:4],'little')}
def descriptor(h):
    b=ctypes.create_string_buffer(4096);needed=w.DWORD()
    ctypes.set_last_error(0);ok=bool(get_sd(h,7,b,4096,ctypes.byref(needed)));error=ctypes.get_last_error()
    require(ok,'DESCRIPTOR_QUERY');require(valid_sd(b),'DESCRIPTOR_VALID')
    length=sd_length(b);require(20<=length<=4096,'DESCRIPTOR_LENGTH')
    owner=ctypes.c_void_p();defaulted=w.BOOL();require(sd_owner(b,ctypes.byref(owner),ctypes.byref(defaulted)),'DESCRIPTOR_OWNER')
    text=w.LPWSTR();require(sid_string(owner,ctypes.byref(text)),'OWNER_SID')
    try:name=text.value
    finally:require(local_free(text) is None,'OWNER_SID_FREE')
    control,revision=w.WORD(),w.DWORD();require(sd_control(b,ctypes.byref(control),ctypes.byref(revision)),'DESCRIPTOR_CONTROL')
    return b,{'owner':name,'protected':bool(control.value&0x1000),'length_needed':needed.value,
              'actual_length':length,'immediate_error':error,'sha256':hashlib.sha256(b.raw[:length]).hexdigest()}
D.mkdir()
try:
    job=w.BOOL();require(in_job(get_process(),None,ctypes.byref(job)),'SELF_JOB');result['tool_in_job']=bool(job.value)
    primary=w.HANDLE();require(open_token(get_process(),10,ctypes.byref(primary)),'OWN_TOKEN');handles.append(primary.value)
    result['own_token']={}
    for kind,name in ((8,'type'),(20,'elevated'),(29,'appcontainer')):
        v,n=w.DWORD(),w.DWORD();require(token_info(primary,kind,ctypes.byref(v),4,ctypes.byref(n)),'OWN_TOKEN_FIELD')
        require(n.value==4,'TOKEN_FIELD_SIZE');result['own_token'][name]=v.value
    require(result['own_token']=={'type':1,'elevated':0,'appcontainer':0},'ORDINARY_TOOL_REQUIRED')
    subject=w.HANDLE();require(duplicate_token(primary,8,None,1,2,ctypes.byref(subject)),'OWN_IDENTIFICATION_COPY');handles.append(subject.value)
    for path,directory in ((binary.parent.parent,True),(binary.parent,True),(binary,False)):
        h=open_file(str(path),0x80020080 if not directory else 0x20080,1,None,3,0x00200000|(0x02000000 if directory else 0),None)
        require(h and h!=ctypes.c_void_p(-1).value,'READ_ONLY_OPEN');handles.append(h)
        first=metadata(h);require(first['directory']==directory and not first['delete_pending'] and not first['attributes']&0x400,'OBJECT_SHAPE')
        resolved=ctypes.create_unicode_buffer(512);n=final_path(h,resolved,512,0)
        require(0<n<512 and resolved.value.casefold()==('\\\\?\\'+str(path)).casefold(),'FINAL_PATH')
        buffer,sd=descriptor(h)
        fresh,fresh_sd=descriptor(h);require(fresh_sd['sha256']==sd['sha256'],'DESCRIPTOR_STABILITY')
        mapping=Mapping(0x120089,0x120116,0x1200a0,0x1f01ff);privs=ctypes.create_string_buffer(1024)
        size,granted,status=w.DWORD(1024),w.DWORD(),w.BOOL()
        require(access(fresh,subject,0x02000000,ctypes.byref(mapping),privs,ctypes.byref(size),ctypes.byref(granted),ctypes.byref(status)),'OWN_ORDINARY_ACCESS_CHECK')
        require(sd['owner']=='S-1-5-32-544' and sd['protected'] and not(granted.value&0x000D0156),'READONLY_AUTHORITY')
        row={'path':str(path),'first':first,'descriptor':sd,'ordinary_maximum':granted.value,'final_path':resolved.value}
        if not directory:
            require(first['identity']==source['identity'] and first['bytes']==source['bytes'] and first['links']==1,'EXACT_PUBLISHED_OBJECT')
            digest=hashlib.sha256();remaining=first['bytes'];calls=requests=0
            while remaining:
                request=min(65536,remaining);buf=ctypes.create_string_buffer(request);got=w.DWORD()
                require(read_file(h,buf,request,ctypes.byref(got),None) and got.value==request,'EXACT_READ')
                digest.update(buf.raw[:got.value]);remaining-=got.value;calls+=1;requests+=request
            tail=ctypes.create_string_buffer(1);got=w.DWORD()
            require(read_file(h,tail,1,ctypes.byref(got),None) and got.value==0,'EXACT_EOF')
            require(digest.hexdigest()==source['sha256'],'EXACT_SHA')
            row.update(sha256=digest.hexdigest(),source_read_calls=calls+1,source_read_requests=requests+1,eof=True)
        row['final']=metadata(h);require(row['final']==first,'METADATA_STABILITY');rows.append(row)
    result['state']='PASS_ORDINARY_READONLY_PUBLISHED_V3_OBJECTS'
except BaseException as e:result['issue']={'type':type(e).__name__,'message':str(e)[:1024]}
finally:
    result['closes']=[]
    while handles:
        h=handles[-1];ok=bool(close(h));result['closes'].append(ok)
        if not ok:result['state']='UNKNOWN_CLOSE_NO_RETRY';break
        handles.pop()
    result['remaining_known_handles']=len(handles);result['objects']=rows
    with (D/'actual.json').open('x') as f:json.dump(result,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
print(json.dumps({'state':result['state'],'objects':len(rows),'remaining':len(handles),'issue':result.get('issue')}))
