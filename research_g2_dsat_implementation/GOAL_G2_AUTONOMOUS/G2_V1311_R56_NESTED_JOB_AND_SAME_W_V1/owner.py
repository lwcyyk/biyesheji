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
ledger=checked(ROOT/"G2_V1309_PARTIAL_LEDGER_V1.json","4274799a56b4b2647c604f1227c7e505de6fff4ca15a4ae36bb43177c9f08941")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1309'
assert prior['acceptance']['sha256']=='24db34f8a387ddc0aadbff7249df6c63003840c78dfb34dd2af366bd305c62d7'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
if not __debug__:raise RuntimeError('assertions required')
scope=checked(ROOT/'G2_V1310_R56_NESTED_INPUT_WINDOW_V1'/'SCOPE.md','47077eb01c5d080c78eeea8e23ec2fc4dbbb2d66d4c891746d284211e0789368')
old=a['r56_V1276_to_V1280_terminal_mapping_and_W']
suite=a['r56_V1301_to_V1305_extension_request_accounting']
study=doc(a['r56_V1259_to_V1262_late_parent_mapping']['independent'])
assert study['comparisons']['synchronous_then_thread']['first_seen']=='single_thread_active'
assert doc(a['r56_V1257_V1258_nested_prefix_origins']['audit'])['terminal_module_list_contains_unlisted']
assert suite['candidate']['sha256']=='3760ea422395c10cff08ce9baffcc17da0c420938cd24e197ea734ced9a2b96e'
staged=doc(suite['candidate'])
files={Path(x['path']).name:x for x in staged['files']}
assert not staged['formal_loader_enabled'] and not staged['protected_publication_done'] and len(files)==22
for f in files.values():read(f)
assert b'_QUALIFIED_LOADER_READY = False' in read(files['direct_loader.py'])
assert doc(suite['independent'])['measurements']['extension_request_bytes']==43204
batch=doc(old['actual'])
past=doc(batch['ready'])
context=doc(batch['intent'])
assert context['component']['sha256']=='19bba286393305bb61297de17a5a7e4e73b77ee7f501cbbbf0392abf5d83da0d'
assert context['owner']['sha256']=='e0feed5c58d7abce2d7689d5e2c5c604282f83e2dd8b17eb4ee2e2bf750f4beb'
original_exercise=read(context['component']).decode()
original_owner=read(context['owner']).decode()
helper=doc(context['prior_inputs'])['helper']
assert helper['sha256']=='a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c'
kernel_source=checked(ROOT/'G2_V657_NATIVE_R5_LIVE_JOB_CONTROLS_V1'/'run_r5_probe.py','55663d9d8389e63ad738592f48a4ea73a35bbb5152f08740401502ee07e0b36d')
read(helper)
recent=doc(suite['actual'])
current=doc(recent['ready'])['originals'][:110]
assert len(current)==110 and len({r['identity'] for r in current})==110
index={Path(r['path']):r for r in current}
def substitute(path):
    p=Path(path)
    if p.parent==Path(past['files']['direct_loader.py']['path']).parent:
        p=Path(files[p.name]['path'])
    return p
for p in past['physical'][:110]:
    x=index[substitute(p['path'])]
    if x['path']==p['path']:assert all(x[k]==p[k] for k in ('bytes','identity','sha256'))
    else:assert files[Path(x['path']).name]['parent_sha256']==p['sha256']
assert sum(r['body_and_EOF_requested'] for r in current)==24731436
def minimum(rows):return [{k:r[k] for k in ('path','identity','bytes','sha256')} for r in rows]
order=('ROOT','H','L','W')
profiles={role:minimum(index[substitute(x['path'])] for x in doc(past['catalogues'][role])['rows']) for role in order}
initial=minimum(index[substitute(x['path'])] for x in past['initial'])
assert len(initial)==17 and [len(x) for x in profiles.values()]==[91,93,99,99]
assert all(all(x in profile for x in initial) for profile in profiles.values())
assert profiles['W']==profiles['L']
image=Path(past['python'])
assert image==Path(r'D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V2\python.exe') and index[image]['sha256']=='50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869'
cwd=ROOT.parent.parent/'auth-lifecycle'
assert cwd.is_dir()
public={**past['public'],'candidate':files['targeted_validator.py']}
for item in public.values():read(item)
limits=past['limits']
assert limits==dict(io=10000,faults=37,callbacks=66,trace=20480,milestones=1280,directories=22,payload=2097152,win32=1024,handles=16)
job_settings=dict(flags=0x308,active=4,per_process=134217728,aggregate=268435456,ws_min=204800,ws_max=67108864)

