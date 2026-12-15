from pathlib import Path
import ast,ctypes,json,threading,types
from ctypes import wintypes as w
r=Path(r"D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS");h=r/'R56_ROOT_QUALIFICATION_V1_SOURCE'/'trusted_h.py'
def load(path):
 root=ast.parse(path.read_bytes());need=next(x for x in root.body if isinstance(x,ast.FunctionDef) and x.name=='need');bridge=next(x for x in root.body if isinstance(x,ast.ClassDef) and x.name=='Bridge');host=ast.parse(h.read_bytes());err=next(x for x in host.body if isinstance(x,ast.ClassDef) and x.name=='AdmissionError');require=next(x for x in host.body if isinstance(x,ast.FunctionDef) and x.name=='require');nc=next(x for x in host.body if isinstance(x,ast.ClassDef) and x.name=='Native');own=next(x for x in nc.body if isinstance(x,ast.FunctionDef) and x.name=='own');nc=ast.ClassDef(name='Native',bases=[],keywords=[],body=[own],decorator_list=[]);env={'threading':threading,'ctypes':ctypes};exec(compile(ast.fix_missing_locations(ast.Module(body=[err,require,need,bridge,nc],type_ignores=[])),str(path),'exec'),env);return env
k=ctypes.WinDLL('kernel32',use_last_error=True);k.CreateEventW.argtypes=[ctypes.c_void_p,w.BOOL,w.BOOL,w.LPCWSTR];k.CreateEventW.restype=w.HANDLE;k.CreatePipe.argtypes=[ctypes.POINTER(w.HANDLE),ctypes.POINTER(w.HANDLE),ctypes.c_void_p,w.DWORD];k.CreatePipe.restype=w.BOOL;k.CloseHandle.argtypes=[w.HANDLE];k.CloseHandle.restype=w.BOOL

def case(env,name,initial_native,new_slots,guard):
 native=object.__new__(env['Native']);native.handles=set();native.close_attempted=set();native.stream_eof={};native.stream_requests={};native.budget=types.SimpleNamespace(limits={'handles':10});bridge=env['Bridge'](None,{},native,{'handles':10});owned=[];dispatch_calls=0;error=None;out=None
 def event():
  h=k.CreateEventW(None,False,False,None)
  if not h:raise ctypes.WinError(ctypes.get_last_error())
  owned.append(int(h));return int(h)
 try:
  for _ in range(4):event();bridge.hold()
  bridge.pending_remote=4
  for _ in range(initial_native):native.own(event())
  before=bridge.live_handles+bridge.pending_remote+len(native.handles)
  try:
   with bridge._lock:
    if guard:bridge.admit_native(new_slots)
    dispatch_calls+=1
    if new_slots==1:native.own(event())
    else:
     a=w.HANDLE();b=w.HANDLE()
     if not k.CreatePipe(ctypes.byref(a),ctypes.byref(b),None,4096):raise ctypes.WinError(ctypes.get_last_error())
     owned.extend([int(a.value),int(b.value)]);native.own(a.value);native.own(b.value)
  except BaseException as e:error=str(e)
  after=bridge.live_handles+bridge.pending_remote+len(native.handles)
  out={'case':name,'sdk_live_actual':bridge.live_handles,'pending_synthetic':bridge.pending_remote,'native_before':initial_native,'joint_before':before,'requested_slots':new_slots,'create_calls':dispatch_calls,'joint_after':after,'error':error,'actual_new_os_handles':len(owned)-4-initial_native}
 finally:
  closes=[]
  for h in reversed(owned):closes.append(bool(k.CloseHandle(h)))
  if out is not None:out['all_actual_handles_closed']=all(closes);out['actual_handles_closed']=len(closes)
 return out
old=load(r/'R56_ROOT_MANIFEST_BOOTSTRAP_CANDIDATE_V1'/'root_provider.py');new=load(r/'R56_ROOT_JOINT_NATIVE_ADMISSION_CANDIDATE_V1'/'root_provider.py')
rows=[case(old,'old_overflow_one',2,1,False),case(new,'new_reject_one',2,1,True),case(new,'new_exact_pipe',0,2,True),case(new,'new_reject_pipe',1,2,True)]
assert rows[0]['joint_before']==10 and rows[0]['joint_after']==11 and rows[0]['create_calls']==1 and rows[0]['error'] is None
assert rows[1]['joint_before']==10 and rows[1]['joint_after']==10 and rows[1]['create_calls']==0 and rows[1]['error']=='ROOT_JOINT_NATIVE_SLOTS'
assert rows[2]['joint_before']==8 and rows[2]['joint_after']==10 and rows[2]['create_calls']==1 and rows[2]['actual_new_os_handles']==2 and rows[2]['error'] is None
assert rows[3]['joint_before']==9 and rows[3]['joint_after']==9 and rows[3]['create_calls']==0 and rows[3]['error']=='ROOT_JOINT_NATIVE_SLOTS'
assert all(x['all_actual_handles_closed'] for x in rows)
print(json.dumps({'state':'PASS_REAL_EVENT_AND_PIPE_BOUNDARIES','rows':rows,'remote_pending_is_synthetic':True,'formal_starts':0},separators=(',',':')))
