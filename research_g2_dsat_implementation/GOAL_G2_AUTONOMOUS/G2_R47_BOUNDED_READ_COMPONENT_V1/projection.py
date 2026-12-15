from pathlib import Path
import ast,base64,ctypes,hashlib,io,json,types
ROOT=Path(r"D:\毕业设计\auth-lifecycle\scripts")
paths={"old":ROOT/"run_dsat_poison28_supervisor_r51_rebind.py","new":ROOT/"run_dsat_poison28_supervisor_r51_bounded_read.py"}
def load(path):
 tree=ast.parse(path.read_bytes());names={"AdmissionError","require","canonical","OutputController"};nodes=[n for n in tree.body if isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name in names];assert len(nodes)==4
 env={"ctypes":ctypes,"DWORD":ctypes.c_uint32,"hashlib":hashlib,"json":json,"base64":base64,"os":types.SimpleNamespace(fsync=lambda _:None),"WORK_SECONDS":90,"HARD_SECONDS":120}
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),"exec"),env);return env
class Deadline:
 def __init__(self,scenario):self.t=114.9;self.scenario=scenario
 def elapsed(self,cleanup=False):return self.t
 def admit(self,seconds=115,cleanup=False):
  if self.t>=seconds:raise RuntimeError("SUPERVISOR_DEADLINE")
class API:
 def __init__(self,deadline,data):self.deadline=deadline;self.data=data;self.read_calls=0;self.read_requested=[]
 def call(self,name,handle,buf,n,used,avail,left):
  assert name=="PeekNamedPipe"
  avail._obj.value=len(self.data) if handle==1 else 0
  if self.deadline.scenario=="peek_cross" and handle==1:self.deadline.t=115.001
  return (True,0)
 def check(self,name,handle,buffer,size,returned,overlap):
  assert name=="ReadFile";self.read_calls+=1;self.read_requested.append(size);data=self.data[:size];self.data=self.data[len(data):];ctypes.memmove(buffer,data,len(data));returned._obj.value=len(data)
  if self.deadline.scenario=="read_cross":self.deadline.t=115.001
  return True
class Stream(io.BytesIO):
 def fileno(self):return 7
class IOMeter:
 def __init__(self):self.phase="";self.persisted_serialized=0;self.uncertain_serialized=0
 def call(self,site,op,fn,*args,**kwargs):return fn(*args)
def case(env,scenario,cap,max_record,data):
 deadline=Deadline(scenario);api=API(deadline,data);io_meter=IOMeter();policy={"_explicit_io":io_meter,"observer":{"max_drain_chunks":1,"pipe_chunk_bytes":65536},"evidence":{"stdout_raw_bytes":cap,"stderr_raw_bytes":65536,"max_record_bytes":max_record,"witness_bytes":1000000,"failure_reserve_bytes":100}}
 o=env["OutputController"](api,deadline,policy);o.handles={"stdout_read":1,"stderr_read":2};o.stream=Stream();child=types.SimpleNamespace(resumed=False,exited=True)
 error=None
 try:o.drain(child)
 except BaseException as e:error=str(e)
 return {"scenario":scenario,"error":error,"read_calls":api.read_calls,"requested":api.read_requested,"raw_read":o.raw_counts["stdout"],"persisted":o.raw_prefixes["stdout"]["persisted_bytes"],"remaining_pipe":len(api.data),"pending":o.raw_prefixes["stdout"]["pending"] is not None,"witness_bytes":len(o.stream.getvalue())}
rows={}
for version,path in paths.items():
 env=load(path);rows[version]=[case(env,"steady",1,10000,b"ab"),case(env,"steady",10,269,b"ab"),case(env,"peek_cross",2,10000,b"ab"),case(env,"read_cross",2,10000,b"ab"),case(env,"steady",10,274,b"abcdefg")]
a,b=rows["old"],rows["new"]
assert a[0]["read_calls"]==1 and a[0]["raw_read"]==2 and a[0]["persisted"]==0 and a[0]["error"]=="PIPE_OUTPUT_LIMIT"
assert b[0]["requested"]==[1] and b[0]["raw_read"]==1 and b[0]["persisted"]==1 and b[0]["remaining_pipe"]==1 and b[0]["error"] is None
assert a[1]["read_calls"]==1 and a[1]["persisted"]==0 and a[1]["error"]=="WITNESS_CAP_EXCEEDED"
assert b[1]["read_calls"]==0 and b[1]["remaining_pipe"]==2 and b[1]["error"]=="WITNESS_CAP_EXCEEDED"
assert a[2]["read_calls"]==1 and a[2]["error"]=="SUPERVISOR_DEADLINE" and a[2]["pending"]
assert b[2]["read_calls"]==0 and b[2]["remaining_pipe"]==2 and b[2]["error"]=="SUPERVISOR_DEADLINE"
assert all(x[3]["read_calls"]==1 and x[3]["pending"] and x[3]["persisted"]==0 and x[3]["error"]=="SUPERVISOR_DEADLINE" for x in (a,b))
assert a[4]["read_calls"]==1 and a[4]["persisted"]==0 and a[4]["error"]=="WITNESS_CAP_EXCEEDED"
assert b[4]["requested"]==[6] and b[4]["persisted"]==6 and b[4]["remaining_pipe"]==1 and b[4]["error"] is None
print(json.dumps({"state":"PASS_MEMORY_PROJECTIONS","rows":rows,"target_module_imported":False,"actual_win32_calls":0,"formal_starts":0},separators=(",",":")))
