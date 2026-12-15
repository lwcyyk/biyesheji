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
scope=checked(HERE/'SCOPE.md','df2ec875bd231481d178cee55ef6084859689e91b736806cc3d0558208eaca35')
script=checked(HERE/'probe.py','6a45f495955952b44aa68a227b66ee0a9bd18cb1f95b9035041558b8fe07d970')
live_source=checked(ROOT/'G2_V1381_R56_LIVE_INTERPRETER_AND_CODE_JOIN_V1'/'independent.json','d97ae5b85fb348017ba2ea6a537a4289994093e6a6186993c31e7ae8b93a78f4')
credentials=doc(live_source)
current=credentials['previous']
revised=doc(current)
rows=revised['current_physical']
assert len(rows)==114 and revised['previous_failure']['sha256']=='355ba7a1edb39a4a66378cac9ed34cbc5567826f65ca6ff9d31573a7d566d395'
prior_failure=doc(revised['previous_failure'])
assert prior_failure['state']=='UNKNOWN_NO_RETRY' and prior_failure['ordinary_remaining']==0
helper=win['helper']
assert helper['sha256']=='a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c'
assert win['owner']['sha256']=='e0feed5c58d7abce2d7689d5e2c5c604282f83e2dd8b17eb4ee2e2bf750f4beb'
def method(src,key):return next(t for t in ast.parse(src).body if getattr(t,'name',None)==key)
traces=[json.loads(line)for line in read(pr['raw_witness']).splitlines()]
assert len(traces)==20
subject=doc(pr['independent'])
rootpins=Path(pr['raw_witness']['path']).parent
earlypins=Path(prior_failure['W_artifacts'][0]['path']).parent
files1311={Path(v['path']):v for v in subject['inventory']if Path(v['path']).parent.parent==rootpins}
files1376={Path(v['path']):v for v in prior_failure['W_artifacts']}
assert len(files1311)==76 and len(files1376)==8 and sum(x['bytes']for x in files1311.values())==57243
assert len(set(files1311)|set(files1376))==84 and set(files1311).isdisjoint(files1376)
source_names=['r56_descriptor','file_facade','process_facade','direct_sdk']
sources={k:files[k+'.py']for k in source_names}
abi=files['g2_platform_abi.cp312-win_amd64.pyd']
for part in [*sources.values(),abi,files['root_provider.py']]:
    assert any(all(x[k]==part[k]for k in ('path','bytes','sha256')) for x in rows)
    read(part)
calls=method(Rp,'independent_artifacts')
all_names=next(ast.literal_eval(n.value)for n in calls.body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None)=='all_names')
caps=dict(zip(all_names,(4096,2048,4096,12288,4096,1024,1024,8192),strict=True))
assert 'caps = dict(zip(all_names, (4096, 2048, 4096, 12288, 4096, 1024, 1024, 8192)))' in Rp
assert 'entries = protection.api.files.enumerate_directory(directory_handle.value, max_calls=4)' in Rp
assert 'facts, body = protection.api.file_bytes(directory / name, caps[name])' in Rp
variants=[t['variant_id']for t in traces]
assert len(variants)==len(set(variants))==20 and all(t['witness']['observation_complete'] for t in traces)
for x in traces:
    p=rootpins/x['variant_id'].replace('/','__')
    assert p.is_dir() and not p.lstat().st_file_attributes&0x400
    assert {t.name for t in files1311 if t.parent==p}==set(x['witness']['output_charges'])=={q.name for q in p.iterdir()}
assert set(caps)=={t.name for t in files1376}=={q.name for q in earlypins.iterdir()}
assert all(row['bytes']<=caps[p.name] and p.stat().st_nlink==1 for p,row in {**files1311,**files1376}.items())
from contextlib import ExitStack
import ctypes,types,time,subprocess,traceback
from ctypes import wintypes
mod=types.ModuleType('_held')
mod.__file__=helper['path']
exec(compile(read(helper),mod.__file__,'exec',dont_inherit=True),mod.__dict__)
exec(compile(ast.Module([method(read(win['owner']),k) for k in ('Handles','stamp','guard','recheck')],type_ignores=[]),'<held>','exec'),globals())
api=ctypes.WinDLL('kernel32.dll',use_last_error=True)
api.GetProcessTimes.argtypes=[wintypes.HANDLE]+[ctypes.POINTER(ctypes.c_ulonglong)]*4
api.GetProcessTimes.restype=wintypes.BOOL
api.GetProcessId.argtypes=[wintypes.HANDLE];api.GetProcessId.restype=wintypes.DWORD
live=HERE/'actual'
def save(name,value):
    data=value if type(value)==bytes else encode(value)
    p=live/name
    create(p,data)
    return ref(p,data)
