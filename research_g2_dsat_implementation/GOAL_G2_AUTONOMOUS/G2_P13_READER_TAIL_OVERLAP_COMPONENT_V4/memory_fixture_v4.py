"""Current source's exact Writer/main/tail in a named memory fault state.

No original admit/controller/native interface runs. The uncaught exception
is intentionally left to the fixed interpreter's original terminal renderer.
"""
from pathlib import Path
from _sha2 import sha256
import ast
import json
import sys
import types
import threading

BASE=Path(r'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS')
SOURCE=Path('D:\\G2-CC02-FormalHostCode-V1\\g2_native_job_zip_control_v13.py')
raw=SOURCE.read_bytes();assert sha256(raw).hexdigest()=='bf3c8a8e4526ac73984fec5f70c7889f800e8bbddd24adacfc19b7fa4b449958'
calc=BASE/'G2_NATIVE_COUNTER_PROFILE_ENCODER_V1.py.txt'
ct=ast.parse(calc.read_bytes());cut=next(i for i,n in enumerate(ct.body)if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='result'for t in n.targets))
state={}
exec(compile(ast.Module(body=ct.body[:cut],type_ignores=[]),str(calc),'exec'),state)
tree=ast.parse(raw)
def node(name):return next(n for n in tree.body if getattr(n,'name',None)==name)
controller=node('controller');tail_start=next(i for i,n in enumerate(controller.body)if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='local_ok'for t in n.targets))
tail=ast.FunctionDef(name='memory_tail',args=ast.arguments(posonlyargs=[],args=[],kwonlyargs=[],kw_defaults=[],defaults=[]),body=controller.body[tail_start:],decorator_list=[])
ast.fix_missing_locations(tail)
operations=[];files={}
case=json.loads(sys.argv[1]);failure={'name':case['name'],'op':case['op']}
case_id=case['case_id']
primary_issued=False
class MemoryFile:
 def __init__(self,name,data=b''):self.name=name;self.data=bytearray(data);self.closed=False
 def write(self,data):assert not self.closed;self.data.extend(data);return len(data)
 def flush(self):assert not self.closed
 def close(self):self.closed=True
 def fileno(self):return list(files).index(self.name)+100
class Meter:
 def __init__(self):self.used=dict(state['counter']);self.used['payload']=0
 def take(self,name,n=1):self.used[name]=self.used.get(name,0)+n
meter=Meter()
def io(operation,action,*args,**kwargs):
 global primary_issued
 owner=getattr(action,'__self__',None);name=getattr(owner,'name',None)
 if operation=='write.fsync':name=list(files)[args[0]-100]
 operations.append({'op':operation,'name':name,'requested':len(args[0])if operation=='write'else 0})
 primary=(name==failure['name']and operation==failure['op'])
 if primary:primary_issued=True
 if primary or (primary_issued and operation=='write.close' and name in case.get('close_failures',[])):
  if case.get('short') and operation=='write':
   owner.write(args[0][:1]);return 1
  raise OSError(5,'FIXED_FIRST_TAIL_'+case_id)
 if operation=='write.fsync':return None
 return action(*args,**kwargs)
namespace={'json':json,'threading':threading,'need':state['need'],'io':io,'os':types.SimpleNamespace(fsync=lambda fd:None),
 'SCENARIO':'R58-NQ-ONE-BARRIER-ANCESTOR-TERMINATE','WRITE':None,'ROLE_BUS':None}
