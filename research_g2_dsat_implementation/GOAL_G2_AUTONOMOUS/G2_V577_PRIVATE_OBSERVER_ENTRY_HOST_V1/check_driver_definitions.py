"""Check actual selected imports and source-audit startup without role launches."""
from pathlib import Path
from hashlib import sha256
import ctypes as c
from ctypes import wintypes as w
import json
import sys
import types

HERE=Path(__file__).resolve().parent
plan=json.loads((HERE/'inputs.frozen.json').read_text(encoding='utf-8'))
kernel=c.WinDLL(r'C:\Windows\System32\kernel32.dll',use_last_error=True)
kernel.CreatePipe.argtypes=[c.POINTER(w.HANDLE),c.POINTER(w.HANDLE),c.c_void_p,w.DWORD]
kernel.CreatePipe.restype=w.BOOL
kernel.CloseHandle.argtypes=[w.HANDLE];kernel.CloseHandle.restype=w.BOOL
reader=w.HANDLE();writer=w.HANDLE()
if not kernel.CreatePipe(c.byref(reader),c.byref(writer),None,4096):raise c.WinError(c.get_last_error())
capsule={'directory':str(HERE/'definitions-only-unused'),'private_sddl':'UNUSED_NO_CREATE',
         'runtime_sources':plan['runtime_sources'],'source_records':plan['observer_source_records'],
         'contract_ref':{'scope':'UNUSED_NO_CREATE'},'ack_read_handle':str(reader.value)}
path=HERE/'observer_driver.frozen.py';raw=path.read_bytes()
assert len(raw)==plan['driver']['bytes'] and sha256(raw).hexdigest()==plan['driver']['sha256']
module=types.ModuleType('_v577_definitions_only');module.__file__=str(path);module.CAPSULE=capsule
sys.modules[module.__name__]=module
exec(compile(raw,str(path),'exec'),module.__dict__)
assert module._unknown_code_paths==[]
assert not module.api.budget.retained and module.api.budget.live_handles==1
module.management_ack.close(tail=True)
assert module.api.budget.live_handles==0
assert kernel.CloseHandle(writer)
result={'schema':'g2-v577-definition-source-selection-control/1','state':'PASS_DEFINITIONS_AND_IMPORT_AUDIT_ONLY',
        'source':plan['driver'],'code_open_events':module._code_open_events,'unknown_code_paths':module._unknown_code_paths,
        'dynamic_compile_observations':module._dynamic_compile,'source_guard_scope':'definitions only; no main/start_birth call',
        'actual_subject_child_starts':0,'protected_writes':0,'formal_native_starts':0,
        'known_ack_handles_closed':True,'sdk_snapshot_before_record':module.api.budget.snapshot()}
with (HERE/'definitions.control.actual.json').open('x',encoding='utf-8') as out:json.dump(result,out,ensure_ascii=True,indent=2)
print(json.dumps({'state':result['state'],'source_open_events':len(module._code_open_events),
                  'dynamic_compile_events':len(module._dynamic_compile),'actual_subject_child_starts':0}))
