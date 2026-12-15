from pathlib import Path
import ast,ctypes,json,threading,types
r=Path(r"D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS");cand=r/'R56_HL_JOINT_ADMISSION_CANDIDATE_V1';old=r/'R56_ROOT_QUALIFICATION_V1_SOURCE'
class PI(ctypes.Structure):_fields_=[('process',ctypes.c_void_p),('thread',ctypes.c_void_p),('pid',ctypes.c_uint32),('tid',ctypes.c_uint32)]
class Ledger:
 def __init__(self,mode):self._lock=threading.RLock();self.mode=mode
 def admit_native(self,n):
  assert n==2
  if self.mode=='quota':raise RuntimeError('ROOT_JOINT_NATIVE_SLOTS')
class Native:
 def __init__(self,mode,process):self.mode=mode;self.process=process;self.ownership_unknown=False;self.calls=0;self.owns=0;self.handles=set();self.pending_api={}
 def good(self,name,*args):
  assert name=='CreateProcessW';self.calls+=1
  if self.mode=='false':raise OSError(5,'R56_WIN32_CreateProcessW')
  self.process.process=100;self.process.thread=200;self.process.pid=42
  if self.mode=='lost':raise RuntimeError('INJECTED_LOST_RETURN')
  return 1
 def own(self,h):
  self.owns+=1
  if self.mode=='own' and self.owns==1:raise RuntimeError('INJECTED_OWN_FAILURE')
  self.handles.add(h);return h

def block(path,role):
 m=ast.parse(path.read_bytes());fn=next(x for x in m.body if isinstance(x,ast.FunctionDef) and x.name==('create_launcher' if role=='H' else 'create_suspended_worker'));node=next(x for x in ast.walk(fn) if isinstance(x,ast.With) and "native.good('CreateProcessW'" in ast.unparse(x));f=ast.FunctionDef(name='run',args=ast.arguments(posonlyargs=[],args=[ast.arg(arg=x) for x in ('native','protection','state','process','command','environment','startup')],kwonlyargs=[],kw_defaults=[],defaults=[]),body=[node],decorator_list=[]);env={'ctypes':ctypes,'PYTHON':'synthetic','PROJECT':'synthetic'};exec(compile(ast.fix_missing_locations(ast.Module(body=[f],type_ignores=[])),str(path),'exec'),env);return env['run']
def case(role,mode):
 process=PI();native=Native(mode,process);protection=types.SimpleNamespace(ledger=Ledger(mode));state={};error=None
 try:block(cand/('trusted_h.py' if role=='H' else 'targeted_validator.py'),role)(native,protection,state,process,None,None,ctypes.c_int())
 except BaseException as e:error=str(e)
 return {'role':role,'mode':mode,'calls':native.calls,'owns':native.owns,'unknown':native.ownership_unknown,'created':state.get('created',False),'error':error}
rows=[case(role,mode) for role in ('H','L') for mode in ('quota','lost','false','own','good')]
for role in ('H','L'):
 a,b,c,d,e=[x for x in rows if x['role']==role];assert a['calls']==0 and not a['unknown'] and a['error']=='ROOT_JOINT_NATIVE_SLOTS';assert all(x['calls']==1 and x['unknown'] for x in (b,c,d));assert e['calls']==1 and e['owns']==2 and not e['unknown'] and e['created']
def cleanup(path):
 m=ast.parse(path.read_bytes());fn=next(x for x in m.body if isinstance(x,ast.FunctionDef) and x.name=='launcher_cleanup');node=next(x for x in ast.walk(fn) if isinstance(x,ast.Assign) and any(isinstance(t,ast.Subscript) and isinstance(t.value,ast.Name) and t.value.id=='state' and isinstance(t.slice,ast.Constant) and t.slice.value=='cleanup_confirmed' for t in x.targets));f=ast.FunctionDef(name='run',args=ast.arguments(posonlyargs=[],args=[ast.arg(arg=x) for x in ('state','native','failures','process')],kwonlyargs=[],kw_defaults=[],defaults=[]),body=[node],decorator_list=[]);env={};exec(compile(ast.fix_missing_locations(ast.Module(body=[f],type_ignores=[])),str(path),'exec'),env);state={};env['run'](state,types.SimpleNamespace(handles=set(),pending_api={},ownership_unknown=True),[],None);return state['cleanup_confirmed']
old_conf=cleanup(old/'targeted_validator.py');new_conf=cleanup(cand/'targeted_validator.py');assert old_conf is True and new_conf is False
print(json.dumps({'state':'PASS_HL_CREATION_AND_CLEANUP_PROJECTIONS','rows':rows,'old_L_cleanup_with_unknown':old_conf,'new_L_cleanup_with_unknown':new_conf,'actual_createprocess_calls':0,'formal_starts':0},separators=(',',':')))
