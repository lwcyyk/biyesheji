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
ledger=checked(ROOT/"G2_V1395_PARTIAL_LEDGER_V1.json","98cad8de01622469facb31927fb02b782dc9ec4ccaa95f7588e73a61934b8128")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1395'
assert prior['acceptance']['sha256']=='407c9b3cbbcbdb925d3f5dcb28697a1b6687ee1697c7d30a80beace214e47c3d'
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

archive=acc('r56_V1386')
tree89=acc('r56_V1389');readback91=acc('r56_V1391');rates93=acc('r56_V1393')
prep=doc(archive['independent']);trial=doc(tree89['actual']);observed=doc(tree89['independent'])
frozen=doc(tree89['intake'])
rates=doc(rates93['account'])
site_review=doc(readback91['independent'])
assignment=doc(p72['inputs'])
groups=assignment['group_inputs']
checker=read(frozen['checker']).decode()
protocol=read(frozen['script']).decode()
issuer=read(doc(trial['intent'])['owner']).decode()
def node(src,key):return next(t for t in ast.parse(src).body if getattr(t,'name',None)==key)
def line(src,key):return ast.get_source_segment(src,node(src,key))
def compact(obj):return json.dumps(obj,ensure_ascii=True,sort_keys=True,separators=(',',':')).encode('ascii')
def ident(r):return {k:r[k] for k in ('path','identity','sha256','bytes')}
assert observed['anchor']['sha256']==doc(acc('thesis_V1394')['index'])['anchor']['sha256']
assert observed['source']==tree89['actual'] and not observed['ordinary_remaining'] and not trial['ordinary_remaining']
assert rates['active']==tree89['independent'] and rates['production_sensitivity']['if_catalogue_only']['margin']==-691784

import types,sys,time
def take(r):return {k:r[k]for k in ('path','bytes','identity','sha256')}
groupA=groups['A']
fixed=rates['sites']['H']['fixed_items']
assert len(fixed)==4 and sum(x['bytes']+1 for x in fixed)==365773 and len({x['identity']for x in fixed})==4
for k in ('ROOT','H','L','W'):
    present={t['path'] for t in catalogue['local'][k]}
    assert [x for x in groupA if x['path']not in present]==fixed
    assert fixed==rates['sites'][k]['fixed_items']
def literal(src,key):
    return ast.literal_eval(next(item.value for item in ast.parse(src).body if isinstance(item,ast.Assign)and getattr(item.targets[0],'id',None)==key))
def select(name):
    t,=[z for z in fixed if Path(z['path']).name==name]
    return t
expect={}
for key in ('DRIVER','RUNNER','SUPERVISOR'):
    assert literal(WH,key)==literal(W,key)
    t=select(Path(literal(W,key)).name)
    assert t['path']==literal(W,key) and t['sha256']==literal(WH,key+'_SHA')==literal(W,key+'_SHA')
    expect[t['path']]=t['sha256']
v=select('targeted_validator.py')
assert all(v[k]==files['targeted_validator.py'][k]for k in ('path','sha256','bytes'))
assert literal(WH,'VALIDATOR_SHA')==v['sha256']
expect[v['path']]=v['sha256']
assert set(expect)=={q['path']for q in fixed}
assert 'data = pinned(sources[name])' in WH and 'data = read_pin(sources[name])' in W
assert 'require(digest is None or hashlib.sha256(data).hexdigest() == digest' in WH
assert 'require(frozen_hash is None or hashlib.sha256(data).hexdigest() == frozen_hash' in W
assert 'protection.pin_source(reference)' in Rp
assert not any(t['path']==v['path']and t['sha256']!=v['sha256']for t in primary)
assert all(take(next(x for x in primary if x['path']==t['path']))==t for t in fixed)
assert frozen['checker']['sha256']=='9f854d9eeabada0e5079ff94ebd2a56e1529cdd3785166b8bcf43dbf16f733b5'
helper=win['helper'];caller=win['owner']
assert helper['sha256']=='a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c'
assert caller['sha256']=='e0feed5c58d7abce2d7689d5e2c5c604282f83e2dd8b17eb4ee2e2bf750f4beb'
abi=files['g2_platform_abi.cp312-win_amd64.pyd']
assert abi['sha256']=='6958505a12a4ed288a32a346cf2ae9a437c72d8d1a1a69728e55e09e6da62079'
instrument=doc(doc(j['actual'])['spec'])['extractor']
assert instrument['sha256']=='919eec8caf1c5a70265ca3c93a5dfcd74daef26df3d4b582cf8aafae0fdab0d0'
scope96=checked(ROOT/'G2_V1396_R56_BOUND_FIXED_DIGEST_VIEW_V1'/'SCOPE.md','b02b5ce4bbadc7081513c50f215eb29c96f6d5a9f3c5c3ee5b1bbdcd90bec757')

component_ref=checked(ROOT/'G2_V1396_R56_BOUND_FIXED_DIGEST_VIEW_V1'/'component.json','af222b1dc1a8708a104251e49f8b8155bbd88cd14a32907546d6308f08ae49d0')
component=doc(component_ref)
assert component['anchor']==ledger and component['scope']==scope96 and component['sites']==fixed
assert component['original']==frozen['checker'] and component['readers']==['H','L','W']
candidate96=read(component['source'])
for k in ('validate','canonical','unique','meter'):
    assert ast.dump(node(candidate96,k))==ast.dump(node(checker,k))
