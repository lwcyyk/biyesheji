from pathlib import Path
from ctypes import wintypes as w
import ctypes, hashlib, json, os, re, subprocess, sys, threading

r=Path(__file__).resolve().parent
cfg=json.loads((r/'build_v2.json').read_bytes());exe=r/'receiver_v2.exe'
assert cfg['compile_exit']==0 and hashlib.sha256(exe.read_bytes()).hexdigest()==cfg['exe_sha256']
catalog=r.parent/'G2_ELEVEN_PROVIDER_CANDIDATES_BUILD_V1'/'g2_formal_provider_catalog_v1.h'
text=catalog.read_text(encoding='utf8')
entries=re.findall(r'\{L"((?:\\.|[^"\\])*)",\s*"[0-9a-f]{48}",\s*\d+',text)
paths=[json.loads('"'+x+'"') for x in entries];assert len(paths)==11
k=ctypes.WinDLL('kernel32',use_last_error=True)

class SA(ctypes.Structure):
    _fields_=[('length',w.DWORD),('descriptor',ctypes.c_void_p),('inherit',w.BOOL)]

k.CreateEventW.argtypes=[ctypes.POINTER(SA),w.BOOL,w.BOOL,w.LPCWSTR];k.CreateEventW.restype=w.HANDLE
k.CreateFileW.argtypes=[w.LPCWSTR,w.DWORD,w.DWORD,ctypes.POINTER(SA),w.DWORD,w.DWORD,w.HANDLE];k.CreateFileW.restype=w.HANDLE
k.CreateFileMappingW.argtypes=[w.HANDLE,ctypes.POINTER(SA),w.DWORD,w.DWORD,w.DWORD,w.LPCWSTR];k.CreateFileMappingW.restype=w.HANDLE
k.DuplicateHandle.argtypes=[w.HANDLE,w.HANDLE,w.HANDLE,ctypes.POINTER(w.HANDLE),w.DWORD,w.BOOL,w.DWORD];k.DuplicateHandle.restype=w.BOOL
k.GetCurrentProcess.argtypes=[];k.GetCurrentProcess.restype=w.HANDLE
k.CloseHandle.argtypes=[w.HANDLE];k.CloseHandle.restype=w.BOOL
k.GetProcessTimes.argtypes=[w.HANDLE]+[ctypes.POINTER(w.FILETIME)]*4;k.GetProcessTimes.restype=w.BOOL
INVALID=ctypes.c_void_p(-1).value

def fresh(path,data):
    with path.open('xb') as f:assert f.write(data)==len(data);f.flush();os.fsync(f.fileno())

def journal(row):
    with (r/'holder.journal.jsonl').open('ab',buffering=0) as f:
        b=(json.dumps(row)+'\n').encode();assert f.write(b)==len(b);os.fsync(f.fileno())

def close_one(h):
    if not k.CloseHandle(h):raise ctypes.WinError(ctypes.get_last_error())

def times(h):
    x=[w.FILETIME() for _ in range(4)]
    if not k.GetProcessTimes(h,*(ctypes.byref(y) for y in x)):raise ctypes.WinError(ctypes.get_last_error())
    return tuple(y.dwLowDateTime|(y.dwHighDateTime<<32) for y in x[:2])

