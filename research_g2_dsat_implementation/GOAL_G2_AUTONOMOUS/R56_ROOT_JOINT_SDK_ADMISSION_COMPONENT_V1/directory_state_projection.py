from pathlib import Path
import ast,json,types
r=Path(r"D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS");paths={'v1':r/'R56_ROOT_JOINT_SDK_ADMISSION_CANDIDATE_V1'/'root_provider.py','v2':r/'R56_ROOT_JOINT_SDK_ADMISSION_CANDIDATE_V2'/'root_provider.py'}
def load(path):
 m=ast.parse(path.read_bytes());need=next(x for x in m.body if isinstance(x,ast.FunctionDef) and x.name=='need');c=next(x for x in m.body if isinstance(x,ast.ClassDef) and x.name=='Protection');close=next(x for x in c.body if isinstance(x,ast.FunctionDef) and x.name=='close');cls=ast.ClassDef(name='Protection',bases=[],keywords=[],body=[close],decorator_list=[]);env={};exec(compile(ast.fix_missing_locations(ast.Module(body=[need,cls],type_ignores=[])),str(path),'exec'),env);return env
def case(env,state,value,status=None):
 p=object.__new__(env['Protection']);p.ledger=types.SimpleNamespace(cleanup=False,live_handles=0,retained=[],pending_remote=0);p.pins=[];p.ordinary=types.SimpleNamespace(closed=True);row={'state':state,'returned':types.SimpleNamespace(value=value)}
 if status is not None:row['status']=status
 p.pending_creations=[row];error=None
 try:p.close()
 except BaseException as e:error=str(e)
 return {'pending_state':state,'value':value,'status':status,'error':error,'accepted':error is None}
a,b=load(paths['v1']),load(paths['v2']);rows={'v1_before':case(a,'BEFORE_CALL',None),'v2_not_issued':case(b,'NOT_ISSUED',None),'v2_dispatching':case(b,'CALL_DISPATCHING',None),'v2_failed_zero':case(b,'RETURNED',None,-1),'v2_failed_nonzero':case(b,'RETURNED',123,-1),'v2_owned':case(b,'OWNED_CONFIRMED',123)}
assert not rows['v1_before']['accepted'] and rows['v2_not_issued']['accepted'] and not rows['v2_dispatching']['accepted'] and rows['v2_failed_zero']['accepted'] and not rows['v2_failed_nonzero']['accepted'] and rows['v2_owned']['accepted']
print(json.dumps({'state':'PASS_DIRECTORY_RETURN_STATE_PROJECTIONS','rows':rows,'actual_nt_calls':0,'formal_starts':0},separators=(',',':')))