assert digest(compact(fixed))=='4c2cf8ea315a59f94e417af48df153e53906877fb101ae411cc5c06fc629b00f'
def load_verified(ref,name):
    mod=types.ModuleType(name)
    mod.__file__=ref['path']
    exec(compile(read(ref),mod.__file__,'exec',dont_inherit=True),mod.__dict__)
    return mod
packets={k:read(item) for k,item in frozen['prepared'].items()}

negative_ref=checked(ROOT/'G2_V1397_R56_FIXED_SITES_FAILURE_CONTROLS_V1'/'negative.json','5bdffd9782eb932206813f9d86ff0732cdab34af6a766b25f78a1d6300fc5fc1')
assert doc(negative_ref)['source']==component_ref and doc(negative_ref)['rejections']==60
first_parent=read(p72['owner']).decode()
first_reader=read(p72['reader']).decode()
assert p72['owner']['sha256']=='42d39dbfa82f55bcc017c80026e067ce8bed52b94fd034f2f0278d414f592507'
assert p72['reader']['sha256']=='3502eae76e7ef41c97010282b9d32d990ced7330a6f1f9a5c454c802a1f2abb9'

from contextlib import ExitStack
input_certificate=checked(HERE/'inputs.json','00e0db8480f26aed08fb7d4debe95ce4c2680a80d98c55830e72aa9dcaebfa66')
assembly=doc(input_certificate)
assert assembly['anchor']==ledger and assembly['checker']==component['source'] and not assembly['approved']
assert assembly['ordinary_each']==1 and not assembly['automatic_retries'] and not assembly['formal_role_starts']
read(assembly['reader']);read(assembly['builder']);read(instrument)
order=('H','L','W')
old=doc(doc(acc('r56_V1229')['outside'])['intent'])
proofs={k:tuple(v['profile'])for k,v in records['paired'].items()}
scope=scope96
prepared=frozen['prepared']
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

def setup(stack,held,owner,caller,limit,run):
    for t in primary:lock(stack,held,t,'primary')
    for k,r in prepared.items():lock(stack,held,r,'archive_'+k)
    for item in [scope96,component_ref,component['source'],negative_ref,instrument,win['helper'],win['owner'],old['owner'],
                 caller,assembly['reader'],assembly['builder'],input_certificate]:
        lock(stack,held,item,'helper')
    shared=dict(schema='g2-r56-current-ab-data/1',holder=owner,fixture_only=True,role_starts=0,eligible=False,
        groups=groups,archives=prepared,reader=assembly['reader'],checker=component['source'],abi=abi,
        host=files['trusted_h.py'],validator=files['targeted_validator.py'],fixed=fixed,expected=expect,
        extractor=instrument,python=win['python'],cwd=win['cwd'],end=limit)
    assert len(compact(shared))+1<=49152
    control=save('control.json',shared)
    lock(stack,held,control,'controller')
    assert len(held)==len({rec['identity']for _,_,rec in held})==129
    recheck(held)
    run['originals']=save('originals.json',[rec for _,_,rec in held])
    run['config']=control
    run['ready']=clock()
    return control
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
    with ThreadPoolExecutor(max_workers=3) as pool:
        try:
            for role in order:
                assert clock()<limit
                args=[win['python'],'-I','-S','-B','-u','-X','utf8',assembly['reader']['path'],'--fixed-digests-once',role,conf['sha256']]
                child=subprocess.Popen(args,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                    bufsize=0,close_fds=True,cwd=win['cwd'],env={'SystemRoot':r'C:\Windows','WINDIR':r'C:\Windows'},creationflags=8)
                children[role]=child
                born=stamp(child)
                recipient={k:born[k]for k in ('pid','created')}
                assert born['exited']=='0'
                process=dict(holder=owner,recipient=recipient)
                ticket=digest(compact([role,conf['sha256'],process,limit]))
                fixed_payload=compact(dict(schema='g2-v1396-data-digests/1',role=role,data_only=True,process=process,batch=conf['sha256'],fixed=fixed))
                request=dict(role=role,config=conf,process=process,end=limit,ticket=ticket,fixed_pin=digest(fixed_payload))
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
            assert len({v['original']['pid']for v in live.values()})==3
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
    assert sys.argv[1:]==['--one-fixed-data-set']
    caller=make(Path(__file__))
    self_stamp=stamp(types.SimpleNamespace(_handle=-1,pid=os.getpid()))
    owner={k:self_stamp[k]for k in ('pid','created')}
    start=clock();end=start+90_000_000_000
    folder.mkdir()
    intent=save('intent.json',dict(scope=scope,anchor=ledger,owner=caller,holder=owner,frozen=input_certificate,begin=start,end=end,
        children=3,ordinary_each=1,automatic_retries=0,role_starts=0))
    run=dict(schema='g2-v1398-same-window-fixed-only/1',state='UNKNOWN_NO_RETRY',anchor=ledger,intent=intent,inputs={},release={},terminals={},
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
        assert run['released']==run['held']==129 and run['closed_at']<end
        run['state']='THREE_PAIRED_FIXED_READERS_TERMINAL'
    except BaseException:run['issue']=traceback.format_exc()[-2200:]
    rec=save('outside.actual.json',run)
    print(json.dumps([rec,run['state'],run.get('issue'),{k:doc(v)['exit']for k,v in run['terminals'].items()}]))
    return 2 if 'issue'in run else 0
if __name__=='__main__':raise SystemExit(main())