inputs=checked(ROOT/'G2_V1310_R56_NESTED_INPUT_WINDOW_V1'/'inputs.json','850322988fff75d6116dd233653d762244675baa072b357d70dba3c94621e137')
spec=doc(inputs)
assert spec['anchor']==ledger and spec['scope']==scope and spec['roles']==profiles and spec['initial']==initial
assert spec['physical']==recent['ready'] and spec['build']==suite['candidate'] and spec['R5']==job_settings
assert not spec['approved'] and not spec['formal_dispatch_allowed'] and spec['quota']==1
read(spec['source'])

script=checked(ROOT/'G2_V1311_R56_NESTED_JOB_AND_SAME_W_V1'/'exercise.py','36216ae2afd7afec84faa1aa685eab06fc22cc5059e7c6a5f37118a31f01104e')
code=read(script).decode()
def method(src,key):
    return next(n for n in ast.parse(src).body if getattr(n,'name',None)==key)
for name in ('owner_budget','workload','stamp','wire','census'):
    assert ast.dump(method(code,name))==ast.dump(method(original_exercise,name))

import ctypes,types,sys,subprocess,time,msvcrt,_winapi
from ctypes import wintypes as wt
from contextlib import ExitStack
from types import SimpleNamespace as N
def require(ok,reason):
    if not ok:raise RuntimeError(reason)
def extract(source,names):
    nodes=[method(source,k) for k in names]
    exec(compile(ast.Module(nodes,type_ignores=[]),'<pinned local definitions>','exec',dont_inherit=True),globals())
mod=types.ModuleType('_locked_regular_files')
mod.__file__=helper['path']
exec(compile(read(helper),mod.__file__,'exec',dont_inherit=True),mod.__dict__)
extract(read(kernel_source),('Basic','Extended','kernel_calls'))
extract(original_owner,('Handles','guard','recheck','save','stamp'))
extract(code,('wire','signal','drain','command'))
LIVE=live=HERE/'observations'
api=ctypes.WinDLL(r'C:\Windows\System32\kernel32.dll',use_last_error=True)
wintypes=wt
class Memory(ctypes.Structure):
    _fields_=[('size',wt.DWORD),('faults',wt.DWORD)]+[(n,ctypes.c_size_t) for n in
        ('peak_ws','working_set','peak_paged_pool','paged_pool','peak_nonpaged_pool','nonpaged_pool','pagefile','peak_pagefile','private')]
class ProcessList(ctypes.Structure):
    _fields_=[('assigned',wt.DWORD),('listed',wt.DWORD),('ids',ctypes.c_size_t*8)]
def declare(name,result,*args):
    fn=getattr(api,name)
    fn.argtypes=list(args);fn.restype=result
    return fn
declare('GetProcessTimes',wt.BOOL,wt.HANDLE,*([ctypes.POINTER(ctypes.c_ulonglong)]*4))
declare('GetProcessId',wt.DWORD,wt.HANDLE)
declare('K32GetProcessMemoryInfo',wt.BOOL,wt.HANDLE,ctypes.POINTER(Memory),wt.DWORD)
declare('SetProcessWorkingSetSizeEx',wt.BOOL,wt.HANDLE,ctypes.c_size_t,ctypes.c_size_t,wt.DWORD)
declare('QueryFullProcessImageNameW',wt.BOOL,wt.HANDLE,wt.DWORD,wt.LPWSTR,ctypes.POINTER(wt.DWORD))
K=kernel_calls()
now=time.perf_counter_ns
def ok(value):
    if not value:raise ctypes.WinError(ctypes.get_last_error())
def pair(obj):
    x=stamp(obj)
    assert x['exited']=='0'
    return {k:x[k] for k in ('pid','created')}
