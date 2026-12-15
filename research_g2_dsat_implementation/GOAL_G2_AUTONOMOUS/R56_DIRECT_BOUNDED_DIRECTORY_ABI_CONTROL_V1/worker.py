import ctypes,hashlib,json,os,pathlib,sys,types
from ctypes import wintypes
if sys.stdin.buffer.read(1)!=b"G":raise RuntimeError("HANDSHAKE")
HERE=pathlib.Path(__file__).resolve().parent;GOAL=HERE.parent;CAND=GOAL/"R56_DIRECT_BOUNDED_DIRECTORY_CANDIDATE_V1";ROOT=pathlib.Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V18");sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha((CAND/"build/g2_platform_abi.cp312-win_amd64.pyd").read_bytes())=="9744d6fcf68615031ba7726ca5b81168d5d510bf9fefa6df2ba6e7d395c889d9" and sha((CAND/"file_facade.py.txt").read_bytes())=="02f3f3a8fc69b9200f6296cae23af8fb888b5be84d8ede6b126e5ed3c5b9f5b5"
sys.path[:0]=[str(CAND/"build"),str(ROOT)];import g2_platform_abi as abi
mod=types.ModuleType("_bounded_directory_facade");mod.__file__=str(CAND/"file_facade.py.txt");exec(compile((CAND/"file_facade.py.txt").read_bytes(),mod.__file__,"exec"),mod.__dict__)
class Budget:
 def __init__(self):self.events=[]
 def charge(self,operation,**kw):self.events.append({"operation":operation,**kw})
k=ctypes.WinDLL("kernel32",use_last_error=True);k.CreateFileW.argtypes=[wintypes.LPCWSTR,wintypes.DWORD,wintypes.DWORD,ctypes.c_void_p,wintypes.DWORD,wintypes.DWORD,wintypes.HANDLE];k.CreateFileW.restype=wintypes.HANDLE;k.CloseHandle.argtypes=[wintypes.HANDLE];k.CloseHandle.restype=wintypes.BOOL
names=["STATE_WITNESS.json","TEST_MANIFEST.json","SOURCE_LOCK.json","EARLY_FAILURE.json","RESOURCE_LEDGER.json","stdout.log","stderr.log","RESULTS.json"];cases=[("empty",[]),("four",names[:4]),("five",names[3:]),("seven",names[:3]+names[4:]),("eight",names),("extra",names+["unexpected.extra"]),("unicode",["样本😀.raw","normal.txt"])];results=[]
for label,values in cases:
 path=HERE/label;path.mkdir(exist_ok=False)
 for name in values:
  with (path/name).open("xb"):pass
 h=k.CreateFileW(str(path),0x120081,3,None,3,0x02200000,None);assert h and h!=ctypes.c_void_p(-1).value
 try:
  budget=Budget();fac=mod.FileFacade(abi,budget);before=fac.identity(h,path,directory=True);entries=fac.enumerate_directory(h,max_calls=4);after=fac.identity(h,path,directory=True)
  with os.scandir(path) as it:reference={x.name for x in it}
  assert before==after and set(entries)==reference==set(values) and not fac.pending
  batch=[x for x in budget.events if x["operation"]=="directory_enum_batch"];assert batch and all(x["read"]==1024 for x in batch) and len(batch)<=4
  if label=="extra":assert set(entries)!=set(names)
  frame=abi.Frame()
  try:abi.invoke(frame,25,(h,11,bytearray(512),512));raise AssertionError("small buffer accepted")
  except ValueError as ex:assert "bounded directory buffer" in str(ex)
  results.append({"case":label,"entries":len(entries),"enum_calls":len(batch),"enum_requested":sum(x["read"] for x in batch),"all_named_requested":sum(x.get("read",0) for x in budget.events),"same_handle_identity":before==after,"same_as_scandir":True,"extra_rejected":set(entries)!=set(names) if label=="extra" else None,"small_buffer_rejected":True,"pending":len(fac.pending)})
 finally:assert k.CloseHandle(h)
class MockFrame:
 def __init__(self):self.saved={"stage":2,"raw_return":1,"last_error":0};self.acked=False
 def snapshot(self):return self.saved
 def ack(self):self.acked=True
class MockBackend:
 Frame=MockFrame
 def __init__(self,mode):self.mode=mode;self.calls=0
 def invoke(self,frame,opcode,args):
  assert opcode==25;self.calls+=1;raw=args[2];name=("entry"+str(self.calls)).encode("utf-16-le");raw[60:64]=(3 if self.mode=="odd" else len(name)).to_bytes(4,"little");raw[104:104+len(name)]=name
  if self.mode=="bad_offset":raw[0:4]=(1).to_bytes(4,"little")
controls={}
for mode,reason in (("no_eof","DIRECTORY_ENUM_INCOMPLETE"),("odd","DIRECTORY_ENUM_NAME_BOUNDS"),("bad_offset","DIRECTORY_ENUM_OFFSET")):
 budget=Budget();backend=MockBackend(mode);fac=mod.FileFacade(backend,budget)
 try:fac.enumerate_directory(1,max_calls=4);raise AssertionError("bad enumeration accepted")
 except mod.DirectFileError as ex:assert ex.reason==reason
 before=len(fac.pending)
 for row in list(fac.pending):assert row["state"]=="RETURNED";fac._finish(row)
 controls[mode]={"reason":reason,"calls":backend.calls,"read_requests":sum(e.get("read",0) for e in budget.events),"pending_before_cleanup":before,"pending_after_cleanup":len(fac.pending)}
assert controls["no_eof"]["calls"]==4 and controls["no_eof"]["read_requests"]==4096
result={"schema":"r56-direct-bounded-directory-abi-control/1","state":"PASS_SCOPED_NEW_ABI","cases":results,"mock_failure_controls":controls,"files_created":sum(len(v) for _,v in cases),"directory_handles_closed":len(cases),"prior_six_long_unknown_retried":False,"formal_native_starts":0,"limitations":"ordinary synthetic dirs, reference scandir sequential, no ROOT workload, issuer, protected ancestry, concurrent mutation or full R1-R8 proof"}
with (HERE/"actual.json").open("x",encoding="utf-8",newline="\n") as h:json.dump(result,h,ensure_ascii=True,indent=2);h.write("\n")
print(json.dumps({"state":result["state"],"cases":len(results),"mock_controls":len(controls)}),flush=True)
