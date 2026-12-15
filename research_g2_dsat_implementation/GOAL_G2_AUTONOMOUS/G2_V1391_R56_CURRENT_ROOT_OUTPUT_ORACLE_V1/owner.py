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
ledger=checked(ROOT/"G2_V1385_PARTIAL_LEDGER_V1.json","28f11ffda2d478d3b7666379f623cf28aac5fc417c31be1ad66c6973b3ffcf03")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1385'
assert prior['acceptance']['sha256']=='2b086e42d59fea9c5083cf86068cac05fc65601e85709bdba6ab698c00588cce'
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

pair=acc('r56_V1371')
verify=acc('r56_V1373')
tree=acc('r56_V1376')
driver=acc('r56_V1378')
sdk=acc('r56_V1382')
receipts=[doc(ref)for ref in (pair['independent'],verify['independent'],tree['independent'],driver['lookup'],driver['independent'],sdk['independent'])]
p72,p75,p77,p79,p81,p83=receipts
catalogue=doc(driver['catalogue'])
primary=p79['current_physical']
assert len(primary)==114 and not catalogue['approved'] and not catalogue['execution_authorized']

import sys,types,ctypes,time,subprocess,traceback,zlib,struct
from ctypes import wintypes
from contextlib import ExitStack
def compact(data):return json.dumps(data,ensure_ascii=True,sort_keys=True,separators=(',',':')).encode('ascii')
def method(src,k):return next(t for t in ast.parse(src).body if getattr(t,'name',None)==k)
def raw_reference(item):return {k:item[k]for k in ('path','bytes','identity','sha256')}
def unique_load(x,name):
    candidate=types.ModuleType(name)
    candidate.__file__=x['path']
    exec(compile(read(x),candidate.__file__,'exec',dont_inherit=True),candidate.__dict__)
    return candidate
assert __debug__ and not ctypes.windll.shell32.IsUserAnAdmin()
helper=win['helper']
assert helper['sha256']=='a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c'
assert win['owner']['sha256']=='e0feed5c58d7abce2d7689d5e2c5c604282f83e2dd8b17eb4ee2e2bf750f4beb'
mod=unique_load(helper,'_held')
exec(compile(ast.Module([method(read(win['owner']),k) for k in ('Handles','stamp','guard','recheck')],type_ignores=[]),'<fixed-custody>','exec'),globals())
api=ctypes.WinDLL('kernel32.dll',use_last_error=True)
api.GetProcessTimes.argtypes=[wintypes.HANDLE]+[ctypes.POINTER(ctypes.c_ulonglong)]*4
api.GetProcessTimes.restype=wintypes.BOOL
api.GetProcessId.argtypes=[wintypes.HANDLE];api.GetProcessId.restype=wintypes.DWORD
clock=time.perf_counter_ns
previous_assembly=doc(p72['inputs'])
groups=previous_assembly['group_inputs']
assert p72['checker']['sha256']=='f5d658498cb21c4492d70c895f37b9a3be26a1558115a7614ed2976458a2ff14'
codec=unique_load(p72['checker'],'_verification_only')
index={t['path']:t for t in primary}
for k,v in groups.items():
    codec.validate(k,v)
    assert all(index[row['path']]['links']==1 and raw_reference(index[row['path']])==row for row in v)
    assert digest(compact(v))==codec.PROFILES[k][4]
assert set(groups)=={'A','B'} and sum(len(v)for v in groups.values())==79
prices={k:p72['streams'][k]['stream']['bytes'] for k in groups}
weights={k:1+len([role for role,g in previous_assembly['members'].items()if k in g])for k in groups}
assert weights=={'A':5,'B':4} and prices=={'A':429436,'B':45213}
cap=33554432
assert p83['terms']['conditional_total']-cap==71828
assert p83['terms']['plus_earlier_fallback_gap']==240788

