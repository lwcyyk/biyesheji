from pathlib import Path
from ctypes import wintypes as w
import ctypes,hashlib,json,os,sys,traceback
r=Path(__file__).resolve().parent;k=ctypes.WinDLL('kernel32',use_last_error=True);nt=ctypes.WinDLL('ntdll',use_last_error=True)
class FILE_ID_128(ctypes.Structure):_fields_=[('id',ctypes.c_ubyte*16)]
class FILE_ID_INFO(ctypes.Structure):_fields_=[('volume',ctypes.c_ulonglong),('file',FILE_ID_128)]
class FILE_STANDARD_INFO(ctypes.Structure):_fields_=[('allocation',ctypes.c_longlong),('eof',ctypes.c_longlong),('links',w.DWORD),('delete_pending',ctypes.c_ubyte),('directory',ctypes.c_ubyte)]
class MBI(ctypes.Structure):_fields_=[('base',ctypes.c_void_p),('allocation_base',ctypes.c_void_p),('allocation_protect',w.DWORD),('partition',w.WORD),('region',ctypes.c_size_t),('state',w.DWORD),('protect',w.DWORD),('type',w.DWORD)]
assert ctypes.sizeof(FILE_ID_INFO)==24 and ctypes.sizeof(FILE_STANDARD_INFO)==24 and ctypes.sizeof(MBI)==48
k.CreateFileW.argtypes=[w.LPCWSTR,w.DWORD,w.DWORD,ctypes.c_void_p,w.DWORD,w.DWORD,w.HANDLE];k.CreateFileW.restype=w.HANDLE
k.GetFileInformationByHandleEx.argtypes=[w.HANDLE,ctypes.c_int,ctypes.c_void_p,w.DWORD];k.GetFileInformationByHandleEx.restype=w.BOOL
k.ReadFile.argtypes=[w.HANDLE,ctypes.c_void_p,w.DWORD,ctypes.POINTER(w.DWORD),ctypes.c_void_p];k.ReadFile.restype=w.BOOL
k.CreateFileMappingW.argtypes=[w.HANDLE,ctypes.c_void_p,w.DWORD,w.DWORD,w.DWORD,w.LPCWSTR];k.CreateFileMappingW.restype=w.HANDLE
k.MapViewOfFile.argtypes=[w.HANDLE,w.DWORD,w.DWORD,w.DWORD,ctypes.c_size_t];k.MapViewOfFile.restype=ctypes.c_void_p
k.VirtualQuery.argtypes=[ctypes.c_void_p,ctypes.POINTER(MBI),ctypes.c_size_t];k.VirtualQuery.restype=ctypes.c_size_t
k.UnmapViewOfFile.argtypes=[ctypes.c_void_p];k.UnmapViewOfFile.restype=w.BOOL;k.CloseHandle.argtypes=[w.HANDLE];k.CloseHandle.restype=w.BOOL
nt.NtAreMappedFilesTheSame.argtypes=[ctypes.c_void_p,ctypes.c_void_p];nt.NtAreMappedFilesTheSame.restype=ctypes.c_long
invalid=ctypes.c_void_p(-1).value;handles=[];views=[];result={'schema':'g2-parent-image-sec-image-probe/1','state':'UNKNOWN','formal_Native_starts':0,'job_creations':0,'credentials_read':0,'explicit_reads':[],'cleanup':[]}
def check(ok,label):
 if not ok:raise OSError(ctypes.get_last_error(),label)
def identity(h):
 a=FILE_ID_INFO();b=FILE_STANDARD_INFO();check(k.GetFileInformationByHandleEx(h,18,ctypes.byref(a),ctypes.sizeof(a)),'FileIdInfo');check(k.GetFileInformationByHandleEx(h,1,ctypes.byref(b),ctypes.sizeof(b)),'FileStandardInfo');return {'volume':str(a.volume),'file_id':bytes(a.file.id).hex(),'bytes':b.eof,'links':b.links,'delete_pending':bool(b.delete_pending),'directory':bool(b.directory)}
def create_blob(path,data):
 with path.open('xb') as f:check(f.write(data)==len(data),'write');f.flush();os.fsync(f.fileno())
def open_guard(path):
 h=k.CreateFileW(str(path),0x80000000|0x00020000,1,None,3,0x00200000,None);check(h and h!=invalid,'CreateFileW');handles.append(('file',h));return h
