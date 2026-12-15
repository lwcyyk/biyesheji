from pathlib import Path
from hashlib import sha256
from ctypes import wintypes
import ctypes,subprocess,time,os,json
d=Path(__file__).resolve().parent
python=Path(r'D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V2\python.exe')
script=d/'component.py'
def reference(p):
 raw=p.read_bytes()
 return dict(path=str(p),bytes=len(raw),sha256=sha256(raw).hexdigest())
def save(leaf,raw):
 p=d/leaf
 with p.open('xb',buffering=0) as f:
    if raw:assert f.write(raw)==len(raw)
    f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==raw
 return reference(p)
def seal(leaf,val):return save(leaf,(json.dumps(val,indent=2,ensure_ascii=True)+'\n').encode('utf8'))
assert reference(python)['sha256']=='50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869'
assert reference(script)['sha256']=='5365ec6bfb77423943657357f72f1a159a4a8ff67fd17b630fa960d8542b8997'
assert not (d/'local.intent.json').exists() and not (d/'outputs').exists()
api=ctypes.WinDLL('kernel32.dll',use_last_error=True)
api.GetProcessTimes.argtypes=[wintypes.HANDLE]+[ctypes.POINTER(ctypes.c_ulonglong)]*4
api.GetProcessTimes.restype=wintypes.BOOL
api.GetProcessId.argtypes=[wintypes.HANDLE]
api.GetProcessId.restype=wintypes.DWORD
def stamp(child):
 times=[ctypes.c_ulonglong() for _ in range(4)]
 h=wintypes.HANDLE(int(child._handle))
 assert api.GetProcessTimes(h,*(ctypes.byref(t) for t in times))
 assert api.GetProcessId(h)==child.pid
 return dict(pid=child.pid,created=str(times[0].value),exited=str(times[1].value))

import types,sys
from contextlib import ExitStack
def authentic(record):
    p=Path(record['path'])
    raw=p.read_bytes()
    assert len(raw)==record['bytes'] and sha256(raw).hexdigest()==record['sha256']
    return raw
def doc(record):return json.loads(authentic(record))
def verify(tag,digest):
    r=reference(d.parent/tag)
    assert r['sha256']==digest
    return r
if not __debug__ or sys.argv[1:]!=['--new-original-window-control']:raise SystemExit('CONDITION')
build_ref=verify('G2_V1211_R56_DRIVER_ORIGINAL_WINDOW_V1/build.json','7b62c957f9d6715c64a3de70b91ab5f68f1a95b5d95820eeafedfafa0ea090ac')
prior_build=doc(build_ref)
build_ref=verify('G2_V1217_R56_TRACE_TERMINAL_RESERVATION_V1/build.json','ec118d038b8ea953b1c9ab13df02705c27dd1802d9873370977dc8a84f40bb6b')
build=doc(build_ref)
assert build['prior_worktree']==prior_build['worktree'] and build['anchor']==prior_build['anchor']
dependency=verify('G2_V1136_R56_POSTBIRTH_MANIFEST_FOUR_ROLE_SHARED_CUSTODY_V1/fixture.dependencies.json','2539becb7edfc3123ff3e09aff9098baffa5d87814ef0756a63afe6acc28c9db')
dep=doc(dependency)
catalogue=doc(dep['current_catalogue'])
prior=doc(prior_build['prior_review'])
refs=doc(prior['intent'])['inputs']
assert len(catalogue['source_rows'])==106 and not catalogue['formal_loader_enabled']
assert dep['current_catalogue']['sha256']=='45be4d407f1f352160b261eda6bb7d27a21628631e7b7ef6ab7ed02d05047f87'
newer=[build['worktree'],reference(script),refs['fixture'],refs['manifest'],refs['Driver'],refs['proposal']]
helper=dep['T01_holder_helper']
assert helper['sha256']=='a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c'
mod=types.ModuleType('_v1221_retained_source_checks')
mod.__file__=helper['path']
exec(compile(authentic(helper),helper['path'],'exec'),mod.__dict__)
start=time.perf_counter_ns()
intent=seal('outside.intent.json',dict(source=reference(script),owner=reference(Path(__file__)),image=reference(python),scope=reference(d/'SCOPE.md'),
    anchor=build['anchor'],helper=helper,dependency=dependency,build=build_ref,before_ns=start,ordinary_processes_max=1,
    new_files_outside_106=newer,automatic_retries=0,formal_native_starts=0,formal_R56_starts=0))
