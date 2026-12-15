from pathlib import Path
from ctypes import wintypes as w
import ast,ctypes,json,threading,types
r=Path(r"D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\R56_HL_JOINT_ADMISSION_CANDIDATE_V1");root=ast.parse((r/'root_provider.py').read_bytes());need=next(x for x in root.body if isinstance(x,ast.FunctionDef) and x.name=='need');bridge=next(x for x in root.body if isinstance(x,ast.ClassDef) and x.name=='Bridge');pc=next(x for x in root.body if isinstance(x,ast.ClassDef) and x.name=='Protection');guard=next(x for x in pc.body if isinstance(x,ast.FunctionDef) and x.name=='_guard_native_creation_methods');pc=ast.ClassDef(name='Protection',bases=[],keywords=[],body=[guard],decorator_list=[]);common={'threading':threading};exec(compile(ast.fix_missing_locations(ast.Module(body=[need,bridge,pc],type_ignores=[])),str(r/'root_provider.py'),'exec'),common)
def host(path):
 m=ast.parse(path.read_bytes());err=next(x for x in m.body if isinstance(x,ast.ClassDef) and x.name=='AdmissionError');require=next(x for x in m.body if isinstance(x,ast.FunctionDef) and x.name=='require');orig=next(x for x in m.body if isinstance(x,ast.ClassDef) and x.name=='Native');methods=[x for x in orig.body if isinstance(x,ast.FunctionDef) and x.name in ('own','pipe','good','make_job')];assert len(methods)==4;c=ast.ClassDef(name='Native',bases=[],keywords=[],body=methods,decorator_list=[]);env={'ctypes':ctypes};exec(compile(ast.fix_missing_locations(ast.Module(body=[err,require,c],type_ignores=[])),str(path),'exec'),env);return env
k=ctypes.WinDLL('kernel32',use_last_error=True);k.CreateEventW.argtypes=[ctypes.c_void_p,w.BOOL,w.BOOL,w.LPCWSTR];k.CreateEventW.restype=w.HANDLE;k.CreatePipe.argtypes=[ctypes.POINTER(w.HANDLE),ctypes.POINTER(w.HANDLE),ctypes.c_void_p,w.DWORD];k.CreatePipe.restype=w.BOOL;k.SetHandleInformation.argtypes=[w.HANDLE,w.DWORD,w.DWORD];k.SetHandleInformation.restype=w.BOOL;k.CloseHandle.argtypes=[w.HANDLE];k.CloseHandle.restype=w.BOOL
class SA(ctypes.Structure):_fields_=[('length',w.DWORD),('sd',ctypes.c_void_p),('inherit',w.BOOL)]
class Budget:
 def __init__(self):self.limits={'handles':10};self.used={}
 def take(self,name,amount=1):self.used[name]=self.used.get(name,0)+amount

def case(role,mode):
 e=host(r/('trusted_h.py' if role=='H' else 'targeted_validator.py'));native=object.__new__(e['Native']);native.handles=set();native.close_attempted=set();native.stream_eof={};native.stream_requests={};native.ownership_unknown=False;native.budget=Budget();native.SA=SA;bridge=common['Bridge'](None,{},native,{'handles':10});protection=object.__new__(common['Protection']);protection.ledger=bridge;owned=[];calls=[];result=None;error=None
 def event():
  h=k.CreateEventW(None,False,False,None)
  if not h:raise ctypes.WinError(ctypes.get_last_error())
  owned.append(int(h));return int(h)
 def call(name,*args,cleanup=False):
  calls.append(name);ctypes.set_last_error(0)
  if name=='CreatePipe':
   value=k.CreatePipe(*args);error=ctypes.get_last_error()
   if value:owned.extend([int(ctypes.cast(args[0],ctypes.POINTER(ctypes.c_void_p)).contents.value),int(ctypes.cast(args[1],ctypes.POINTER(ctypes.c_void_p)).contents.value)])
   return value,error
  if name=='SetHandleInformation':return k.SetHandleInformation(*args),ctypes.get_last_error()
  raise AssertionError(name)
 native.call=call
 try:
  for _ in range(4):event();bridge.hold()
  bridge.pending_remote=4
  if mode=='cap':
   native.own(event());native.own(event())
  if mode=='injected':
   def bad_own(handle):raise RuntimeError('INJECTED_OWN_FAILURE')
   native.own=bad_own
  protection._guard_native_creation_methods(native)
  before=bridge.live_handles+bridge.pending_remote+len(native.handles)
  try:result=native.pipe(4096)
  except BaseException as e:error=str(e)
  after=bridge.live_handles+bridge.pending_remote+len(native.handles)
  row={'role':role,'mode':mode,'joint_before':before,'joint_after':after,'calls':calls,'error':error,'ownership_unknown':native.ownership_unknown,'result':list(result) if result else None,'pipe_hint':native.budget.used.get('pipe_hint',0)}
 finally:
  closed=[bool(k.CloseHandle(h)) for h in reversed(owned)]
  if 'row' in locals():row['all_actual_handles_closed']=all(closed);row['close_calls']=len(closed)
 return row
rows=[case(role,mode) for role in ('H','L') for mode in ('cap','exact','injected')]
for role in ('H','L'):
 a,b,c=[x for x in rows if x['role']==role]
 assert a['joint_before']==10 and a['calls']==[] and a['error']=='ROOT_JOINT_NATIVE_SLOTS' and not a['ownership_unknown']
 assert b['joint_before']==8 and b['joint_after']==10 and b['calls']==['CreatePipe','SetHandleInformation'] and b['error'] is None
 assert c['joint_before']==8 and c['calls']==['CreatePipe'] and c['error']=='INJECTED_OWN_FAILURE' and c['ownership_unknown']
assert all(x['all_actual_handles_closed'] for x in rows)
print(json.dumps({'state':'PASS_HL_REAL_PIPE_GUARDS','rows':rows,'remote_slots_synthetic':4,'formal_starts':0},separators=(',',':')))
