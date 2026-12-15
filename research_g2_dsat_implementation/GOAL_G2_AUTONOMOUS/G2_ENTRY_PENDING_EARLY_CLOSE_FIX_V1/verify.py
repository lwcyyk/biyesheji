from pathlib import Path
from ctypes import wintypes
import ctypes,hashlib,json,os,subprocess,sys

r=Path(__file__).resolve().parent
build=json.loads((r/'builds.json').read_bytes())
assert len(build['entry'])==2 and all(x['exit']==0 for x in build['entry'])
get=ctypes.WinDLL('kernel32',use_last_error=True).GetProcessTimes
get.argtypes=[wintypes.HANDLE]+[ctypes.POINTER(wintypes.FILETIME)]*4;get.restype=wintypes.BOOL


def fresh(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())


def journal(row):
    with (r/'verify.journal.jsonl').open('ab',buffering=0) as f:f.write((json.dumps(row)+'\n').encode());os.fsync(f.fileno())


def run(name,mode,expected):
    cfg=next(x for x in build['entry'] if x['mode']==name);exe=r/(name+'.exe')
    assert hashlib.sha256(exe.read_bytes()).hexdigest()==cfg['exe_sha256']
    journal({'state':'ABOUT_TO_CREATE','name':name,'mode':mode})
    p=subprocess.Popen([str(exe)]+([mode] if mode else []),stdin=subprocess.DEVNULL,
                       stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=r,creationflags=subprocess.CREATE_NO_WINDOW)
    def times():
        f=[wintypes.FILETIME() for _ in range(4)]
        if not get(int(p._handle),*(ctypes.byref(x) for x in f)):raise ctypes.WinError(ctypes.get_last_error())
        return tuple(x.dwLowDateTime|(x.dwHighDateTime<<32) for x in f[:2])
    born,_=times();journal({'state':'CREATED','name':name,'mode':mode,'pid':p.pid,'created':str(born)})
    try:out,err=p.communicate(timeout=30)
    except subprocess.TimeoutExpired:
        journal({'state':'ORIGINAL_RETAINED_UNKNOWN','pid':p.pid});out,err=p.communicate()
    again,end=times();same=again==born and end>=born>0
    label=name+'_'+(mode[2:].replace('-','_') if mode else 'missing')
    fresh(r/(label+'.stdout.raw'),out);fresh(r/(label+'.stderr.raw'),err)
    row={'name':name,'mode':mode,'pid':p.pid,'created':str(born),'exited':str(end),'exit':p.returncode,
         'same_original_handle':same,'stdout_eof':p.stdout.closed,'stderr_eof':p.stderr.closed,
         'stdout':out.decode('utf8'),'stderr_bytes':len(err)}
    p._handle.Close();row['original_handle_close_returned']=True;journal({'state':'TERMINAL','row':row})
    assert same and p.returncode==expected and not err
    return row


if (r/'verify.journal.jsonl').exists() or (r/'verify.terminal.json').exists():raise SystemExit('ALREADY_ATTEMPTED')
rows=[]
try:
    for x in [('diagnostic','--admission-selftest',0),('diagnostic','--dispatch-allocation-selftest',0),
              ('diagnostic',None,2),('release','--admission-selftest',2),('release',None,2)]:rows.append(run(*x))
    result={'state':'PASS_COMPONENT_SELFTESTS','rows':rows,'formal_starts':0}
except BaseException as e:result={'state':'UNKNOWN','issue':repr(e),'rows':rows,'formal_starts':0}
journal({'state':'FINAL','result':result['state']});fresh(r/'verify.terminal.json',(json.dumps(result,indent=2)+'\n').encode())
print(json.dumps(result));sys.exit(0 if result['state']=='PASS_COMPONENT_SELFTESTS' else 2)