exec(compile(ast.Module(body=[node('Refusal'),node('need'),node('canonical'),node('Evidence'),node('main'),node('runtime'),node('_source_view_file_open'),node('_source_view_lines'),node('_source_view_prepare'),tail],type_ignores=[]),str(SOURCE),'exec'),namespace)
namespace.update(SELF=str(SOURCE),PYTHON=r'D:\G2-CC02-FormalHostCode-V1\G2_PY312_MINZIP_V1\python.exe')
namespace['runtime']()
origin=json.loads((BASE/'G2_NATIVE_INPUT_DRAFT_V13/runtime_certificate.json').read_bytes())
archive=Path(origin['code_archive']['path']);packed=archive.read_bytes()
assert len(packed)==410527 and sha256(packed).hexdigest()==origin['code_archive']['sha256']
namespace['INPUT']['_source_raw'].update({str(SOURCE):raw,str(archive):packed})
namespace['_source_view_prepare'](origin)
assert namespace['INPUT']['_source_view_state']=='READY'
view_observation={k:namespace['INPUT'][k] for k in ('_source_view_state','_source_view_bytes','_source_view_line_count')}
writer=namespace['Evidence'].__new__(namespace['Evidence'])
policy=dict(state['policy'],supervision=state['ownership']['external_supervision'])
candidate=json.loads((BASE/'G2_TIGHT_NATIVE_JOINT_RESOURCE_CANDIDATE_V8.json').read_bytes())
policy['resources'][6]['approved_limit']={'artifact_caps':candidate['artifact_caps'] if case_id=='CANDIDATE_R7' else {n:2097152 for n in state['names']},'failure_reserve_bytes':1024,'frame_bytes':65536}
policy['resources'][2]={'approved_limit':{'queue_items':64}}
writer.policy=policy;writer.meter=meter;writer.context=state['context'];writer.caps=policy['resources'][6]['approved_limit']['artifact_caps'];writer.claims=set();writer.lock=threading.RLock()
writer.records={'SOURCE_AND_PLATFORM_LOCK.json':{'requested':state['artifacts']['SOURCE_AND_PLATFORM_LOCK.json'],'returned':state['artifacts']['SOURCE_AND_PLATFORM_LOCK.json'],'protocol':'CONFIRMED'}}
initial_witness=b'N'* (state['native_witness']+sum(map(len,state['received_events'])))
for name in state['names']:files[name]=MemoryFile(name,initial_witness if name=='NATIVE_CALL_WITNESS.jsonl'else b'L'*state['artifacts']['SOURCE_AND_PLATFORM_LOCK.json'] if name=='SOURCE_AND_PLATFORM_LOCK.json'else b'')
files['SOURCE_AND_PLATFORM_LOCK.json'].closed=True
writer.streams={name:{'stream':f,'close_attempted':name=='SOURCE_AND_PLATFORM_LOCK.json'}for name,f in files.items()}
writer.witness=files['NATIVE_CALL_WITNESS.jsonl'];writer.prefix={'confirmed':len(initial_witness),'unknown':0}
native=types.SimpleNamespace(fatal=[],deadline_stop=False,log=state['native_log'],io_results=state['io_records'],stop_requests=state['ownership']['termination_requests'],owned={},pending={},quarantined=set())
bus=types.SimpleNamespace(raw_out=bytearray(state['raw_stdout']),raw_err=bytearray(),emergency=[],native=native)

# Exact original Bus/diagnostic/Native.bytes_read; no Win32 interface executes.
import queue,traceback
ns=dict(json=json,threading=threading,queue=queue,traceback=traceback,time=types.SimpleNamespace(monotonic=lambda:0.0))
N=next(x for x in tree.body if isinstance(x,ast.ClassDef)and x.name=='Native')
br=next(x for x in N.body if isinstance(x,ast.FunctionDef)and x.name=='bytes_read')
exec(compile(ast.Module(body=[node('Refusal'),node('need'),node('canonical'),node('diagnostic'),node('Bus'),br],type_ignores=[]),str(SOURCE),'exec'),ns)
class Buffer:
 def __init__(self,n):self.data=bytearray(n)
 @property
 def raw(self):return bytes(self.data)
ns['ctypes']=types.SimpleNamespace(create_string_buffer=Buffer,c_uint32=lambda:types.SimpleNamespace(value=0),byref=lambda x:x)
capture=json.loads((BASE/'G2_TIGHT_ROLE_PIPE_COMPLETION_ACTUAL_V1.json').read_bytes())
H=next(x for x in capture['rows']if x['role']=='H_s')['original_received_stderr']
hdata=Path(H['path']).read_bytes();assert len(hdata)==20480 and sha256(hdata).hexdigest()==H['sha256']
streams={11:state['raw_stdout'],12:hdata};offsets={11:0,12:0};requests=[];returns=[];lock=threading.RLock()
meter.used['native']=82;meter.used['read_bytes']=0
native.io_results=[dict(x)for x in state['io_records']if x['operation']=='WriteFile']
native.reader_threads=[];native.meter=meter
def call(name,*a,**k):
 assert name=='ReadFile'
 with lock:
  assert meter.used['native']+96<200
  meter.take('native');handle,buf,count,got,_=a
  start=offsets[handle];value=streams[handle][start:start+count];offsets[handle]+=len(value)
  requests.append(dict(handle=handle,requested=count));returns.append(len(value))
  buf.data[:len(value)]=value;got.value=len(value)
  k['observe'](1 if value else 0,0 if value else 109)
  return (1 if value else 0,0 if value else 109)
