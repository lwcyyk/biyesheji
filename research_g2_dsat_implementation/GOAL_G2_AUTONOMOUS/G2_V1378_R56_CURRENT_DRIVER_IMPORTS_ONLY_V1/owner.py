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
scope=checked(HERE/'SCOPE.md','fde384e44ffef91bbce9e6b56b68d944dc1d7f230c8bc8998e7e86cc96e447fe')
script=checked(HERE/'probe.py','4774ca6ce0431b202f86a87877f5d8527b57bd4b3f4fcbf070b37e4b42dc8b45')
control=checked(ROOT/'G2_V1377_R56_INTEGRATED_T01_ORIGIN_REFUSAL_AUDIT_V1'/'independent.json','355ba7a1edb39a4a66378cac9ed34cbc5567826f65ca6ff9d31573a7d566d395')
failure=doc(control)
assert failure['anchor']==ledger and failure['ordinary_remaining']==0 and failure['state']=='UNKNOWN_NO_RETRY'
trial=doc(failure['actual'])
first=doc(trial['intent']);setup=doc(first['inputs'])
assert setup['catalogue']==corrected['catalogue']
names=['struct','base64','importlib.machinery']
paths=[Path(t[1])for t in failure['unlisted']]
assert [t[0] for t in failure['unlisted']]==names
base=Path(win['python']).parent/'Lib'
assert paths==[base/'struct.py',base/'base64.py',base/'importlib'/'machinery.py']
assert all(str(p)not in [x['path']for x in roster] for p in paths)
def method(src,key):return next(n for n in ast.parse(src).body if getattr(n,'name',None)==key)
driver=win['public']['Driver'];guard_ref=files['driver_import_guard.py']
assert driver['sha256']=='d578403369d3e65e8b0dec0748975f14cac9815cb4a80c856097fba269fbb238'
statements=[n for n in method(read(driver),'main').body if isinstance(n,(ast.Import,ast.ImportFrom))]
assert [n.lineno for n in statements]==[1038,1039,1040,1041,1042]
tree=ast.Module(statements,type_ignores=[])
frozen_imports=ast.dump(tree,show_empty=True)
assert frozen_imports.endswith('type_ignores=[])') and 'Call('not in frozen_imports
helper=win['helper']
assert helper['sha256']=='a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c'
assert win['owner']['sha256']=='e0feed5c58d7abce2d7689d5e2c5c604282f83e2dd8b17eb4ee2e2bf750f4beb'
instrument=doc(doc(j['actual'])['spec'])['extractor']
assert instrument['sha256']=='919eec8caf1c5a70265ca3c93a5dfcd74daef26df3d4b582cf8aafae0fdab0d0'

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
    assert __debug__ and not live.exists() and sys.argv[1:]==['--one-import-only-window'] and not ctypes.windll.shell32.IsUserAnAdmin()
    caller=make(Path(__file__))
    before=time.perf_counter_ns()
    end=before+90_000_000_000
    live.mkdir()
    ticket=save('intent.json',dict(anchor=ledger,scope=scope,component=script,owner=caller,
        start=before,end=end,observed=control,holder=stamp(types.SimpleNamespace(pid=os.getpid(),_handle=-1)),
        ast_sha256=digest(frozen_imports.encode()),quota=1,automatic_retries=0,role_starts=0))
    result=dict(anchor=ledger,state='UNKNOWN_NO_RETRY',intent=ticket,ordinary_remaining=0,role_starts=0,automatic_retries=0,protected_writes=0,
        formal_native_starts=0,formal_native_remaining=1,formal_R56_starts=0,formal_dispatch_allowed=False,actual_formal_overrun='UNKNOWN')
    stack=Handles();held=[]
    try:
        try:
            with stack:
                for t in roster:guard(stack,held,Path(t['path']),t)
                new=[]
                for path in paths:
                    guard(stack,held,path,make(path))
                    new.append(simple(held[-1][2]))
                assert len(held)==114
                for extra in (scope,script,caller,control,failure['study'],first['script'],setup['checker'],instrument,helper,win['owner'],corrected['catalogue']):
                    guard(stack,held,Path(extra['path']),extra)
                cfg=save('mapping.json',dict(approved=False,probe=script,driver=driver,guard=guard_ref,import_digest=digest(frozen_imports.encode()),
                    validator=files['targeted_validator.py'],module_names=names,python=win['python'],cwd=win['cwd'],study=failure['study'],
                    instrument=instrument,baseline=book['local']['W'],new=new,
                    prior_allow=book['local']['W']+[first['script'],setup['checker'],files['targeted_validator.py']]))
                guard(stack,held,Path(cfg['path']),cfg)
                assert len(held)==len({x['identity'] for _,_,x in held})==126
                recheck(held)
                result['held_records']=save('originals.json',[t for _,_,t in held])
                result['new']=new
                result['ready']=time.perf_counter_ns()
                assert result['ready']<end
                cmd=[win['python'],'-I','-S','-B','-u','-X','utf8',script['path']]
                with subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                    close_fds=True,cwd=win['cwd'],env={'SystemRoot':r'C:\Windows','WINDIR':r'C:\Windows'},creationflags=8)as child:
                    req=dict(pid=child.pid,parent=os.getpid(),cfg=cfg)
                    born=stamp(child)
                    birth=save('birth.json',dict(request=req,intent=ticket,original=born,at=time.perf_counter_ns()))
                    late=False
                    try:out,err=child.communicate(encode(req),timeout=max(.1,(end-time.perf_counter_ns())/1e9))
                    except subprocess.TimeoutExpired:
                        late=True;save('cutoff.json',dict(state='UNKNOWN_NO_RETRY',birth=birth))
                        out,err=child.communicate()
                    final=stamp(child);status=child.returncode
                    ends=dict(stdout=child.stdout.closed,stderr=child.stderr.closed)
                child._handle.Close()
                result['terminal']=save('terminal.json',dict(original=final,birth=birth,closed=True,late=late,exit=status,eof=ends,
                    stdout=save('stdout.raw',out),stderr=save('stderr.raw',err),at=time.perf_counter_ns()))
                recheck(held)
                result['rechecked_at']=time.perf_counter_ns()
                assert {**final,'exited':'0'}==born and int(final['exited'])>int(final['created'])
                assert not late and all(ends.values()) and max(len(out),len(err))<=262144 and status==0 and not err,err[-710:]
                inner=json.loads(out)
                assert inner['message']==req and inner['official_mains']==inner['variants']==0
                result.update(facts=inner['module_facts'],tests=inner['tests'],readers=inner['readers'])
        finally:result.update(held=len(held),released=len(stack.closed),end=time.perf_counter_ns())
        assert result['held']==result['released']==126 and result['end']<end
        result['state']='ORDINARY_IMPORT_AND_TABLE_RESULTS_CAPTURED'
    except BaseException:result['issue']=traceback.format_exc()[-1250:]
    f=save('outside.actual.json',result)
    print(json.dumps([f,result['state'],result.get('issue'),result.get('tests',{}).get('W')]))
    return 2 if result.get('issue')else 0
if __name__=='__main__':raise SystemExit(main())