def pidlist(job):
    p=ProcessList()
    size=wt.DWORD()
    ok(K.QueryInformationJobObject(job,3,ctypes.byref(p),ctypes.sizeof(p),ctypes.byref(size)))
    assert 0<=p.assigned==p.listed<=4
    return sorted(int(p.ids[j]) for j in range(p.listed))
def snapshot(job):
    out=Extended();length=wt.DWORD()
    ok(K.QueryInformationJobObject(job,9,ctypes.byref(out),ctypes.sizeof(out),ctypes.byref(length)))
    assert length.value==ctypes.sizeof(out)
    sample=dict(flags=out.basic.flags,active=out.basic.active,per_process=out.process_limit,aggregate=out.job_limit)
    assert all(value==job_settings[k] for k,value in sample.items())
    return dict(**sample,peak_job=out.peak_job,peak_process=out.peak_process,members=pidlist(job),at=now())
def make_job(stack):
    job=K.CreateJobObjectW(None,None)
    ok(job)
    stack.callback(_winapi.CloseHandle,job)
    cfg=Extended()
    cfg.basic.flags=job_settings['flags'];cfg.basic.active=job_settings['active']
    cfg.process_limit=job_settings['per_process'];cfg.job_limit=job_settings['aggregate']
    ok(K.SetInformationJobObject(job,9,ctypes.byref(cfg),ctypes.sizeof(cfg)))
    return job
def check_handle(process,job,expected):
    h=int(process._handle)
    assert pair(process)==expected
    member=wt.BOOL()
    ok(K.IsProcessInJob(h,job,ctypes.byref(member)))
    assert member.value
    buf=ctypes.create_unicode_buffer(512)
    size=wt.DWORD(len(buf))
    ok(api.QueryFullProcessImageNameW(h,0,buf,ctypes.byref(size)))
    assert Path(buf.value)==image
    return h
def read_ws(h):
    lo=ctypes.c_size_t();hi=ctypes.c_size_t();flags=wt.DWORD()
    ok(K.GetProcessWorkingSetSizeEx(h,ctypes.byref(lo),ctypes.byref(hi),ctypes.byref(flags)))
    assert lo.value==job_settings['ws_min'] and hi.value==job_settings['ws_max'] and flags.value & 4 and not flags.value & 8
    return dict(minimum=lo.value,maximum=hi.value,flags=flags.value)
def sample(process,job,expected):
    begin=now()
    h=check_handle(process,job,expected)
    ws=read_ws(h)
    m=Memory()
    m.size=ctypes.sizeof(m)
    ok(api.K32GetProcessMemoryInfo(h,ctypes.byref(m),m.size))
    assert pair(process)==expected
    return dict(birth=expected,ws=ws,working_set=m.working_set,private=m.private,peak_ws=m.peak_ws,peak_commit=m.peak_pagefile,
                begin=begin,end=now())
def wait_for(name,root,due):
    checks=0
    while not (LIVE/name).exists():
        checks+=1
        if root.poll() is not None:raise RuntimeError('EARLY_ROOT_END_'+name)
        if now()>=due or checks>6000:raise TimeoutError(name)
        time.sleep(.005)
    return checks
def identify(path):
    return ref(path,path.read_bytes())
