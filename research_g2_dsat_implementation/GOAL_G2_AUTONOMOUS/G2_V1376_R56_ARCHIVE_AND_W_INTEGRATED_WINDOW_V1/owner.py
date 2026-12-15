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
ledger=checked(ROOT/"G2_V1370_PARTIAL_LEDGER_V1.json","2dad73affe8c5fa83fc46018ba8806b03422e00580ab462f71407bafa1032e25")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1370'
assert prior['acceptance']['sha256']=='8793ea7bfb4e70d4536b245025ae4105904ec542a1ef0cc1d5fbd0e56decc802'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
def acc(key):
    x,=[t for k,t in a.items() if key in k]
    return x
def d(n):
    p,=[p for p in ROOT.glob('G2_V'+str(n)+'_*') if p.is_dir()]
    return p
def at(v,name):return (d(v)/name).read_text('utf8')
def make(p):return ref(p,p.read_bytes())
def show(s,i,j):print('\n'.join(f'{n} {t[:190]}' for n,t in enumerate(s.splitlines(),1)if i<=n<=j))
def match(s,terms,lim=13):return [(i,t.strip()[:140])for i,t in enumerate(s.splitlines(),1) if any(k in t for k in terms)][:lim]
def functions(s):return [(x.lineno,x.name)for x in ast.walk(ast.parse(s)) if isinstance(x,(ast.FunctionDef,ast.ClassDef))]

j=acc("r56_V1336")
cat=doc(j['catalogue'])
candidate=doc(j['candidate'])
files={Path(r['path']).name:r for r in candidate['files']}
def code(name):return read(files[name+'.py']).decode()
Ldr,WH,W,Rp=[code(n) for n in ['direct_loader','trusted_h','targeted_validator','root_provider']]
pr=acc("r56_V1310")
win=doc(pr['inputs'])

corrected=acc("r56_V1355")
book=doc(corrected["catalogue"])
prior_group=acc("r56_V1357")
records=doc(prior_group["ordinary"])
roster=doc(doc(corrected["actual"])["originals"])[:111]
assert len(roster)==111 and sum(t['bytes']+1 for t in roster)==24732458

import sys
scope=checked(HERE/'SCOPE.md','110024a8c38415aed9236855b1c55be89a7090cdde4568884c4abdf73fe9beb6')
audit_ref=checked(ROOT/'G2_V1375_R56_ARCHIVE_AND_CONSUMER_BUDGET_V1'/'independent.json','d02447f9cebe27b5fc0c76ee188c4c378e6cea76b2ab11c423141514a06dc1ee')
tariff=doc(audit_ref)
assert tariff['anchor']==ledger and not tariff['ordinary_remaining'] and len(tariff['first_faults'])==7
archive_source=tariff['component'];archive_code=read(archive_source)
price_ref=tariff['source']
price=doc(price_ref)
assert price_ref['sha256']=='91a9a4489e7a301a2a5ac8c34a41b208d4eaaed1b23051fe119f0f661854b478' and price['ordinary_remaining']==0 and price['held']==price['released']==123
corpus=doc(price['inputs'])
grefs=corpus['group_inputs']
members=corpus['members']
assert corpus['catalogue']==corrected['catalogue'] and corpus['active_staged']==j['candidate']
assert corpus['checker']['sha256']=='f5d658498cb21c4492d70c895f37b9a3be26a1558115a7614ed2976458a2ff14'
original_control=read(corpus['checker'])
order=('ROOT','H','L','W')
profiles=book['local'];initial=doc(doc(acc("r56_V1353")['actual'])['ready'])['initial']
assert [len(profiles[k])for k in order]==[92,96,102,102] and len(initial)==17
assert all(x in group for group in profiles.values()for x in initial)
assert all(corrected['codec']in v for v in profiles.values())
assert not candidate['formal_loader_enabled'] and not candidate['protected_publication_done'] and not book['approved']
assert not book['execution_authorized'] and b'_QUALIFIED_LOADER_READY = False' in read(files['direct_loader.py'])
assert all(x['identity'] and x['sha256'] for x in roster) and len({x['identity']for x in roster})==111
assert all(x['bytes']==Path(x['path']).stat().st_size and x['links']==Path(x['path']).stat().st_nlink for x in roster)
assigned={}
for k in order:
    share={t['path']:t for g in members[k] for t in grefs[g]}
    matched=[t for t in profiles[k] if t['path'] in share]
    assert all(x==share[x['path']] and x not in initial for x in matched)
    assert len(matched)==(67 if k=='ROOT' else 75) and len(share)-len(matched)==4
    others=[t for t in profiles[k]if t not in matched and t not in initial]
    assert corrected['codec'] in others
    assigned[k]=dict(grouped_count=len(matched),grouped_bytes=sum(x['bytes']+1 for x in matched),
        ungrouped_count=len(others),ungrouped_bytes=sum(x['bytes']+1 for x in others))