def run(mode):
    owned=[];guards=[];temporary=[];p=None;terminal_confirmed=False
    try:
        sa=SA(ctypes.sizeof(SA),None,True);events=[]
        for _ in range(17):
            h=k.CreateEventW(ctypes.byref(sa),False,False,None)
            if not h:raise ctypes.WinError(ctypes.get_last_error())
            events.append(int(h));owned.append(int(h))
        providers=[];current=k.GetCurrentProcess()
        for path in paths:
            guard=k.CreateFileW(path,0x80020000,1,None,3,0x00200000,None)
            if not guard or guard==INVALID:raise ctypes.WinError(ctypes.get_last_error())
            guards.append(int(guard))
            meta=k.CreateFileW(path,0x00120080,1,ctypes.byref(sa),3,0x00200000,None)
            if not meta or meta==INVALID:raise ctypes.WinError(ctypes.get_last_error())
            owned.append(int(meta));providers.append(int(meta))
            section=k.CreateFileMappingW(guard,None,2,0,0,None)
            if not section:raise ctypes.WinError(ctypes.get_last_error())
            temporary.append(int(section));grant=w.HANDLE()
            if not k.DuplicateHandle(current,section,current,ctypes.byref(grant),4,True,0):raise ctypes.WinError(ctypes.get_last_error())
            owned.append(int(grant.value));providers.append(int(grant.value))
            close_one(temporary.pop())
        vector=events[:15]+providers+events[15:];assert len(vector)==39 and len(set(vector))==39
        if mode=='swap':vector[15],vector[17]=vector[17],vector[15]
        args=['x']*54
        for index,flag in {1:'--observe',4:'--root-parent',6:'--root-job',8:'--root-pid',10:'--root-created',12:'--external-raw',25:'--root-source',28:'--formal-providers',51:'--parent-source'}.items():args[index]=flag
        positions=[5,7,13,14,16,17,19,20,22,23,26,27]+list(range(29,51))+[52,53]
        for index,handle in zip(positions,vector[3:]):args[index]=str(handle)
        args[9]='123';args[11]='456';startup=subprocess.STARTUPINFO();startup.lpAttributeList={'handle_list':owned}
        journal({'state':'ABOUT_TO_CREATE','mode':mode,'inherited':len(owned),'guards':len(guards)})
        p=subprocess.Popen([str(exe),mode]+list(map(str,vector[:3]))+args,stdin=subprocess.DEVNULL,
                           stdout=subprocess.PIPE,stderr=subprocess.PIPE,startupinfo=startup,close_fds=True,
                           creationflags=subprocess.CREATE_NO_WINDOW)
        born,_=times(p._handle);journal({'state':'CREATED','mode':mode,'pid':p.pid,'created':str(born)})
        child_copies_closed=0
        while owned:close_one(owned.pop());child_copies_closed+=1
        try:out,err=p.communicate(timeout=30)
        except subprocess.TimeoutExpired:
            journal({'state':'ORIGINAL_RETAINED_UNKNOWN','mode':mode,'pid':p.pid});out,err=p.communicate()
        again,end=times(p._handle);same=again==born and end>=born>0
        if not same:raise RuntimeError("ORIGINAL_TERMINAL_UNKNOWN")
        terminal_confirmed=True
        fresh(r/(mode+'.stdout.raw'),out);fresh(r/(mode+'.stderr.raw'),err);outer=json.loads(out);actual=outer['summary'];actual.update({k:v for k,v in outer.items() if k!='summary'})
        row={'mode':mode,'pid':p.pid,'created':str(born),'exited':str(end),'exit':p.returncode,
             'same_original_handle':same,'stdout_eof':p.stdout.closed,'stderr_eof':p.stderr.closed,
             'parent_launch_handles_closed':child_copies_closed,'guards_held_until_terminal':len(guards),'actual':actual}
        p._handle.Close();p=None;row['original_handle_close_returned']=True
        guard_closes=0
        while guards:close_one(guards.pop());guard_closes+=1
        row['guard_closes_returned']=guard_closes;journal({'state':'TERMINAL','row':row})
        assert same and row['exit']==0 and not err and child_copies_closed==39 and guard_closes==11
        assert actual['state']=='PASS_EXPECTED_MOVE_CASE' and actual['registered']==39 and actual['pending']==0 and actual['before_move']==53 and actual['live_final']==0
        return row
    except BaseException as error:
        if p is not None and not terminal_confirmed:
            journal({"state":"ORIGINAL_RETAINED_UNKNOWN","pid":p.pid,"issue":repr(error)})
            print(json.dumps({"state":"ORIGINAL_RETAINED_UNKNOWN","pid":p.pid}),flush=True)
            threading.Event().wait()
        raise
    finally:
        if p is None or terminal_confirmed:
            for h in temporary+owned+guards:k.CloseHandle(h)

if (r/'holder.journal.jsonl').exists() or (r/'terminal.json').exists():raise SystemExit('ALREADY_ATTEMPTED')
result={'state':'UNKNOWN','rows':[],'formal_starts':0,'issuer_qualified':False}
try:
    for mode in ('t581','t582'):result['rows'].append(run(mode))
    result['state']='PASS_TWO_FORMAL_FLOOR_TRACE_BOUNDARIES'
except BaseException as e:result['issue']=repr(e)
journal({'state':'FINAL','result':result['state']});fresh(r/'terminal.json',(json.dumps(result,indent=2)+'\n').encode())
print(json.dumps(result));sys.exit(0 if result['state']=='PASS_TWO_FORMAL_FLOOR_TRACE_BOUNDARIES' else 2)
