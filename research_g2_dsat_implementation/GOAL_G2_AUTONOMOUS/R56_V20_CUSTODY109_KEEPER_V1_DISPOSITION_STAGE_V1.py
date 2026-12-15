"""Preserve the failed control, settle its known terminals, then release custody."""
import ast,ctypes,hashlib,json
from ctypes import wintypes as w
from pathlib import Path

ROOT=Path(__file__).resolve().parent
OLD=ROOT/"R56_V20_CUSTODY109_KEEPER_TERMINATION_V1"
NEW=ROOT/"R56_V20_CUSTODY109_KEEPER_V1_DISPOSITION_V1"
assert not NEW.exists()
raw=(OLD/"custody.unknown.json").read_bytes();unknown=json.loads(raw)
assert unknown["guard_state"]["issues"]==[{"type":"KeyError","message":"'image'"}]
k=ctypes.WinDLL("kernel32",use_last_error=True)
k.OpenProcess.argtypes=[w.DWORD,w.BOOL,w.DWORD];k.OpenProcess.restype=w.HANDLE
k.GetProcessTimes.argtypes=[w.HANDLE]+[ctypes.POINTER(w.FILETIME)]*4;k.GetProcessTimes.restype=w.BOOL
k.QueryFullProcessImageNameW.argtypes=[w.HANDLE,w.DWORD,w.LPWSTR,ctypes.POINTER(w.DWORD)];k.QueryFullProcessImageNameW.restype=w.BOOL
k.CloseHandle.argtypes=[w.HANDLE];k.CloseHandle.restype=w.BOOL
anchor=k.OpenProcess(0x1000,False,60412);assert anchor
times=[w.FILETIME() for _ in range(4)]
assert k.GetProcessTimes(anchor,*map(ctypes.byref,times))
born=str((times[0].dwHighDateTime<<32)|times[0].dwLowDateTime)
assert times[1].dwHighDateTime==times[1].dwLowDateTime==0
image=ctypes.create_unicode_buffer(512);width=w.DWORD(512)
assert k.QueryFullProcessImageNameW(anchor,0,image,ctypes.byref(width))
assert image.value.casefold()==r"C:\Program Files\Python314\python.exe".casefold()
assert k.CloseHandle(anchor)
plan={"pid":60412,"created":born,"image":image.value,"unknown_sha256":hashlib.sha256(raw).hexdigest()}
original=(OLD/"supervisor.py").read_text();tree=ast.parse(original)
definitions="\n\n".join(ast.get_source_segment(original,n) for n in tree.body
 if isinstance(n,ast.ClassDef) and n.name.startswith('File') or isinstance(n,ast.FunctionDef)
 and n.name in ('save_raw','custody_retain','custody_charge','custody_metadata','snapshot'))
