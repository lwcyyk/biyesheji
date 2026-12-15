from pathlib import Path
import ast,ctypes,json,threading,types
r=Path(r"D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS");old=r/'R56_ROOT_JOINT_SDK_ADMISSION_CANDIDATE_V2'/'root_provider.py';new=r/'R56_ROOT_CREATION_CUSTODY_CANDIDATE_V1'/'root_provider.py'
def load_old():
 m=ast.parse(old.read_bytes());main=next(x for x in m.body if isinstance(x,ast.FunctionDef) and x.name=='main');block=next(x for x in ast.walk(main) if isinstance(x,ast.With) and 'native.good(\'CreateProcessW\'' in ast.unparse(x));cleanup=next(x for x in main.body if isinstance(x,ast.If) and 'protection.ledger.pending_remote = 0' in ast.unparse(x) and 'resume_invocation_started' in ast.unparse(x));f=ast.FunctionDef(name='create',args=ast.arguments(posonlyargs=[],args=[ast.arg(arg=x) for x in ('native','protection','state','process','h','command','environment','startup')],kwonlyargs=[],kw_defaults=[],defaults=[]),body=[block],decorator_list=[]);g=ast.FunctionDef(name='cleanup',args=ast.arguments(posonlyargs=[],args=[ast.arg(arg=x) for x in ('native','protection','state','issues')],kwonlyargs=[],kw_defaults=[],defaults=[]),body=[cleanup],decorator_list=[]);env={'ctypes':ctypes};exec(compile(ast.fix_missing_locations(ast.Module(body=[f,g],type_ignores=[])),str(old),'exec'),env);return env
def load_new():
 m=ast.parse(new.read_bytes());helper=next(x for x in m.body if isinstance(x,ast.FunctionDef) and x.name=='create_root_h');main=next(x for x in m.body if isinstance(x,ast.FunctionDef) and x.name=='main');assign=next(x for x in main.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='create_unconfirmed' for t in x.targets));items=main.body;idx=items.index(assign);assert isinstance(items[idx+1],ast.If) and isinstance(items[idx+2],ast.If);g=ast.FunctionDef(name='cleanup',args=ast.arguments(posonlyargs=[],args=[ast.arg(arg=x) for x in ('native','protection','state','issues')],kwonlyargs=[],kw_defaults=[],defaults=[]),body=items[idx:idx+3],decorator_list=[]);env={};exec(compile(ast.fix_missing_locations(ast.Module(body=[helper,g],type_ignores=[])),str(new),'exec'),env);return env
class PI(ctypes.Structure):_fields_=[('process',ctypes.c_void_p),('thread',ctypes.c_void_p),('pid',ctypes.c_uint32),('tid',ctypes.c_uint32)]
class Native:
 def __init__(self,mode,process):self.mode=mode;self.process=process;self.ownership_unknown=False;self.calls=0;self.own_calls=0;self.handles=[];self.effect=False
 def call(self,name,*args):
  assert name=='CreateProcessW';self.calls+=1
  if self.mode=='lost':self.effect=True;raise RuntimeError('LOST_RETURN')
  if self.mode=='false':return 0,5
  self.effect=True;self.process.process=100;self.process.thread=200;self.process.pid=42;return 1,0
 def good(self,name,*args):
  result,error=self.call(name,*args)
  if not result:raise OSError(error,'R56_WIN32_'+name)
  return result
 def own(self,h):
  self.own_calls+=1;self.handles.append(h)
  if (self.mode=='own_first' and self.own_calls==1) or (self.mode=='own_second' and self.own_calls==2):raise RuntimeError('OWN_FAILURE')
  return h
class Ledger:
 def __init__(self,mode):self._lock=threading.RLock();self.pending_remote=4;self.mode=mode
 def admit_native(self,n):
  assert n==2
  if self.mode=='quota':raise RuntimeError('ROOT_JOINT_NATIVE_SLOTS')
def exercise(env,version,mode):
 process=PI();native=Native(mode,process);protection=types.SimpleNamespace(ledger=Ledger(mode));state={};issues=[];error=None
 try:
  if version=='old':env['create'](native,protection,state,process,types.SimpleNamespace(PYTHON='x',PROJECT='y'),None,None,ctypes.c_int())
  else:env['create_root_h'](native,protection,state,process,())
 except BaseException as e:error=type(e).__name__+':'+str(e)
 env['cleanup'](native,protection,state,issues)
 return {'mode':mode,'api_calls':native.calls,'effect':native.effect,'owned':len(native.handles),'ownership_unknown':native.ownership_unknown,'phase':state.get('H_create_state'),'created':state.get('created',False),'pending_remote':protection.ledger.pending_remote,'issues':issues,'error':error}
a,b=load_old(),load_new();modes=('quota','lost','false','own_first','own_second','good');rows={'old':[exercise(a,'old',m) for m in modes],'new':[exercise(b,'new',m) for m in modes]}
assert rows['old'][0]['api_calls']==0 and rows['new'][0]['phase']=='NOT_ISSUED' and rows['new'][0]['pending_remote']==0
for i in (1,2,3,4):assert not rows['old'][i]['ownership_unknown'] and rows['new'][i]['ownership_unknown'] and rows['old'][i]['pending_remote']==0 and rows['new'][i]['pending_remote']==4
assert rows['new'][5]['phase']=='OWNED' and rows['new'][5]['owned']==2 and not rows['new'][5]['ownership_unknown']
assert all(x['api_calls']<=1 for group in rows.values() for x in group)
print(json.dumps({'state':'PASS_CREATION_CUSTODY_AST_PROJECTIONS','rows':rows,'actual_createprocess_calls':0,'formal_starts':0},separators=(',',':')))
