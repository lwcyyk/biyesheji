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

corpus=acc('r56_V1229')
anchor=doc(corpus['readback'])
old=doc(doc(corpus['outside'])['intent'])
scope=checked(HERE/'SCOPE.md','62ebad26dadc78eeb3f3c48ef6e6d5897405c9d2ec5f5e581374d7188513c83a')
assert not book['approved'] and not book['execution_authorized'] and not book['formal_dispatch_allowed']
assert j['candidate']==book['build'] and not candidate['formal_loader_enabled']
assert not corrected['ordinary_remaining'] and not prior_group['ordinary_remaining'] and not records['formal_credit']
assert old['reader']['sha256']=='34d262fbc024d62c62c42f36a12d77dea6a3d2811d7a9b10714f4ecef2532309'
assert anchor['codec']['sha256']=='6e3958e8692474b03cbc5dd5524ec17bfc4c7e25ef9ef01a8dff49acdeb16634'
reader_base=read(old['reader']).decode()
validator=read(anchor['codec']).decode()
def compact(obj):return json.dumps(obj,ensure_ascii=True,sort_keys=True,separators=(',',':')).encode('ascii')
def method(src,name):return next(t for t in ast.parse(src).body if getattr(t,'name',None)==name)
def subset(v):return {k:v[k] for k in ('path','bytes','identity','sha256')}
by_path={Path(z['path']):z for z in roster}
assert len(by_path)==111 and len({z['identity']for z in roster})==111
acquired=doc(corpus['groups'])['profiles']
def rebound(z):
    p=Path(z['path'])
    if p not in by_path:
        assert p.parent.name=='STAGED'
        x=files[p.name]
        p=Path(x['path'])
        assert by_path[p]['sha256']==x['sha256'] and by_path[p]['bytes']==x['bytes']
    else:assert subset(z)==subset(by_path[p])
    assert by_path[p]['links']==1
    return subset(by_path[p])
order=('ROOT','H','L','W')
groups={k:sorted((rebound(z)for z in acquired[k]['rows']),key=lambda x:Path(x['path'])) for k in 'AB'}
proofs={k:tuple(v['profile'])for k,v in records['paired'].items()}
members={k:tuple(t for t in 'AB' if k in acquired[t]['members']) for k in order}
for key,group in groups.items():
    m=proofs[key]
    assert (len(group),sum(z['bytes']for z in group),max(z['bytes']for z in group))==m[:3]
    assert digest(compact(group))==m[4]
assert len({t['identity'] for g in groups.values()for t in g})==79
assert members==dict(ROOT=('A',),H=('A','B'),L=('A','B'),W=('A','B'))
assert corrected['codec']==subset(by_path[Path(corrected['codec']['path'])])
assert all(corrected['codec']in rows for rows in book['local'].values())
assert len(set(z['path'] for z in groups['A']) & {z['path'] for z in groups['B']})==0
exclude={'shutil.py','bz2.py','lzma.py','_compression.py','utf_16_le.py','direct_loader.py','root_provider.py'}
assert all(Path(x['path']).name not in exclude and x['path'].endswith('.py') for g in groups.values()for x in g)
expected=records['paired']
assert expected['A']['verification']['compressed_bytes']==429436
assert sum(x['bytes']+1 for x in groups['A'])-(429436+1)-72*96==1359473
assert sum(z['bytes']+1 for z in groups['A']+groups['B'])==1977906
assert corrected['partial_read']['gap_if_joint']==4248987
abi=files['g2_platform_abi.cp312-win_amd64.pyd']
assert abi['sha256']=='6958505a12a4ed288a32a346cf2ae9a437c72d8d1a1a69728e55e09e6da62079'
for x in candidate['files']:read(x)
assert Path(win['python']) in by_path and by_path[Path(win['python'])]['sha256']=='50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869'

