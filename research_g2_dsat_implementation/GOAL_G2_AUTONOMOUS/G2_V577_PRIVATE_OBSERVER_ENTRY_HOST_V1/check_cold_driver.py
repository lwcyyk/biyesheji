"""Fresh CPython imports/audit compatibility; start_birth remains uncalled."""
import ctypes
from ctypes import wintypes
import json
from pathlib import Path
import subprocess
import sys
from hashlib import sha256

HERE=Path(__file__).resolve().parent
plan=json.loads((HERE/'inputs.frozen.json').read_text(encoding='utf-8'))
kernel=ctypes.WinDLL('kernel32',use_last_error=True)
class Security(ctypes.Structure):
    _fields_=[('length',wintypes.DWORD),('descriptor',ctypes.c_void_p),('inherit',wintypes.BOOL)]
kernel.CreatePipe.argtypes=[ctypes.POINTER(wintypes.HANDLE),ctypes.POINTER(wintypes.HANDLE),ctypes.POINTER(Security),wintypes.DWORD]
kernel.CreatePipe.restype=wintypes.BOOL
kernel.SetHandleInformation.argtypes=[wintypes.HANDLE,wintypes.DWORD,wintypes.DWORD]
kernel.SetHandleInformation.restype=wintypes.BOOL
kernel.CloseHandle.argtypes=[wintypes.HANDLE];kernel.CloseHandle.restype=wintypes.BOOL
reader=wintypes.HANDLE();writer=wintypes.HANDLE();security=Security(ctypes.sizeof(Security),None,True)
assert kernel.CreatePipe(ctypes.byref(reader),ctypes.byref(writer),ctypes.byref(security),4096)
assert kernel.SetHandleInformation(writer,1,0)
capsule={'directory':str(HERE/'cold-definitions-unused'),'private_sddl':'UNUSED_NO_CREATE',
    'runtime_sources':plan['runtime_sources'],'source_records':plan['observer_source_records'],
    'contract_ref':{'scope':'UNUSED_NO_CREATE'},'ack_read_handle':str(reader.value)}
driver=(HERE/'observer_driver.frozen.py').read_bytes()
code=("CAPSULE="+repr(capsule)+"\n__name__='_v577_cold_definitions'\n").encode('utf-8')+driver+b'''
assert not _unknown_code_paths
management_ack.close(tail=True)
assert api.budget.live_handles==0 and not api.budget.retained
print(json.dumps({'state':'PASS_COLD_DEFINITIONS_ONLY','source_open_events':_code_open_events,
    'dynamic_compile_observations':_dynamic_compile,'unknown_code_paths':_unknown_code_paths,
    'issuer_starts':0,'Entry_creates':0,'formal_native_starts':0}),flush=True)
'''
startup=subprocess.STARTUPINFO();startup.lpAttributeList={'handle_list':[reader.value]}
process=subprocess.Popen([sys.executable,'-I','-S','-B','-u','-X','utf8','-c',
    'import sys;b=sys.stdin.buffer.read();exec(compile(b,"<v577-cold-definition-control>","exec"))'],
    stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,startupinfo=startup,close_fds=True)
assert kernel.CloseHandle(reader)
out,err=process.communicate(code,timeout=20)
assert kernel.CloseHandle(writer)
(HERE/'cold_definitions.stdout.raw').write_bytes(out)
(HERE/'cold_definitions.stderr.raw').write_bytes(err)
result={'schema':'g2-v577-cold-definition-control/1','exit':process.returncode,'actual_fixture_child_starts':1,
    'private_observer_runs':0,'issuer_starts':0,'Entry_creates':0,'formal_native_starts':0,
    'frame_bytes':len(code),'frame_sha256':sha256(code).hexdigest(),'scope':'ordinary fresh-interpreter import path only'}
if process.returncode==0:result['result']=json.loads(out)
else:result['stderr']=err.decode('utf-8',errors='replace')[:1024]
with (HERE/'cold_definitions.actual.json').open('x',encoding='utf-8') as stream:json.dump(result,stream,ensure_ascii=True,indent=2)
print(json.dumps({'exit':process.returncode,'source_open_events':len(result.get('result',{}).get('source_open_events',[])),
                  'private_observer_runs':0,'issuer_starts':0,'Entry_creates':0,'issue':result.get('stderr')}))
raise SystemExit(process.returncode)
