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

import ast
def acc(term):
    value,=[x for k,x in a.items() if term in k]
    return value
def make(p):return ref(p,p.read_bytes())

j=acc("r56_V1336")
cat=doc(j['catalogue'])
candidate=doc(j['candidate'])
files={Path(r['path']).name:r for r in candidate['files']}
def code(name):return read(files[name+'.py']).decode()
Ldr,WH,W,Rp=[code(n) for n in ['direct_loader','trusted_h','targeted_validator','root_provider']]
pr=acc("r56_V1310")
win=doc(pr['inputs'])

diagnostic=checked(ROOT/'G2_V1354_R56_H_ORIGIN_DIGEST_RECONSTRUCTION_V1'/'independent.json','7a52aef7e0fdaeb098a0581f21ffe5f2c52bc1120deab01b1888dac9cc999691')
failure=doc(diagnostic)
assert failure['state']=='UNKNOWN_NO_RETRY' and not failure['ordinary_remaining']
run=doc(failure['receipt'])
old=doc(run['intent'])
basis=doc(old['inputs'])
assert basis['build']==j['candidate'] and basis['catalogue']==j['catalogue']
new_path=Path(failure['new_module'][1])
cache_path=Path(failure['new_module'][2])
assert new_path==Path(win['python']).parent/'Lib'/'encodings'/'utf_16_le.py' and not cache_path.exists()
assert new_path.is_file() and new_path.stat().st_nlink==1 and not new_path.lstat().st_file_attributes&0x400
extractor=doc(doc(j['actual'])['spec'])['extractor']
assert extractor['sha256']=='919eec8caf1c5a70265ca3c93a5dfcd74daef26df3d4b582cf8aafae0fdab0d0'

import ctypes,types,sys,time,subprocess
from ctypes import wintypes
from contextlib import ExitStack
scope=checked(HERE/'SCOPE.md','40c89ce729e19874e3c5ecf3c658d48a810950dd31e929376416d7e296cbfe3f')
script=checked(HERE/'reader.py','a06f5eb62fd2e2d1db22f17974becbd89134d330e937eb9bbd36f6c85e0c4f7a')
compile(read(script),'reader.py','exec')
def get(source,k):return next(n for n in ast.parse(source).body if getattr(n,'name',None)==k)
mod=types.ModuleType('_held_inputs')
mod.__file__=win['helper']['path']
exec(compile(read(win['helper']),mod.__file__,'exec',dont_inherit=True),mod.__dict__)
exec(compile(ast.Module([get(read(win['owner']),k) for k in ('Handles','stamp','guard','recheck')],type_ignores=[]),'<guard>','exec'),globals())
api=ctypes.WinDLL('kernel32.dll',use_last_error=True)
api.GetProcessTimes.argtypes=[wintypes.HANDLE]+[ctypes.POINTER(ctypes.c_ulonglong)]*4
api.GetProcessTimes.restype=wintypes.BOOL
api.GetProcessId.argtypes=[wintypes.HANDLE];api.GetProcessId.restype=wintypes.DWORD
live=HERE/'actual'
def keep(name,value):
    b=value if type(value)==bytes else encode(value)
    create(live/name,b)
    return ref(live/name,b)
def main():
    assert __debug__ and sys.argv[1:]==['--one-library-read'] and not live.exists() and not ctypes.windll.shell32.IsUserAnAdmin()
    start=time.perf_counter_ns()
    owner=make(Path(__file__))
    deadline=start+90_000_000_000
    live.mkdir()
    plan=keep('intent.json',dict(anchor=ledger,scope=scope,reader=script,owner=owner,started=start,deadline=deadline,
        parent=stamp(types.SimpleNamespace(pid=os.getpid(),_handle=-1)),ordinary_reader_quota=1,automatic_retries=0,roles=0))
    r=dict(intent=plan,state='UNKNOWN_NO_RETRY',ordinary_remaining=0,automatic_retries=0,formal_R56_starts=0,
        formal_native_starts=0,formal_native_remaining=1,protected_writes=0,role_starts=0,formal_dispatch_allowed=False)
    stack=Handles();held=[]
    try:
        try:
            with stack:
                for t in [*basis['originals'],make(new_path),diagnostic,script,scope,owner,win['helper'],win['owner'],extractor,
                          failure['reconstruction'],old['script'],old['inputs'],j['catalogue'],j['candidate']]:
                    guard(stack,held,Path(t['path']),t)
                codec={k:held[110][2][k] for k in ('path','bytes','identity','sha256')}
                assert codec['path']==str(new_path) and not cache_path.exists()
                cfg=keep('inputs.json',dict(tables=failure['reconstruction'],observed=failure['observed_digests'],extractor=extractor,
                    source=codec,python=win['python'],host=files['trusted_h.py'],validator=files['targeted_validator.py'],
                    prior_allow=cat['local']['H']+[old['script'],files['trusted_h.py']],diagnostic_only=True,execution_authorized=False))
                guard(stack,held,Path(cfg['path']),cfg)
                assert len(held)==len({x['identity'] for _,_,x in held})
                recheck(held)
                r['originals']=keep('originals.json',[x for _,_,x in held])
                r['source']=codec
                r['ready_ns']=time.perf_counter_ns()
                assert r['ready_ns']<deadline
                cmd=[win['python'],'-I','-S','-B','-X','utf8',script['path']]
                with subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,close_fds=True,
                    cwd=win['cwd'],env={'SystemRoot':r'C:\Windows','WINDIR':r'C:\Windows'},creationflags=8) as child:
                    born=stamp(child);request=dict(inputs=cfg,parent=os.getpid(),pid=child.pid)
                    birth=keep('birth.json',dict(intent=plan,original=born,request=request,at=time.perf_counter_ns()))
                    late=False
                    try:out,err=child.communicate(encode(request),timeout=max(.1,(deadline-time.perf_counter_ns())/1e9))
                    except subprocess.TimeoutExpired:
                        late=True;keep('cutoff.json',dict(state='UNKNOWN_NO_RETRY',birth=birth))
                        out,err=child.communicate()
                    end=stamp(child);rc=child.returncode
                    eofs=dict(stdout=child.stdout.closed,stderr=child.stderr.closed)
                child._handle.Close()
                r['terminal']=keep('terminal.json',dict(original=end,birth=birth,exit=rc,late=late,eof=eofs,closed=True,
                    stdout=keep('stdout.raw',out),stderr=keep('stderr.raw',err),at=time.perf_counter_ns()))
                recheck(held)
                r['last_check_ns']=time.perf_counter_ns()
                assert born['exited']=='0' and end['pid']==born['pid'] and end['created']==born['created'] and int(end['exited'])>int(end['created'])
                assert rc==0 and not err and not late and all(eofs.values()) and max(len(out),len(err))<=262144,err[-840:]
                assert not cache_path.exists()
                data=json.loads(out)
                assert data['inputs']==request and data['codec']==failure['new_module'] and not data['formal_role_starts']
                r['measured']=data['reader']
        finally:r.update(held=len(held),released=len(stack.closed),closed_ns=time.perf_counter_ns())
        assert r['held']==r['released'] and r['closed_ns']<deadline
        r['state']='OFFLINE_H_TABLE_AND_CODEC_SELECTED_READERS_ONLY'
    except BaseException:
        import traceback
        r['issue']=traceback.format_exc()[-1400:]
    answer=keep('outside.actual.json',r)
    print(json.dumps([answer,r['state'],r.get('issue'),r.get('measured')]))
    return 2 if 'issue' in r else 0
if __name__=='__main__':raise SystemExit(main())