frozen=checked(HERE/'inputs.json','430f73c27089388b7f126367d9f90ec4506dc912d0803f445908c7739cdd0a43')
assembly=doc(frozen)
assert assembly['anchor']==ledger and assembly['scope']==scope and assembly['group_inputs']==groups
assert assembly['stream_proofs']==expected and assembly['catalogue']==corrected['catalogue']
assert assembly['ordinary_only'] and not assembly['execution_authorized'] and assembly['quota_each']==1
assert assembly['helper']==win['helper'] and assembly['measurement_tools']==win['owner']
assert win['helper']['sha256']=='a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c'
assert win['owner']['sha256']=='e0feed5c58d7abce2d7689d5e2c5c604282f83e2dd8b17eb4ee2e2bf750f4beb'
for x in ('reader','checker','helper','measurement_tools','verifier'):read(assembly[x])

from contextlib import ExitStack
from concurrent.futures import ThreadPoolExecutor,wait
import ctypes,types,time,zlib,subprocess,sys,traceback
from ctypes import wintypes
mod=types.ModuleType('_physical')
mod.__file__=win['helper']['path']
exec(compile(read(win['helper']),mod.__file__,'exec',dont_inherit=True),mod.__dict__)
exec(compile(ast.Module([method(read(win['owner']),k)for k in ('Handles','stamp','recheck')],type_ignores=[]),'<working-tree sources>','exec'),globals())
api=ctypes.WinDLL('kernel32.dll',use_last_error=True)
api.GetProcessTimes.argtypes=[wintypes.HANDLE]+[ctypes.POINTER(ctypes.c_ulonglong)]*4
api.GetProcessTimes.restype=wintypes.BOOL
api.GetProcessId.argtypes=[wintypes.HANDLE];api.GetProcessId.restype=wintypes.DWORD
prior_owner=read(old['owner']).decode()
assert old['owner']['sha256']=='492614817339f70f2d7dac32082b59a3708e83f73f89c14a496f5a4397f699f3'
codec=types.SimpleNamespace(PROFILES=proofs)
exec(compile(prior_owner[prior_owner.index('class Peak('):prior_owner.index('def put(')],'<frozen counter and compressor>','exec'),globals())
clock=time.perf_counter_ns
folder=HERE/'actual'
def save(name,value):
    p=folder/name
    raw=value if type(value)==bytes else compact(value)+b'\n'
    create(p,raw)
    return ref(p,raw)
def lock(stack,holds,rec,kind,stream=None):
    p=Path(rec['path'])
    assert not p.lstat().st_file_attributes&0x400
    h,raw=mod.original_source(stack,p)
    facts,cost=mod.check_body(h,raw,rec if 'identity'in rec else None,copy=stream)
    st=os.fstat(h)
    assert st.st_nlink==rec.get('links',1)
    assert facts['sha256']==rec['sha256'] and facts['bytes']==rec['bytes']
    bill=dict(path=str(p),**facts,**cost,kind=kind,mtime=st.st_mtime_ns,links=st.st_nlink)
    holds.append((h,raw,bill))
    return subset(bill)
def setup(stack,holds,owner,caller,limit,run):
    paths=[r['path'] for r in roster]
    packed={}
    checked_keys=set()
    for k,entries in groups.items():
        encoder=Feed(k)
        for row in entries:
            assert row['path']not in checked_keys
            lock(stack,holds,by_path[Path(row['path'])],'primary_'+k,encoder)
            checked_keys.add(row['path'])
        data=bytes(encoder.finish())
        want=expected[k]
        assert len(data)==want['verification']['compressed_bytes'] and digest(data)==want['sha256']
        archive=save(k+'.deflate',data)
        packed[k]=lock(stack,holds,archive,'archive_'+k)
    for t in roster:
        if t['path']not in checked_keys:lock(stack,holds,t,'primary_other')
    assert sum(v[2]['body_and_EOF_requested'] for v in holds if v[2]['kind'].startswith('primary'))==24732458
    for item in [caller,scope,frozen,assembly['reader'],assembly['checker'],assembly['helper'],assembly['measurement_tools'],
                 assembly['verifier'],old['owner']]:
        lock(stack,holds,item,'control')
    shared=dict(schema='g2-r56-current-ab-data/1',fixture_only=True,role_starts=0,eligible=False,
        archives=packed,groups=groups,holder=owner,reader=assembly['reader'],checker=assembly['checker'],abi=abi,
        codec=corrected['codec'],python=win['python'],cwd=win['cwd'],indexes=assembly['source_indices'],paths=paths,end=limit)
    assert len(compact(shared))+1<=49152
    config=save('control.json',shared)
    lock(stack,holds,config,'control')
    assert len(holds)==len({r['identity'] for _,_,r in holds})==123
    recheck(holds)
    run['originals']=save('originals.json',[r for _,_,r in holds])
    run['config']=config
    run['ready']=clock()
    return config
