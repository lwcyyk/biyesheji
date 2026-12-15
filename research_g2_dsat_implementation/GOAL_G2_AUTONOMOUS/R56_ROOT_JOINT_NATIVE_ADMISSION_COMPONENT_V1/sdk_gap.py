from pathlib import Path
import ast,ctypes,json,os,threading,types
from ctypes import wintypes as w
root=Path(r"D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\R56_ROOT_JOINT_NATIVE_ADMISSION_CANDIDATE_V1\root_provider.py");sdk=Path(r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py");h=Path(r"D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\R56_ROOT_QUALIFICATION_V1_SOURCE\trusted_h.py")
a=ast.parse(root.read_bytes());b=ast.parse(sdk.read_bytes());c=ast.parse(h.read_bytes());need=next(x for x in a.body if isinstance(x,ast.FunctionDef) and x.name=='need');bridge=next(x for x in a.body if isinstance(x,ast.ClassDef) and x.name=='Bridge');unk=next(x for x in b.body if isinstance(x,ast.ClassDef) and x.name=='HostUnknown');owned=next(x for x in b.body if isinstance(x,ast.ClassDef) and x.name=='OwnedHandle');ae=next(x for x in c.body if isinstance(x,ast.ClassDef) and x.name=='AdmissionError');req=next(x for x in c.body if isinstance(x,ast.FunctionDef) and x.name=='require');nc=next(x for x in c.body if isinstance(x,ast.ClassDef) and x.name=='Native');own=next(x for x in nc.body if isinstance(x,ast.FunctionDef) and x.name=='own');native=ast.ClassDef(name='Native',bases=[],keywords=[],body=[own],decorator_list=[]);future=ast.ImportFrom(module='__future__',names=[ast.alias(name='annotations')],level=0);env={'ctypes':ctypes,'threading':threading,'INVALID_HANDLE':ctypes.c_void_p(-1).value};exec(compile(ast.fix_missing_locations(ast.Module(body=[future,ae,req,need,unk,bridge,owned,native],type_ignores=[])),str(root),'exec'),env)
k=ctypes.WinDLL('kernel32',use_last_error=True);k.CreateEventW.argtypes=[ctypes.c_void_p,w.BOOL,w.BOOL,w.LPCWSTR];k.CreateEventW.restype=w.HANDLE;k.CreateFileW.argtypes=[w.LPCWSTR,w.DWORD,w.DWORD,ctypes.c_void_p,w.DWORD,w.DWORD,w.HANDLE];k.CreateFileW.restype=w.HANDLE;k.CloseHandle.argtypes=[w.HANDLE];k.CloseHandle.restype=w.BOOL
p=Path(__file__).resolve().parent/'sdk_gap_fixture.raw'
with p.open('xb') as f:f.flush();os.fsync(f.fileno())
native=object.__new__(env['Native']);native.handles=set();native.close_attempted=set();native.stream_eof={};native.stream_requests={};native.budget=types.SimpleNamespace(limits={'handles':10});bridge=env['Bridge'](None,{},native,{'handles':10});api=types.SimpleNamespace(budget=bridge);handles=[]
def event():
 x=k.CreateEventW(None,False,False,None)
 if not x:raise ctypes.WinError(ctypes.get_last_error())
 handles.append(int(x));return int(x)
try:
 for _ in range(4):event();bridge.hold()
 bridge.pending_remote=4
 for _ in range(2):native.own(event())
 before=bridge.live_handles+bridge.pending_remote+len(native.handles);x=k.CreateFileW(str(p),0x80020080,1,None,3,0x00200000,None)
 if x==ctypes.c_void_p(-1).value:raise ctypes.WinError(ctypes.get_last_error())
 handles.append(int(x));error=None
 try:env['OwnedHandle'](api,x,'synthetic-sdk-file')
 except BaseException as e:error={'type':type(e).__name__,'message':str(e)}
 after=bridge.live_handles+bridge.pending_remote+len(native.handles);retained=len(bridge.retained)
 assert before==10 and after==11 and retained==1 and error=={'type':'HostUnknown','message':'CC02_NEW_HANDLE_OVER_LIMIT'}
finally:
 closes=[bool(k.CloseHandle(x)) for x in reversed(handles)];assert all(closes)
print(json.dumps({'state':'PASS_SDK_POST_CREATE_GAP','before':before,'after':after,'real_createfile_calls':1,'retained':retained,'error':error,'actual_handles_close_returned':len(closes),'pending_remote_synthetic':4,'formal_starts':0},separators=(',',':')))