def read_hash(h,label,length):
 total=0;sha=hashlib.sha256();requests=[];returned=[]
 while total<length:
  width=min(131072,length-total);data=(ctypes.c_ubyte*width)();n=w.DWORD();check(k.ReadFile(h,data,width,ctypes.byref(n),None) and n.value==width,'ReadFile body');sha.update(bytes(data));total+=n.value;requests.append(width);returned.append(n.value)
 z=(ctypes.c_ubyte*1)();e=w.DWORD();check(k.ReadFile(h,z,1,ctypes.byref(e),None) and e.value==0,'ReadFile eof');requests.append(1);returned.append(e.value);result['explicit_reads'].append({'owner':label,'requests':requests,'returned':returned});return sha.hexdigest()
def section(h,label,image=False):
 q=k.CreateFileMappingW(h,None,0x01000002 if image else 2,0,0 if image else 4096,None);check(q,'CreateFileMappingW');handles.append((label,q));return q
def view(h,label,image=False):
 q=k.MapViewOfFile(h,4,0,0,0 if image else 4096);check(q,'MapViewOfFile');views.append((label,q));z=MBI();check(k.VirtualQuery(q,ctypes.byref(z),ctypes.sizeof(z))==ctypes.sizeof(z),'VirtualQuery');check(z.base==q and z.allocation_base==q and z.state==0x1000 and z.type==(0x1000000 if image else 0x40000) and z.region>=4096 and (image or z.protect==2),'EXPECTED_MAPPED_VIEW');result.setdefault('views',[]).append({'kind':label,'type':z.type,'protect':z.protect,'first_region_bytes':z.region});return q
try:
 a=r/'original.exe';b=r/'shadow.exe';source=r.parent/'G2_ENTRY_SEAL_FLOOR_BUILD_V1'/'entry_release_v2_v23.exe';payload=source.read_bytes();check(len(payload)==244736 and hashlib.sha256(payload).hexdigest()=='f13bb622806b53cd88209a66d431830eeb2f85a51265628d4d923213358708ff','SOURCE_BYTES');create_blob(a,payload);create_blob(b,payload);result['setup_source_returned_bytes']=len(payload);result['setup_write_bytes']=2*len(payload)
 ha=open_guard(a);hb=open_guard(b);first_a=identity(ha);first_b=identity(hb);check(first_a['bytes']==first_b['bytes']==len(payload) and first_a['links']==first_b['links']==1 and not first_a['directory'] and not first_b['directory'] and not first_a['delete_pending'] and not first_b['delete_pending'],'IDENTITY_SHAPE');check((first_a['volume'],first_a['file_id'])!=(first_b['volume'],first_b['file_id']),'DISTINCT_OBJECTS')
 sha_a=read_hash(ha,'original',len(payload));sha_b=read_hash(hb,'shadow',len(payload));check(sha_a==sha_b==hashlib.sha256(payload).hexdigest(),'SAME_BYTES')
 sa1=section(ha,'original_image_section',True);sa2=section(ha,'original_data_section');sb=section(hb,'shadow_data_section');va1=view(sa1,'original_image_view',True);va2=view(sa2,'original_data_view');vb=view(sb,'shadow_data_view');check(len({va1,va2,vb})==3,'DISTINCT_VIEWS')
 same=nt.NtAreMappedFilesTheSame(va1,va2)&0xffffffff;different=nt.NtAreMappedFilesTheSame(va1,vb)&0xffffffff;result.update(original=first_a,shadow=first_b,sha256=sha_a,same_status=f'{same:08x}',different_status=f'{different:08x}',original_final=identity(ha),shadow_final=identity(hb));check(result['original']==result['original_final'] and result['shadow']==result['shadow_final'],'FINAL_IDENTITY');check(same==0 and different!=0,'MAPPED_PAIR_DISCRIMINATION');result['state']='PASS_IMAGE_AND_DATA_PHYSICAL_DISCRIMINATION'
except BaseException as e:result['issue']={'type':type(e).__name__,'args':repr(e.args),'traceback':traceback.format_exc()}
finally:
 for name,v in reversed(views):
  ok=bool(k.UnmapViewOfFile(v));result['cleanup'].append({'kind':name,'api':'UnmapViewOfFile','returned':ok,'error':0 if ok else ctypes.get_last_error()})
 for name,h in reversed(handles):
  ok=bool(k.CloseHandle(h));result['cleanup'].append({'kind':name,'api':'CloseHandle','returned':ok,'error':0 if ok else ctypes.get_last_error()})
 if any(not x['returned'] for x in result['cleanup']):result['state']='UNKNOWN_CLEANUP'
print(json.dumps(result,separators=(',',':')));sys.exit(0 if result['state']=='PASS_IMAGE_AND_DATA_PHYSICAL_DISCRIMINATION' else 2)
