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
ledger=checked(ROOT/"G2_V1425_PARTIAL_LEDGER_V1.json","579f7bd639f31ef5a26dc1bf467ac34073648d61a9e109484f5b144c2f09a950")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1425'
assert prior['acceptance']['sha256']=='45562d5d119bc21bdcf63cacc82c27b539a3a0b9ea222f8b8db908c5790236d0'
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

scope=checked(HERE/'SCOPE.md','c4b565ab766e860d1a03244763f6179b58f2af1104164600b6be10235e239d80')
setup_ref=checked(d(1427)/'independent.json','499d6d1cf26580fed92d2c81d686c27a88bb778ee2023add7436845a3cad83bc')
eof=doc(setup_ref)
assert eof['anchor']==ledger and not eof['ordinary_remaining'] and eof['original_positions']==67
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
reader=checked(HERE/'reader.py','67a8dff4138dcaec6750c9ac888120ae6ac13ad745129b2687f7defd2a449c54')
r29=checked(d(1429)/'classified.json','0c94375bb9cb464240ea81dfac14ca298a2f396734b134402d8fff0fe7ba16ee')
sec=doc(r29)
assert sec['anchor']==ledger and not sec['ordinary_remaining']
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
def main():
    assert __debug__ and not live.exists() and sys.argv[1:]==['--one-four-sdk-site-comparison'] and not ctypes.windll.shell32.IsUserAnAdmin()
    owner=make(Path(__file__))
    begin=clock();limit=begin+90_000_000_000
    live.mkdir()
    holder=stamp(types.SimpleNamespace(_handle=-1,pid=os.getpid()))
    plan=save('intent.json',dict(holder=holder,begin=begin,end=limit,caller=owner,reader=reader,scope=scope,prior=r29,
         anchor=ledger,ordinary_quota=1,automatic_retries=0,formal_native_starts=0))
    result=dict(intent=plan,anchor=ledger,state='UNKNOWN_NO_RETRY',ordinary_remaining=0,automatic_retries=0,formal_dispatch_allowed=False,
         formal_native_starts=0,formal_native_remaining=1,formal_R56_starts=0,protected_writes=0,formal_credit=0,role_starts=0,
         actual_formal_overrun='UNKNOWN')
    stack=Handles();held=[]
    try:
        try:
            with stack:
                for item in [*primary,helper,caller,scope,owner,reader,r29,instrument]:
                    guard(stack,held,Path(item['path']),item)
                data=save('config.json',dict(data_only=True,approved=False,tools=source_map,
                     factory=instrument,core=core,H=files["trusted_h.py"],L=files["targeted_validator.py"],root=files["root_provider.py"],python=win['python'],abi=abi,role_starts=0))
                guard(stack,held,Path(data['path']),data)
                assert len(held)==len({z['identity'] for fd,h,z in held})==122
                recheck(held)
                result['originals']=save('held.json',[z for fd,h,z in held])
                ready=clock()
                result['ready']=ready
                assert ready<limit
                cmd=[win['python'],'-I','-S','-B','-u','-X','utf8',reader['path']]
                with subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                    cwd=win['cwd'],env={'SystemRoot':r'C:\Windows','WINDIR':r'C:\Windows'},bufsize=0,close_fds=True,creationflags=8)as proc:
                    initial=stamp(proc)
                    message=dict(parent=os.getpid(),pid=proc.pid,cfg=data,end=limit)
                    b=save('birth.json',dict(intent=plan,original=initial,request=message,at=clock()))
                    late=False;issue=None;prefix=b''
                    with ThreadPoolExecutor(max_workers=1)as pool:
                        future=pool.submit(proc.stdout.readline,4097)
                        try:
                            body=compact(message)+b'\n'
                            assert len(body)<=4096 and proc.stdin.write(body)==len(body)
                            proc.stdin.flush()
                            prefix=future.result(timeout=max(.1,(limit-clock())/1e9))
                            assert prefix.endswith(b'\n') and len(prefix)<=4096
                            offer=json.loads(prefix)
                            assert offer['held']==1 and offer['pid']==proc.pid and offer['parent']==os.getpid()
                            assert offer['readers']==3
                            assert stamp(proc)==initial and not initial['exited'].strip('0')
                            recheck(held)
                            confirm=dict(parent=os.getpid(),pid=proc.pid,data_only=True,commitment=offer['commitment'],at=clock())
                            assert offer['at']<confirm['at']<limit
                            result['joint']=save('joint.json',dict(ready=offer,observation=initial,retained=len(held),answer=confirm))
                            ack=compact(confirm)+b'\n'
                            assert len(ack)<=4096 and proc.stdin.write(ack)==len(ack)
                            proc.stdin.flush()
                        except WaitExpired:
                            late=True
                            result['cutoff']=save('cutoff.json',dict(state='UNKNOWN_NO_RETRY',at=clock(),birth=b))
                        except BaseException:
                            issue=traceback.format_exc()[-850:]
                        finally:
                            try:proc.stdin.close()
                            except OSError:pass
                            proc.stdin=None
                        prefix=future.result()
                    try:ending,err=proc.communicate(timeout=max(.1,(limit-clock())/1e9))
                    except subprocess.TimeoutExpired:
                        late=True
                        result['timeout']=save('terminal_cutoff.json',dict(state='UNKNOWN_NO_RETRY',at=clock(),birth=b))
                        ending,err=proc.communicate()
                    final=stamp(proc)
                    status=proc.returncode
                    ends=dict(stdout=proc.stdout.closed,stderr=proc.stderr.closed)
                proc._handle.Close()
                out=prefix+ending
                result['terminal']=save('terminal.json',dict(birth=b,original=final,closed=True,exit=status,eof=ends,late=late,
                      stdout=save('stdout.raw',out),stderr=save('stderr.raw',err),at=clock()))
                recheck(held)
                result['last_identity']=clock()
                assert {**final,'exited':'0'}==initial and int(final['exited'])>int(initial['created'])
                assert not late and issue is None and max(len(out),len(err))<=262144 and not err and status==0 and all(ends.values()),(issue,err[-950:])
                data=json.loads(ending)
                assert data['request']==message and data['confirm']==confirm and data['live']==0 and len(data['entries'])==3 and data['original_closed']
                result.update(all_calls=data['all_calls'],all_requests=data['all_requests'])
        finally:result.update(held=len(held),closed=len(stack.closed),end=clock())
        assert result['end']<limit and result['held']==result['closed']==122
        result['state']='OBSERVED_FOUR_SDK_READ_SITES_ONLY'
    except BaseException:result['issue']=traceback.format_exc()[-1536:]
    rec=save('outside.actual.json',result)
    print(json.dumps([rec,result['state'],result.get('issue'),result.get('all_calls'),result.get('all_requests')]))
    return 2 if result.get('issue') else 0
if __name__=='__main__':raise SystemExit(main())
