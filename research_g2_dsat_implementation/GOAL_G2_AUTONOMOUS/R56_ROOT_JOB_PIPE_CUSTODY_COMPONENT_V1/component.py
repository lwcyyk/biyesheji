from pathlib import Path
from ctypes import wintypes as w
import ast,ctypes,json,threading,types
p=Path(r"D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\R56_ROOT_JOB_PIPE_CUSTODY_CANDIDATE_V1\root_provider.py");m=ast.parse(p.read_bytes());names={'need','create_root_job','create_root_pipe'};nodes=[x for x in m.body if isinstance(x,ast.FunctionDef) and x.name in names];assert len(nodes)==3;env={'ctypes':ctypes};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'),env)
k=ctypes.WinDLL('kernel32',use_last_error=True);k.CreateJobObjectW.argtypes=[ctypes.c_void_p,w.LPCWSTR];k.CreateJobObjectW.restype=w.HANDLE;k.CreatePipe.argtypes=[ctypes.POINTER(w.HANDLE),ctypes.POINTER(w.HANDLE),ctypes.c_void_p,w.DWORD];k.CreatePipe.restype=w.BOOL;k.SetHandleInformation.argtypes=[w.HANDLE,w.DWORD,w.DWORD];k.SetHandleInformation.restype=w.BOOL;k.GetHandleInformation.argtypes=[w.HANDLE,ctypes.POINTER(w.DWORD)];k.GetHandleInformation.restype=w.BOOL;k.CloseHandle.argtypes=[w.HANDLE];k.CloseHandle.restype=w.BOOL
class SA(ctypes.Structure):_fields_=[('length',w.DWORD),('sd',ctypes.c_void_p),('inherit',w.BOOL)]
class Budget:
 def __init__(self):self.used={}
 def take(self,name,n=1):self.used[name]=self.used.get(name,0)+n
class Ledger:
 def __init__(self,mode):self._lock=threading.RLock();self.mode=mode
 def admit_native(self,n):
  if self.mode=='quota':raise RuntimeError('ROOT_JOINT_NATIVE_SLOTS')
class Native:
 SA=SA
 def __init__(self,mode):self.mode=mode;self.budget=Budget();self.ownership_unknown=False;self.own_calls=0;self.calls=[];self.raw=[]
 def call(self,name,*args):
  self.calls.append(name)
  if name=='CreateJobObjectW':
   ctypes.set_last_error(0);v=k.CreateJobObjectW(*args);e=ctypes.get_last_error()
   if v:self.raw.append(int(v))
   if self.mode=='job_lost' and v:raise RuntimeError('INJECTED_RETURN_LOST')
   return v,e
  if name=='CreatePipe':
   if self.mode=='pipe_false':return 0,5
   ctypes.set_last_error(0);v=k.CreatePipe(*args);e=ctypes.get_last_error()
   if v:self.raw.extend([int(ctypes.cast(args[0],ctypes.POINTER(ctypes.c_void_p)).contents.value),int(ctypes.cast(args[1],ctypes.POINTER(ctypes.c_void_p)).contents.value)])
   if self.mode=='pipe_lost' and v:raise RuntimeError('INJECTED_RETURN_LOST')
   return v,e
  if name=='SetHandleInformation':
   ctypes.set_last_error(0);v=k.SetHandleInformation(*args);return v,ctypes.get_last_error()
  raise AssertionError(name)
 def good(self,name,*args):
  value,error=self.call(name,*args)
  if not value:raise OSError(error,'R56_WIN32_'+name)
  return value
 def own(self,handle):
  self.own_calls+=1
  if (self.mode=='job_own' or self.mode=='pipe_first') and self.own_calls==1:raise RuntimeError('INJECTED_OWN_FAILURE')
  if self.mode=='pipe_second' and self.own_calls==2:raise RuntimeError('INJECTED_OWN_FAILURE')
  if not handle:raise RuntimeError('INVALID_OWNED_HANDLE')
  return int(handle)
def case(mode):
 n=Native(mode);protection=types.SimpleNamespace(ledger=Ledger(mode));state={};error=None;result=None;flags=None
 try:
  try:
   if mode.startswith('job'):result=env['create_root_job'](n,protection,state)
   else:result=env['create_root_pipe'](n,protection,state,'stdout',4096)
  except BaseException as e:error=type(e).__name__+':'+str(e)
  if mode=='pipe_good':
   a=w.DWORD();b=w.DWORD();assert k.GetHandleInformation(result[0],ctypes.byref(a)) and k.GetHandleInformation(result[1],ctypes.byref(b));flags=[a.value,b.value]
  out={'mode':mode,'state':state,'calls':n.calls,'own_calls':n.own_calls,'unknown':n.ownership_unknown,'error':error,'result':result,'flags':flags,'pipe_hint':n.budget.used.get('pipe_hint',0),'real_handles_returned':len(n.raw)}
 finally:
  closed=[bool(k.CloseHandle(x)) for x in reversed(n.raw)]
  if 'out' in locals():out['fixture_all_original_handles_closed']=all(closed);out['fixture_close_calls']=len(closed)
 return out
modes=('quota','pipe_good','pipe_first','pipe_second','pipe_lost','pipe_false','job_own','job_lost');rows=[case(x) for x in modes];x={v['mode']:v for v in rows}
assert x['quota']['state']['stdout_pipe_create_state']=='NOT_ISSUED' and not x['quota']['calls'] and not x['quota']['unknown']
assert x['pipe_good']['state']['stdout_pipe_create_state']=='OWNED' and x['pipe_good']['state']['stdout_pipe_inherit_state']=='RETURNED_SUCCESS' and x['pipe_good']['flags']==[0,1] and not x['pipe_good']['unknown']
for mode in ('pipe_first','pipe_second'):assert x[mode]['state']['stdout_pipe_create_state']=='RETURNED_SUCCESS' and x[mode]['unknown'] and x[mode]['real_handles_returned']==2
assert x['pipe_lost']['state']['stdout_pipe_create_state']=='DISPATCHING' and x['pipe_lost']['unknown'] and x['pipe_lost']['real_handles_returned']==2
assert x['pipe_false']['state']['stdout_pipe_create_state']=='RETURNED_FALSE' and x['pipe_false']['unknown'] and not x['pipe_false']['real_handles_returned']
assert x['job_own']['state']['job_create_state']=='RETURNED_SUCCESS' and x['job_own']['unknown'] and x['job_own']['real_handles_returned']==1
assert x['job_lost']['state']['job_create_state']=='DISPATCHING' and x['job_lost']['unknown'] and x['job_lost']['real_handles_returned']==1
assert all(v['fixture_all_original_handles_closed'] for v in rows)
print(json.dumps({'state':'PASS_REAL_JOB_PIPE_WITH_INJECTED_FAILURES','rows':rows,'failure_injection':'PYTHON_WRAPPER_NOT_SPONTANEOUS_OS_FAILURE','job_has_no_assigned_process':True,'formal_starts':0},separators=(',',':')))