def exercise(root,job,job_stack,stack,held,ready,config,result,until,peers):
    touch={}
    prior=config['holder']
    for k,role in enumerate(order):
        polls=wait_for(role+'.born',root,until)
        ticket=identify(live/(role+'.birth.json'))
        birth=doc(ticket)
        info=birth['info'];recipient=info['recipient']
        assert info['role']==role and info['parent']==prior and info['holder']==config['holder'] and birth['ready']==ready
        assert birth['original']=={**recipient,'exited':'0'}
        assert recipient['pid'] not in {t['pid'] for t in touch.values()}
        assert int(recipient['created'])>=int(prior['created'])
        members=sorted([t['pid'] for t in touch.values()]+[recipient['pid']])
        assert members==pidlist(job)
        if role=='ROOT':
            assert recipient==pair(root)
            obj=root
        else:
            h=_winapi.OpenProcess(0x0500,False,recipient['pid'])
            job_stack.callback(_winapi.CloseHandle,h)
            obj=N(pid=recipient['pid'],_handle=h)
        # Only the four members of this test job, before any candidate code.
        h=check_handle(obj,job,recipient)
        ok(api.SetProcessWorkingSetSizeEx(h,job_settings['ws_min'],job_settings['ws_max'],6))
        first=sample(obj,job,recipient)
        peers[role]=obj
        token=digest(wire(info)+role.encode()+bytes.fromhex(ready['sha256']))
        payload=dict(schema='r56-shared-runtime-images/1',role=role,attempt=token,holder=config['holder'],
                     recipient=recipient,certificate=config['catalogues'][role],files=config['initial'])
        raw=wire(payload)
        assert len(raw)<=16384
        offer=save(role+'.offer.raw',raw)
        guard(stack,held,Path(offer['path']),offer)
        recheck(held)
        message=dict(ready=ready,birth=ticket,info=info,attempt=token,offer=offer,member=True,ws=first['ws'],
            initial=first,job=snapshot(job),formal_authority=False,polls=polls,issued=now())
        note=save(role+'.owner.json',message)
        guard(stack,held,Path(note['path']),note)
        result['offers'][role]=note
        assert now()<until and pair(obj)==recipient
        touch[role]=recipient
        prior=recipient
        signal(role+'.issued')
    polls=wait_for('W.at_barrier',root,until)
    mark=identify(live/'W.measured.json')
    state=doc(mark)
    assert state['info']['recipient']==prior and state['used']['faults']==37 and state['used']['callbacks']==66
    read(state['receipt'])
    recheck(held)
    first=snapshot(job)
    window={key:sample(peers[key],job,touch[key]) for key in order}
    last=snapshot(job)
    assert first['members']==last['members']==sorted(t['pid'] for t in touch.values())
    assert state['at']<=first['at']<=last['at']<until
    rec=save('common.json',dict(mark=mark,offers=result['offers'],window=window,before=first,after=last,polls=polls))
    result['common']=rec
    guard(stack,held,Path(rec['path']),rec)
    signal('W.release')
def prepare(stack,held,owner,until,intent):
    paths={Path(r['path']):r for r in current}
    for r in [script,owner,helper,scope,inputs,suite['candidate'],kernel_source,*public.values()]:
        p=Path(r['path'])
        if p in paths:assert paths[p]['sha256']==r['sha256'] and paths[p]['bytes']==r['bytes']
        else:paths[p]=r
    for p,r in paths.items():guard(stack,held,p,r)
    certificates={}
    for role in order:
        book=save(role+'.catalogue.json',dict(role=role,formal_dispatch_allowed=False,ordinary=True,rows=profiles[role]))
        certificates[role]=book
        guard(stack,held,Path(book['path']),book)
    recheck(held)
    all_files=[row for fd,h,row in held]
    assert len(set(r['identity'] for r in all_files))==len(all_files)
    conf=dict(intent=intent,holder=doc(intent)['holder'],physical=all_files,catalogues=certificates,
        public=public,files=files,initial=initial,limits=limits,deadline_ns=until,python=str(image),cwd=str(cwd),
        script=script,abi=files['g2_platform_abi.cp312-win_amd64.pyd']['path'],held_at=now(),formal_role_starts=0)
    ready=save('ready.json',conf)
    guard(stack,held,Path(ready['path']),ready)
    return ready,conf
