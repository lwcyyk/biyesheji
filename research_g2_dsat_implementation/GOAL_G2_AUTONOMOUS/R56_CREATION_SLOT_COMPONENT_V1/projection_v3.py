from pathlib import Path
import ast,ctypes,json,threading,types
p=Path(r"D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\R56_CREATION_SLOT_CANDIDATE_V3\root_provider.py");m=ast.parse(p.read_bytes());names={'need','create_guarded_child','creation_slot_receipt'};nodes=[x for x in m.body if isinstance(x,ast.FunctionDef) and x.name in names];assert len(nodes)==3;env={"ctypes":ctypes};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'),env)
class PI(ctypes.Structure):_fields_=[('process',ctypes.c_void_p),('thread',ctypes.c_void_p),('pid',ctypes.c_uint32),('tid',ctypes.c_uint32)]
class Ledger:
 def __init__(self,mode):self._lock=threading.RLock();self.mode=mode
 def admit_native(self,n):
  assert n==2
  if self.mode=='quota':raise RuntimeError('ROOT_JOINT_NATIVE_SLOTS')
class Native:
 def __init__(self,mode,pi):self.mode=mode;self.pi=pi;self.calls=0;self.owns=0;self.ownership_unknown=False;self.handles=[]
 def call(self,name,*args):
  assert name=='CreateProcessW';self.calls+=1;self.pi.process=111;self.pi.thread=222;self.pi.pid=333;self.pi.tid=444
  if self.mode=='lost':raise RuntimeError('INJECTED_RETURN_LOST')
  if self.mode=='false':return 0,5
  return 1,0
 def own(self,h):
  self.owns+=1
  if (self.mode=='own_first' and self.owns==1) or (self.mode=='own_second' and self.owns==2):raise RuntimeError('INJECTED_OWN_FAILURE')
  self.handles.append(h);return h
def case(role,mode):
 pi=PI();n=Native(mode,pi);protect=types.SimpleNamespace(ledger=Ledger(mode));state={};error=None
 try:env['create_guarded_child'](n,protect,state,pi,(),role)
 except BaseException as e:error=type(e).__name__+':'+str(e)
 receipt=env['creation_slot_receipt'](n);same_slot=n.creation_slot['process'] is pi;retry=None
 try:env['create_guarded_child'](n,protect,state,pi,(),role)
 except BaseException as e:retry=str(e)
 return {'role':role,'mode':mode,'calls':n.calls,'owns':n.owns,'unknown':n.ownership_unknown,'state':state,'slot':receipt,'same_live_slot_object':same_slot,'retry_error':retry,'error':error}
rows=[case(role,mode) for role in ('H','L','W') for mode in ('quota','lost','false','own_first','own_second','good')]
for role in ('H','L','W'):
 q,l,f,a,b,g=[x for x in rows if x['role']==role]
 assert q['calls']==0 and not q['unknown'] and q['slot']['phase']=='NOT_ISSUED' and q['slot']['raw_success_slots']=='UNTRUSTED_NOT_INTERPRETED'
 assert l['calls']==1 and l['unknown'] and l['slot']['phase']=='DISPATCHING' and l['slot']['raw_success_slots']=='UNTRUSTED_NOT_INTERPRETED'
 assert f['calls']==1 and f['unknown'] and f['slot']['phase']=='RETURNED_FALSE' and f['slot']['raw_success_slots']=='UNTRUSTED_NOT_INTERPRETED'
 assert a['unknown'] and not a['slot']['process_registered'] and a['slot']['raw_success_slots']['process']==111
 assert b['unknown'] and b['slot']['process_registered'] and not b['slot']['thread_registered'] and b['slot']['raw_success_slots']['thread']==222
 assert not g['unknown'] and g['slot']['phase']=='OWNED' and g['slot']['process_registered'] and g['slot']['thread_registered'] and g['slot']['raw_success_slots']['independent_identity_bound'] is False
 assert all(x['same_live_slot_object'] and x['retry_error']=='R56_CHILD_CREATE_RETRY_REFUSED' for x in (q,l,f,a,b,g))
 assert all(x['slot']['raw_slot_snapshot_status']=='PROCESS_LOCAL_UNTRUSTED_BYTES' and len(x['slot']['raw_slot_snapshot_hex'])==48 for x in (q,l,f,a,b,g))
bad=types.SimpleNamespace(creation_slot={'role':'H','phase':'RETURNED_SUCCESS','returned':True,'winerror':0,'process':object(),'process_registered':False,'thread_registered':False})
unknown=env['creation_slot_receipt'](bad);assert unknown['raw_slot_snapshot_hex'] is None and unknown['raw_slot_snapshot_status']=='UNKNOWN' and unknown['raw_success_slots']=='UNKNOWN_UNAVAILABLE'
print(json.dumps({'state':'PASS_CREATION_SLOT_RAW_FALLBACK_PROJECTIONS','rows':rows,'invalid_slot':unknown,'real_createprocess_calls':0,'formal_starts':0},separators=(',',':')))
