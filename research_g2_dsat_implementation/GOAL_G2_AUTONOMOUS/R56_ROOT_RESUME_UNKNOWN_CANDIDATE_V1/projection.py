from pathlib import Path
import ast,json,types
r=Path(r"D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS");paths={"old":r/"R56_ROOT_QUALIFICATION_V1_SOURCE"/"root_provider.py","new":r/"R56_ROOT_RESUME_UNKNOWN_CANDIDATE_V1"/"root_provider.py"}
def selected(path):
 tree=ast.parse(path.read_bytes());main=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=="main");lists=[]
 for n in ast.walk(main):
  for field,value in ast.iter_fields(n):
   if isinstance(value,list) and value and all(isinstance(x,ast.stmt) for x in value):lists.append(value)
 def is_call(n):return isinstance(n,ast.Assign) and isinstance(n.value,ast.Call) and isinstance(n.value.func,ast.Attribute) and n.value.func.attr=="call" and n.value.args and isinstance(n.value.args[0],ast.Constant) and n.value.args[0].value=="ResumeThread"
 owner=next(v for v in lists if any(is_call(x) for x in v));i=next(i for i,n in enumerate(owner) if is_call(n));begin=i-1 if i and isinstance(owner[i-1],ast.Assign) and "resume_invocation_started" in ast.unparse(owner[i-1]) else i;end=i+1
 while end<len(owner) and ("resume_returned" in ast.unparse(owner[end]) or "resume_previous_count" in ast.unparse(owner[end]) or "ROOT_RESUME_COUNT" in ast.unparse(owner[end]) or "state['resumed']" in ast.unparse(owner[end])):end+=1
 body=owner[begin:end];assert len(body) in (3,6)
 cleanup=next(n for n in main.body if isinstance(n,ast.If) and "protection.ledger.pending_remote = 0" in ast.unparse(n) and ("resumed" in ast.unparse(n) or "resume_invocation_started" in ast.unparse(n)))
 module=ast.fix_missing_locations(ast.Module(body=[ast.FunctionDef(name="apply",args=ast.arguments(posonlyargs=[],args=[ast.arg(arg="native"),ast.arg(arg="state"),ast.arg(arg="need")],kwonlyargs=[],kw_defaults=[],defaults=[]),body=body,decorator_list=[]),ast.FunctionDef(name="finish",args=ast.arguments(posonlyargs=[],args=[ast.arg(arg="protection"),ast.arg(arg="state"),ast.arg(arg="issues")],kwonlyargs=[],kw_defaults=[],defaults=[]),body=[cleanup],decorator_list=[])],type_ignores=[]));env={};exec(compile(module,str(path),"exec"),env);return env
class Native:
 def __init__(self,mode):self.mode=mode;self.calls=0;self.effect=False
 def call(self,name,thread):
  assert name=="ResumeThread";self.calls+=1
  if self.mode=="throw_before":raise RuntimeError("PRE_DISPATCH")
  if self.mode=="throw_after":self.effect=True;raise RuntimeError("RETURN_LOST")
  if self.mode=="zero":self.effect=True;return 0,0
  if self.mode=="one":self.effect=True;return 1,0
  if self.mode=="two":return 2,0
  raise AssertionError(self.mode)
def need(value,code):
 if not value:raise RuntimeError(code)
def exercise(env,mode):
 state={"thread":123};native=Native(mode);ledger=types.SimpleNamespace(pending_remote=4);protection=types.SimpleNamespace(ledger=ledger);issues=[];error=None
 if mode!="never":
  try:env["apply"](native,state,need)
  except BaseException as e:error=str(e)
 env["finish"](protection,state,issues)
 return {"mode":mode,"calls":native.calls,"synthetic_effect":native.effect,"resumed":bool(state.get("resumed")),"started":bool(state.get("resume_invocation_started")),"returned":bool(state.get("resume_returned")),"previous":state.get("resume_previous_count"),"pending_remote":ledger.pending_remote,"issues":issues,"error":error}
rows={k:[exercise(selected(p),m) for m in ("never","throw_before","throw_after","zero","one","two")] for k,p in paths.items()}
a,b=rows['old'],rows['new'];assert [x['pending_remote'] for x in a]==[0,0,0,0,4,0];assert [x['pending_remote'] for x in b]==[0,4,4,4,4,4];assert all(x['issues'] and x['issues'][0]['state']=='UNKNOWN' for x in (b[1],b[2],b[3],b[5]));assert not b[0]['issues'] and not b[4]['issues'] and b[4]['resumed'];assert all(x['calls']<=1 for group in rows.values() for x in group)
print(json.dumps({'state':'PASS_ACTUAL_AST_MEMORY_PROJECTIONS','rows':rows,'actual_win32_calls':0,'target_module_imported':False,'formal_starts':0},separators=(',',':')))
