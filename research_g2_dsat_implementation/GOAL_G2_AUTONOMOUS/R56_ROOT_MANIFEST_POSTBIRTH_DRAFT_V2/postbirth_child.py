from pathlib import Path
import ast,ctypes,hashlib,json,os,sys
from ctypes import wintypes as w
p=Path(r"D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\R56_ROOT_MANIFEST_BOOTSTRAP_CANDIDATE_V1\root_provider.py");tree=ast.parse(p.read_bytes());nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('need','read_manifest_bootstrap')];env={'ctypes':ctypes,'os':os,'sys':sys};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'),env)
k=ctypes.WinDLL('kernel32',use_last_error=True);k.WaitForSingleObject.argtypes=[w.HANDLE,w.DWORD];k.WaitForSingleObject.restype=w.DWORD;k.GetCurrentProcess.argtypes=[];k.GetCurrentProcess.restype=w.HANDLE;k.GetProcessTimes.argtypes=[w.HANDLE]+[ctypes.POINTER(w.FILETIME)]*4;k.GetProcessTimes.restype=w.BOOL
assert len(sys.argv)==3 and k.WaitForSingleObject(int(sys.argv[1]),10000)==0
counter={'calls':0,'read_bytes':0};events=[];digest,obs=env['read_manifest_bootstrap'](counter,events);body=Path(sys.argv[2]).read_bytes();manifest=json.loads(body);t=[w.FILETIME() for _ in range(4)];assert k.GetProcessTimes(k.GetCurrentProcess(),*(ctypes.byref(x) for x in t));born=t[0].dwLowDateTime|(t[0].dwHighDateTime<<32);identity=manifest['bootstrap_identity']
assert digest==hashlib.sha256(body).hexdigest() and manifest['child']=={'pid':os.getpid(),'created':str(born)} and obs['volume']==int(identity[:16],16) and obs['file_id']==int.from_bytes(bytes.fromhex(identity)[8:],'little')
print(json.dumps({'state':'PASS_POST_BIRTH_DIGEST_AND_IDENTITY','pid':os.getpid(),'created':str(born),'digest':digest,'manifest_bytes':len(body),'bootstrap':obs,'counter':counter,'events':events,'formal_starts':0},separators=(',',':')))
