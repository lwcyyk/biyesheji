"""Normal-token metadata-only check of descriptor length outputs for pipe handles."""
import ctypes,hashlib,json,os,uuid
from ctypes import wintypes as w
from pathlib import Path
R=Path(__file__).resolve().parent;D=R/'R56_NAMED_PIPE_DESCRIPTOR_LENGTH_CONTROL_V1';assert not D.exists();D.mkdir()
k=ctypes.WinDLL('kernel32',use_last_error=True);a=ctypes.WinDLL('advapi32',use_last_error=True)
k.CreateNamedPipeW.argtypes=[w.LPCWSTR,w.DWORD,w.DWORD,w.DWORD,w.DWORD,w.DWORD,w.DWORD,ctypes.c_void_p];k.CreateNamedPipeW.restype=w.HANDLE
k.CreateFileW.argtypes=[w.LPCWSTR,w.DWORD,w.DWORD,ctypes.c_void_p,w.DWORD,w.DWORD,w.HANDLE];k.CreateFileW.restype=w.HANDLE
k.ConnectNamedPipe.argtypes=[w.HANDLE,ctypes.c_void_p];k.ConnectNamedPipe.restype=w.BOOL
k.CloseHandle.argtypes=[w.HANDLE];k.CloseHandle.restype=w.BOOL
k.GetCurrentProcess.restype=w.HANDLE
k.DuplicateHandle.argtypes=[w.HANDLE,w.HANDLE,w.HANDLE,ctypes.POINTER(w.HANDLE),w.DWORD,w.BOOL,w.DWORD];k.DuplicateHandle.restype=w.BOOL
a.GetKernelObjectSecurity.argtypes=[w.HANDLE,w.DWORD,ctypes.c_void_p,w.DWORD,ctypes.POINTER(w.DWORD)];a.GetKernelObjectSecurity.restype=w.BOOL
a.GetSecurityDescriptorLength.argtypes=[ctypes.c_void_p];a.GetSecurityDescriptorLength.restype=w.DWORD
a.IsValidSecurityDescriptor.argtypes=[ctypes.c_void_p];a.IsValidSecurityDescriptor.restype=w.BOOL
name='\\\\.\\pipe\\G2R56DescriptorLength-'+uuid.uuid4().hex
server=k.CreateNamedPipeW(name,1|0x80000,8,1,0,8192,0,None);assert server and server!=ctypes.c_void_p(-1).value
client=k.CreateFileW(name,0x40000000,0,None,3,0,None);assert client and client!=ctypes.c_void_p(-1).value
connected=k.ConnectNamedPipe(server,None);error=0 if connected else ctypes.get_last_error();assert connected or error==535
copy=w.HANDLE();assert k.DuplicateHandle(k.GetCurrentProcess(),server,k.GetCurrentProcess(),ctypes.byref(copy),0x120089,False,0)
rows=[]
try:
    for label,handle in [('server_original',server),('server_read_copy',copy.value),('writer_client',client)]:
        buffer=ctypes.create_string_buffer(512);needed=w.DWORD(0)
        ctypes.set_last_error(0)
        ok=bool(a.GetKernelObjectSecurity(handle,7,buffer,512,ctypes.byref(needed)))
        saved_error=ctypes.get_last_error()
        valid=bool(a.IsValidSecurityDescriptor(buffer)) if ok else None
        actual=int(a.GetSecurityDescriptorLength(buffer)) if valid else None
        rows.append({'handle_kind':label,'returned':ok,'immediate_last_error':saved_error,'length_needed':needed.value,
                     'descriptor_valid':valid,'actual_descriptor_length':actual})
        if valid:
            raw=buffer.raw[:actual]
            with (D/(label+'.descriptor.raw')).open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
            rows[-1]['descriptor_sha256']=hashlib.sha256(raw).hexdigest()
finally:
    closes=[bool(k.CloseHandle(h)) for h in (copy.value,client,server)]
result={'schema':'r56-named-pipe-descriptor-length-control/1','state':'OBSERVED','rows':rows,'closes':closes,
 'formal_native_starts':0,'credential_reads':0,'elevations':0,'management_provider_calls':0,'protected_writes':0,
 'scope':'default ordinary-token ephemeral named pipe; descriptor API outputs only'}
with (D/'actual.json').open('x') as f:json.dump(result,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
print(json.dumps(result))
