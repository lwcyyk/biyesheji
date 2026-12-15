"""Normal local child; preserve original process handle and raw streams."""
import ctypes,hashlib,json,os,subprocess,time
from ctypes import wintypes as w
from pathlib import Path
HERE=Path(__file__).resolve().parent
STAGE=json.loads((HERE/'stage_actual.json').read_bytes())
probe=HERE/'probe.py';raw=probe.read_bytes()
assert hashlib.sha256(raw).hexdigest()==STAGE['probe_sha256']
python=Path(r'D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V2\python.exe')
assert hashlib.sha256(python.read_bytes()).hexdigest()=='50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869'
with (HERE/'launch.slot').open('xb') as f:f.write(b'ONE_NORMAL_LOCAL_READONLY_TWO_METHOD_CONTROL\n');f.flush();os.fsync(f.fileno())
k=ctypes.WinDLL('kernel32',use_last_error=True)
k.GetProcessTimes.argtypes=[w.HANDLE]+[ctypes.POINTER(w.FILETIME)]*4;k.GetProcessTimes.restype=w.BOOL
k.IsProcessInJob.argtypes=[w.HANDLE,w.HANDLE,ctypes.POINTER(w.BOOL)];k.IsProcessInJob.restype=w.BOOL
def snapshot(handle):
    ts=[w.FILETIME() for _ in range(4)];assert k.GetProcessTimes(handle,*map(ctypes.byref,ts))
    job=w.BOOL();assert k.IsProcessInJob(handle,None,ctypes.byref(job))
    value=lambda t:str((t.dwHighDateTime<<32)|t.dwLowDateTime)
    return {'created':value(ts[0]),'exited':value(ts[1]),'in_job':bool(job.value)}
loader="import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);b=p.read_bytes();assert sha256(b).hexdigest()=="+repr(STAGE['probe_sha256'])+";exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})"
p=subprocess.Popen([str(python),'-I','-S','-B','-u','-X','utf8','-c',loader,str(probe)],
    stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
result={'schema':'r56-exact-two-link-image-readonly-launch/1','pid':p.pid,'initial':snapshot(p._handle),'state':'UNKNOWN',
        'formal_native_starts':0,'credential_reads':0,'protected_writes':0,'boundary':'normal local child; no elevation or management provider'}
try:out,err=p.communicate(timeout=25)
except subprocess.TimeoutExpired:
    result['observation_timeout']=True
    print('READONLY_PROCESS_STILL_RETAINED_NO_RESTART',flush=True)
    out,err=p.communicate()
result['terminal']=snapshot(p._handle);result['exit']=p.returncode
for name,data in [('stdout.raw',out),('stderr.raw',err)]:
    with (HERE/name).open('xb') as f:f.write(data);f.flush();os.fsync(f.fileno())
    result[name]={'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
result['stdout_eof_via_communicate']=result['stderr_eof_via_communicate']=True
if (HERE/'actual.json').exists():
    actual=json.loads((HERE/'actual.json').read_bytes());result['child_state']=actual['state']
    if actual['state']=='PASS_SCOPED_READONLY_TWO_METHOD_SDK' and p.returncode==0 and not err and not result.get('observation_timeout'):
        assert result['initial']['created']==result['terminal']['created'] and result['terminal']['exited']!='0'
        result['state']='PASS_SCOPED_READONLY_TWO_METHOD_CONTROL'
p._handle.Close();result['original_handle_released_after_terminal']=True
with (HERE/'launch.actual.json').open('x') as f:json.dump(result,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
print(json.dumps(result))
