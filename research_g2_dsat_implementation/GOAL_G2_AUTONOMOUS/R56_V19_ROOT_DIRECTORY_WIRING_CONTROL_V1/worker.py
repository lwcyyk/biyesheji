import ast,ctypes,hashlib,json,os,pathlib,sys,types
from ctypes import wintypes
if sys.stdin.buffer.read(1)!=b"G":raise RuntimeError("HANDSHAKE")
HERE=pathlib.Path(__file__).resolve().parent;STAGE=HERE.parent/"R56_DIRECT_SOURCE_V19_STAGING_V1";FIX=STAGE/"fixture";OTHER=pathlib.Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V18");sha=lambda b:hashlib.sha256(b).hexdigest();record=json.loads((STAGE/"stage_actual.json").read_bytes());refs={x["name"]:x for x in record["files"]}
for name in ("root_provider.py","file_facade.py","g2_platform_abi.cp312-win_amd64.pyd"):assert sha((FIX/name).read_bytes())==refs[name]["sha256"]
sys.path[:0]=[str(FIX),str(OTHER)];import g2_platform_abi as abi
fm=types.ModuleType("_v19_facade_control");fm.__file__=str(FIX/"file_facade.py");exec(compile((FIX/"file_facade.py").read_bytes(),fm.__file__,"exec"),fm.__dict__)
tree=ast.parse((FIX/"root_provider.py").read_bytes());fn=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=="independent_artifacts");selected=[]
for n in ast.walk(fn):
 if isinstance(n,ast.For):
  for index,node in enumerate(n.body):
   if isinstance(node,ast.With) and "directory_handle" in ast.unparse(node.items[0].optional_vars):selected=[node,n.body[index+1]]
assert len(selected)==2 and "ROOT_VARIANT_FILES" in ast.unparse(selected[1])
proto=ast.parse("def probe(protection,directory,names):\n pass\n").body[0];proto.body=selected+[ast.Return(value=ast.Name(id="entries",ctx=ast.Load()))];m=ast.Module(body=[proto],type_ignores=[]);ast.fix_missing_locations(m)
def need(condition,reason):
 if not condition:raise ValueError(reason)
env={"need":need};exec(compile(m,"<extracted-v19-root-directory-statements>","exec"),env);probe=env["probe"]
k=ctypes.WinDLL("kernel32",use_last_error=True);k.CreateFileW.argtypes=[wintypes.LPCWSTR,wintypes.DWORD,wintypes.DWORD,ctypes.c_void_p,wintypes.DWORD,wintypes.DWORD,wintypes.HANDLE];k.CreateFileW.restype=wintypes.HANDLE;k.CloseHandle.argtypes=[wintypes.HANDLE];k.CloseHandle.restype=wintypes.BOOL
class Budget:
 def __init__(self):self.events=[]
 def charge(self,operation,**kw):self.events.append({"operation":operation,**kw})
class Owned:
 def __init__(self,handle,api):self.value=handle;self.api=api
 def __enter__(self):return self
 def __exit__(self,*args):
  self.api.budget.charge("close");ok=bool(k.CloseHandle(self.value));self.api.close_results.append(ok)
  if not ok:raise OSError(ctypes.get_last_error(),"CLOSE_UNKNOWN")
class API:
 def __init__(self):self.budget=Budget();self.files=fm.FileFacade(abi,self.budget);self.close_results=[]
 def open(self,path,access,*,directory=False,share=1):
  assert access==0x120081 and directory and share==3;self.budget.charge("open");h=k.CreateFileW(str(path),access,share,None,3,0x02200000,None)
  if not h or h==ctypes.c_void_p(-1).value:raise OSError(ctypes.get_last_error(),"OPEN")
  return Owned(h,self)
 def identity(self,handle,path,*,directory=False):return self.files.identity(handle.value,path,directory=directory)
names=["STATE_WITNESS.json","TEST_MANIFEST.json","SOURCE_LOCK.json","EARLY_FAILURE.json","RESOURCE_LEDGER.json","stdout.log","stderr.log","RESULTS.json"];cases=[("empty",[]),("four",names[:4]),("five",names[3:]),("seven",names[:3]+names[4:]),("eight",names),("extra",names+["unexpected.extra"]),("unicode",["样本😀.raw","normal.txt"])];results=[]
for label,values in cases:
 path=HERE/label;path.mkdir(exist_ok=False)
 for name in values:
  with (path/name).open("xb"):pass
 api=API();entries=probe(types.SimpleNamespace(api=api),path,values)
 assert set(entries)==set(values) and all(api.close_results) and len(api.close_results)==1 and not api.files.pending
 batches=[e for e in api.budget.events if e["operation"]=="directory_enum_batch"];assert 1<=len(batches)<=4
 neg=None
 if label=="extra":
  x=API()
  try:probe(types.SimpleNamespace(api=x),path,names);raise AssertionError("extra accepted")
  except ValueError as ex:assert str(ex)=="ROOT_VARIANT_FILES";neg=True
  assert x.close_results==[True] and not x.files.pending
 results.append({"case":label,"entries":len(entries),"enum_calls":len(batches),"all_named_read_requests":sum(e.get("read",0) for e in api.budget.events),"directory_handle_closed":api.close_results==[True],"extra_rejected":neg})
result={"schema":"r56-v19-root-directory-wiring-control/1","state":"PASS_SCOPED_EXTRACTED_ROOT","cases":results,"formal_native_starts":0,"formal_admission_calls":0,"old_six_long_unknown_retried":False,"limitations":"actual extracted ROOT statements with staged unprotected ABI/facade on new synthetic dirs; no full ROOT, Job, issuer, concurrent mutation or complete resource proof"}
with (HERE/"actual.json").open("x",encoding="utf-8",newline="\n") as h:json.dump(result,h,ensure_ascii=True,indent=2);h.write("\n")
print(json.dumps({"state":result["state"],"cases":len(results)}),flush=True)
