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
ledger=checked(ROOT/"G2_V1437_PARTIAL_LEDGER_V1.json","eee0ce3b92060b826d08c4288ae85c19e172ea784713acdcf557f2ac632987a7")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1437'
assert prior['acceptance']['sha256']=='9c125d589c04b8023109113600c6dec128f5662e49872b223d6130dca576fc48'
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

ref99=checked(ROOT/'G2_V1399_R56_FIXED_SOURCE_LIVE_RECONCILIATION_V1'/'independent.json','b109a1de997d252838387b954e301d4cf99f10441a6f86661f0b1fe0ee9b928b')
result99=doc(ref99)
assert result99['anchor']['sha256']=='98cad8de01622469facb31927fb02b782dc9ec4ccaa95f7588e73a61934b8128' and not result99['formal_credit'] and not result99['ordinary_remaining']

scope=checked(HERE/'SCOPE.md','f6c71061418704f8b565e98bc58f47a6188a93e98d25f5174ae1eeed90e75af5')
prior_ledger=checked(ROOT/'G2_V1425_PARTIAL_LEDGER_V1.json','579f7bd639f31ef5a26dc1bf467ac34073648d61a9e109484f5b144c2f09a950')
assert a['previous_acceptance']==doc(prior_ledger)['acceptance']
setup_ref=checked(d(1427)/'independent.json','499d6d1cf26580fed92d2c81d686c27a88bb778ee2023add7436845a3cad83bc')
eof=doc(setup_ref)
assert eof['anchor']==prior_ledger and not eof['ordinary_remaining'] and eof['original_positions']==67
lineage=doc(eof['held_set'])[:114]
assert len(primary)==len(lineage) and all(ident(x)==ident(y) for x,y in zip(primary,lineage,strict=True))
selected=[ident(y) for y in lineage if y['links']==1]
assert len(selected)==101 and all(Path(x['path']).drive.lower()=='d:' for x in selected)
assert all(x in selected for x in groupA)
assert all(x['links']==2 and Path(x['path']).drive.lower()=='c:' for x in lineage if x['links']!=1)
source_map={k:files[k+'.py'] for k in ('r56_descriptor','file_facade','process_facade','direct_sdk')}
assert 'self.api.allowed_mask(handle, descriptor["raw"], self.ordinary)' in Rp
assert 'descriptor["protected"] and not (granted & MUTATION)' in Rp
assert 'self._call(27, (handle, 7, raw, 4096, used))' in code('file_facade')
reader=checked(HERE/'joint_reader.py','b5ff5bfcb1135f7b26545a20cc6315a13b138ee525d623a89df35f5ccb01dd5d')
r29=checked(d(1429)/'classified.json','0c94375bb9cb464240ea81dfac14ca298a2f396734b134402d8fff0fe7ba16ee')
sec=doc(r29)
assert sec['anchor']==prior_ledger and not sec['ordinary_remaining']
core,=[row for row in selected if Path(row['path']).name.startswith('cc02_windows_host_')]
assert core['sha256']=='1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d'
assert all('PROTECTION_SDK' in text for text in (WH,W))
assert all(p in Rp for p in ('raw = reader(SDK, SDK_BYTES)','need(len(raw) == SDK_BYTES','initial_read, budget, counter, native'))
assert 'helper.Protection(bounded_read' in WH and 'helper.Protection(read_bytes' in W
from contextlib import ExitStack
import ctypes,types,time,subprocess,traceback
from ctypes import wintypes
mod=types.ModuleType('_held')
mod.__file__=helper['path']
exec(compile(read(helper),mod.__file__,'exec',dont_inherit=True),mod.__dict__)
exec(compile(ast.Module([node(read(win['owner']),k) for k in ('Handles','stamp','guard','recheck')],type_ignores=[]),'<held>','exec'),globals())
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

from concurrent.futures import ThreadPoolExecutor,TimeoutError as WaitExpired
clock=time.perf_counter_ns

