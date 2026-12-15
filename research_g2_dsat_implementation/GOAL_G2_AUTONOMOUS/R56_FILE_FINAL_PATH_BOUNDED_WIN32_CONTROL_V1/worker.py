import ctypes,hashlib,json,os,pathlib,sys,types
from ctypes import wintypes
HERE=pathlib.Path(__file__).resolve().parent
ROOT=pathlib.Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V17")
CAND=HERE.parent/"R56_FILE_FINAL_PATH_BOUNDED_CANDIDATE_V1"/"file_facade.py.txt"
sha=lambda x:hashlib.sha256(x).hexdigest()
base=(ROOT/"file_facade.py").read_bytes();new=CAND.read_bytes();abi=(ROOT/"g2_platform_abi.cp312-win_amd64.pyd").read_bytes()
assert sha(base)=="fcd8dda5b930d0112ccda586e148003020c8e859a11197372d1bd00f91e3c6f1" and sha(new)=="244c0a942bfa8b3dfa8502a0b8d20c4cc37cc8c9ab81fb693f15b1954c649816" and sha(abi)=="515adde06b61c0d7001c911a96c14f5b736480b4e4ffe9172cc58f56b68909eb"
sys.path.insert(0,str(ROOT));import g2_platform_abi as native
mods=[]
for name,raw in (("_baseline",base),("_candidate",new)):
 m=types.ModuleType(name);m.__file__=name;exec(compile(raw,name,"exec"),m.__dict__);mods.append(m)
class Budget:
 def __init__(self):self.events=[]
 def charge(self,op,**kw):self.events.append({"op":op,**kw})
k=ctypes.WinDLL("kernel32",use_last_error=True);k.CreateFileW.argtypes=[wintypes.LPCWSTR,wintypes.DWORD,wintypes.DWORD,ctypes.c_void_p,wintypes.DWORD,wintypes.DWORD,wintypes.HANDLE];k.CreateFileW.restype=wintypes.HANDLE;k.CloseHandle.argtypes=[wintypes.HANDLE];k.CloseHandle.restype=wintypes.BOOL
results=[]
for leaf,kind in (("sample_ascii.raw","ascii"),("sample_样本_😀.raw","unicode"),("CaseSS.raw","casefold")):
 path=HERE/leaf
 with path.open("xb") as h:h.write(b"fixed7!");h.flush()
 handle=k.CreateFileW(str(path),0x80020080,1,None,3,0x00200000,None)
 assert handle and handle!=ctypes.c_void_p(-1).value
 try:
  cases=[("exact",path),("short_mismatch",pathlib.Path(r"D:\x")),("same_length_mismatch",path.with_name(path.name[:-1]+"x")),("long_mismatch",pathlib.Path("D:\\"+"a"*600))]
  if kind=="casefold":cases.append(("longer_casefold_equal",path.with_name("Caseß.raw")))
  for label,expected in cases:
   pair=[]
   for m in mods:
    budget=Budget();f=m.FileFacade(native,budget)
    try:value=f.identity(handle,expected);result={"ok":True,"value":value}
    except m.DirectFileError as ex:result={"ok":False,"reason":ex.reason}
    result["events"]=budget.events;result["pending_before_cleanup"]=len(f.pending)
    for row in list(f.pending):
     assert row["state"]=="RETURNED";f._finish(row)
    result["pending_after_cleanup"]=len(f.pending);pair.append(result)
   assert pair[0]["ok"]==pair[1]["ok"]
   if pair[0]["ok"]:assert pair[0]["value"]==pair[1]["value"]
   else:assert pair[0]["reason"]==pair[1]["reason"]
   candidate_paths=[x for x in pair[1]["events"] if x["op"] in ("file_final_path","file_final_path_fallback")]
   if label=="exact":assert pair[0]["ok"] and len(candidate_paths)==1 and candidate_paths[0]["read"]<1024
   if label=="short_mismatch":assert not pair[1]["ok"] and len(candidate_paths)==2 and candidate_paths[-1]["read"]==1024
   if label=="longer_casefold_equal":assert pair[0]["ok"] and len(candidate_paths)==2 and candidate_paths[-1]["read"]==1024
   results.append({"sample":kind,"case":label,"outcome":{k:v for k,v in pair[1].items() if k not in ("events","value")},"candidate_path_charges":candidate_paths,"baseline_path_charges":[x for x in pair[0]["events"] if x["op"]=="file_final_path"],"same_identity":pair[0].get("value")==pair[1].get("value")})
 finally:assert k.CloseHandle(handle)
result={"schema":"r56-bounded-final-path-win32-controls/1","state":"PASS_SCOPED_WIN32_SAME_HANDLE","cases":results,"files_created":3,"file_handles_closed":3,"candidate_source_sha256":sha(new),"baseline_source_sha256":sha(base),"actual_native_abi_sha256":sha(abi),"formal_native_starts":0,"driver_main_calls":0,"limitations":"ordinary synthetic files and isolated FileFacade only; no formal source/role/Job, R1-R8, protected ancestry or concurrent rename proof"}
with (HERE/"actual.json").open("x",encoding="utf-8",newline="\n") as h:json.dump(result,h,ensure_ascii=True,indent=2);h.write("\n")
print(json.dumps({"state":result["state"],"cases":len(results),"files":3},ensure_ascii=True),flush=True)
