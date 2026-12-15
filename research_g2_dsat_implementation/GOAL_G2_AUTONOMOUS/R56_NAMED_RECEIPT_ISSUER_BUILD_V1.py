"""Strict compile only; compiled diagnostic binaries are never launched here."""
import ctypes,hashlib,json,os,subprocess,sys
from ctypes import wintypes as w
from pathlib import Path
R=Path(__file__).resolve().parent
assert len(sys.argv)==2 and sys.argv[1] in ('V1','V2')
D=R/('R56_NAMED_RECEIPT_ISSUER_CANDIDATE_'+sys.argv[1])
stage=json.loads((D/'stage_actual.json').read_bytes())
for item in stage['items']:
    raw=Path(item['path']).read_bytes();assert len(raw)==item['bytes'] and hashlib.sha256(raw).hexdigest()==item['sha256']
assert not (D/'build.slot').exists() and not (D/'guard_fixture.exe').exists()
with (D/'build.slot').open('xb') as f:f.write(b'ONE_STRICT_COMPILE_NO_BINARY_EXECUTION\n');f.flush();os.fsync(f.fileno())
gcc=Path(r'C:\Strawberry\c\bin\gcc.exe')
args=[str(gcc),'-std=c11','-O2','-Wall','-Wextra','-Werror','-o',str(D/'guard_fixture.exe'),str(D/'guard_fixture.c'),'-lbcrypt','-ladvapi32','-lntdll']
k=ctypes.WinDLL('kernel32',use_last_error=True)
k.GetProcessTimes.argtypes=[w.HANDLE]+[ctypes.POINTER(w.FILETIME)]*4;k.GetProcessTimes.restype=w.BOOL
def snapshot(h):
    ts=[w.FILETIME() for _ in range(4)];assert k.GetProcessTimes(h,*map(ctypes.byref,ts))
    number=lambda t:str((t.dwHighDateTime<<32)|t.dwLowDateTime)
    return {'created':number(ts[0]),'exited':number(ts[1])}
p=subprocess.Popen(args,cwd=D,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
first=snapshot(p._handle)
try:out,err=p.communicate(timeout=45)
except subprocess.TimeoutExpired:
    print('COMPILER_HANDLE_RETAINED_NO_RESTART',flush=True);out,err=p.communicate()
end=snapshot(p._handle)
assert first['created']==end['created'] and end['exited']!='0'
record={'state':'BUILT_NOT_EXECUTED' if p.returncode==0 else 'COMPILE_FAILED_NOT_EXECUTED','compiler_arguments':args,
        'compiler_pid':p.pid,'initial':first,'terminal':end,'exit':p.returncode,'both_streams_eof_via_communicate':True,
        'inputs':stage['items'],'formal_native_starts':0,'binary_runs':0,'protected_publications':0}
for name,data in [('build.stdout.raw',out),('build.stderr.raw',err)]:
    with (D/name).open('xb') as f:f.write(data);f.flush();os.fsync(f.fileno())
    record[name]={'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
p._handle.Close();record['original_compiler_handle_released']=True
if p.returncode==0:
    raw=(D/'guard_fixture.exe').read_bytes()
    record['binary']={'path':str(D/'guard_fixture.exe'),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
with (D/'build_actual.json').open('x') as f:json.dump(record,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
print(json.dumps({k:v for k,v in record.items() if k in ('state','exit','binary','build.stderr.raw')}))
if p.returncode:print(err.decode('utf-8',errors='replace')[:6000])
