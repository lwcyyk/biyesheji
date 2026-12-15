from pathlib import Path
from ctypes import wintypes
import ctypes,hashlib,json,os,subprocess,sys

r=Path(__file__).resolve().parent;build=json.loads((r/'builds.json').read_bytes())
assert build['state']=='BUILT_UNPUBLISHED_GATES_CLOSED' and all(build['checks'].values())
get=ctypes.WinDLL('kernel32',use_last_error=True).GetProcessTimes
get.argtypes=[wintypes.HANDLE]+[ctypes.POINTER(wintypes.FILETIME)]*4;get.restype=wintypes.BOOL


def fresh(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())


def journal(row):
    with (r/'verify.journal.jsonl').open('ab',buffering=0) as f:f.write((json.dumps(row)+'\n').encode());os.fsync(f.fileno())


def run(label,exe,cfg,args,expected):
    assert hashlib.sha256(exe.read_bytes()).hexdigest()==cfg['sha256']
    journal({'state':'ABOUT_TO_CREATE','label':label})
    p=subprocess.Popen([str(exe)]+args,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                       cwd=r,creationflags=subprocess.CREATE_NO_WINDOW)
    def times():
        x=[wintypes.FILETIME() for _ in range(4)]
        if not get(int(p._handle),*(ctypes.byref(y) for y in x)):raise ctypes.WinError(ctypes.get_last_error())
        return tuple(y.dwLowDateTime|(y.dwHighDateTime<<32) for y in x[:2])
    born,_=times();journal({'state':'CREATED','label':label,'pid':p.pid,'created':str(born)})
    try:out,err=p.communicate(timeout=30)
    except subprocess.TimeoutExpired:
        journal({'state':'ORIGINAL_RETAINED_UNKNOWN','pid':p.pid});out,err=p.communicate()
    again,end=times();same=again==born and end>=born>0
    fresh(r/(label+'.stdout.raw'),out);fresh(r/(label+'.stderr.raw'),err)
    row={'label':label,'pid':p.pid,'created':str(born),'exited':str(end),'exit':p.returncode,
         'same_original_handle':same,'stdout_eof':p.stdout.closed,'stderr_eof':p.stderr.closed,
         'stdout_bytes':len(out),'stderr_bytes':len(err)}
    p._handle.Close();row['original_handle_close_returned']=True;journal({'state':'TERMINAL','row':row})
    assert same and p.returncode==expected and not err
    if expected==0:assert b'PASS' in out
    else:assert not out
    return row


if (r/'verify.journal.jsonl').exists() or (r/'verify.terminal.json').exists():raise SystemExit('ALREADY_ATTEMPTED')
entries={x['name']:x for x in build['entry']};rows=[]
try:
    cases=[('root_missing',r/'root'/'root.exe',build['root'],['--observe'],2),
           ('entry_admission',r/'entry'/'diagnostic.exe',entries['diagnostic'],['--admission-selftest'],0),
           ('entry_allocation',r/'entry'/'diagnostic.exe',entries['diagnostic'],['--dispatch-allocation-selftest'],0),
           ('entry_release_component',r/'entry'/'release.exe',entries['release'],['--admission-selftest'],2),
           ('entry_release_missing',r/'entry'/'release.exe',entries['release'],[],2)]
    for case in cases:rows.append(run(*case))
    result={'state':'PASS_COMPONENT_SELFTESTS','rows':rows,'formal_starts':0}
except BaseException as e:result={'state':'UNKNOWN','issue':repr(e),'rows':rows,'formal_starts':0}
journal({'state':'FINAL','result':result['state']});fresh(r/'verify.terminal.json',(json.dumps(result,indent=2)+'\n').encode())
print(json.dumps(result));sys.exit(0 if result['state']=='PASS_COMPONENT_SELFTESTS' else 2)
