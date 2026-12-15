from pathlib import Path
from ctypes import wintypes
import ctypes,hashlib,json,os,subprocess,sys

r=Path(__file__).resolve().parent;build=json.loads((r/'builds.json').read_bytes())
assert len(build['builds'])==3 and all(x['exit']==0 for x in build['builds'])
get=ctypes.WinDLL('kernel32',use_last_error=True).GetProcessTimes
get.argtypes=[wintypes.HANDLE]+[ctypes.POINTER(wintypes.FILETIME)]*4;get.restype=wintypes.BOOL


def fresh(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())


def journal(row):
    with (r/'verify.journal.jsonl').open('ab',buffering=0) as f:f.write((json.dumps(row)+'\n').encode());os.fsync(f.fileno())


def run(name,args,expected):
    cfg=next(x for x in build['builds'] if x['name']==name);exe=r/(name+'.exe')
    assert hashlib.sha256(exe.read_bytes()).hexdigest()==cfg['sha256']
    journal({'state':'ABOUT_TO_CREATE','name':name,'args':args})
    p=subprocess.Popen([str(exe)]+args,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                       cwd=r,creationflags=subprocess.CREATE_NO_WINDOW)
    def times():
        x=[wintypes.FILETIME() for _ in range(4)]
        if not get(int(p._handle),*(ctypes.byref(y) for y in x)):raise ctypes.WinError(ctypes.get_last_error())
        return tuple(y.dwLowDateTime|(y.dwHighDateTime<<32) for y in x[:2])
    born,_=times();journal({'state':'CREATED','name':name,'pid':p.pid,'created':str(born)})
    try:out,err=p.communicate(timeout=30)
    except subprocess.TimeoutExpired:
        journal({'state':'ORIGINAL_RETAINED_UNKNOWN','pid':p.pid});out,err=p.communicate()
    again,end=times();same=again==born and end>=born>0
    label=name+('_'+args[0][2:].replace('-','_') if args else '')
    fresh(r/(label+'.stdout.raw'),out);fresh(r/(label+'.stderr.raw'),err)
    row={'name':name,'pid':p.pid,'created':str(born),'exited':str(end),'exit':p.returncode,
         'same_original_handle':same,'stdout_eof':p.stdout.closed,'stderr_eof':p.stderr.closed,
         'stdout_bytes':len(out),'stderr_bytes':len(err)}
    p._handle.Close();row['original_handle_close_returned']=True;journal({'state':'TERMINAL','row':row})
    assert same and p.returncode==expected and not err
    return row,out


if (r/'verify.journal.jsonl').exists() or (r/'verify.terminal.json').exists():raise SystemExit('ALREADY_ATTEMPTED')
rows=[]
try:
    a,oa=run('report_o2',[],0);rows.append(a)
    b,ob=run('report_o1',[],0);rows.append(b)
    assert oa==ob and len([json.loads(x) for x in oa.splitlines()])==1
    for mode in ('--selftest','--meter-selftest'):
        c,oc=run('supervisor_o1',[mode],0);rows.append(c);assert b'PASS' in oc
    c,oc=run('supervisor_o1',['--run'],2);rows.append(c);assert not oc
    result={'state':'PASS_REPORT_SAMPLE_EQUAL_AND_MISSING_REJECTED','rows':rows,
            'report_stdout_sha256':hashlib.sha256(oa).hexdigest(),'formal_starts':0}
except BaseException as e:result={'state':'UNKNOWN','issue':repr(e),'rows':rows,'formal_starts':0}
journal({'state':'FINAL','result':result['state']});fresh(r/'verify.terminal.json',(json.dumps(result,indent=2)+'\n').encode())
print(json.dumps(result));sys.exit(0 if result['state']=='PASS_REPORT_SAMPLE_EQUAL_AND_MISSING_REJECTED' else 2)