class Handles(ExitStack):
    def __init__(self):
        super().__init__()
        self.closed=[]
    def callback(self,f,*a,**k):
        assert f is os.close and len(a)==1
        def finish(fd):
            f(fd)
            self.closed.append(fd)
        return super().callback(finish,*a,**k)
held={}
seen=set()
rows=[]
record=dict(intent=intent,state='UNKNOWN_NO_RETRY',automatic_retries=0,formal_R56_starts=0,formal_native_starts=0,
            formal_dispatch_allowed=False,ordinary_component_remaining=0,protected_writes=0)
try:
    with Handles() as stack:
        for ix,r in enumerate([*catalogue['source_rows'],*newer]):
            p=Path(r['path'])
            fd,h=mod.original_source(stack,p)
            fact,meter=mod.check_body(fd,h,r if ix<106 else None)
            st=os.fstat(fd)
            assert (fact['bytes'],fact['sha256'])==(r['bytes'],r['sha256'])
            assert st.st_nlink==r.get('links',1) and not st.st_file_attributes&0x400
            assert fact['identity'] not in seen and p not in held
            seen.add(fact['identity'])
            held[p]=(fd,h,fact['identity'],fact['bytes'],st.st_mtime_ns,st.st_nlink)
            rows.append(dict(path=str(p),**fact,**meter,links=st.st_nlink))
        assert len(held)==112 and len(stack.closed)==0
        ready=seal('custody.ready.json',dict(actor=os.getpid(),component=reference(script),candidate=build['worktree'],
            intent=intent,runtime_count=106,extra_count=6,records=rows,at=time.perf_counter_ns()))
        record['ready']=ready
        with subprocess.Popen([str(python),'-I','-S','-B','-u','-X','utf8',str(script),'--local-backing-only'],
                stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,close_fds=True) as child:
            birth=stamp(child)
            birth_receipt=seal('outside.birth.json',dict(intent=intent,birth=birth,at=time.perf_counter_ns()))
            record['birth']=birth_receipt
            try:out,err=child.communicate(timeout=25)
            except subprocess.TimeoutExpired:
                record['initial_timeout']=seal('outside.timeout.json',dict(state='UNKNOWN_NO_RETRY',birth=birth_receipt,
                    sources_held=len(held),at=time.perf_counter_ns()))
                out,err=child.communicate()
            exit_code=child.returncode
            terminal=stamp(child)
            end=time.perf_counter_ns()
            assert birth['created']==terminal['created'] and int(terminal['exited'])>=int(birth['created'])
            stdout=save('outside.stdout.raw',out)
            stderr=save('outside.stderr.raw',err)
            pipe_closed=child.stdout.closed and child.stderr.closed
            record.update(terminal=terminal,exit_code=exit_code,elapsed_ns=end-start,stdout=stdout,stderr=stderr,
                       communicate_returned=True,pipes_closed=pipe_closed,termination_seen_ns=end)
        child._handle.Close()
        record['original_close_returned']=True
        if (d/'local.actual.json').is_file():record['inside']=reference(d/'local.actual.json')
        for fd,h,identity,size,mtime,links in held.values():
            st=os.fstat(fd)
            assert (mod.file_id(h),st.st_size,st.st_mtime_ns,st.st_nlink)==(identity,size,mtime,links)
        assert not stack.closed
        record['all_rechecked_after_terminal']=len(held)
        record['sources_final_ns']=time.perf_counter_ns()
    assert len(stack.closed)==len(set(stack.closed))==len(held)
    record.update(handle_closes=len(stack.closed),close_end_ns=time.perf_counter_ns(),
        body_and_EOF_requested=sum(r['body_and_EOF_requested'] for r in rows),
        file_id_requests=3*24*len(held),body_and_EOF_calls=sum(r['reads'] for r in rows))
    if exit_code==0 and not err and 'initial_timeout' not in record and record['close_end_ns']-start<30_000_000_000:
        record['state']='ORDINARY_IMAGE_COMPARISON_TERMINAL_AND_GUARDS_CONFIRMED'
except BaseException as exc:
    import traceback
    record.update(error=str(exc)[:300],detail=traceback.format_exc()[-1500:])
print(json.dumps([seal('outside.actual.json',record),record['state'],record.get('exit_code'),record.get('detail')]))
if 'out' in globals():print(out.decode('utf8','replace')[-2090:],err.decode('utf8','replace')[-750:])
raise SystemExit(0 if record['state']=='ORDINARY_W_TERMINAL_AND_GUARDS_CONFIRMED' else 2)