declarations=original[original.index('k = ctypes.WinDLL'):original.index('class FileIdInfo')]
probe='''import ctypes,hashlib,json,os,time
from pathlib import Path
from ctypes import wintypes
from types import SimpleNamespace
HERE=Path(__file__).resolve().parent
PLAN=json.loads((HERE/"plan.json").read_bytes())
OLD=HERE.parent/"R56_V20_CUSTODY109_KEEPER_TERMINATION_V1"
raw=(OLD/"custody.unknown.json").read_bytes()
assert hashlib.sha256(raw).hexdigest()==PLAN["unknown_sha256"]
unknown=json.loads(raw)
''' + declarations + definitions + r'''
k.OpenProcess.argtypes=[wintypes.DWORD,wintypes.BOOL,wintypes.DWORD];k.OpenProcess.restype=wintypes.HANDLE
k.WaitForSingleObject.argtypes=[wintypes.HANDLE,wintypes.DWORD];k.WaitForSingleObject.restype=wintypes.DWORD
k.GetExitCodeProcess.argtypes=[wintypes.HANDLE,ctypes.POINTER(wintypes.DWORD)];k.GetExitCodeProcess.restype=wintypes.BOOL
k.TerminateProcess.argtypes=[wintypes.HANDLE,wintypes.UINT];k.TerminateProcess.restype=wintypes.BOOL
custody={"native_calls":0,"read_requests":0,"live_handles":0,"peak_handles":0,"copies":[],"first":[],"final":[],"closes":[]}
result={"schema":"r56-custody109-failed-control-disposition/1","state":"UNKNOWN","historical_control":"UNKNOWN",
        "historical_raw_streams":"UNKNOWN_UNSEALED_IN_OLD_RETAINER","formal_native_starts":0,"body_writes":0}
with (HERE/"slot").open('xb') as f:f.write(b'ONE_KNOWN_RETAINER_DISPOSITION_NO_RETRY\n');f.flush();os.fsync(f.fileno())
parent=k.OpenProcess(0x1000|0x40|0x100000|1,False,PLAN["pid"])
if not parent:custody_retain("RETAINER_OPEN")
wrapped=SimpleNamespace(_handle=parent,pid=PLAN["pid"])
initial=snapshot(wrapped)
if initial.get("created")!=PLAN["created"] or initial.get("exited")!="0" or initial.get("image","").casefold()!=PLAN["image"].casefold():custody_retain("RETAINER_IDENTITY")
result["retainer_initial"]=initial
for name in ("guard","leaf"):
    ref=unknown["guard_state"][name+"_initial"];copied=wintypes.HANDLE()
    if not k.DuplicateHandle(parent,int(ref["original_handle_value"]),k.GetCurrentProcess(),ctypes.byref(copied),0,False,2):custody_retain(name+"_ORIGINAL_COPY")
    if k.WaitForSingleObject(copied,0)!=0:custody_retain(name+"_NOT_TERMINAL")
    current=snapshot(SimpleNamespace(_handle=copied.value,pid=ref["pid"]))
    code=wintypes.DWORD()
    if current.get("created")!=ref["created"] or int(current.get("exited","0"))<=int(ref["created"]):custody_retain(name+"_TERMINAL_IDENTITY")
    if not k.GetExitCodeProcess(copied,ctypes.byref(code)):custody_retain(name+"_EXIT_QUERY")
    result[name+"_terminal"]={**current,"exit":code.value,"original_duplicated":True}
    if not k.CloseHandle(copied):custody_retain(name+"_COPY_CLOSE")
for item,ref in zip(unknown["custody"]["copies"],unknown["custody"]["first"]):
    copied=wintypes.HANDLE();custody_charge()
    if not k.DuplicateHandle(parent,item["handle"],k.GetCurrentProcess(),ctypes.byref(copied),0,False,2) or not copied.value:custody_retain("SOURCE_COPY")
    custody["copies"].append({"index":item["index"],"handle":copied.value});custody["live_handles"]+=1
    custody["first"].append({"index":item["index"],**custody_metadata(copied,ref)})
if custody["live_handles"]!=109:custody_retain("SOURCE_COUNT")
result["pre_disposition_record"]=save_raw('before_retainer_disposition.json',(json.dumps({"result":result,"custody":custody},indent=2)+'\n').encode())
if not k.TerminateProcess(parent,0xCC02D150):custody_retain("RETAINER_STOP")
if k.WaitForSingleObject(parent,10000)!=0:custody_retain("RETAINER_STOP_UNKNOWN")
result["retainer_terminal"]=snapshot(wrapped)
if result["retainer_terminal"].get("created")!=PLAN["created"] or int(result["retainer_terminal"].get("exited","0"))<=int(PLAN["created"]):custody_retain("RETAINER_TERMINAL")
for item,ref in zip(custody["copies"],unknown["custody"]["first"]):
    value=custody_metadata(item["handle"],ref)
    if value!={key:ref[key] for key in ("identity","bytes","links","attributes")}:custody_retain("SOURCE_FINAL")
    custody["final"].append({"index":item["index"],**value})
result["before_release_record"]=save_raw('before_source_release.json',(json.dumps({"result":result,"custody":custody},indent=2)+'\n').encode())
while custody["copies"]:
    item=custody["copies"][-1];custody_charge(cleanup=True)
    if not k.CloseHandle(item["handle"]):custody_retain("SOURCE_CLOSE")
    custody["closes"].append({"index":item["index"],"returned":True});custody["copies"].pop();custody["live_handles"]-=1
if not k.CloseHandle(parent):custody_retain("RETAINER_ANCHOR_CLOSE")
result.update(state="PASS_SCOPED_DISPOSITION_HISTORICAL_CONTROL_UNKNOWN",custody=custody,retainer_stop_calls=1,
              keeper_stop_calls=0,leaf_stop_calls=0,historical_retry=False)
save_raw('actual.json',(json.dumps(result,indent=2)+'\n').encode())
'''
launcher=(ROOT/"R56_V20_CUSTODY109_LIVE_DIAGNOSTIC_V1"/"launch.py").read_text()
# Use only the established ShellExecute declarations and process observation helpers.
prefix=launcher[:launcher.index('with (HERE / "launcher.slot").open')]
prefix=prefix[:prefix.index('def access_probe(')]
prefix=prefix.replace('STAGE = json.loads((HERE / "stage_actual.json").read_bytes())','STAGE = json.loads((HERE / "stage_actual.json").read_bytes())')
launch=prefix+r'''
with (HERE/'launcher.slot').open('xb') as f:f.write(b'ONE_DISPOSITION_HELPER\n');f.flush();os.fsync(f.fileno())
loader="import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);b=p.read_bytes();assert sha256(b).hexdigest()=="+repr(STAGE['supervisor_sha256'])+";exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})"
args=subprocess.list2cmdline(['-I','-S','-B','-X','utf8','-c',loader,str(SUPERVISOR)])
info=ShellExecuteInfo();info.cbSize=ctypes.sizeof(info);info.fMask=0x540;info.lpVerb='runas'
info.lpFile=str(PYTHON);info.lpParameters=args;info.lpDirectory=str(HERE);info.nShow=0
assert shell.ShellExecuteExW(ctypes.byref(info)) and info.hProcess
handle=info.hProcess;first=snapshot(handle)
if kernel.WaitForSingleObject(handle,20000)!=0:
    print('UNKNOWN_DISPOSITION_HELPER_RETAINED',flush=True)
    while kernel.WaitForSingleObject(handle,30000)!=0:pass
last=snapshot(handle);code=w.DWORD();assert kernel.GetExitCodeProcess(handle,ctypes.byref(code))
actual=json.loads((HERE/'actual.json').read_bytes())
result={'state':actual['state'],'first':first,'last':last,'exit':code.value,'pid':kernel.GetProcessId(handle)}
assert first['created']==last['created'] and last['exited']!='0' and code.value==0
close(handle)
with (HERE/'launcher.actual.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
print(json.dumps(result),flush=True)
'''
for body in (probe,launch):ast.parse(body)
NEW.mkdir()
for name,data in {'supervisor.py':probe.encode(),'launch.py':launch.encode(),'plan.json':(json.dumps(plan,indent=2)+'\n').encode(),
 'build_actual.json':(OLD/'build_actual.json').read_bytes(),
 'stage_actual.json':(json.dumps({'supervisor_sha256':hashlib.sha256(probe.encode()).hexdigest()})+'\n').encode()}.items():
    with (NEW/name).open('xb') as f:f.write(data)
print(json.dumps({'state':'STAGED','plan':plan}))