def signal(ch,obj):
    data=compact(obj)+b'\n'
    assert 0<len(data)<=4096
    assert ch.stdin.write(data)==len(data)
    ch.stdin.flush()
    return len(data)
def collect(ch,slot,first,born,run):
    status=None
    try:
        out,err=ch.communicate()
        last=stamp(ch)
        status=ch.returncode
        eof=dict(stdout=ch.stdout.closed,stderr=ch.stderr.closed)
    finally:
        if ch.poll() is not None:ch._handle.Close()
    raw=first+out
    row=dict(birth=born,original=last,closed=True,exit=status,eof=eof,at=clock(),
        stdout=save(slot+'.stdout.raw',raw),stderr=save(slot+'.stderr.raw',err))
    run['terminals'][slot]=save(slot+'.terminal.json',row)
    assert last['pid']==doc(born)['original']['pid'] and {**last,'exited':'0'}==doc(born)['original']
    assert int(last['exited'])>int(last['created']) and all(eof.values()) and max(len(raw),len(err))<=262144
def window(owner,conf,limit,held,run):
    children={};births={};futures={};lines={};messages={};pending={}
    caught=None
    with ThreadPoolExecutor(max_workers=4) as pool:
        try:
            for role in order:
                assert clock()<limit
                args=[win['python'],'-I','-S','-B','-u','-X','utf8',assembly['reader']['path'],'--one-reader',role,conf['sha256']]
                child=subprocess.Popen(args,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                    bufsize=0,close_fds=True,cwd=win['cwd'],env={'SystemRoot':r'C:\Windows','WINDIR':r'C:\Windows'},creationflags=8)
                children[role]=child
                born=stamp(child)
                recipient={k:born[k]for k in ('pid','created')}
                assert born['exited']=='0'
                process=dict(holder=owner,recipient=recipient)
                ticket=digest(compact([role,conf['sha256'],process,limit]))
                request=dict(role=role,config=conf,process=process,end=limit,ticket=ticket)
                births[role]=save(role+'.birth.json',dict(intent=run['intent'],original=born,request=request,at=clock()))
                futures[role]=pool.submit(child.stdout.readline,4097)
                run['inputs'][role]=signal(child,request)
            _,missing=wait(list(futures.values()),timeout=max(.1,(limit-clock())/1e9))
            if missing:
                run['cutoff']=save('cutoff.json',dict(at=clock(),state='UNKNOWN_NO_RETRY',waiting=[n for n,f in futures.items()if f in missing]))
                raise TimeoutError('READERS_WAIT')
            for role,f in futures.items():
                line=f.result();lines[role]=line
                assert len(line)<=4096 and line.endswith(b'\n'),role
                msg=json.loads(line)
                req=doc(births[role])['request']
                assert msg['ticket']==req['ticket'] and msg['role']==role and msg['process']==req['process']
                assert msg['state']=='BODIES_VERIFIED_ORIGINALS_HELD' and len(msg['proof'])==64
                messages[role]=msg
            now=clock()
            recheck(held)
            live={}
            for slot,ch in children.items():
                check=stamp(ch)
                assert ch.poll() is None and check==doc(births[slot])['original'] and check['exited']=='0'
                live[slot]=dict(original=check,peak=peak(ch._handle),at=clock())
            assert len({v['original']['pid']for v in live.values()})==4
            observed=clock()
            assert max(m['at'] for m in messages.values())<=now<=observed<limit
            checksums={role:q['proof']for role,q in messages.items()}
            for role,q in messages.items():
                pending[role]=dict(role=role,ticket=q['ticket'],members=checksums,observed=observed,data_release_only=True)
            run['common']=save('common.json',dict(holders=live,ready=messages,release=pending,begin=now,end=observed,checked=len(held)))
            recheck(held)
            for role,ch in children.items():
                assert stamp(ch)==live[role]['original']
                run['release'][role]=signal(ch,pending[role])
        except BaseException:
            caught=traceback.format_exc()[-1300:]
        finally:
            for name,ch in children.items():
                try:ch.stdin.close()
                except OSError:pass
                ch.stdin=None
            for role,f in futures.items():
                if role not in lines:lines[role]=f.result()
            tasks=[pool.submit(collect,ch,k,lines.get(k,b''),births[k],run) for k,ch in children.items()]
            _,still=wait(tasks,timeout=max(.1,(limit-clock())/1e9))
            if still:run['terminal_cutoff']=save('terminal.cutoff.json',dict(at=clock(),state='UNKNOWN_NO_RETRY'))
            for future in tasks:future.result()
    if caught:raise RuntimeError(caught)
    assert set(run['terminals'])==set(order)
    for k,q in run['terminals'].items():
        term=doc(q)
        assert term['exit']==0 and not read(term['stderr']),read(term['stderr'])[-800:]
        first,last=read(term['stdout']).splitlines()
        t=json.loads(last)
        assert json.loads(first)==messages[k] and t['role']==k and t['release']==pending[k]
        assert t['status']=='DATA_VERIFIED_ONLY' and t['body_identity_order']==assembly['ordered_identity_sha256'][k]
        assert t['at']<term['at']<limit
