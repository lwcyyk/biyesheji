"""New standard-API control: narrow the inherited server handle to FILE_GENERIC_READ."""
import ast,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
OLD=R/'R56_NAMED_SERVER_RECEIVER_PEER_CONTROL_V1.py'
NEW=R/'R56_NAMED_SERVER_RECEIVER_PEER_CONTROL_V2.py'
a=json.loads((R/'R56_NAMED_SERVER_RECEIVER_PEER_CONTROL_V1'/'actual.json').read_bytes())
assert a['child']['server_access']==0x1a0089 and a['child']['remaining_owned']==0
assert a['original_child_handle_released_after_terminal'] and a['exit']==0
assert not NEW.exists()
s=OLD.read_text()
s=s.replace("D=R/'R56_NAMED_SERVER_RECEIVER_PEER_CONTROL_V1'","D=R/'R56_NAMED_SERVER_RECEIVER_PEER_CONTROL_V2'",1)
s=s.replace("sa=SA(ctypes.sizeof(SA),None,True)","sa=SA(ctypes.sizeof(SA),None,False)",1)
needle="initial=stamps(k.GetCurrentProcess())"
insert='''k.DuplicateHandle.argtypes=[w.HANDLE,w.HANDLE,w.HANDLE,ctypes.POINTER(w.HANDLE),w.DWORD,w.BOOL,w.DWORD]
k.DuplicateHandle.restype=w.BOOL
copy=w.HANDLE()
assert k.DuplicateHandle(k.GetCurrentProcess(),server,k.GetCurrentProcess(),ctypes.byref(copy),0x120089,True,0) and copy.value
assert k.CloseHandle(server)
server=copy.value
'''
assert s.count(needle)==1;s=s.replace(needle,insert+needle,1)
s=s.replace("'parent_pid':os.getpid(),'parent_initial':initial", "'server_handle_hardening':'inherited FILE_GENERIC_READ duplicate; original creator handle closed',\n 'historical_V1':'UNKNOWN_PRESERVED', 'parent_pid':os.getpid(),'parent_initial':initial",1)
ast.parse(s)
with NEW.open('xb') as f:f.write(s.encode())
print(json.dumps({'state':'STAGED_NEW_EXACT_ACCESS_CONTROL','path':str(NEW),'bytes':len(s.encode()),'sha256':hashlib.sha256(s.encode()).hexdigest(),
 'delta_native_calls':2,'new_inherited_access':0x120089,'historical_retry':False,'formal_native_starts':0}))
