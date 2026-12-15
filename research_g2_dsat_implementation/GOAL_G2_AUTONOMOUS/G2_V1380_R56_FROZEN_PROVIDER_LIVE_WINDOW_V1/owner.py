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
scope=checked(HERE/'SCOPE.md','590b56f283e085c7b7254abeed7f2c788e01d9956083e410b8d2b34afbf09fc3')
script=checked(HERE/'probe.py','f9cd33a0a509ab37a4bc1f6c3c6398b88eac1a4f195de804bb433b5adc45ad1b')
current=checked(ROOT/'G2_V1379_R56_DRIVER_ORIGIN_AND_REVISED_PRICING_V1'/'independent.json','c1edcdf317f796a75f5f2e3563b22cea6656cbf646b5095ff22cad9d7344d12d')
revised=doc(current)
rows=revised['current_physical']
assert revised['anchor']==ledger and len(rows)==114 and revised['ordinary_remaining']==0
assert not doc(revised['candidate'])['approved']
previous=doc(revised['previous_failure'])
initial=doc(doc(previous['actual'])['ready'])['initial']
assert len(initial)==17 and revised['image']in initial
assert all(r in doc(revised['candidate'])['local']['W'] for r in initial)
abi=files['g2_platform_abi.cp312-win_amd64.pyd']
verifier=files['serial_image_consumer.py']
assert verifier['sha256']=='e1f143c0961a0ee1f4e63889990e6b51a3a26743508c86730aa5b88bc1108ebf'
assert abi['sha256']=='6958505a12a4ed288a32a346cf2ae9a437c72d8d1a1a69728e55e09e6da62079'
assert next(x for x in initial if x['path']==abi['path'])['sha256']==abi['sha256']
helper=win['helper']
assert helper['sha256']=='a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c'
assert win['owner']['sha256']=='e0feed5c58d7abce2d7689d5e2c5c604282f83e2dd8b17eb4ee2e2bf750f4beb'
def method(src,key):return next(n for n in ast.parse(src).body if getattr(n,'name',None)==key)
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
    assert __debug__ and not live.exists() and not ctypes.windll.shell32.IsUserAnAdmin() and sys.argv[1:]==['--one-provider-check']
    owner=make(Path(__file__))
    begin=time.perf_counter_ns()
    until=begin+90_000_000_000
    live.mkdir()
    holder=stamp(types.SimpleNamespace(_handle=-1,pid=os.getpid()))
    ticket=save('intent.json',dict(anchor=ledger,scope=scope,owner=owner,probe=script,holder=holder,quota=1,
        provider=verifier,inventory=current,start=begin,end=until,role_starts=0,automatic_retries=0))
    result=dict(state='UNKNOWN_NO_RETRY',intent=ticket,anchor=ledger,role_starts=0,protected_writes=0,formal_dispatch_allowed=False,
        formal_native_starts=0,formal_native_remaining=1,formal_R56_starts=0,ordinary_remaining=0,automatic_retries=0,
        actual_formal_overrun='UNKNOWN')
    stack=Handles();held=[]
    try:
        try:
            with stack:
                for t in [*rows,owner,scope,script,helper,win['owner'],current,revised['candidate']]:
                    guard(stack,held,Path(t['path']),t)
                data=save('config.json',dict(approved=False,only_self=True,role_starts=0,python=win['python'],initial=initial,
                      dll=revised['image'],verifier=verifier,abi=abi,inputs=revised['identity_rows']))
                guard(stack,held,Path(data['path']),data)
                assert len(held)==len({v['identity']for _,_,v in held})==122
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
                assert evidence['request']==req and evidence['same_provider'] and evidence['role_starts']==0
                result['providers']=evidence['modules']
        finally:result.update(held=len(held),released=len(stack.closed),end=time.perf_counter_ns())
        assert result['held']==result['released']==122 and result['end']<until
        result['state']='ORDINARY_LIVE_PROVIDER_OBSERVATIONS_CAPTURED'
    except BaseException:result['issue']=traceback.format_exc()[-1400:]
    f=save('outside.actual.json',result)
    print(json.dumps([f,result['state'],result.get('issue'),[(k,v.get('matching_events'),v.get('code_equal'))for k,v in result.get('providers',{}).items()]]))
    return int('issue'in result)*2
if __name__=='__main__':raise SystemExit(main())
