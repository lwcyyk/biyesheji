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

ref99=checked(ROOT/'G2_V1399_R56_FIXED_SOURCE_LIVE_RECONCILIATION_V1'/'independent.json','b109a1de997d252838387b954e301d4cf99f10441a6f86661f0b1fe0ee9b928b')
result99=doc(ref99)
assert result99['anchor']==ledger and not result99['formal_credit'] and not result99['ordinary_remaining']
scope=checked(ROOT/'G2_V1400_R56_ROOT_RETAINED_SOURCE_COMPARISON_V1'/'SCOPE.md','df61360144c1bbe3c116d92ffb0ed43f14e7878b22490778d5fa3deb485d9d0c')
selected=[z for z in groupA if z in catalogue['local']['ROOT']]
assert len(selected)==67 and sum(v['bytes']+1 for v in selected)==1430049
assert [z for z in groupA if z not in selected]==fixed
assert all(ident(next(item for item in primary if item['path']==r['path']))==r for r in groupA)
assert p83['component']['sha256']=='6a45f495955952b44aa68a227b66ee0a9bd18cb1f95b9035041558b8fe07d970'
assert p83['caller']['sha256']=='258ba2b44a14e273919bea89b2f2ac7dca7670836cadd0b528f1bdf19402943a'
source_map={k:files[k+'.py'] for k in ('r56_descriptor','file_facade','process_facade','direct_sdk')}
rawsdk=code('direct_sdk')
assert 'api.source_end_identity(handle, before)' in rawsdk and 'if api.read(handle, 1) != b""'in rawsdk
assert not candidate['formal_loader_enabled']