assert sum(x['grouped_bytes']for x in assigned.values())==6266448
old_run=acc('r56_V1353')
assert old_run['state']=='UNKNOWN_NO_RETRY' and old_run['ordinary_remaining']==0
old_header=doc(doc(old_run['actual'])['intent'])
assert old_header['owner']['sha256']=='7f06f325a43e395288b4f80d5dbd7ab0c0ffbdebf9e60c7c5e5a8e6dc56090c9'
assert old_header['script']['sha256']=='ccff15f8861ecc00cd9b89c74c6b4d674252319ae86e34768413bf019a97984e'
template=read(old_header['script']).decode()
owner_template=read(old_header['owner']).decode()
original_owner=read(win['owner']).decode()
helper=win['helper'];kernel_source=win['kernel']
assert helper['sha256']=='a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c'
assert win['owner']['sha256']=='e0feed5c58d7abce2d7689d5e2c5c604282f83e2dd8b17eb4ee2e2bf750f4beb'
assert kernel_source['sha256']=='55663d9d8389e63ad738592f48a4ea73a35bbb5152f08740401502ee07e0b36d'
read(helper);read(kernel_source)
matrix=checked(ROOT.parent/'2026-11-17_r54'/'R54_EIGHT_RESOURCE_ADMISSION_MATRIX.json','abad9393e4b3dd4982cfd386062c4b36eec18f62385dab8a9db64244df7feb08')
r2=doc(matrix)['rows'][1]
assert r2['approved_limit']is None and r2['proposed_limit']['inner_R52_proposal']['parent_win32_calls']==4096
limits={**win['limits'],'win32':2048}
assert limits==dict(io=10000,faults=37,callbacks=66,trace=20480,milestones=1280,directories=22,payload=2097152,win32=2048,handles=16)
job_settings=win['R5']
assert job_settings==dict(flags=0x308,active=4,per_process=134217728,aggregate=268435456,ws_min=204800,ws_max=67108864)
public={**win['public'],'candidate':files['targeted_validator.py']}
image=Path(win['python']);cwd=Path(win['cwd'])
assert cwd==ROOT.parent.parent/'auth-lifecycle' and image==Path(corpus['interpreter'])
assert corpus['abi']==files['g2_platform_abi.cp312-win_amd64.pyd']
def method(src,key):return next(q for q in ast.parse(src).body if getattr(q,'name',None)==key)
def part(t,k):return ast.get_source_segment(t,method(t,k))

import zlib
inputs=checked(HERE/'frozen.json','f28f4d58ca2ed16e311b85f9385658af49456253b8a40ed0db1e06a7d33867f1')
spec=doc(inputs)
assert spec['scope']==scope and spec['anchor']==ledger and spec['stage']==j['candidate'] and spec['catalogue']==corrected['catalogue']
assert spec['reader_qualification']==price_ref and spec['holder_qualification']==audit_ref
assert not spec['policy_approved'] and spec['grant']is None and not spec['formal_dispatch_allowed']
assert spec['limits']==limits and spec['job']==job_settings and spec['quota_each']==1 and spec['matrix']==matrix
assert spec['planned_consumer_intersection']==assigned and spec['archive']==archive_source and spec['primary_count']==111
assert read(spec['checker'])==original_control
read(spec['builder'])
script=spec['script']
code=read(script).decode()
for subject in ('workload','owner_budget','drain','launch','role_launch','census','Local','restrict'):
    assert ast.dump(method(template,subject))==ast.dump(method(code,subject))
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

archive=types.ModuleType('data_only_archive')
archive.__file__=archive_source['path']
exec(compile(archive_code,archive.__file__,'exec',dont_inherit=True),archive.__dict__)

def done(x):
    return {n:x[n] for n in ('path','bytes','sha256','identity')}