native.call=call;native.bytes_read=types.MethodType(ns['bytes_read'],native)
reader_policy=dict(policy);reader_policy['resources']=list(policy['resources'])
reader_policy['resources'][6]={'approved_limit':{'artifact_caps':candidate['artifact_caps'],'frame_bytes':65536}}
bus=ns['Bus'](native,reader_policy,state['identities']['P'],'f'*64)
bus.reader('H_s',11);bus.reader('H_s.err',12,False)
for t,_ in bus.readers:
 while t.is_alive():t.join(1)
reader_snapshot=dict(callback_calls=len(requests),requested=sum(x['requested']for x in requests),returns=returns,
 callback_native_counter=meter.used['native'],raw_out_bytes=len(bus.raw_out),raw_err_bytes=len(bus.raw_err),
 emergency=bus.emergency,IO_records=native.io_results,original_received_source=H,
 preserved_all_received_stderr=(bytes(bus.raw_err)+bytes.fromhex(bus.emergency[0]['full_refused_chunk_hex'])==hdata))
assert len(requests)==14 and meter.used['native']==96 and len(bus.raw_out)==74021 and len(bus.raw_err)==16384
assert len(bus.emergency)==2 and reader_snapshot['preserved_all_received_stderr']
# Subsequent cleanup/log metadata use the existing200-entry typed upper state.
# This does not assert that its API distribution is a real Windows schedule.
meter.used['native']=200

namespace.update(policy=policy,meter=meter,writer=writer,native=native,bus=bus,observed=True,failure=None,children=state['children'],exit_record=dict(state['exit_record'],CLEANUP_CONFIRMED=not bool(bus.emergency)),me=state['identities']['P'],jobs={'R':state['U64'],'O_query':state['U64'],'I_query':state['U64']},memberships=state['memberships'],reports=state['reports'])
def runtime():namespace.update(WRITE=writer,ROLE_BUS=bus)
namespace['runtime']=runtime
namespace['entered_main']=lambda argv:namespace['memory_tail']()
summary=BASE/'G2_P13_READER_TAIL_OVERLAP_COMPONENT_V4'/('state_'+case_id+'.json')
try:
 result=namespace['main']()
except BaseException as error:
 record={'schema':'g2-current-late-Receipt-memory-state/1','state':'EXPECTED_UNCAUGHT_GROUP_FOR_FIXED_C_RENDERER',
  'source_sha256':sha256(raw).hexdigest(),'scope':'exact extracted Writer/main/controller tail; typed synthetic prefix and named primary tail fault plus actual subsequent close faults',
  'file_sizes':{name:len(f.data)for name,f in files.items()},'protocols':writer.records,'closed':{name:f.closed for name,f in files.items()},
  'memory_operations':operations,'fixture_cleanup_confirmed':namespace['exit_record']['CLEANUP_CONFIRMED'],'receipt_snapshot':json.loads(files['PROBE_RECEIPT.json'].data) if files['PROBE_RECEIPT.json'].data else None,'case':case,'reader_snapshot':reader_snapshot,'source_view':view_observation,'candidate_caps_applied_in_memory':case_id=='CANDIDATE_R7','direct_group_members':len(error.exceptions)if isinstance(error,BaseExceptionGroup)else 1,
  'prefix_shape_not_whole_reachability_proof':True,'formal_Native_runs':0,'jobs':0,'extracted_main_calls':1,'original_full_main_calls':0,'original_full_controller_calls':0,'Native_ctor_calls':0,'conditional_profile_only':True}
 with summary.open('xb')as f:f.write(json.dumps(record,ensure_ascii=False,indent=2).encode()+b'\n')
 raise
record={'schema':'g2-current-normal-tail-memory-state/1','case':case,'result':result,'reader_snapshot':reader_snapshot,'source_view':view_observation,'file_sizes':{name:len(f.data)for name,f in files.items()},'memory_operations':operations,'fixture_cleanup_confirmed':namespace['exit_record']['CLEANUP_CONFIRMED'],'receipt_snapshot':json.loads(files['PROBE_RECEIPT.json'].data) if files['PROBE_RECEIPT.json'].data else None,'formal_Native_runs':0}
with summary.open('xb')as f:f.write(json.dumps(record,indent=2).encode()+b'\n')

raise SystemExit(result)
