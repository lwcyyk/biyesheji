from pathlib import Path
from ctypes import wintypes as w
import ast,ctypes,json,os,threading,types
r=Path(r"D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\R56_HL_JOINT_ADMISSION_CANDIDATE_V1");sdk=Path(r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py");a=ast.parse((r/'root_provider.py').read_bytes());b=ast.parse(sdk.read_bytes());need=next(x for x in a.body if isinstance(x,ast.FunctionDef) and x.name=='need');bridge=next(x for x in a.body if isinstance(x,ast.ClassDef) and x.name=='Bridge');pc=next(x for x in a.body if isinstance(x,ast.ClassDef) and x.name=='Protection');methods=[x for x in pc.body if isinstance(x,ast.FunctionDef) and x.name in ('_guard_sdk_creation_methods','_guard_native_creation_methods')];assert len(methods)==2;pc=ast.ClassDef(name='Protection',bases=[],keywords=[],body=methods,decorator_list=[]);rootenv={'threading':threading};exec(compile(ast.fix_missing_locations(ast.Module(body=[need,bridge,pc],type_ignores=[])),str(r/'root_provider.py'),'exec'),rootenv)
names={'HostRefusal','HostUnknown','need','OwnedHandle','Win32'};nodes=[x for x in b.body if isinstance(x,(ast.ClassDef,ast.FunctionDef)) and x.name in names];future=ast.ImportFrom(module='__future__',names=[ast.alias(name='annotations')],level=0);sdkenv={'ctypes':ctypes,'wintypes':w,'os':os,'Path':Path,'INVALID_HANDLE':ctypes.c_void_p(-1).value,'FILE_FLAG_OPEN_REPARSE_POINT':0x00200000,'FILE_FLAG_BACKUP_SEMANTICS':0x02000000};exec(compile(ast.fix_missing_locations(ast.Module(body=[future]+nodes,type_ignores=[])),str(sdk),'exec'),sdkenv)
def host(path):
 m=ast.parse(path.read_bytes());err=next(x for x in m.body if isinstance(x,ast.ClassDef) and x.name=='AdmissionError');req=next(x for x in m.body if isinstance(x,ast.FunctionDef) and x.name=='require');orig=next(x for x in m.body if isinstance(x,ast.ClassDef) and x.name=='Native');methods=[x for x in orig.body if isinstance(x,ast.FunctionDef) and x.name in ('own','pipe','good','make_job')];c=ast.ClassDef(name='Native',bases=[],keywords=[],body=methods,decorator_list=[]);env={'ctypes':ctypes};exec(compile(ast.fix_missing_locations(ast.Module(body=[err,req,c],type_ignores=[])),str(path),'exec'),env);return env
k=ctypes.WinDLL('kernel32',use_last_error=True);k.CreateEventW.argtypes=[ctypes.c_void_p,w.BOOL,w.BOOL,w.LPCWSTR];k.CreateEventW.restype=w.HANDLE;k.CreatePipe.argtypes=[ctypes.POINTER(w.HANDLE),ctypes.POINTER(w.HANDLE),ctypes.c_void_p,w.DWORD];k.CreatePipe.restype=w.BOOL;k.SetHandleInformation.argtypes=[w.HANDLE,w.DWORD,w.DWORD];k.SetHandleInformation.restype=w.BOOL;k.CloseHandle.argtypes=[w.HANDLE];k.CloseHandle.restype=w.BOOL
class SA(ctypes.Structure):_fields_=[('length',w.DWORD),('sd',ctypes.c_void_p),('inherit',w.BOOL)]
class Budget:
 def __init__(self):self.limits={'handles':10};self.used={'read_bytes':0}
 def take(self,name,amount=1):self.used[name]=self.used.get(name,0)+amount
 def io_admit(self,operation):pass
fixture=Path(__file__).resolve().parent/'native_first_fixture.raw'
with fixture.open('xb') as f:f.flush();os.fsync(f.fileno())
def run(role):
 e=host(r/('trusted_h.py' if role=='H' else 'targeted_validator.py'));native=object.__new__(e['Native']);native.handles=set();native.close_attempted=set();native.stream_eof={};native.stream_requests={};native.ownership_unknown=False;native.budget=Budget();native.SA=SA;bridge=rootenv['Bridge'](native.budget,{'calls':0,'read_bytes':0},native,{'handles':10});api=sdkenv['Win32'](bridge);protection=object.__new__(rootenv['Protection']);protection.ledger=bridge;protection.api=api;events=[];native_raw=[];file_ref=[];outcomes={};started=threading.Event();sdk_waiting=threading.Event()
 def call(name,*args,cleanup=False):
  ctypes.set_last_error(0)
  if name=='CreatePipe':
   value=k.CreatePipe(*args);err=ctypes.get_last_error()
   if value:
    native_raw.extend([int(ctypes.cast(args[0],ctypes.POINTER(ctypes.c_void_p)).contents.value),int(ctypes.cast(args[1],ctypes.POINTER(ctypes.c_void_p)).contents.value)])
    started.set()
    if not sdk_waiting.wait(5):raise RuntimeError('SDK_THREAD_NOT_READY')
   return value,err
  if name=='SetHandleInformation':return k.SetHandleInformation(*args),ctypes.get_last_error()
  raise AssertionError(name)
 native.call=call
 try:
  for _ in range(4):
   h=k.CreateEventW(None,False,False,None)
   if not h:raise ctypes.WinError(ctypes.get_last_error())
   events.append(int(h));bridge.hold()
  bridge.pending_remote=4;protection._guard_sdk_creation_methods();protection._guard_native_creation_methods(native)
  def do_native():
   try:native.pipe(4096);outcomes['native']='PASS'
   except BaseException as e:outcomes['native']=str(e)
  def do_sdk():
   if not started.wait(5):outcomes['sdk']='NATIVE_THREAD_NOT_READY';return
   sdk_waiting.set()
   try:file_ref.append(api.open(fixture,0x80020080,share=1));outcomes['sdk']='PASS'
   except BaseException as e:outcomes['sdk']=str(e)
  threads=[threading.Thread(target=do_native),threading.Thread(target=do_sdk)]
  for t in threads:t.start()
  for t in threads:t.join(timeout=10)
  if any(t.is_alive() for t in threads):print('UNKNOWN_THREADS_RETAINED',flush=True);threading.Event().wait()
  joint=bridge.live_handles+bridge.pending_remote+len(native.handles)
  row={'role':role,'outcomes':outcomes,'joint_after':joint,'sdk_live':bridge.live_handles,'native_live':len(native.handles),'ownership_unknown':native.ownership_unknown,'native_actual_handles':len(native_raw)}
 finally:
  for handle in file_ref:
   if not handle.closed:handle.close()
  closings=[bool(k.CloseHandle(h)) for h in reversed(native_raw+events)]
  if 'row' in locals():row['all_explicit_handles_closed']=all(closings)
 assert outcomes=={'native':'PASS','sdk':'ROOT_JOINT_NATIVE_SLOTS'} and joint==10 and not native.ownership_unknown and row['all_explicit_handles_closed']
 return row
rows=[run('H'),run('L')];print(json.dumps({'state':'PASS_HL_NATIVE_FIRST_JOINT_BOUND','rows':rows,'remote_slots_synthetic':4,'sdk_library_loads_unmetered':True,'formal_starts':0},separators=(',',':')))
