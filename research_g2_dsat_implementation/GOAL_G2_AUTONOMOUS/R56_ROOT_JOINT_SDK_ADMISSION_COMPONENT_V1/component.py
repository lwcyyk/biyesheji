from pathlib import Path
import ast,ctypes,json,os,threading,types
from ctypes import wintypes
r=Path(r"D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS");rp=r/'R56_ROOT_JOINT_SDK_ADMISSION_CANDIDATE_V1'/'root_provider.py';sp=Path(r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py");a=ast.parse(rp.read_bytes());b=ast.parse(sp.read_bytes());need_root=next(x for x in a.body if isinstance(x,ast.FunctionDef) and x.name=='need');bridge_node=next(x for x in a.body if isinstance(x,ast.ClassDef) and x.name=='Bridge');protection=next(x for x in a.body if isinstance(x,ast.ClassDef) and x.name=='Protection');guard=next(x for x in protection.body if isinstance(x,ast.FunctionDef) and x.name=='_guard_sdk_creation_methods');protection=ast.ClassDef(name='Protection',bases=[],keywords=[],body=[guard],decorator_list=[]);renv={'threading':threading};exec(compile(ast.fix_missing_locations(ast.Module(body=[need_root,bridge_node,protection],type_ignores=[])),str(rp),'exec'),renv)
names={'HostRefusal','HostUnknown','need','OwnedHandle','Win32'};nodes=[x for x in b.body if isinstance(x,(ast.ClassDef,ast.FunctionDef)) and x.name in names];assert len(nodes)==5;future=ast.ImportFrom(module='__future__',names=[ast.alias(name='annotations')],level=0);senv={'ctypes':ctypes,'wintypes':wintypes,'os':os,'Path':Path,'INVALID_HANDLE':ctypes.c_void_p(-1).value,'FILE_FLAG_OPEN_REPARSE_POINT':0x00200000,'FILE_FLAG_BACKUP_SEMANTICS':0x02000000};exec(compile(ast.fix_missing_locations(ast.Module(body=[future]+nodes,type_ignores=[])),str(sp),'exec'),senv)
k=ctypes.WinDLL('kernel32',use_last_error=True);k.CreateEventW.argtypes=[ctypes.c_void_p,wintypes.BOOL,wintypes.BOOL,wintypes.LPCWSTR];k.CreateEventW.restype=wintypes.HANDLE;k.CloseHandle.argtypes=[wintypes.HANDLE];k.CloseHandle.restype=wintypes.BOOL
fixture=Path(__file__).resolve().parent/'guarded_sdk_fixture.raw'
with fixture.open('xb') as f:f.flush();os.fsync(f.fileno())
class Budget:
 def __init__(self):self.used={'read_bytes':0}
 def io_admit(self,operation):pass
 def take(self,name,amount=1):self.used[name]=self.used.get(name,0)+amount

def case(name,native_count,method):
 handles=[];file_handle=None;closed=[];calls={'CreateFileW':0,'OpenProcessToken':0,'CreatePipe':0};error=None;result=None
 try:
  native=types.SimpleNamespace(handles=set());budget=Budget();bridge=renv['Bridge'](budget,{'calls':0,'read_bytes':0},native,{'handles':10});api=senv['Win32'](bridge)
  for opname in calls:
   original=getattr(api,opname)
   def count_call(*args,_f=original,_name=opname):calls[_name]+=1;return _f(*args)
   setattr(api,opname,count_call)
  obj=object.__new__(renv['Protection']);obj.ledger=bridge;obj.api=api;obj._guard_sdk_creation_methods()
  for _ in range(4):
   h=k.CreateEventW(None,False,False,None)
   if not h:raise ctypes.WinError(ctypes.get_last_error())
   handles.append(int(h));bridge.hold()
  bridge.pending_remote=4
  for _ in range(native_count):
   h=k.CreateEventW(None,False,False,None)
   if not h:raise ctypes.WinError(ctypes.get_last_error())
   handles.append(int(h));native.handles.add(int(h))
  before=bridge.live_handles+bridge.pending_remote+len(native.handles)
  try:
   if method=='open':file_handle=api.open(fixture,0x80020080,share=1)
   elif method=='token':api.token(None)
   elif method=='linked':api.linked_ordinary_token()
   else:api.pipe(child_reads=True)
  except BaseException as e:error=str(e)
  peak=bridge.live_handles+bridge.pending_remote+len(native.handles)
  if file_handle is not None:file_handle.close();file_handle=None
  result={'case':name,'joint_before':before,'joint_after_call':peak,'calls':calls,'error':error,'budget_io':budget.used.get('io',0)}
 finally:
  if file_handle is not None and not file_handle.closed:file_handle.close()
  for h in reversed(handles):closed.append(bool(k.CloseHandle(h)))
  if result is not None:result['all_event_handles_closed']=all(closed)
 return result
rows=[case('open_at_cap',2,'open'),case('open_one_slot',1,'open'),case('token_at_cap',2,'token'),case('linked_needs_three',0,'linked'),case('pipe_needs_two',1,'pipe')]
assert rows[0]['error']=='ROOT_JOINT_NATIVE_SLOTS' and rows[0]['calls']['CreateFileW']==0 and rows[0]['joint_after_call']==10
assert rows[1]['error'] is None and rows[1]['calls']['CreateFileW']==1 and rows[1]['joint_after_call']==10
assert rows[2]['error']=='ROOT_JOINT_NATIVE_SLOTS' and rows[2]['calls']['OpenProcessToken']==0
assert rows[3]['error']=='ROOT_JOINT_NATIVE_SLOTS' and rows[3]['calls']['OpenProcessToken']==0
assert rows[4]['error']=='ROOT_JOINT_NATIVE_SLOTS' and rows[4]['calls']['CreatePipe']==0
assert all(row['all_event_handles_closed'] for row in rows)
print(json.dumps({'state':'PASS_SDK_PRECREATE_NAMED_PATHS','rows':rows,'pending_remote_synthetic':4,'sdk_native_library_loads_unmetered':True,'formal_starts':0},separators=(',',':')))
