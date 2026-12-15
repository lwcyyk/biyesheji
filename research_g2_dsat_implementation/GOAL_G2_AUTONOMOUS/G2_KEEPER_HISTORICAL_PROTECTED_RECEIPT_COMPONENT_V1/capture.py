from pathlib import Path
from ctypes import wintypes
import ctypes,hashlib,json,os,subprocess,sys

r=Path(__file__).resolve().parent;cfg=json.loads((r/'build.json').read_bytes());exe=r/'probe.exe'
assert cfg['compile_exit']==0 and hashlib.sha256(exe.read_bytes()).hexdigest()==cfg['exe_sha256']
get=ctypes.WinDLL('kernel32',use_last_error=True).GetProcessTimes
get.argtypes=[wintypes.HANDLE]+[ctypes.POINTER(wintypes.FILETIME)]*4;get.restype=wintypes.BOOL


def fresh(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())


def journal(row):
    with (r/'capture.journal.jsonl').open('ab',buffering=0) as f:f.write((json.dumps(row)+'\n').encode());os.fsync(f.fileno())


if (r/'capture.journal.jsonl').exists() or (r/'terminal.json').exists():raise SystemExit('ALREADY_ATTEMPTED')
result={'state':'UNKNOWN','formal_starts':0}
try:
    journal({'state':'ABOUT_TO_CREATE','exe_sha256':cfg['exe_sha256']})
    p=subprocess.Popen([str(exe)],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                       cwd=r,creationflags=subprocess.CREATE_NO_WINDOW)
    def times():
        x=[wintypes.FILETIME() for _ in range(4)]
        if not get(int(p._handle),*(ctypes.byref(y) for y in x)):raise ctypes.WinError(ctypes.get_last_error())
        return tuple(y.dwLowDateTime|(y.dwHighDateTime<<32) for y in x[:2])
    born,_=times();journal({'state':'CREATED','pid':p.pid,'created':str(born)})
    try:out,err=p.communicate(timeout=30)
    except subprocess.TimeoutExpired:
        journal({'state':'ORIGINAL_RETAINED_UNKNOWN','pid':p.pid});out,err=p.communicate()
    again,end=times();same=again==born and end>=born>0
    fresh(r/'stdout.raw',out);fresh(r/'stderr.raw',err);actual=json.loads(out)
    result.update({'pid':p.pid,'created':str(born),'exited':str(end),'exit':p.returncode,
                   'same_original_handle':same,'stdout_eof':p.stdout.closed,'stderr_eof':p.stderr.closed,'actual':actual})
    p._handle.Close();result['original_handle_close_returned']=True
    assert same and p.returncode==0 and not err and actual['state']=='PASS_LEGACY_REJECTED' and actual['required_fields_found']==0 and actual['source_requests']==12509 and actual['live']==0
    result['state']='PASS_PROTECTED_LEGACY_REJECTED'
except BaseException as e:result['issue']=repr(e)
journal({'state':'FINAL','result':result['state']});fresh(r/'terminal.json',(json.dumps(result,indent=2)+'\n').encode())
print(json.dumps(result));sys.exit(0 if result['state']=='PASS_PROTECTED_LEGACY_REJECTED' else 2)
