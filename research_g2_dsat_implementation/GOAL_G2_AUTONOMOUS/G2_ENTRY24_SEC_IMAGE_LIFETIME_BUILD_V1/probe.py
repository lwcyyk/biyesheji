from pathlib import Path
from ctypes import wintypes as w
import ctypes,hashlib,json,os,struct,sys,traceback
r=Path(__file__).resolve().parent;source=r.parent/'G2_ENTRY_ROOT_S_BINDING_REBUILD_V1'/'entry'/'release.exe';k=ctypes.WinDLL('kernel32',use_last_error=True);nt=ctypes.WinDLL('ntdll',use_last_error=True)
class FI(ctypes.Structure):_fields_=[('volume',ctypes.c_ulonglong),('file',ctypes.c_ubyte*16)]
class FS(ctypes.Structure):_fields_=[('allocation',ctypes.c_longlong),('eof',ctypes.c_longlong),('links',w.DWORD),('delete',ctypes.c_ubyte),('directory',ctypes.c_ubyte)]
class MBI(ctypes.Structure):_fields_=[('base',ctypes.c_void_p),('allocation_base',ctypes.c_void_p),('allocation_protect',w.DWORD),('partition',w.WORD),('region',ctypes.c_size_t),('state',w.DWORD),('protect',w.DWORD),('type',w.DWORD)]
class PMC(ctypes.Structure):_fields_=[('cb',w.DWORD),('faults',w.DWORD),('peak_ws',ctypes.c_size_t),('ws',ctypes.c_size_t),('peak_paged',ctypes.c_size_t),('paged',ctypes.c_size_t),('peak_nonpaged',ctypes.c_size_t),('nonpaged',ctypes.c_size_t),('pagefile',ctypes.c_size_t),('peak_pagefile',ctypes.c_size_t),('private',ctypes.c_size_t)]
class IOC(ctypes.Structure):_fields_=[('read_ops',ctypes.c_ulonglong),('write_ops',ctypes.c_ulonglong),('other_ops',ctypes.c_ulonglong),('read_bytes',ctypes.c_ulonglong),('write_bytes',ctypes.c_ulonglong),('other_bytes',ctypes.c_ulonglong)]
assert ctypes.sizeof(FI)==ctypes.sizeof(FS)==24 and ctypes.sizeof(MBI)==48 and ctypes.sizeof(PMC)==80 and ctypes.sizeof(IOC)==48
k.CreateFileW.argtypes=[w.LPCWSTR,w.DWORD,w.DWORD,ctypes.c_void_p,w.DWORD,w.DWORD,w.HANDLE];k.CreateFileW.restype=w.HANDLE;k.GetFileInformationByHandleEx.argtypes=[w.HANDLE,ctypes.c_int,ctypes.c_void_p,w.DWORD];k.GetFileInformationByHandleEx.restype=w.BOOL;k.ReadFile.argtypes=[w.HANDLE,ctypes.c_void_p,w.DWORD,ctypes.POINTER(w.DWORD),ctypes.c_void_p];k.ReadFile.restype=w.BOOL
k.CreateFileMappingW.argtypes=[w.HANDLE,ctypes.c_void_p,w.DWORD,w.DWORD,w.DWORD,w.LPCWSTR];k.CreateFileMappingW.restype=w.HANDLE;k.MapViewOfFile.argtypes=[w.HANDLE,w.DWORD,w.DWORD,w.DWORD,ctypes.c_size_t];k.MapViewOfFile.restype=ctypes.c_void_p;k.VirtualQuery.argtypes=[ctypes.c_void_p,ctypes.POINTER(MBI),ctypes.c_size_t];k.VirtualQuery.restype=ctypes.c_size_t;k.UnmapViewOfFile.argtypes=[ctypes.c_void_p];k.UnmapViewOfFile.restype=w.BOOL;k.CloseHandle.argtypes=[w.HANDLE];k.CloseHandle.restype=w.BOOL
k.GetCurrentProcess.restype=w.HANDLE;k.K32GetProcessMemoryInfo.argtypes=[w.HANDLE,ctypes.POINTER(PMC),w.DWORD];k.K32GetProcessMemoryInfo.restype=w.BOOL;k.GetProcessIoCounters.argtypes=[w.HANDLE,ctypes.POINTER(IOC)];k.GetProcessIoCounters.restype=w.BOOL;nt.NtAreMappedFilesTheSame.argtypes=[ctypes.c_void_p,ctypes.c_void_p];nt.NtAreMappedFilesTheSame.restype=ctypes.c_long
invalid=ctypes.c_void_p(-1).value;handles=[];views=[];result={'schema':'g2-entry24-sec-image-lifetime/1','state':'UNKNOWN','formal_Native_starts':0,'job_creations':0,'credentials_read':0,'snapshots':[],'cleanup':[],'read_requests':[],'regions':[]}
def check(ok,label):
 if not ok:raise OSError(ctypes.get_last_error(),label)
def identity(h):
 a=FI();b=FS();check(k.GetFileInformationByHandleEx(h,18,ctypes.byref(a),24),'FileIdInfo');check(k.GetFileInformationByHandleEx(h,1,ctypes.byref(b),24),'FileStandardInfo');return {'volume':f'{a.volume:016x}','file_id':bytes(a.file).hex(),'bytes':b.eof,'links':b.links,'delete_pending':bool(b.delete),'directory':bool(b.directory)}