def run_tree(ready,conf,stack,held,until,results):
    viewers={}
    job_stack=ExitStack()
    with job_stack:
        job=make_job(job_stack)
        results['job_created']=snapshot(job)
        assert results['job_created']['members']==[]
        env={'SystemRoot':r'C:\Windows','WINDIR':r'C:\Windows'}
        started=now()
        assert started<until
        with subprocess.Popen(command(conf,'ROOT',ready),executable=str(image),cwd=str(cwd),env=env,
              stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,close_fds=True,creationflags=8) as root:
            root_stamp=stamp(root)
            info=dict(holder=conf['holder'],parent=conf['holder'],recipient=pair(root),role='ROOT')
            ticket=save('ROOT.birth.json',dict(ready=ready,original=root_stamp,info=info,began=started,observed=now()))
            results['root_birth']=ticket
            sent=0
            issue=None
            try:
                ok(K.AssignProcessToJobObject(job,int(root._handle)))
                results['assigned']=snapshot(job)
                assert results['assigned']['members']==[root.pid]
                signal('ROOT.born')
                sent=root.stdin.write(wire(info))
                root.stdin.close()
                assert sent==len(wire(info))
                exercise(root,job,job_stack,stack,held,ready,conf,results,until,viewers)
            except BaseException:
                import traceback
                issue=traceback.format_exc()[-1800:]
                results['issue_at_gate']=issue
                if not root.stdin.closed:root.stdin.close()
            out,err,bills,late=drain(root,'ROOT',until)
            last=stamp(root)
            status=root.returncode
        root._handle.Close()
        terminal=save('ROOT.terminal.json',dict(birth=ticket,original=last,exit=status,late=late,stdin_bytes=sent,
          stdout=save('ROOT.stdout.raw',out),stderr=save('ROOT.stderr.raw',err),streams=bills,closed=True,observed=now()))
        results['root_terminal']=terminal
        results['job_finished']=snapshot(job)
        results['descendant_stamps']={r:stamp(proc) for r,proc in viewers.items() if r!='ROOT'}
        for leaf in sorted(live.glob('*.actual.json')):
            results['reports'][leaf.name]=identify(leaf)
        assert not issue,issue
        assert not results['job_finished']['members'] and len(viewers)==4 and len(results['reports'])==4
        assert status==0 and not err and not late and last['pid']==root_stamp['pid'] and last['created']==root_stamp['created']
        assert int(last['exited'])>int(last['created']) and all(x['eof'] and not x['overflow'] for x in bills.values())
        assert json.loads(out)['receipt']==results['reports']['ROOT.actual.json']
        for role in order:
            x=doc(results['reports'][role+'.actual.json'])
            assert x['state']=='OBSERVED_TERMINAL_BACKING' and x['proof']['matched']==(19 if role=='W' else 17)
            if role!='ROOT':
                assert doc(identify(live/(role+'.terminal.json')))['original']==results['descendant_stamps'][role]
    results['query_and_job_close_returned']=True

def main():
    assert sys.argv[1:]==['--one-nested-accounting-control'] and not live.exists() and not ctypes.windll.shell32.IsUserAnAdmin()
    owner=ref(Path(__file__),Path(__file__).read_bytes())
    holder=pair(N(pid=os.getpid(),_handle=-1))
    begin=now()
    deadline=begin+90_000_000_000
    live.mkdir()
    purpose=save('outside.intent.json',dict(anchor=ledger,inputs=inputs,scope=scope,owner=owner,script=script,holder=holder,
      begin=begin,deadline=deadline,one_batch=1,maximum_ordinary_children=4,formal_role_starts=0,automatic_retries=0))
    result=dict(schema='g2-v1311-held-tree-ordinary-component/1',anchor=ledger,intent=purpose,state='UNKNOWN_NO_RETRY',
        offers={},reports={},ordinary_remaining=0,automatic_retries=0,formal_R56_starts=0,formal_native_starts=0,
        formal_native_remaining=1,protected_writes=0,formal_dispatch_allowed=False)
    stack=Handles()
    held=[]
    try:
        try:
            with stack:
                ready,conf=prepare(stack,held,owner,deadline,purpose)
                result['ready']=ready
                try:run_tree(ready,conf,stack,held,deadline,result)
                finally:
                    recheck(held)
                    result['last_identity_ns']=now()
                    result['held_records']=save('originals.json',[r for fd,h,r in held])
        finally:
            result.update(held=len(held),released=len(stack.closed),closed_ns=now())
        assert len(held)==len(stack.closed) and result['closed_ns']<deadline
        result['state']='ORDINARY_NESTED_FOUR_AND_W_PROFILE_RETURNED'
    except BaseException:
        import traceback
        result['issue']=traceback.format_exc()[-2400:]
    rec=save('outside.actual.json',result)
    print(json.dumps([rec,result['state'],result.get('issue'),result.get('issue_at_gate')]))
    return 2 if 'issue' in result else 0
if __name__=='__main__':raise SystemExit(main())
