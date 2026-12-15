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

scope=checked(HERE/'SCOPE.md','61c5c4f4c5f9aaedcb1f857df15722b253e255c120924fc9199129c9a0cfbe50')
base=Path(r'C:\Program Files\7-Zip')
tool=checked(base/'7z.exe','4cd7d776c686427226a151789d2d61f0b2ed2c392148cc4e69c0238362fafecf')
library=checked(base/'7z.dll','5bd20fb38499d95c39594f41d4781b6181b3304b7f1f4d06b0182f514e7eaa74')
live=HERE/'actual'
def keep(file,x):
    data=x if type(x)==bytes else encode(x)
    create(live/file,data)
    return ref(live/file,data)
def unwrap(raw,plain):
    assert raw[:3]==b'\x1f\x8b\x08' and len(raw)>18
    flags=raw[3]
    assert flags&~9==0
    at=10
    if flags&8:at=raw.index(0,at)+1
    crc,n=struct.unpack('<II',raw[-8:])
    assert crc==zlib.crc32(plain) and n==len(plain)
    payload=raw[at:-8]
    assert len(payload)>0 and len(payload)<len(plain)
    packed=b'\x78\xda'+payload+struct.pack('>I',zlib.adler32(plain))
    for b,w in ((raw,31),(payload,-15),(packed,15)):
        obj=zlib.decompressobj(w)
        assert obj.decompress(b,n+1)==plain and obj.eof and not obj.unused_data and not obj.unconsumed_tail
    return packed,at
def main():
    assert not live.exists() and sys.argv[1:]==['--one-offline-pair']
    owner=make(Path(__file__))
    now=clock()
    live.mkdir()
    intent=keep('intent.json',dict(anchor=ledger,scope=scope,program=owner,compressor=tool,provider=library,baseline=p72['inputs'],
       groups=previous_assembly['stream_proofs'],profile=p72['checker'],source=driver['lookup'],reference=sdk['independent'],
       holder=stamp(types.SimpleNamespace(pid=os.getpid(),_handle=-1)),quota_per_group=1,start=now,automatic_retries=0))
    result=dict(anchor=ledger,intent=intent,state='UNKNOWN_NO_RETRY',terminal={},costs={},ordinary_remaining=0,
         automatic_retries=0,role_starts=0,formal_R56_starts=0,formal_R47_starts=0,formal_native_starts=0,formal_native_remaining=1,
         protected_writes=0,formal_dispatch_allowed=False,approved=False,formal_credit=0,actual_formal_overrun='UNKNOWN')
    stack=Handles();held=[]
    try:
        try:
            with stack:
                for r in [*primary,tool,library,owner,scope,helper,win['owner'],p72['checker'],p72['inputs']]:
                    guard(stack,held,Path(r['path']),r)
                assert len(held)==len({r['identity']for _,_,r in held})==122
                recheck(held)
                result['originals']=keep('originals.json',[r for _,_,r in held])
                result['ready']=clock()
                for key in ('A','B'):
                    plain=b''.join(read(x)for x in groups[key])
                    assert len(plain)==codec.PROFILES[key][1]
                    args=[tool['path'],'a','-tgzip','-mx=9','-mfb=258','-mpass=15','-mmt=1','-so','-si'+key+'.bin','-bso0','-bsp0','-bse2','-y',key+'.gz']
                    assert not (live/(key+'.gz')).exists()
                    point=clock()
                    with subprocess.Popen(args,cwd=live,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                            close_fds=True,creationflags=8) as child:
                        born=stamp(child)
                        birth=keep(key+'.birth.json',dict(owner=intent,pid=child.pid,original=born,command=args,at=clock(),
                            start=point,body_sha256=digest(plain),body_bytes=len(plain)))
                        late=False
                        try:out,err=child.communicate(plain,timeout=120)
                        except subprocess.TimeoutExpired:
                            late=True;keep(key+'.cutoff.json',dict(birth=birth,at=clock(),state='UNKNOWN_NO_RETRY'))
                            out,err=child.communicate()
                        term=stamp(child);rc=child.returncode
                        eof=dict(stdout=child.stdout.closed,stderr=child.stderr.closed)
                    child._handle.Close()
                    result['terminal'][key]=keep(key+'.terminal.json',dict(original=term,birth=birth,exit=rc,eof=eof,late=late,closed=True,at=clock(),
                         stdout=keep(key+'.stdout.raw',out),stderr=keep(key+'.stderr.raw',err)))
                    recheck(held)
                    assert born=={**term,'exited':'0'} and int(term['exited'])>int(term['created'])
                    assert not late and all(eof.values()) and rc==0 and not err and len(out)<len(plain),err[-720:]
                    packed,skip=unwrap(out,plain)
                    assert len(packed)<=codec.PROFILES[key][3]
                    candidate=keep(key+'.zlib',packed)
                    codec.validate(key,groups[key])
                    result['costs'][key]=dict(source=len(plain),old=prices[key],gzip_bytes=len(out),deflate_offset=skip,
                         zlib=candidate,per_pass=prices[key]-len(packed),passes=weights[key],
                         weighted_difference=(prices[key]-len(packed))*weights[key])
                recheck(held)
                result['last_check']=clock()
        finally:result.update(held=len(held),released=len(stack.closed),ended=clock())
        assert result['held']==result['released']==122
        result['weighted_saving']=sum(z['weighted_difference']for z in result['costs'].values())
        result['state']='OFFLINE_STANDARD_STREAMS_CAPTURED'
    except BaseException:
        result['issue']=traceback.format_exc()[-1200:]
    r=keep('outside.actual.json',result)
    print(json.dumps([r,result['state'],result.get('issue'),result.get('weighted_saving'),[q['zlib']['bytes'] for q in result['costs'].values()]]))
    return int('issue'in result)*2
if __name__=='__main__':raise SystemExit(main())
