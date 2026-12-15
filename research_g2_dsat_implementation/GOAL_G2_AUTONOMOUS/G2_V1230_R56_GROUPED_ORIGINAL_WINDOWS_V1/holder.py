"""Local read-only comparison on frozen sources, excluding validation entries."""
import ctypes, time,zlib,subprocess,sys,types
from ctypes import wintypes
from contextlib import ExitStack
from hashlib import sha256
import json
import os
from pathlib import Path


def digest(data):
    return sha256(data).hexdigest()


def ref(path, data):
    return {"path": str(path.resolve()), "bytes": len(data), "sha256": digest(data)}


def checked(path, expected):
    data = path.read_bytes()
    assert digest(data) == expected, path
    return ref(path, data)


def read(info):
    path = Path(info["path"])
    body = path.read_bytes()
    assert all(info[k] == v for k, v in ref(path, body).items()), path
    return body


def doc(info):
    return json.loads(read(info))


def encode(obj):
    return (json.dumps(obj, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def create(path, data):
    with path.open("xb") as stream:
        assert stream.write(data) == len(data)
        stream.flush()
        os.fsync(stream.fileno())
    assert path.read_bytes() == data


ROOT=Path(__file__).resolve().parent.parent
HERE=Path(__file__).resolve().parent
ledger=checked(ROOT/"G2_V1225_PARTIAL_LEDGER_V1.json","6e5027e8392495b62facc5d86a3cf1eb2ed981a56c75f2b03ccd94df931067c0")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1225'
assert prior['acceptance']['sha256']=='57321a81d255b385e0a049345698a441881ef6de46678a6ce686cad4fe457cba'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError("assertions required")
directory=ROOT/'G2_V1229_R56_GROUPED_VERIFICATION_INPUTS_V1'
pinned=checked(directory/'public_groups.json','de5d96e673de42f3b984bea5abaf978f295c92d430814d0151da08005c28dda3')
control=doc(pinned)
assert control['anchor']==ledger and control['staged']==a['r56_V1221_to_V1223_image_profile_and_staged_set']['prepared_only']
program=checked(HERE/'reader.py','34d262fbc024d62c62c42f36a12d77dea6a3d2811d7a9b10714f4ecef2532309')
checker=checked(directory/'verify_only.py','6e3958e8692474b03cbc5dd5524ec17bfc4c7e25ef9ef01a8dff49acdeb16634')
codec=types.ModuleType('_bounded_group_check')
exec(compile(read(checker),checker['path'],'exec'),codec.__dict__)
catalogue=doc(control['original'])
abi,=[r for r in catalogue['source_rows'] if r['path'].endswith('g2_platform_abi.cp312-win_amd64.pyd')]
assert abi['sha256']=='6958505a12a4ed288a32a346cf2ae9a437c72d8d1a1a69728e55e09e6da62079'
runtime={Path(t['path']):t for t in control['sources']}
by_id={t['identity']:t for t in runtime.values()}
assert len(by_id)==len(runtime)==110 and abi['identity'] not in by_id
selected=set()
for key,group in control['profiles'].items():
    codec.validate(key,group['rows'])
    for row in group['rows']:
        orig=by_id[row['identity']]
        assert all(row[k]==orig[k] for k in row) and orig['links']==1
        assert orig['identity'] not in selected
        selected.add(orig['identity'])
assert len(selected)==80
holder=control['helper']
assert holder['sha256']=='a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c'
support=types.ModuleType('_retained_read_only')
support.__file__=holder['path']
exec(compile(read(holder),holder['path'],'exec'),support.__dict__)
python=Path(r'D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V2\python.exe')
assert runtime[python]['sha256']=='50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869'
api=ctypes.WinDLL('kernel32.dll',use_last_error=True)
api.GetProcessTimes.argtypes=[wintypes.HANDLE]+[ctypes.POINTER(ctypes.c_ulonglong)]*4
api.GetProcessTimes.restype=wintypes.BOOL
api.GetProcessId.argtypes=[wintypes.HANDLE]
api.GetProcessId.restype=wintypes.DWORD
def stamp(child):
    values=[ctypes.c_ulonglong() for _ in range(4)]
    handle=wintypes.HANDLE(int(child._handle))
    assert api.GetProcessTimes(handle,*(ctypes.byref(t) for t in values))
    assert api.GetProcessId(handle)==child.pid
    return dict(pid=child.pid,created=str(values[0].value),exited=str(values[1].value))
class Holder(ExitStack):
    def __init__(self):
        super().__init__()
        self.returns=[]
    def callback(self,fn,*args,**kwargs):
        assert fn is os.close and len(args)==1 and not kwargs
        def finish(fd):
            fn(fd)
            self.returns.append(fd)
        return super().callback(finish,*args)
class Peak(ctypes.Structure):
    _fields_=[('cb',wintypes.DWORD),('faults',wintypes.DWORD)]+[(n,ctypes.c_size_t) for n in
        ('peak_working','working','peak_paged','paged','peak_non_paged','non_paged','pagefile','peak_pagefile')]
mem=api.K32GetProcessMemoryInfo
mem.argtypes=[wintypes.HANDLE,ctypes.POINTER(Peak),wintypes.DWORD]
mem.restype=wintypes.BOOL
def peak(handle):
    m=Peak()
    m.cb=ctypes.sizeof(m)
    if not mem(wintypes.HANDLE(handle),ctypes.byref(m),m.cb):
        return dict(unavailable=ctypes.get_last_error())
    return dict(working_set_peak=m.peak_working,pagefile_peak=m.peak_pagefile)
class Feed:
    def __init__(self,group):
        _,self.expected,_,self.limit,_=codec.PROFILES[group]
        self.encoder=zlib.compressobj(9)
        self.output=bytearray()
        self.plain_size=0
    def write(self,part):
        self.plain_size+=len(part)
        assert self.plain_size<=self.expected
        self.output.extend(self.encoder.compress(part))
        assert len(self.output)<=self.limit
        return len(part)
    def finish(self):
        self.output.extend(self.encoder.flush())
        assert self.plain_size==self.expected and len(self.output)<=self.limit
        return bytes(self.output)
HERE_REAL=HERE/'actual'
def put(name,value):
    wire=value if type(value) is bytes else encode(value)
    f=HERE_REAL/name
    create(f,wire)
    return ref(f,wire)
def write_data(name,data):
    # The data transport and manifest get exactly one counted readback in guard().
    f=HERE_REAL/name
    with f.open('xb',buffering=0) as fd:
        assert fd.write(data)==len(data)
        os.fsync(fd.fileno())
    return ref(f,data)
def guard(stack,row,kind,copy=None):
    path=Path(row['path'])
    fd,h=support.original_source(stack,path)
    actual,meter=support.check_body(fd,h,row if 'identity' in row else None,copy)
    st=os.fstat(fd)
    assert st.st_nlink==row.get('links',1) and not st.st_file_attributes&0x400
    assert row['sha256']==actual['sha256'] and row['bytes']==actual['bytes']
    return fd,h,dict(path=row['path'],kind=kind,**actual,**meter,links=st.st_nlink,mtime=st.st_mtime_ns)
def check_end(originals):
    for fd,h,fact in originals:
        st=os.fstat(fd)
        assert support.file_id(h)==fact['identity'] and st.st_size==fact['bytes']
        assert st.st_nlink==fact['links'] and st.st_mtime_ns==fact['mtime']
def compare(role,due,cfg,originals):
    assert time.perf_counter_ns()<due
    begin=time.perf_counter_ns()
    args=[str(python),'-I','-S','-B','-u','-X','utf8',program['path'],'--ordinary-only',role,str(cfg['bytes']),cfg['sha256']]
    with subprocess.Popen(args,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,close_fds=True) as child:
        born=stamp(child)
        first=put(role+'.birth.json',dict(birth=born,observed=time.perf_counter_ns(),owner=os.getpid(),config=cfg))
        late=False
        try:
            out,err=child.communicate(timeout=max(.05,min(8,(due-time.perf_counter_ns())/1e9)))
        except subprocess.TimeoutExpired:
            late=True
            put(role+'.cutoff.json',dict(first=first,state='UNKNOWN_NO_RETRY',sources=len(originals)))
            out,err=child.communicate()
        terminal=stamp(child)
        peaks=peak(int(child._handle))
        status=child.returncode
        closed=child.stdout.closed and child.stderr.closed
        observed=time.perf_counter_ns()
    child._handle.Close()
    stdout=put(role+'.stdout.raw',out)
    stderr=put(role+'.stderr.raw',err)
    result=put(role+'.terminal.json',dict(birth_record=first,terminal=terminal,original_close_returned=True,
        observed=observed,begin=begin,exit=status,peaks=peaks,streams_closed=closed,stdout_eof=closed,stderr_eof=closed,stdout=stdout,stderr=stderr,late=late))
    assert not late and not err and status==0 and closed and born['exited']=='0' and terminal['created']==born['created']
    assert int(terminal['exited'])>int(terminal['created']) and terminal['pid']==born['pid']
    data=json.loads(out)
    assert data['pid']==born['pid'] and data['owner']==os.getpid() and data['slot']==role
    assert data['control_sha256']==cfg['sha256'] and data['original_IO_set_released']
    assert begin<=data['begin']<=data['end']<=observed<due
    return result
def main():
    assert sys.argv[1:]==['--one-grouped-comparison'] and not HERE_REAL.exists()
    HERE_REAL.mkdir()
    start=time.perf_counter_ns()
    due=start+35_000_000_000
    slots=['ROOT','H','L','W']
    owner=ref(Path(__file__),Path(__file__).read_bytes())
    intent=put('intent.json',dict(scope=ref(HERE/'SCOPE.md',(HERE/'SCOPE.md').read_bytes()),owner=owner,reader=program,
         parent_pid=os.getpid(),inputs=pinned,holder=holder,start=start,deadline_ns=due,ordinary_groups=slots,
         maximum_per_slot=1,formal_role_starts=0,automatic_retries=0))
    output=dict(schema='g2-v1230-grouped-source-ordinary-pair/1',anchor=ledger,intent=intent,state='UNKNOWN_NO_RETRY',
        formal_native_starts=0,formal_native_remaining=1,formal_R56_starts=0,formal_dispatch_allowed=False,
        protected_writes=0,automatic_retries=0,remaining=0,reader_receipts={})
    try:
        with Holder() as stack:
            originals=[]
            groups={}
            for group,profile in control['profiles'].items():
                encoder=Feed(group)
                for row in profile['rows']:
                    originals.append(guard(stack,by_id[row['identity']],'source_'+group,encoder))
                packed=encoder.finish()
                assert len(packed)==profile['compressed_bytes'] and digest(packed)==profile['compressed_sha256']
                archive=write_data(group+'.deflate',packed)
                originals.append(guard(stack,archive,'archive_'+group))
                groups[group]=dict(rows=profile['rows'],archive={**archive,'identity':originals[-1][2]['identity']})
                del packed,encoder
            originals.extend(guard(stack,item,'source_other') for i,item in by_id.items() if i not in selected)
            originals.append(guard(stack,abi,'used_ABI'))
            config=dict(owner=os.getpid(),deadline_ns=due,groups=groups,official_roles=0)
            wire=encode(config)
            assert len(wire)<=49152
            cfg=write_data('control.json',wire)
            originals.append(guard(stack,cfg,'manifest'))
            for item in (program,checker,owner):originals.append(guard(stack,item,'fixture_source'))
            assert len({z['identity'] for _,_,z in originals})==len(originals)==118
            output.update(archives={k:v['archive'] for k,v in groups.items()},manifest=cfg,
                          retained=put('originals.json',[z for _,_,z in originals]))
            check_end(originals)
            output['held_before']=time.perf_counter_ns()
            for role in slots:
                output['reader_receipts'][role]=compare(role,due,cfg,originals)
            assert not stack.returns
            check_end(originals)
            output['held_after']=time.perf_counter_ns()
        assert len(stack.returns)==len(set(stack.returns))==118
        output.update(original_close_returns=len(stack.returns),closed_ns=time.perf_counter_ns(),
                      owner_peaks=peak(-1))
        assert output['closed_ns']<due
        output['state']='OBSERVED_FOUR_GROUPED_ORDINARY_READERS'
    except BaseException as exc:
        import traceback
        output.update(issue=type(exc).__name__,detail=traceback.format_exc()[-1350:])
    saved=put('owner.actual.json',output)
    print(json.dumps([saved,output['state'],list(output['reader_receipts']),output.get('detail')]))
    return 0 if output['state'].startswith('OBSERVED') else 2
if __name__=='__main__':raise SystemExit(main())