ref90=checked(ROOT/'G2_V1390_R56_SAME_W_PROVIDERS_AND_ORIGINALS_V1'/'independent.json','a342931a0a1ac3120a5093e7c88bcdf4168410b0334133874c4f4073723f603e')
latest=doc(ref90)
assert latest['anchor']==ledger and latest['state']=='ORDINARY_INTEGRATED_SAME_W_20_AND_TERMINAL_CUSTODY_VERIFIED'
assert latest['ordinary_remaining']==0 and not latest['formal_R56_starts'] and not latest['approved']
current_source=doc(latest['source'])
subject=latest['witness'];base=Path(subject['path']).parent
archive={Path(t['path']):t for t in latest['inventory']if Path(t['path']).parent.parent==base}
assert len(archive)==76 and sum(t['bytes'] for t in archive.values())==57243
scope91=checked(ROOT/'G2_V1391_R56_CURRENT_ROOT_OUTPUT_ORACLE_V1'/'SCOPE.md','c7444e6153ff1f592c995ca2a68f907c387bf892441d52d5b144e05edf592ee0')
assert p83['component']['sha256']=='6a45f495955952b44aa68a227b66ee0a9bd18cb1f95b9035041558b8fe07d970'
assert p83['caller']['sha256']=='258ba2b44a14e273919bea89b2f2ac7dca7670836cadd0b528f1bdf19402943a'
abi=files['g2_platform_abi.cp312-win_amd64.pyd']
sources={k:files[k+'.py']for k in ('r56_descriptor','file_facade','process_facade','direct_sdk')}
captured_root=files['root_provider.py']
root_function=method(Rp,'independent_artifacts')
end_nodes=[x for x in root_function.body if 757<=x.lineno<=808]
assert end_nodes[0].lineno==757 and end_nodes[-1].end_lineno==808
assert len(end_nodes)==6
assert all(isinstance(x,(ast.For,ast.Expr,ast.Assign))for x in end_nodes)
assert method(Rp,'need').lineno==37
expected=[t['case'] for t in latest['oracle_rows']]
assert len(expected)==20 and expected==[q['variant_id']for q in map(json.loads,read(subject).splitlines())]

script=checked(HERE/'probe.py','28edf40983b189699d6fea638fc3ab048ee7d11deda81d3efbddee6032f0da21')
scope=scope91
current=ref90
live=HERE/'actual'
def save(name,value):
    data=value if type(value)==bytes else encode(value)
    p=live/name
    create(p,data)
    return ref(p,data)
def simple(item):return {k:item[k]for k in ('path','bytes','identity','sha256')}
def main():
    assert __debug__ and not live.exists() and not ctypes.windll.shell32.IsUserAnAdmin() and sys.argv[1:]==['--read-current-artifacts-once']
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

                for t in [*primary,*archive.values(),owner,scope,script,helper,win['owner'],current,subject]:
                    guard(stack,held,Path(t['path']),t)
                stored={Path(t['path']):t for _,_,t in held}
                data=save('config.json',dict(approved=False,role_starts=0,python=win['python'],root=captured_root,order=expected,
                    targets={str(p):simple(stored[p])for p in archive},journal=subject,abi=abi,tools=sources,data_only=True))
                guard(stack,held,Path(data['path']),data)
                assert len(held)==len({v['identity']for _,_,v in held})==198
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
                assert evidence['request']==req and len(evidence['checked'])==76 and evidence['role_starts']==0
                result.update(calls=evidence['calls'],requested=evidence['total'])
        finally:result.update(held=len(held),released=len(stack.closed),end=time.perf_counter_ns())
        assert result['held']==result['released']==198 and result['end']<until
        result['state']='CURRENT_VARIANT_ORACLE_AND_SDK_CHECKS_ONLY'
    except BaseException:result['issue']=traceback.format_exc()[-1480:]
    f=save('outside.actual.json',result)
    print(json.dumps([f,result['state'],result.get('issue'),result.get('calls'),result.get('requested')]))
    return int('issue'in result)*2
if __name__=='__main__':raise SystemExit(main())
