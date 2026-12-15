from pathlib import Path
import ast,base64,ctypes,hashlib,json,os,sys,types
from ctypes import wintypes as w
r=Path(__file__).resolve().parent;p=Path(r"D:\毕业设计\auth-lifecycle\scripts\run_dsat_poison28_supervisor_r51_bounded_read.py");raw_source=p.read_bytes();assert hashlib.sha256(raw_source).hexdigest()=="9d075ce23d211f99c57e1aec6ee867a9692d40aa769ce086b048579c5e622942"
m=ast.parse(raw_source);names={"AdmissionError","require","canonical","OutputController"};nodes=[n for n in m.body if isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name in names];assert len(nodes)==4
env={"ctypes":ctypes,"DWORD":w.DWORD,"hashlib":hashlib,"json":json,"base64":base64,"os":os,"WORK_SECONDS":90,"HARD_SECONDS":120};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),"exec"),env)
k=ctypes.WinDLL('kernel32',use_last_error=True);k.CreatePipe.argtypes=[ctypes.POINTER(w.HANDLE),ctypes.POINTER(w.HANDLE),ctypes.c_void_p,w.DWORD];k.CreatePipe.restype=w.BOOL;k.WriteFile.argtypes=[w.HANDLE,ctypes.c_void_p,w.DWORD,ctypes.POINTER(w.DWORD),ctypes.c_void_p];k.WriteFile.restype=w.BOOL;k.PeekNamedPipe.argtypes=[w.HANDLE,ctypes.c_void_p,w.DWORD,ctypes.POINTER(w.DWORD),ctypes.POINTER(w.DWORD),ctypes.POINTER(w.DWORD)];k.PeekNamedPipe.restype=w.BOOL;k.ReadFile.argtypes=[w.HANDLE,ctypes.c_void_p,w.DWORD,ctypes.POINTER(w.DWORD),ctypes.c_void_p];k.ReadFile.restype=w.BOOL;k.CloseHandle.argtypes=[w.HANDLE];k.CloseHandle.restype=w.BOOL
class Deadline:
 def elapsed(self,cleanup=False):return 1.0
 def admit(self,seconds=115,cleanup=False):assert seconds>1
class API:
 def __init__(self):self.calls={};self.requests=[]
 def call(self,name,*args):
  assert name=="PeekNamedPipe";self.calls[name]=self.calls.get(name,0)+1;ctypes.set_last_error(0);ret=k.PeekNamedPipe(*args);return bool(ret),ctypes.get_last_error()
 def check(self,name,*args):
  assert name=="ReadFile";self.calls[name]=self.calls.get(name,0)+1;self.requests.append(int(args[2]));ctypes.set_last_error(0)
  if not k.ReadFile(*args):raise ctypes.WinError(ctypes.get_last_error())
  return True
class Meter:
 def __init__(self):self.phase="";self.persisted_serialized=0;self.uncertain_serialized=0;self.calls={};self.read_requested=0;self.read_returned=0;self.write_requested=0
 def call(self,site,op,fn,*args,requested=0,direction=None,result_bytes=None):
  self.calls[site]=self.calls.get(site,0)+1
  if direction=="read":self.read_requested+=requested
  if direction=="write":self.write_requested+=requested
  result=fn(*args)
  if direction=="read":self.read_returned+=result_bytes(result)
  return result

def case(name,data,raw_cap,record_cap,expected_read,expected_remaining,expected_error):
 handles=[];stream=None;api=API();meter=Meter();deadline=Deadline();error=None;result={};witness=r/(name+'.witness.raw')
 try:
  pipes=[]
  for _ in range(2):
   read=w.HANDLE();write=w.HANDLE()
   if not k.CreatePipe(ctypes.byref(read),ctypes.byref(write),None,4096):raise ctypes.WinError(ctypes.get_last_error())
   pipes.append((read.value,write.value));handles.extend([read.value,write.value])
  payload=ctypes.create_string_buffer(data);written=w.DWORD()
  if not k.WriteFile(pipes[0][1],payload,len(data),ctypes.byref(written),None) or written.value!=len(data):raise RuntimeError('FIXTURE_WRITE')
  policy={"_explicit_io":meter,"observer":{"max_drain_chunks":1,"pipe_chunk_bytes":65536},"evidence":{"stdout_raw_bytes":raw_cap,"stderr_raw_bytes":65536,"max_record_bytes":record_cap,"witness_bytes":1000000,"failure_reserve_bytes":100}}
  controller=env['OutputController'](api,deadline,policy);controller.handles={'stdout_read':pipes[0][0],'stderr_read':pipes[1][0]};stream=witness.open('xb',buffering=0);controller.stream=stream
  try:controller.drain(types.SimpleNamespace(resumed=False,exited=True))
  except BaseException as e:error=str(e)
  remaining=w.DWORD()
  if not k.PeekNamedPipe(pipes[0][0],None,0,None,ctypes.byref(remaining),None):raise ctypes.WinError(ctypes.get_last_error())
  stream.close();stream=None;body=witness.read_bytes();decoded=b''
  if body:
   row=json.loads(body);given=row.pop('sha256');assert hashlib.sha256(env['canonical'](row)).hexdigest()==given;decoded=base64.b64decode(row['value']['base64'],validate=True);assert row['value']['raw_bytes']==len(decoded)
  result={'case':name,'error':error,'requested':api.requests,'raw_read':controller.raw_counts['stdout'],'persisted':controller.raw_prefixes['stdout']['persisted_bytes'],'pipe_remaining':remaining.value,'decoded_hex':decoded.hex(),'witness_bytes':len(body),'witness_sha256':hashlib.sha256(body).hexdigest(),'controller_api_calls':api.calls,'controller_io_calls':meter.calls,'controller_read_requested':meter.read_requested,'controller_read_returned':meter.read_returned,'controller_write_requested':meter.write_requested,'fixture_input_written':written.value}
  assert error==expected_error and result['raw_read']==expected_read and result['persisted']==expected_read and remaining.value==expected_remaining and decoded==data[:expected_read]
 finally:
  if stream is not None:stream.close()
  closed=0
  for h in handles:
   if not k.CloseHandle(h):raise ctypes.WinError(ctypes.get_last_error())
   closed+=1
  result['fixture_pipe_handles_closed']=closed
 return result
rows=[case('raw_cap',b'ab',1,10000,1,1,None),case('no_frame_room',b'ab',10,269,0,2,'WITNESS_CAP_EXCEEDED'),case('partial_frame_room',b'abcdefg',10,274,6,1,None)]
assert all(x['fixture_pipe_handles_closed']==4 for x in rows)
print(json.dumps({'state':'PASS_REAL_PIPE_AND_WITNESS','rows':rows,'clock_model':'FIXED_STUB_NOT_REAL_DEADLINE','formal_starts':0},separators=(',',':')))