def simple(item):return {k:item[k]for k in ('path','bytes','identity','sha256')}
def main():
    assert __debug__ and not live.exists() and not ctypes.windll.shell32.IsUserAnAdmin() and sys.argv[1:]==['--one-existing-output-read']
    owner=make(Path(__file__))
    begin=time.perf_counter_ns()
    until=begin+90_000_000_000
    live.mkdir()
    holder=stamp(types.SimpleNamespace(_handle=-1,pid=os.getpid()))
    ticket=save('intent.json',dict(anchor=ledger,scope=scope,owner=owner,probe=script,holder=holder,quota=1,
        provider=sources["direct_sdk"],inventory=current,start=begin,end=until,role_starts=0,automatic_retries=0))
    result=dict(state='UNKNOWN_NO_RETRY',intent=ticket,anchor=ledger,role_starts=0,protected_writes=0,formal_dispatch_allowed=False,
        formal_native_starts=0,formal_native_remaining=1,formal_R56_starts=0,ordinary_remaining=0,automatic_retries=0,
        actual_formal_overrun='UNKNOWN')
    stack=Handles();held=[]
    try:
        try:
            with stack:

                for t in [*rows,*files1311.values(),*files1376.values(),owner,scope,script,helper,win['owner'],current,live_source,pr['raw_witness']]:
                    guard(stack,held,Path(t['path']),t)
                stored={Path(t['path']):t for _,_,t in held}
                catalogue=[]
                for kind,places,items in [('V1311',[rootpins/v.replace('/','__')for v in variants],files1311),('V1376',[earlypins],files1376)]:
                    for directory in places:
                        entries={p.name:simple(stored[p])for p in items if p.parent==directory}
                        catalogue.append(dict(path=str(directory),kind=kind,files=entries))
                data=save('config.json',dict(approved=False,role_starts=0,python=win['python'],directories=catalogue,
                    abi=abi,tools=sources,caps=caps,data_only=True))
                guard(stack,held,Path(data['path']),data)
                assert len(held)==len({v['identity']for _,_,v in held})==207
                recheck(held)
                result['originals']=save('originals.json',[t for _,_,t in held])
                result['ready']=time.perf_counter_ns()
                assert result['ready']<until
                cmd=[win['python'],'-I','-S','-B','-u','-X','utf8',script['path']]
                with subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=win['cwd'],
                    env={'SystemRoot':r'C:\Windows','WINDIR':r'C:\Windows'},creationflags=8,close_fds=True)as child:
                    b=stamp(child)
                    req=dict(cfg=data,pid=child.pid,parent=os.getpid(),end=until)
                    birth=save('birth.json',dict(origin=ticket,original=b,request=req,at=time.perf_counter_ns()))
                    late=False
                    try:out,err=child.communicate(encode(req),timeout=max(.1,(until-time.perf_counter_ns())/1e9))
                    except subprocess.TimeoutExpired:
                        late=True;save('cutoff.json',dict(state='UNKNOWN_NO_RETRY',born=birth))
                        out,err=child.communicate()
                    end=stamp(child);status=child.returncode
                    drained=dict(stdout=child.stdout.closed,stderr=child.stderr.closed)
                child._handle.Close()
                result['terminal']=save('terminal.json',dict(original=end,birth=birth,closed=True,eof=drained,exit=status,late=late,
                    stdout=save('stdout.raw',out),stderr=save('stderr.raw',err),at=time.perf_counter_ns()))
                recheck(held)
                result['rechecked_at']=time.perf_counter_ns()
                assert end['pid']==b['pid'] and {**end,'exited':'0'}==b and int(end['exited'])>int(end['created'])
                assert not late and all(drained.values()) and max(len(out),len(err))<=262144 and status==0 and not err,err[-850:]
                evidence=json.loads(out)
                assert evidence['request']==req and len(evidence['observed'])==21 and evidence['role_starts']==0
                result.update(calls=evidence['calls'],requested=evidence['total'])
        finally:result.update(held=len(held),released=len(stack.closed),end=time.perf_counter_ns())
        assert result['held']==result['released']==207 and result['end']<until
        result['state']='ARCHIVED_ARTIFACT_DIRECT_SDK_READS_ONLY'
    except BaseException:result['issue']=traceback.format_exc()[-1480:]
    f=save('outside.actual.json',result)
    print(json.dumps([f,result['state'],result.get('issue'),result.get('calls'),result.get('requested')]))
    return int('issue'in result)*2
if __name__=='__main__':raise SystemExit(main())
