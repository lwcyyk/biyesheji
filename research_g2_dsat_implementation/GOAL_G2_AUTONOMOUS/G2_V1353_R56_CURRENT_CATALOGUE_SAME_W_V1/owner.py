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
ledger=checked(ROOT/"G2_V1350_PARTIAL_LEDGER_V1.json","20d873d67cfcd5c4c3ad309b3942236b58c3060aca1ec3b7fefd0da7f795f498")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1350'
assert prior['acceptance']['sha256']=='55ed3fb7d96d22b59b93590b5ccc52eb5201c9d155936a46284b31b6bf99141d'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast,sys
assert __debug__
suite=a['r56_V1336_V1339_single_metadata_and_current_profile']
est=doc(suite['independent'])
staged=doc(suite['candidate'])
assert est['build']==suite['candidate'] and staged['catalogue']==suite['catalogue']
assert not staged['formal_loader_enabled'] and not staged['protected_publication_done'] and not staged['approved']
assert not suite['formal_R56_starts'] and not est['ordinary_remaining']
past=a['r56_V1310_to_V1312_ordinary_nested_job_and_same_W']
src=doc(past['inputs'])
oldrun=doc(past['actual'])
oldintent=doc(oldrun['intent'])
assert oldrun['ordinary_remaining']==0 and oldrun['held']==oldrun['released']==134
owner_template=read(oldintent['owner']).decode()
test_template=read(oldintent['script']).decode()
assert oldintent['owner']['sha256']=='9fa30aa9a6585e894c9e4ec80f104dae618f10bc9db67237645e22a9fc322015'
assert oldintent['script']['sha256']=='36216ae2afd7afec84faa1aa685eab06fc22cc5059e7c6a5f37118a31f01104e'
original_owner=read(src['owner']).decode()
kernel_source=src['kernel'];helper=src['helper']
read(kernel_source);read(helper)
initial_run=doc(oldrun['ready'])
oldfiles=initial_run['files']
files={Path(t['path']).name:t for t in staged['files']}
assert set(files)==set(oldfiles) and len(files)==22
for n,x in files.items():
    read(x)
    assert x['parent_sha256']==oldfiles[n]['sha256']
assert b'_QUALIFIED_LOADER_READY = False' in read(files['direct_loader.py'])
catalog=doc(suite['catalogue'])
assert not catalog['approved'] and not catalog['execution_authorized'] and not catalog['formal_dispatch_allowed']
profiles=catalog['local']
order=('ROOT','H','L','W')
assert [len(profiles[k]) for k in order]==[91,95,101,101] and profiles['L']==profiles['W']
rows={x['path']:x for group in profiles.values() for x in group}
held_map={x['path']:x for x in doc(doc(suite['actual'])['held_originals'])}
current=[]
def simple(x):
    return {k:x[k] for k in ('path','identity','bytes','sha256')}
for item in initial_run['physical'][:110]:
    p=Path(item['path'])
    if p.parent==Path(oldfiles['direct_loader.py']['path']).parent:
        new=files[p.name]
        replacement=rows.get(new['path'],held_map.get(new['path']))
        assert replacement and all(new[k]==replacement[k] for k in ('path','bytes','sha256'))
        current.append({**simple(replacement),'links':1})
    else:current.append({**simple(item),'links':item['links']})
assert len(current)==len(set(x['identity'] for x in current))==110
full={x['path']:x for x in current}
assert all(simple(full[x['path']])==simple(x) for v in profiles.values() for x in v)
initial=[]
for i in initial_run['initial']:
    r=Path(i['path'])
    target=files[r.name]['path'] if r.name in files else str(r)
    initial.append(simple(full[target]))
assert len(initial)==17 and all(x in v for v in profiles.values() for x in initial)
image=Path(src['python']);cwd=Path(src['cwd'])
assert cwd==ROOT.parent.parent/'auth-lifecycle' and cwd.is_dir() and full[str(image)]['sha256']=='50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869'
public={**src['public'],'candidate':files['targeted_validator.py']}
for x in public.values():read(x)
limits=src['limits'];job_settings=src['R5']
assert limits==dict(io=10000,faults=37,callbacks=66,trace=20480,milestones=1280,directories=22,payload=2097152,win32=1024,handles=16)
assert job_settings==dict(flags=0x308,active=4,per_process=134217728,aggregate=268435456,ws_min=204800,ws_max=67108864)
def localref(path):
    return ref(path,path.read_bytes())
def method(src,key):
    return next(n for n in ast.parse(src).body if getattr(n,'name',None)==key)

scope=checked(HERE/'SCOPE.md','cbabb4e88f2e9842d0c52082e5ffa43249a92f7c4f3d4fb697fd8e7990c724ca')
inputs=checked(HERE/'inputs.json','ccfb0ac5478f345d9cc803ba79c17526b79466d95e3ebc12772d7681f0189e6a')
spec=doc(inputs)
read(spec['source'])
script=spec['script']
assert spec['anchor']==ledger and spec['scope']==scope and spec['build']==suite['candidate'] and spec['catalogue']==suite['catalogue']
assert spec['initial']==initial and spec['originals']==current and spec['R5']==job_settings and spec['limits']==limits
assert spec['public']==public and not spec['formal_dispatch_allowed'] and not spec['approved'] and spec['ordinary_remaining_at_freeze']==1
assert spec['script']['path']==str(HERE/'exercise.py') and spec['template']==oldrun['intent']
code=read(script).decode()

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
    for r in [script,owner,helper,scope,inputs,suite['candidate'],kernel_source,suite['catalogue'],spec['source'],*public.values()]:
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
    assert sys.argv[1:]==['--one-v1337-catalogue'] and not live.exists() and not ctypes.windll.shell32.IsUserAnAdmin()
    owner=ref(Path(__file__),Path(__file__).read_bytes())
    holder=pair(N(pid=os.getpid(),_handle=-1))
    begin=now()
    deadline=begin+90_000_000_000
    live.mkdir()
    purpose=save('outside.intent.json',dict(anchor=ledger,inputs=inputs,scope=scope,owner=owner,script=script,holder=holder,
      begin=begin,deadline=deadline,one_batch=1,maximum_ordinary_children=4,formal_role_starts=0,automatic_retries=0))
    result=dict(schema='g2-v1353-current-catalogue-and-cache/1',anchor=ledger,intent=purpose,state='UNKNOWN_NO_RETRY',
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