def main():
    assert __debug__ and not ctypes.windll.shell32.IsUserAnAdmin() and not folder.exists()
    assert sys.argv[1:]==['--single-reader-window']
    caller=make(Path(__file__))
    self_stamp=stamp(types.SimpleNamespace(_handle=-1,pid=os.getpid()))
    owner={k:self_stamp[k]for k in ('pid','created')}
    start=clock();end=start+90_000_000_000
    folder.mkdir()
    intent=save('intent.json',dict(scope=scope,anchor=ledger,owner=caller,holder=owner,frozen=frozen,begin=start,end=end,
        children=4,ordinary_each=1,automatic_retries=0,role_starts=0))
    run=dict(schema='g2-v1371-current-concurrent-data/1',state='UNKNOWN_NO_RETRY',anchor=ledger,intent=intent,inputs={},release={},terminals={},
          ordinary_remaining=0,automatic_retries=0,role_starts=0,formal_R56_starts=0,formal_R47_starts=0,formal_native_starts=0,
          formal_native_remaining=1,protected_writes=0,formal_dispatch_allowed=False,actual_formal_overrun='UNKNOWN')
    held=[];stack=Handles()
    try:
        try:
            with stack:
                cfg=setup(stack,held,owner,caller,end,run)
                try:window(owner,cfg,end,held,run)
                finally:
                    recheck(held)
                    run['final_recheck']=clock()
        finally:run.update(held=len(held),released=len(stack.closed),closed_at=clock())
        assert run['released']==run['held']==123 and run['closed_at']<end
        run['state']='FOUR_CURRENT_SOURCE_READERS_TERMINAL'
    except BaseException:run['issue']=traceback.format_exc()[-2200:]
    rec=save('outside.actual.json',run)
    print(json.dumps([rec,run['state'],run.get('issue'),{k:doc(v)['exit']for k,v in run['terminals'].items()}]))
    return 2 if 'issue'in run else 0
if __name__=='__main__':raise SystemExit(main())