def packed_setup(stack,held,owner,until,intent):
    payload=HERE/'actual'
    payload.mkdir()
    bag=archive.ArchiveWindow(payload,mod,stack)
    origins={t['path']:t for t in roster}
    seen=set()
    archives={}
    for key in ('A','B'):
        class Collector:
            def __init__(self):
                self.z=zlib.compressobj(9)
                self.data=bytearray()
            def write(self,b):
                self.data.extend(self.z.compress(b))
                assert len(self.data)<=corpus['stream_proofs'][key]['profile'][3]
                return len(b)
        encoder=Collector()
        for record in grefs[key]:
            assert record['path'] not in seen and record['path'] in origins
            target=Path(record['path'])
            assert not target.lstat().st_file_attributes&0x400
            fd,h=mod.original_source(stack,target)
            facts,bill=mod.check_body(fd,h,record,copy=encoder)
            st=os.fstat(fd)
            assert st.st_nlink==1
            held.append((fd,h,dict(path=str(target),**facts,**bill,links=1,mtime=st.st_mtime_ns)))
            seen.add(record['path'])
        encoder.data.extend(encoder.z.flush())
        archives[key]=bag.store(key,bytes(encoder.data),price['streams'][key]['stream'])
    assert len(seen)==79 and len(bag.originals)==2
    for fd,h,r in bag.originals:
        assert r['read_requested']==r['bytes']+1 and r['state']=='DATA_CHECKED_ORIGINAL_HELD'
        held.append((fd,h,{**done(r),'links':1,'mtime':r['mtime'],'body_and_EOF_requested':r['read_requested'],'reads':len(r['reads'])}))
    for t in roster:
        if t['path']not in seen:guard(stack,held,Path(t['path']),t)
    assert len(held)==113
    known={Path(row['path']):row for _,_,row in held}
    for item in [script,owner,helper,scope,inputs,j['candidate'],kernel_source,corrected['catalogue'],spec['builder'],
                 spec['checker'],archive_source,*public.values()]:
        p=Path(item['path'])
        if p in known:assert known[p]['sha256']==item['sha256'] and known[p]['bytes']==item['bytes']
        else:
            guard(stack,held,p,item)
            known[p]=item
    control=save('group_control.json',dict(schema='g2-r56-current-ab-data/1',scope=scope,holder=doc(intent)['holder'],
        eligible=False,fixture_only=True,role_starts=0,groups=grefs,archives=archives,end=until))
    assert control['bytes']<=49152
    guard(stack,held,Path(control['path']),control)
    catalogues={}
    for role in order:
        cert=save(role+'.catalogue.json',dict(role=role,formal_dispatch_allowed=False,ordinary=True,rows=profiles[role]))
        catalogues[role]=cert
        guard(stack,held,Path(cert['path']),cert)
    recheck(held)
    all_rows=[r for _,_,r in held]
    assert len(all_rows)==len({r['identity']for r in all_rows})
    conf=dict(intent=intent,holder=doc(intent)['holder'],physical=all_rows,catalogues=catalogues,
        public=public,files=files,initial=initial,limits=limits,deadline_ns=until,python=str(image),cwd=str(cwd),
        script=script,abi=files['g2_platform_abi.cp312-win_amd64.pyd']['path'],held_at=now(),formal_role_starts=0,
        scope=scope,ordered=corpus['ordered_identity_sha256'],group_control=control,group_checker=spec['checker'])
    ready=save('ready.json',conf)
    guard(stack,held,Path(ready['path']),ready)
    return ready,conf,bag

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
    assert __debug__ and sys.argv[1:]==['--single-integrated-window'] and not (HERE/'actual').exists() and not live.exists() and not ctypes.windll.shell32.IsUserAnAdmin()
    owner=ref(Path(__file__),Path(__file__).read_bytes())
    holder=pair(N(pid=os.getpid(),_handle=-1))
    begin=now()
    deadline=begin+90_000_000_000
    live.mkdir()
    purpose=save('outside.intent.json',dict(anchor=ledger,inputs=inputs,scope=scope,owner=owner,script=script,holder=holder,
      begin=begin,deadline=deadline,one_batch=1,maximum_ordinary_children=4,formal_role_starts=0,automatic_retries=0))
    result=dict(schema='g2-v1376-live-grouped-catalogue-and-same-W/1',anchor=ledger,intent=purpose,state='UNKNOWN_NO_RETRY',
        offers={},reports={},ordinary_remaining=0,automatic_retries=0,formal_R56_starts=0,formal_native_starts=0,
        formal_native_remaining=1,protected_writes=0,formal_dispatch_allowed=False)
    stack=Handles()
    held=[]
    try:
        try:
            with stack:
                ready,conf,bag=packed_setup(stack,held,owner,deadline,purpose)
                result['ready']=ready
                try:run_tree(ready,conf,stack,held,deadline,result)
                finally:
                    recheck(held)
                    assert bag.finish()==2
                    result['archives']=save('archive-hold.json',dict(terminal=bag.state,items=bag.receipts,at=now()))
                    result['last_identity_ns']=now()
                    result['held_records']=save('originals.json',[r for fd,h,r in held])
        finally:
            result.update(held=len(held),released=len(stack.closed),closed_ns=now())
        assert len(held)==len(stack.closed) and result['closed_ns']<deadline
        seen={k:doc(result['reports'][k+'.actual.json']) for k in order}
        assert all(x['group_receipt']['state']=='DATA_VERIFIED_ONLY' for x in seen.values())
        assert seen['L']['used']['win32']+seen['W']['used']['win32']<=4096
        result['state']='ORDINARY_INTEGRATED_ARCHIVE_AND_W_RETURNED'
    except BaseException:
        import traceback
        result['issue']=traceback.format_exc()[-2400:]
    rec=save('outside.actual.json',result)
    print(json.dumps([rec,result['state'],result.get('issue'),result.get('issue_at_gate')]))
    return 2 if 'issue' in result else 0
if __name__=='__main__':raise SystemExit(main())
