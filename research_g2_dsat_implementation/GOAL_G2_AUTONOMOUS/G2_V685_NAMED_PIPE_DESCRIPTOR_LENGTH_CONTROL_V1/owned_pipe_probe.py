import ctypes as c
from ctypes import wintypes as w
from contextlib import ExitStack
from hashlib import sha256
import json,sys,types,uuid
from pathlib import Path
path=Path(r'D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py')
raw=path.read_bytes()
assert sha256(raw).hexdigest()=='1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d'
m=types.ModuleType('_g2_v685_sd_fixture')
m.__file__=str(path)
sys.modules[m.__name__]=m
exec(compile(raw,str(path),'exec'),m.__dict__)
api=m.Win32(m.new_budget(m.default_limits()))
advapi=c.WinDLL(r'C:\Windows\System32\advapi32.dll',use_last_error=True)
length=advapi.GetSecurityDescriptorLength
length.argtypes=[c.c_void_p]
length.restype=w.DWORD
valid=advapi.IsValidSecurityDescriptor
valid.argtypes=[c.c_void_p]
valid.restype=w.BOOL
sid=api.token(types.SimpleNamespace(value=api.GetCurrentProcess()))['user_sid']
descriptor=c.c_void_p()
api.win(api.ConvertStringSecurityDescriptorToSecurityDescriptorW(
    'O:'+sid+'G:'+sid+'D:P(A;;FA;;;'+sid+')(A;;FA;;;SY)',1,c.byref(descriptor),None),'fixture descriptor')
result={}
def get(handle, size, initial):
    memory=c.create_string_buffer(size) if size else None
    out=w.DWORD(initial)
    c.set_last_error(0)
    ok=bool(api.GetKernelObjectSecurity(handle,7,memory,size,c.byref(out)))
    error=c.get_last_error()
    item={'size':size,'length_initial':initial,'ok':ok,'get_last_error':error,'length_out':out.value}
    if ok and memory is not None:
        item['descriptor_is_valid']=bool(valid(memory))
        if item['descriptor_is_valid']:
            control=w.WORD()
            revision=w.DWORD()
            api.win(api.GetSecurityDescriptorControl(memory,c.byref(control),c.byref(revision)),'fixture descriptor control')
            item['self_relative']=bool(control.value & 0x8000)
            item['protected']=bool(control.value & 0x1000)
            n=length(memory)
            item['descriptor_length']=n
            if 20<=n<=size:
                item['sha256']=sha256(memory.raw[:n]).hexdigest()
    return item
with ExitStack() as held:
    try:
        attrs=m.SecurityAttributes(c.sizeof(m.SecurityAttributes),descriptor,False)
        pipe=held.enter_context(m.OwnedHandle(api,api.CreateNamedPipeW(
            r'\\.\pipe\g2-owned-descriptor-v685-'+uuid.uuid4().hex,3|0x80000,1|8,1,4096,4096,1000,c.byref(attrs)),
            'v685_owned_local_pipe'))
    finally:
        api.LocalFree(descriptor)
    try:
        result['legacy']=dict(state='SUCCESS',sha256=api.descriptor(pipe)['sha256'])
    except Exception as error:
        result['legacy']=dict(state='REFUSED',issue=str(error)[:160])
    result['same_pipe']=[get(pipe.value,4096,0),get(pipe.value,4096,0x5A5A5A5A),get(pipe.value,0,0)]
    needed=result['same_pipe'][-1]['length_out']
    if 20<=needed<=4096:
        result['same_pipe'].append(get(pipe.value,needed,0))
result['originals_closed']=api.budget.live_handles==0 and not api.budget.retained
print(json.dumps(result,separators=(',',':')))