end="\n    bundle=load(plan['source_batch'],'_observed_data_group')\n    selected=plan['selected']\n    assert len(selected)==67 and sum(row['bytes']+1 for row in selected)==1430049\n    assert len(set(r['identity']for r in selected))==67 and all(r in plan['A'] for r in selected)\n    bundle.validate('A',plan['A'])\n    assert plan['archive']['sha256']==bundle.EXPECTED_DIGEST['A']\n    handles=[]\n    def compare_shape(row,found):\n        assert found['identity']==row['identity'] and found['bytes']==row['bytes'] and found['directory'] is False\n    def raw_assertion(before,known):\n        assert set(known)=={'path','identity','bytes','sha256'} and known==before\n    stats=[];rechecked=[]\n    tick=time.perf_counter_ns\n    lines=0\n    start=tick()\n    live=None\n    try:\n        for row in selected:\n            path=Path(row['path'])\n            h=api.open(path,0x80020080,share=1)\n            handles.append((h,row))\n            first=api.identity(h,path,require_unique_link=True)\n            compare_shape(row,first)\n        assert len(handles)==len(api.owned)==67\n        group=bundle.Window(abi,msg['end'])\n        profile=group.packed(bundle,'A',plan['A'],plan['archive'])\n        assert profile['files']==71 and profile['stream_end'] and group.live==0 and group.maximum==2\n        assert group.ids==[r['identity']for r in plan['A']]\n        op=group.count\n        group_calls=sum(op[n]for n in ('lstat','opened','closed','identity_calls','body_calls'))\n        group_reads=op['metadata']+op['body_requests']\n        assert group_calls<=900 and group_reads<=450000\n        seen={z['path']:z for z in plan['A']}\n        for h,row in handles:\n            actual=seen[row['path']]\n            raw_assertion(row,actual)\n            api.source_end_identity(h,row)\n            assert not h.closed\n        phase=meter.n\n        commitment=sha256(json.dumps(dict(group=profile,identities=group.ids,held=[r['identity']for h,r in handles]),\n            ensure_ascii=True,separators=(',',':'),sort_keys=True).encode('ascii')).hexdigest()\n        sign=dict(at=tick(),pid=os.getpid(),parent=os.getppid(),held=meter.live_handles,commitment=commitment,\n            headers=phase,profile=profile)\n        print(json.dumps(sign,ensure_ascii=True,separators=(',',':')),flush=True)\n        raw=sys.stdin.buffer.readline(4097)\n        assert 1<=len(raw)<=4096 and raw.endswith(b'\\n')\n        live=json.loads(raw)\n        assert live['commitment']==commitment and live['pid']==os.getpid()and live['parent']==os.getppid()and live['at']>=sign['at']\n        assert live['data_only'] is True and tick()<msg['end']\n        for i,(h,row) in enumerate(handles):\n            path=Path(row['path'])\n            start_call=meter.n\n            observed,record=sdk.hash_and_pin(api,path,row['sha256'],require_unique_link=True)\n            try:\n                assert h.value!=observed.value and not h.closed\n                raw_assertion(row,record)\n            finally:observed.close()\n            assert observed.closed\n            stats.append(dict(path=row['path'],identity=row['identity'],sha256=row['sha256'],bytes=row['bytes'],\n                calls=meter.n-start_call,end=meter.n,from_call=start_call))\n        baseline_end=meter.n\n        for h,row in handles:\n            assert not h.closed\n            actual=api.identity(h,Path(row['path']),require_unique_link=True)\n            compare_shape(row,actual)\n            api.source_end_identity(h,row)\n            rechecked.append(row['identity'])\n        last=meter.n\n    finally:\n        for h,row in reversed(handles):\n            if not h.close_attempted:h.close(tail=True)\n    assert not api.owned and not api.files.pending and not meter.live_handles and not meter.retained\n    assert all(h.closed for h,item in handles) and len(stats)==67\n    assert len(api.records)==268 and [r['state']for r in api.records].count('CLOSED')==134\n    assert meter.n+group_calls<=4096 and meter.bytes+group_reads<=4194304\n    record=dict(first_ns=start,finished=tick(),request=msg,confirm=live,compared=stats,initial_end=phase,full_read_end=baseline_end,\n        last_check=last,held_end=rechecked,observed_ids=group.ids,grouped=op,group_profile=profile,group_calls=group_calls,\n        group_reads=group_reads,group_peak=group.maximum,direct_peak=meter.peak_handles,live=meter.live_handles,states=[r['state']for r in api.records],\n        direct_calls=meter.n,direct_read_bytes=meter.bytes,charges=meter.all,official_role_starts=0,formal_R56_starts=0,formal_native_starts=0)\n    raw=(json.dumps(record,ensure_ascii=True,separators=(',',':'))+'\\n').encode('ascii')\n    assert len(raw)<245760 and sys.stdout.buffer.write(raw)==len(raw)\n    sys.stdout.buffer.flush()\nif __name__=='__main__':main()\n"
main="\nfrom concurrent.futures import ThreadPoolExecutor,TimeoutError as WaitExpired\nclock=time.perf_counter_ns\ndef main():\n    assert __debug__ and not live.exists() and sys.argv[1:]==['--one-retained-comparison'] and not ctypes.windll.shell32.IsUserAnAdmin()\n    owner=make(Path(__file__))\n    begin=clock();limit=begin+90_000_000_000\n    live.mkdir()\n    holder=stamp(types.SimpleNamespace(_handle=-1,pid=os.getpid()))\n    plan=save('intent.json',dict(holder=holder,begin=begin,end=limit,caller=owner,reader=reader,scope=scope,prior=ref99,\n         anchor=ledger,ordinary_quota=1,automatic_retries=0,formal_native_starts=0))\n    result=dict(intent=plan,anchor=ledger,state='UNKNOWN_NO_RETRY',ordinary_remaining=0,automatic_retries=0,formal_dispatch_allowed=False,\n         formal_native_starts=0,formal_native_remaining=1,formal_R56_starts=0,protected_writes=0,formal_credit=0,role_starts=0,\n         actual_formal_overrun='UNKNOWN')\n    stack=Handles();held=[]\n    try:\n        try:\n            with stack:\n                for item in [*primary,frozen['prepared']['A'],frozen['checker'],helper,caller,scope,owner,reader,ref99,setup_ref]:\n                    guard(stack,held,Path(item['path']),item)\n                data=save('config.json',dict(data_only=True,approved=False,tools=source_map,source_batch=frozen['checker'],\n                     selected=selected,A=groupA,archive=frozen['prepared']['A'],python=win['python'],abi=abi,role_starts=0))\n                guard(stack,held,Path(data['path']),data)\n                assert len(held)==len({z['identity'] for fd,h,z in held})==124\n                recheck(held)\n                result['originals']=save('held.json',[z for fd,h,z in held])\n                ready=clock()\n                result['ready']=ready\n                assert ready<limit\n                cmd=[win['python'],'-I','-S','-B','-u','-X','utf8',reader['path']]\n                with subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,\n                    cwd=win['cwd'],env={'SystemRoot':r'C:\\Windows','WINDIR':r'C:\\Windows'},bufsize=0,close_fds=True,creationflags=8)as proc:\n                    initial=stamp(proc)\n                    message=dict(parent=os.getpid(),pid=proc.pid,cfg=data,end=limit)\n                    b=save('birth.json',dict(intent=plan,original=initial,request=message,at=clock()))\n                    late=False;issue=None;prefix=b''\n                    with ThreadPoolExecutor(max_workers=1)as pool:\n                        future=pool.submit(proc.stdout.readline,4097)\n                        try:\n                            body=compact(message)+b'\\n'\n                            assert len(body)<=4096 and proc.stdin.write(body)==len(body)\n                            proc.stdin.flush()\n                            prefix=future.result(timeout=max(.1,(limit-clock())/1e9))\n                            assert prefix.endswith(b'\\n') and len(prefix)<=4096\n                            offer=json.loads(prefix)\n                            assert offer['held']==67 and offer['pid']==proc.pid and offer['parent']==os.getpid()\n                            assert offer['profile']['files']==71 and offer['profile']['stream_end']\n                            assert stamp(proc)==initial and not initial['exited'].strip('0')\n                            recheck(held)\n                            confirm=dict(parent=os.getpid(),pid=proc.pid,data_only=True,commitment=offer['commitment'],at=clock())\n                            assert offer['at']<confirm['at']<limit\n                            result['joint']=save('joint.json',dict(ready=offer,observation=initial,retained=len(held),answer=confirm))\n                            ack=compact(confirm)+b'\\n'\n                            assert len(ack)<=4096 and proc.stdin.write(ack)==len(ack)\n                            proc.stdin.flush()\n                        except WaitExpired:\n                            late=True\n                            result['cutoff']=save('cutoff.json',dict(state='UNKNOWN_NO_RETRY',at=clock(),birth=b))\n                        except BaseException:\n                            issue=traceback.format_exc()[-850:]\n                        finally:\n                            try:proc.stdin.close()\n                            except OSError:pass\n                            proc.stdin=None\n                        prefix=future.result()\n                    try:ending,err=proc.communicate(timeout=max(.1,(limit-clock())/1e9))\n                    except subprocess.TimeoutExpired:\n                        late=True\n                        result['timeout']=save('terminal_cutoff.json',dict(state='UNKNOWN_NO_RETRY',at=clock(),birth=b))\n                        ending,err=proc.communicate()\n                    final=stamp(proc)\n                    status=proc.returncode\n                    ends=dict(stdout=proc.stdout.closed,stderr=proc.stderr.closed)\n                proc._handle.Close()\n                out=prefix+ending\n                result['terminal']=save('terminal.json',dict(birth=b,original=final,closed=True,exit=status,eof=ends,late=late,\n                      stdout=save('stdout.raw',out),stderr=save('stderr.raw',err),at=clock()))\n                recheck(held)\n                result['last_identity']=clock()\n                assert {**final,'exited':'0'}==initial and int(final['exited'])>int(initial['created'])\n                assert not late and issue is None and max(len(out),len(err))<=262144 and not err and status==0 and all(ends.values()),(issue,err[-950:])\n                data=json.loads(ending)\n                assert data['request']==message and data['confirm']==confirm and data['live']==0 and len(data['compared'])==67\n                result.update(direct_calls=data['direct_calls'],grouped=data['group_reads'],paired=data['direct_read_bytes'])\n        finally:result.update(held=len(held),closed=len(stack.closed),end=clock())\n        assert result['end']<limit and result['held']==result['closed']==124\n        result['state']='ROOT_CATALOGUE_GROUP_AND_INDEPENDENT_RETAINED_READ_ONLY'\n    except BaseException:result['issue']=traceback.format_exc()[-1536:]\n    rec=save('outside.actual.json',result)\n    print(json.dumps([rec,result['state'],result.get('issue'),result.get('direct_calls'),result.get('grouped')]))\n    return 2 if result.get('issue') else 0\nif __name__=='__main__':raise SystemExit(main())\n"

