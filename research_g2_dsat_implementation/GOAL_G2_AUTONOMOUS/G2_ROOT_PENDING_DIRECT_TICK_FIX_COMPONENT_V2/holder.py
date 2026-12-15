from pathlib import Path
from ctypes import wintypes as w
import ctypes
import hashlib
import json
import os
import subprocess
import sys

r=Path(__file__).resolve().parent
builds=json.loads((r/'builds.json').read_bytes())['builds']
k=ctypes.WinDLL('kernel32',use_last_error=True)


class SecurityAttributes(ctypes.Structure):
    _fields_=[('length',w.DWORD),('descriptor',ctypes.c_void_p),('inherit',w.BOOL)]


k.CreateEventW.argtypes=[ctypes.POINTER(SecurityAttributes),w.BOOL,w.BOOL,w.LPCWSTR]
k.CreateEventW.restype=w.HANDLE
k.CloseHandle.argtypes=[w.HANDLE]
k.CloseHandle.restype=w.BOOL
k.GetProcessTimes.argtypes=[w.HANDLE]+[ctypes.POINTER(w.FILETIME)]*4
k.GetProcessTimes.restype=w.BOOL


def fresh(path, data):
    with path.open('xb') as f:
        f.write(data);f.flush();os.fsync(f.fileno())


def journal(row):
    with (r/'holder.journal.jsonl').open('ab',buffering=0) as f:
        f.write((json.dumps(row)+'\n').encode());os.fsync(f.fileno())


def times(h):
    v=[w.FILETIME() for _ in range(4)]
    if not k.GetProcessTimes(h,*(ctypes.byref(x) for x in v)):
        raise OSError(ctypes.get_last_error(),'GetProcessTimes')
    return [x.dwLowDateTime+(x.dwHighDateTime<<32) for x in v[:2]]


def run(mode):
    name='work' if mode in ('guarded','unguarded') else mode
    exe=r/(name+'.exe')
    cfg=next(z for z in builds if z['name']==name)
    assert hashlib.sha256(exe.read_bytes()).hexdigest()==cfg['exe_sha256']
    owned=[]
    try:
        sa=SecurityAttributes(ctypes.sizeof(SecurityAttributes),None,True)
        for _ in range(39):
            h=k.CreateEventW(ctypes.byref(sa),True,False,None)
            if not h: raise OSError(ctypes.get_last_error(),'CreateEventW')
            owned.append(int(h))
        args=['x']*54
        for index,flag in {1:'--observe',4:'--root-parent',6:'--root-job',8:'--root-pid',
                           10:'--root-created',12:'--external-raw',25:'--root-source',
                           28:'--formal-providers',51:'--parent-source'}.items():args[index]=flag
        positions=[5,7,13,14,16,17,19,20,22,23,26,27]+list(range(29,51))+[52,53]
        assert len(positions)==36
        for index,h in zip(positions,owned[3:]):args[index]=str(h)
        if mode=='alias':args[52]=args[26]
        startup=subprocess.STARTUPINFO();startup.lpAttributeList={'handle_list':owned}
        journal({'state':'ABOUT_TO_CREATE','mode':mode,'inherited_fixture_events':39})
        p=subprocess.Popen([str(exe),mode]+[str(x) for x in owned[:3]]+args,stdin=subprocess.DEVNULL,
                           stdout=subprocess.PIPE,stderr=subprocess.PIPE,startupinfo=startup,
                           close_fds=True,creationflags=subprocess.CREATE_NO_WINDOW)
        born,_=times(p._handle)
        journal({'state':'CREATED','mode':mode,'pid':p.pid,'created':str(born)})
        closes=[]
        while owned:
            h=owned.pop();result=bool(k.CloseHandle(h));closes.append(result)
            if not result: raise OSError(ctypes.get_last_error(),'parent CloseHandle')
        try:out,err=p.communicate(timeout=30)
        except subprocess.TimeoutExpired:
            journal({'state':'ORIGINAL_RETAINED_UNKNOWN','mode':mode,'pid':p.pid})
            out,err=p.communicate()
        again,end=times(p._handle)
        same=again==born and end>=born and end!=0
        fresh(r/(mode+'.stdout.raw'),out);fresh(r/(mode+'.stderr.raw'),err)
        data=json.loads(out)
        row={'mode':mode,'pid':p.pid,'created':str(born),'exited':str(end),'exit':p.returncode,
             'same_original_handle':same,'stdout_eof':p.stdout.closed,'stderr_eof':p.stderr.closed,
             'parent_event_close_returns':len(closes),'child':data}
        p._handle.Close();row['original_handle_close_returned']=True
        journal({'state':'TERMINAL','row':row})
        assert same and p.returncode==0 and not err and len(closes)==39
        if mode=='unguarded':
            assert data['state']=='UNGUARDED_INCOMPLETE' and data['live']==1
        elif mode=='guarded':
            assert data['state']=='GUARDED' and data['work_issued']==0 and data['live']==0 and data['closed']
        elif mode=='tail':
            assert data['state']=='TAIL_GUARDED' and data['tail_nonclose_issued']==0 and data['live']==0 and data['closed']
        else:
            assert data['state']=='DIRECT_TICK_GUARDED' and data['direct_reads']==0 and data['live']==0 and data['closed']
        return row
    finally:
        for h in owned:k.CloseHandle(h)


if (r/'holder.journal.jsonl').exists() or (r/'terminal.json').exists():
    raise SystemExit('ALREADY_ATTEMPTED')
rows=[]
try:
    for name in ('unguarded','guarded','tail','direct'):rows.append(run(name))
    result={'state':'PASS_COMPONENT','rows':rows,'formal_starts':0,'formal_issuer_qualified':False}
except BaseException as error:
    result={'state':'UNKNOWN','issue':repr(error),'rows':rows,'formal_starts':0}
journal({'state':'FINAL','result':result['state']})
fresh(r/'terminal.json',(json.dumps(result,indent=2)+'\n').encode())
print(json.dumps(result))
sys.exit(0 if result['state']=='PASS_COMPONENT' else 2)
