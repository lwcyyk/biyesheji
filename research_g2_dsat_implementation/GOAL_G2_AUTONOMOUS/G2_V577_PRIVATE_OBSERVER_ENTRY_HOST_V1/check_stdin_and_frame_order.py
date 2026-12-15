"""Actual owned handle flags/pipe reads; source-backed trace gate injection."""
import ast
import ctypes as c
from ctypes import wintypes as w
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys
import types

HERE=Path(__file__).resolve().parent
sdk_path=Path(r'D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py')
raw=sdk_path.read_bytes();assert sha256(raw).hexdigest()=='1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d'
sdk=types.ModuleType('_v577_flag_control_sdk');sdk.__file__=str(sdk_path);sys.modules[sdk.__name__]=sdk
exec(compile(raw,str(sdk_path),'exec'),sdk.__dict__)
api=sdk.Win32(sdk.new_budget())
kernel=c.WinDLL('kernel32',use_last_error=True)
kernel.GetHandleInformation.argtypes=[w.HANDLE,c.POINTER(w.DWORD)];kernel.GetHandleInformation.restype=w.BOOL
def flags(handle):
    value=w.DWORD();api.budget.charge('GetHandleInformation_owned_control',read=4)
    api.win(kernel.GetHandleInformation(handle.value,c.byref(value)),'owned flags');return value.value
with api.open(HERE/'observer_driver.frozen.v2.py',0x80020080,share=1,inherit=True) as source:
    before=flags(source);api.inherited(source);after=flags(source)
    assert before==0 and after==1

ack=b'{"op":"ACK_ORIGINAL","pid":123,"created":"456"}\n'
refusal=b'{"op":"NO_COMMIT_CANDIDATE_REFUSAL"}\n'
def frame_read(reader):
    available=w.DWORD();api.budget.charge('PeekNamedPipe_control_frame',read=4)
    api.win(api.PeekNamedPipe(reader.value,None,0,None,c.byref(available),None),'frame available')
    assert available.value
    body=api.read(reader,available.value)
    return body,body.count(b'\n')==1 and body.endswith(b'\n')
reader,writer=api.pipe(child_reads=True)
api.write(writer,ack+refusal)
coalesced,coalesced_ok=frame_read(reader)
writer.close();reader.close()
assert not coalesced_ok
reader,writer=api.pipe(child_reads=True)
api.write(writer,ack);first,first_ok=frame_read(reader)
available=w.DWORD();api.budget.charge('PeekNamedPipe_ACK_empty',read=4)
api.win(api.PeekNamedPipe(reader.value,None,0,None,c.byref(available),None),'ACK empty')
assert available.value==0
api.write(writer,refusal);second,second_ok=frame_read(reader)
writer.close();reader.close()
assert first==ack and second==refusal and first_ok and second_ok

driver=HERE/'observer_driver.py';tree=ast.parse(driver.read_bytes())
node=next(node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name=='validate_control_reads')
def require(value,label):
    if not value:raise ValueError(label)
namespace={'struct':struct,'require':require}
exec(compile(ast.Module(body=[node],type_ignores=[]),str(driver),'exec'),namespace)
row=struct.Struct('<HBBIIII4xQQQQ')
def modeled_read(size):return row.pack(6,0,2,0,size,0,size,1,0,1,99)
serial_gate=namespace['validate_control_reads'](modeled_read(len(ack))+modeled_read(len(refusal)),ack,refusal)
try:
    namespace['validate_control_reads'](modeled_read(1)+modeled_read(len(coalesced)),ack,refusal)
    raise AssertionError('COALESCED_GATE_ACCEPTED')
except ValueError:pass
assert api.budget.live_handles==0 and not api.budget.retained
result={'schema':'g2-v577-owned-stdin-and-control-frame/1','state':'PASS_SCOPED_OWNED_PIPE_CONTROL',
    'actual_flags_before':before,'actual_flags_after':after,'actual_coalesced_bytes':len(coalesced),
    'coalesced_single_frame_accepted':coalesced_ok,'serialized_frames':[len(first),len(second)],
    'actual_ACK_pending_after_read':available.value,'trace_gate':serial_gate,
    'trace_gate_evidence':'source-backed injected rows; simulation_only for this subsection',
    'SDK_snapshot_before_record':api.budget.snapshot(),'private_observer_runs':0,'issuer_starts':0,
    'Entry_creates':0,'formal_native_starts':0,'protected_writes':0}
with (HERE/'stdin_and_frames.actual.json').open('x',encoding='utf-8') as out:json.dump(result,out,ensure_ascii=True,indent=2)
print(json.dumps({'state':result['state'],'flags':[before,after],'coalesced_rejected':not coalesced_ok,
                  'serialized_lengths':result['serialized_frames'],'private_observer_runs':0}))