from concurrent.futures import wait
import zlib
order=('ROOT','H','L','W')
r31=checked(d(1431)/'reconciliation.json','42172a4fff8a41429869fbdec88983fb5c75d836bf1c1e37368197d1642edadc')
m32=checked(d(1432)/'profile.json','8607a0aa28016db3a05784026d8ea3447ca0dffb5931f3cc6a26decc62d11e6d')
profile=doc(m32)
assert profile['anchor']==prior_ledger and profile['scope']['sha256']=='c664ff6318cfb6a5a919c167ab86bcdce2f081b1a2b340393bfe0fe6e8789ab7' and profile['origin']==r31 and profile['expected']==core
assert not profile['approved'] and len(profile['refusals'])==16 and not profile['formal_dispatch_allowed']
ref_control=doc(acc('r56_V1398')['independent'])['caller']
old=doc(doc(acc('r56_V1229')['outside'])['intent'])
prior_owner=read(old['owner']).decode()
assert old['owner']['sha256']=='492614817339f70f2d7dac32082b59a3708e83f73f89c14a496f5a4397f699f3'
exec(compile(prior_owner[prior_owner.index('class Peak('):prior_owner.index('def put(')],'<frozen peak query>','exec'),globals())
assembly=dict(reader=reader,ordered_identity_sha256={k:core['sha256']for k in order})
stream=profile['stream']
m35=checked(d(1435)/'combined.json','8170a3f9c5b8ab2f8f5446c3800d7265a757f5299d88fffdda1923643df5757d')
prior_data=doc(m35)
decoder=prior_data['source']
assert prior_data['anchor']==prior_ledger and prior_data['SDK']==profile['refusals'] and not prior_data['formal_credit']
assert digest(compact(fixed))=='4c2cf8ea315a59f94e417af48df153e53906877fb101ae411cc5c06fc629b00f'
assert set(groups)==set(frozen['prepared'])=={'A','B'}
assert len(groups['A'])==71 and len(groups['B'])==8
assert all(t in groups['A'] for t in fixed)
assert set(order)==set(('ROOT','H','L','W'))
assert decoder['sha256']=='2d88f5cb6f4940b8504bee31dac79b9be5e53aafd0ea44bd69d9e35538a0a7a6'
assert stream['sha256']=='47ba81c07a73049069ae8df771a2951eac64353b148c9993f4a81ff4efc5df72'
folder=live
input_certificate=m35
def setup(stack,held,owner,source,limit,run):
    extra=[helper,caller,scope,source,reader,m32,instrument,stream,decoder,ref_control,m35,*frozen['prepared'].values()]
    assert len(extra)==13
    for x in [*primary,*extra]:guard(stack,held,Path(x['path']),x)
    setup_data=dict(schema='g2-r56-current-ab-data/1',fixture_only=True,holder=owner,eligible=False,role_starts=0,
       end=limit,cwd=win['cwd'],groups=groups,archives=frozen['prepared'],fixed=fixed,
       core=core,stream=stream,checker=decoder,sdk_profile=profile['decode'],factory=instrument,
       tools=source_map,root=files['root_provider.py'],H=files['trusted_h.py'],L=files['targeted_validator.py'],
       abi=abi,approved=False,data_only=True,python=win['python'],formal_credit=0)
    assert len(compact(setup_data))+1<=49152
    conf=save('config.json',compact(setup_data)+b'\n')
    guard(stack,held,Path(conf['path']),conf)
    assert len(held)==len({x['identity']for fd,h,x in held})==128
    recheck(held)
    run['held_records']=save('held.json',[x for fd,h,x in held])
    run['config']=conf
    run['ready']=clock()
    assert run['ready']<limit
    return conf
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
                args=[win['python'],'-I','-S','-B','-u','-X','utf8',assembly['reader']['path'],'--four-archives-window',role,conf['sha256']]
                child=subprocess.Popen(args,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                    bufsize=0,close_fds=True,cwd=win['cwd'],env={'SystemRoot':r'C:\Windows','WINDIR':r'C:\Windows'},creationflags=8)
                children[role]=child
                born=stamp(child)
                recipient={k:born[k]for k in ('pid','created')}
                assert born['exited']=='0'
                process=dict(holder=owner,recipient=recipient)
                ticket=digest(compact([role,conf['sha256'],process,limit]))
                fixed_pin=digest(compact(dict(schema='g2-v1396-data-digests/1',role=role,data_only=True,process=process,batch=conf['sha256'],fixed=fixed)))
                request=dict(role=role,config=conf,process=process,end=limit,ticket=ticket,fixed_pin=fixed_pin)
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
        assert t['status']=='DATA_VERIFIED_ONLY' and digest(compact(t['request']))==messages[k]['proof'] and t['live']==0
        assert t['at']<term['at']<limit
def main():
    assert __debug__ and not ctypes.windll.shell32.IsUserAnAdmin() and not folder.exists()
    assert sys.argv[1:]==['--one-integrated-data-window']
    caller=make(Path(__file__))
    self_stamp=stamp(types.SimpleNamespace(_handle=-1,pid=os.getpid()))
    owner={k:self_stamp[k]for k in ('pid','created')}
    start=clock();end=start+90_000_000_000
    folder.mkdir()
    intent=save('intent.json',dict(scope=scope,anchor=ledger,owner=caller,holder=owner,frozen=input_certificate,reader=reader,source_controller=ref_control,begin=start,end=end,
        children=4,ordinary_each=1,automatic_retries=0,role_starts=0))
    run=dict(schema='g2-v1438-r56-joint-data/1',state='UNKNOWN_NO_RETRY',anchor=ledger,intent=intent,inputs={},release={},terminals={},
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
        assert run['released']==run['held']==128 and run['closed_at']<end
        run['state']='FOUR_SAME_CHECKER_AND_DATA_PROOFS_TERMINAL'
    except BaseException:run['issue']=traceback.format_exc()[-2200:]
    rec=save('outside.actual.json',run)
    print(json.dumps([rec,run['state'],run.get('issue'),{k:doc(v)['exit']for k,v in run['terminals'].items()}]))
    return 2 if 'issue'in run else 0
if __name__=='__main__':raise SystemExit(main())
