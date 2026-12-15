"""Retain failed records; release source custody only after known zero-receiver termination."""
import ast,ctypes,hashlib,json
from ctypes import wintypes as w
from pathlib import Path
R=Path(__file__).resolve().parent
OLD=R/'R56_V20_CUSTODY109_KEEPER_V1_DISPOSITION_V1'
FAILED=R/'R56_NAMED_RECEIPT_ISSUER_LIVE_CONTROL_V1'
D=R/'R56_NAMED_RECEIPT_FAILED_CONTROL_DISPOSITION_V1'
assert not D.exists()
unknown=(FAILED/'custody.unknown.json').read_bytes();x=json.loads(unknown);state=x['guard_state']
assert x['reason']=='CHILD_TERMINALS_UNCONFIRMED' and x['custody']['live_handles']==109
assert state['guard_same_original_identity'] and state['guard_both_streams_eof'] and state['guard_original_handle_closed']
assert state['guard_exit']==1
raw=(FAILED/'guard.stdout.raw').read_bytes();assert hashlib.sha256(raw).hexdigest()==state['guard_stdout']['sha256']
rows=[json.loads(line) for line in raw.splitlines()]
assert len(rows)==2 and rows[0]['phase']=='ROLE_RESULT' and rows[0]['pid']==0
final=rows[1];assert final['role_process_starts']==0 and final['closed']==109 and final['sections_closed']==20
assert final['formal_native_starts']==0 and final['stage']=='ROLE_PIPES'
k=ctypes.WinDLL('kernel32',use_last_error=True)
k.OpenProcess.argtypes=[w.DWORD,w.BOOL,w.DWORD];k.OpenProcess.restype=w.HANDLE
k.GetProcessTimes.argtypes=[w.HANDLE]+[ctypes.POINTER(w.FILETIME)]*4;k.GetProcessTimes.restype=w.BOOL
k.QueryFullProcessImageNameW.argtypes=[w.HANDLE,w.DWORD,w.LPWSTR,ctypes.POINTER(w.DWORD)];k.QueryFullProcessImageNameW.restype=w.BOOL
k.CloseHandle.argtypes=[w.HANDLE];k.CloseHandle.restype=w.BOOL
p=k.OpenProcess(0x1000,False,58604);assert p
times=[w.FILETIME() for _ in range(4)];assert k.GetProcessTimes(p,*map(ctypes.byref,times))
born=str((times[0].dwHighDateTime<<32)|times[0].dwLowDateTime)
assert times[1].dwHighDateTime==times[1].dwLowDateTime==0
buf=ctypes.create_unicode_buffer(512);width=w.DWORD(512);assert k.QueryFullProcessImageNameW(p,0,buf,ctypes.byref(width))
assert buf.value.casefold()==r'C:\Program Files\Python314\python.exe'.casefold();assert k.CloseHandle(p)
plan={'pid':58604,'created':born,'image':buf.value,'unknown_sha256':hashlib.sha256(unknown).hexdigest(),
 'sealed_guard_stdout_sha256':state['guard_stdout']['sha256'],'guard_role_process_starts':0}
source=(OLD/'supervisor.py').read_text().replace('R56_V20_CUSTODY109_KEEPER_TERMINATION_V1',FAILED.name)
node=next(n for n in ast.parse(source).body if isinstance(n,ast.For) and ast.get_source_segment(source,n).startswith('for name in ("guard","leaf"):'))
lines=source.splitlines(keepends=True)
replacement='''assert unknown["guard_state"]["guard_same_original_identity"]
assert unknown["guard_state"]["guard_both_streams_eof"] and unknown["guard_state"]["guard_original_handle_closed"]
assert unknown["guard_state"]["guard_exit"]==1
sealed=(OLD/"guard.stdout.raw").read_bytes()
assert hashlib.sha256(sealed).hexdigest()==PLAN["sealed_guard_stdout_sha256"]
packets=[json.loads(line) for line in sealed.splitlines()]
assert len(packets)==2 and packets[0]["pid"]==0
assert packets[1]["role_process_starts"]==0 and packets[1]["closed"]==109 and packets[1]["sections_closed"]==20
result["known_no_receiver_start"]=True
result["guard_original_terminal_evidence"]=unknown["guard_state"]["guard_terminal"]
result["guard_original_exit"]=1
result["sealed_guard_source_record_sha256"]=PLAN["sealed_guard_stdout_sha256"]
result["historical_raw_streams"]="SEALED; dummy pid-zero ROLE_RESULT does not represent a created child"
'''
source=''.join(lines[:node.lineno-1])+replacement+''.join(lines[node.end_lineno:])
launcher=(OLD/'launch.py').read_text()
for text in (source,launcher):ast.parse(text)
D.mkdir()
for name,data in {'supervisor.py':source.encode(),'launch.py':launcher.encode(),
 'plan.json':(json.dumps(plan,indent=2)+'\n').encode(),
 'stage_actual.json':(json.dumps({'supervisor_sha256':hashlib.sha256(source.encode()).hexdigest()})+'\n').encode()}.items():
    with (D/name).open('xb') as f:f.write(data)
print(json.dumps({'state':'STAGED_SCOPED_ZERO_RECEIVER_DISPOSITION','plan':plan,'guard_stops_planned':0,'retainer_stops_planned':1}))