src=read(p83['component']).decode()
text=src[:src.index('    observed=[]')]+end
for a1,a2 in [('sys.stdin.buffer.read(4097)','sys.stdin.buffer.readline(4097)'),('self.live_handles<=1','self.live_handles<=68'),('self.live_handles==1','self.live_handles>0'),
        ('self.n+1<=4096 and self.bytes+read<=4194304','self.n+1<=3196 and self.bytes+read<=3744304')]:
    assert text.count(a1)==1,a1
    text=text.replace(a1,a2)
assert 'sys.stdin.buffer.read(4097)'not in text and text.count('readline(4097)')==2
old=read(p83['caller']).decode()
includes=old[old.index('from contextlib import ExitStack'):old.index('def main():')]
assert includes.count('method(read(')==1
includes=includes.replace('method(read(','node(read(')
reader=ref(HERE/'root_data.py',text.encode())
owner_preamble=Path(__file__).read_text('utf8').split('\nend=')[0]
source=owner_preamble+f"\nreader=checked(HERE/'root_data.py','{reader['sha256']}')\nsetup_ref=checked(HERE/'prepare.py','{make(Path(__file__))['sha256']}')\n"+includes+main
compile(text,'root_data.py','exec')
compile(source,'owner.py','exec')
import builtins,symtable
def lookup(t):
    names={v.get_name()for v in t.get_symbols()if v.is_referenced()and v.is_global()}
    for c in t.get_children():names|=lookup(c)
    return names
for program in (source,text):
    sym=symtable.symtable(program,'input','exec')
    missing=lookup(sym)-set(dir(builtins))-{'__file__','stamp','guard','recheck','Handles'}-{s.get_name()for s in sym.get_symbols()if s.is_imported()or s.is_assigned()or s.is_namespace()}
    assert not missing,missing
create(HERE/'root_data.py',text.encode())
create(HERE/'owner.py',source.encode())
print(reader,make(HERE/'owner.py'))