def snapshot(name):
 m=PMC();m.cb=ctypes.sizeof(m);i=IOC();check(k.K32GetProcessMemoryInfo(k.GetCurrentProcess(),ctypes.byref(m),ctypes.sizeof(m)),'GetProcessMemoryInfo');check(k.GetProcessIoCounters(k.GetCurrentProcess(),ctypes.byref(i)),'GetProcessIoCounters');result['snapshots'].append({'phase':name,'page_faults':m.faults,'working_set':m.ws,'private_usage':m.private,'pagefile_usage':m.pagefile,'read_operations':i.read_ops,'read_transfer_bytes':i.read_bytes})
def open_source():
 h=k.CreateFileW(str(source),0x80000000|0x20000,1,None,3,0x00200000,None);check(h and h!=invalid,'CreateFileW');handles.append(('source',int(h)));return int(h)
def make_section(h,label,image):
 x=k.CreateFileMappingW(h,None,0x01000002 if image else 2,0,0 if image else 4096,None);check(x,'CreateFileMappingW');handles.append((label,int(x)));return int(x)
def view(h,label,image):
 x=k.MapViewOfFile(h,4,0,0,0 if image else 4096);check(x,'MapViewOfFile');views.append((label,int(x)));return int(x)
def close_view(name,h):
 i=next(i for i,(n,v) in enumerate(views) if n==name and v==h);ok=bool(k.UnmapViewOfFile(h));result['cleanup'].append({'kind':name,'api':'UnmapViewOfFile','returned':ok,'error':0 if ok else ctypes.get_last_error()});views.pop(i);check(ok,'UnmapViewOfFile')
def close_handle(name,h):
 i=next(i for i,(n,v) in enumerate(handles) if n==name and v==h);ok=bool(k.CloseHandle(h));result['cleanup'].append({'kind':name,'api':'CloseHandle','returned':ok,'error':0 if ok else ctypes.get_last_error()});handles.pop(i);check(ok,'CloseHandle')
try:
 h=open_source();start=identity(h);check(start['bytes']==244736 and start['links']==1 and not start['delete_pending'] and not start['directory'],'SOURCE_IDENTITY');chunks=[];left=start['bytes'];sha=hashlib.sha256()
 while left:
  width=min(131072,left);buf=(ctypes.c_ubyte*width)();got=w.DWORD();check(k.ReadFile(h,buf,width,ctypes.byref(got),None) and got.value==width,'ReadFile');data=bytes(buf);sha.update(data);chunks.append(data);result['read_requests'].append({'requested':width,'returned':got.value});left-=width
 z=(ctypes.c_ubyte*1)();got=w.DWORD();check(k.ReadFile(h,z,1,ctypes.byref(got),None) and got.value==0,'EOF');result['read_requests'].append({'requested':1,'returned':0});raw=b''.join(chunks);check(sha.hexdigest()=='a3781b8ee5aa8af6ca18917b781833ebd06691b9d22cc4d07e890e0556a3fb4f','SOURCE_SHA');off=struct.unpack_from('<I',raw,60)[0];check(raw[off:off+4]==b'PE\0\0' and struct.unpack_from('<H',raw,off+24)[0]==0x20b,'PE_HEADER');image_size=struct.unpack_from('<I',raw,off+24+56)[0];check(image_size==1449984,'SIZE_OF_IMAGE');del chunks,raw,buf,data
 result.update(source=start,sha256=sha.hexdigest(),pe_size_of_image=image_size);snapshot('post_hash')
 imsec=make_section(h,'image_section',True);im=view(imsec,'image_view',True);snapshot('image_mapped')
 offset=0
 while offset<image_size:
  m=MBI();check(k.VirtualQuery(ctypes.c_void_p(im+offset),ctypes.byref(m),ctypes.sizeof(m))==ctypes.sizeof(m),'VirtualQuery image');check(m.base==im+offset and m.allocation_base==im and m.type==0x1000000 and m.region>0 and m.region<=image_size-offset,'IMAGE_REGION');result['regions'].append({'offset':offset,'bytes':m.region,'state':m.state,'protect':m.protect,'type':m.type});offset+=m.region;check(len(result['regions'])<=256,'REGION_LIMIT')
 datasec=make_section(h,'data_section',False);dv=view(datasec,'data_view',False);m=MBI();check(k.VirtualQuery(dv,ctypes.byref(m),ctypes.sizeof(m))==ctypes.sizeof(m) and m.allocation_base==dv and m.type==0x40000 and m.protect==2 and m.region>=4096,'DATA_REGION');snapshot('both_mapped');status=nt.NtAreMappedFilesTheSame(im,dv)&0xffffffff;result['compare_status']=f'{status:08x}';check(status==0,'BACKING_MISMATCH');snapshot('after_compare');result['source_final']=identity(h);check(result['source_final']==start,'SOURCE_CHANGED')
 close_view('data_view',dv);close_view('image_view',im);close_handle('data_section',datasec);close_handle('image_section',imsec);close_handle('source',h);snapshot('after_unmap_and_close');result['state']='PASS_ENTRY24_IMAGE_LIFETIME_COMPONENT'
except BaseException as e:result['issue']={'type':type(e).__name__,'args':repr(e.args),'traceback':traceback.format_exc()}
finally:
 for name,v in reversed(views):
  ok=bool(k.UnmapViewOfFile(v));result['cleanup'].append({'kind':name,'api':'UnmapViewOfFile','returned':ok,'error':0 if ok else ctypes.get_last_error()})
 for name,h in reversed(handles):
  ok=bool(k.CloseHandle(h));result['cleanup'].append({'kind':name,'api':'CloseHandle','returned':ok,'error':0 if ok else ctypes.get_last_error()})
 if any(not x['returned'] for x in result['cleanup']):result['state']='UNKNOWN_CLEANUP'
print(json.dumps(result,separators=(',',':')));sys.exit(0 if result['state']=='PASS_ENTRY24_IMAGE_LIFETIME_COMPONENT' else 2)
