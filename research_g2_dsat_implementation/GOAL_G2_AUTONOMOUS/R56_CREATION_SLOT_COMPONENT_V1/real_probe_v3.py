from pathlib import Path
from ctypes import wintypes as w
import ast,ctypes,json,os,threading,types,sys
r=Path(__file__).resolve().parent;assert len(sys.argv)==2 and sys.argv[1] in ('H','L','W');role=sys.argv[1];j=r/('real_v3_'+role+'.journal.jsonl');assert not j.exists()
def log(x):
 with j.open('ab',buffering=0) as f:f.write((json.dumps(x,separators=(',',':'))+'\n').encode());os.fsync(f.fileno())
p=r.parent/'R56_CREATION_SLOT_CANDIDATE_V3'/'root_provider.py';tree=ast.parse(p.read_bytes());names={'need','create_guarded_child','creation_slot_receipt'};nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names];assert len(nodes)==3;env={'ctypes':ctypes};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'),env)
k=ctypes.WinDLL('kernel32',use_last_error=True)
class SI(ctypes.Structure):_fields_=[('cb',w.DWORD),('reserved',w.LPWSTR),('desktop',w.LPWSTR),('title',w.LPWSTR),('x',w.DWORD),('y',w.DWORD),('xs',w.DWORD),('ys',w.DWORD),('xc',w.DWORD),('yc',w.DWORD),('fill',w.DWORD),('flags',w.DWORD),('show',w.WORD),('reserved2n',w.WORD),('reserved2',ctypes.c_void_p),('stdin',w.HANDLE),('stdout',w.HANDLE),('stderr',w.HANDLE)]
class PI(ctypes.Structure):_fields_=[('process',w.HANDLE),('thread',w.HANDLE),('pid',w.DWORD),('tid',w.DWORD)]
assert ctypes.sizeof(SI)==104 and ctypes.sizeof(PI)==24
k.CreateProcessW.argtypes=[w.LPCWSTR,w.LPWSTR,ctypes.c_void_p,ctypes.c_void_p,w.BOOL,w.DWORD,ctypes.c_void_p,w.LPCWSTR,ctypes.POINTER(SI),ctypes.POINTER(PI)];k.CreateProcessW.restype=w.BOOL;k.GetProcessId.argtypes=[w.HANDLE];k.GetProcessId.restype=w.DWORD;k.GetThreadId.argtypes=[w.HANDLE];k.GetThreadId.restype=w.DWORD;k.GetProcessTimes.argtypes=[w.HANDLE]+[ctypes.POINTER(w.FILETIME)]*4;k.GetProcessTimes.restype=w.BOOL;k.GetExitCodeProcess.argtypes=[w.HANDLE,ctypes.POINTER(w.DWORD)];k.GetExitCodeProcess.restype=w.BOOL;k.WaitForSingleObject.argtypes=[w.HANDLE,w.DWORD];k.WaitForSingleObject.restype=w.DWORD;k.TerminateProcess.argtypes=[w.HANDLE,w.UINT];k.TerminateProcess.restype=w.BOOL;k.CloseHandle.argtypes=[w.HANDLE];k.CloseHandle.restype=w.BOOL
class Ledger:
 def __init__(self):self._lock=threading.RLock();self.pending_remote=4
 def admit_native(self,count):assert count==2
class Native:
 def __init__(self):self.ownership_unknown=False;self.create_calls=0;self.create_return=None;self.own_calls=0
 def call(self,name,*args):
  assert name=='CreateProcessW';self.create_calls+=1;ctypes.set_last_error(0);v=k.CreateProcessW(*args);e=ctypes.get_last_error();self.create_return=bool(v);return v,e
 def own(self,value):self.own_calls+=1;raise RuntimeError('INJECTED_OWN_FAILURE')
py=r'C:\Users\a1887\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe';startup=SI();startup.cb=ctypes.sizeof(startup);info=PI();command=ctypes.create_unicode_buffer('"'+py+'" -I -S -B -c "pass"');state={};native=Native();protection=types.SimpleNamespace(ledger=Ledger());termination_issued=False;terminal=False
log({'state':'CREATE_ABOUT_TO_BEGIN','scope':'SUSPENDED_SYNTHETIC_CHILD_ONLY'})
try:
 error=None
 try:env['create_guarded_child'](native,protection,state,info,(py,command,None,None,False,0x4|0x08000000,None,None,ctypes.byref(startup),ctypes.byref(info)),role)
 except BaseException as e:error=str(e)
 assert error=='INJECTED_OWN_FAILURE' and native.create_calls==1 and native.create_return and native.ownership_unknown and state[role+'_create_state']=='RETURNED_SUCCESS' and state['process'] and state['thread']
 slot=env['creation_slot_receipt'](native);assert slot['role']==role and slot['phase']=='RETURNED_SUCCESS' and not slot['process_registered'] and not slot['thread_registered'] and slot['raw_success_slots']['process']==state['process'] and slot['raw_success_slots']['thread']==state['thread']
 assert slot['raw_slot_snapshot_status']=='PROCESS_LOCAL_UNTRUSTED_BYTES' and slot['raw_slot_snapshot_hex']==ctypes.string_at(ctypes.byref(info),24).hex()
 assert k.GetProcessId(info.process)==info.pid and k.GetThreadId(info.thread)==info.tid and k.WaitForSingleObject(info.process,0)==258
 t=[w.FILETIME() for _ in range(4)];assert k.GetProcessTimes(info.process,*(ctypes.byref(x) for x in t));born=t[0].dwLowDateTime|(t[0].dwHighDateTime<<32);log({'state':'CREATE_SUCCESS_AND_INJECTED_OWN_FAILURE','pid':info.pid,'tid':info.tid,'created':str(born),'ownership_unknown':native.ownership_unknown})
 log({'state':'SYNTHETIC_CHILD_STOP_ABOUT_TO_BEGIN','pid':info.pid});termination_issued=True
 if not k.TerminateProcess(info.process,1380139844):raise ctypes.WinError(ctypes.get_last_error())
 log({'state':'SYNTHETIC_CHILD_STOP_RETURNED'});assert k.WaitForSingleObject(info.process,5000)==0
 code=w.DWORD();assert k.GetExitCodeProcess(info.process,ctypes.byref(code)) and code.value==1380139844;terminal=True
 assert k.CloseHandle(info.thread);info.thread=None;assert k.CloseHandle(info.process);info.process=None
 result={'state':'PASS_REAL_RAW_SLOT_INJECTED_OWN_FAILURE','role':role,'slot':slot,'child_pid':state['pid'],'child_created':str(born),'child_exit':int(code.value),'create_calls':native.create_calls,'create_returned_true':native.create_return,'own_calls':native.own_calls,'phase':state[role+'_create_state'],'ownership_unknown':native.ownership_unknown,'pending_remote_synthetic':protection.ledger.pending_remote,'termination_issued':termination_issued,'original_process_close_returned':True,'original_thread_close_returned':True,'formal_starts':0};log({'state':'CHILD_TERMINAL_AND_ORIGINALS_CLOSED','result':result});print(json.dumps(result,separators=(',',':')))
except BaseException as e:
 log({'state':'SYNTHETIC_CHILD_UNKNOWN_RETAINED','issue':repr(e),'pid':int(info.pid),'termination_issued':termination_issued,'terminal':terminal});print('SYNTHETIC_CHILD_UNKNOWN_RETAINED',flush=True);threading.Event().wait()
