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
ledger=checked(ROOT/"G2_V1335_PARTIAL_LEDGER_V1.json","b35fc557793355592644ef2f2b1a2831ecf3c00a06b768df121ce98411c5c964")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1335'
assert prior['acceptance']['sha256']=='9b38d4ff26a036e487cbe2439b17c46963da4625ce128d0f67c8ab1aab19b0eb'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError('assertions required')
import ast,hashlib,stat
from collections import Counter
from types import SimpleNamespace as NS
scope=checked(ROOT/'G2_V1336_R56_PATH_METADATA_COUNTEREXAMPLE_V1'/'SCOPE.md','bbd508ae1abcd41c1e7d61ebff2b34c322c65538e17b80bcd4a05de8288fb61d')
inventory=a['r56_V1328_V1329_current_origin_inventory']
case=doc(inventory['independent'])
assert inventory['independent']['sha256']=='c6052bf8118c33145ed2c31583a33852826900864e8d903bf4b1a352aca546a2'
for t in case['inventory']:read(t)
read(case['verifier'])
assert case['selected_conditional_calls']==11042 and case['selected_conditional_gap']==1042
profile=doc(inventory['proposed'])
assert not profile['approved'] and not profile['formal_dispatch_allowed'] and profile['local']['L']==profile['local']['W']
assert profile['base']==a['r56_V1310_to_V1312_ordinary_nested_job_and_same_W']['inputs']
window=doc(profile['base']);driver=window['public']['Driver']
old=doc(profile['build']);objects={Path(x['path']).name:x for x in old['files']}
assert len(objects)==22 and not old['protected_publication_done'] and not old['formal_loader_enabled']
for x in objects.values():read(x)
H='trusted_h.py';V='targeted_validator.py';L='direct_loader.py';R='root_provider.py'
def take(src,k):
    return next(n for n in ast.parse(src).body if getattr(n,'name',None)==k)
def literal(src,k):
    return ast.literal_eval(next(n.value for n in ast.parse(src).body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None)==k))
assert not literal(read(objects[L]),'_QUALIFIED_LOADER_READY')
assert literal(read(objects[H]),'DRIVER_SHA')==literal(read(objects[V]),'DRIVER_SHA')==driver['sha256']
assert len(Path(driver['path']).parts)==5 and driver['bytes']==59734

base_ref=checked(ROOT/'G2_V1336_R56_PATH_METADATA_COUNTEREXAMPLE_V1'/'counterexample.json','f03391503b4571bff3c6cb9e46d3dc3d7c62f156effc4ea6830b4a2b0831639b')
baseline=doc(base_ref)
assert baseline['anchor']==ledger and baseline['scope']==scope and baseline['driver']==driver
assert baseline['current_profile']==inventory['independent'] and baseline['state']=='EXISTENCE_AND_UNFOLLOWED_METADATA_PAIRS_REPRODUCED'
for sample in baseline['measurements'].values():
    assert len(sample['calls'])==15 and sample['reads']==59735
    assert [r['site'] for r in sample['calls'][:10]]==['exists','lstat']*5
read(baseline['verifier'])

staged_ref=checked(ROOT/'G2_V1337_R56_SINGLE_LSTAT_GUARDS_WORKTREE_V1'/'candidate.json','b3e01e12300082e35bdf5e1bf6c63ac3550e4150c7ccd059b3c4409d2058816a')
staged=doc(staged_ref)
assert staged['prior']==profile['build'] and staged['source_baseline']==base_ref and set(staged['changes'])=={H,V,L,R}
assert staged['anchor']==ledger and not staged['formal_loader_enabled'] and not staged['protected_publication_done']
read(staged['patch']);read(staged['builder'])
now={Path(z['path']).name:z for z in staged['files']}
for k,z in now.items():
    assert z['parent_sha256']==objects[k]['sha256']
    read(z)
assert literal(read(now[H]),'VALIDATOR_SHA')==now[V]['sha256']
assert not literal(read(now[L]),'_QUALIFIED_LOADER_READY')
roster=doc(staged['catalogue'])
assert not roster['approved'] and not roster['execution_authorized']
initial={Path(r['path']).name for r in window['initial']}
assert len(initial)==17
reader=doc(case['reader'])
def compact(t):
    return {k:t[k] for k in ('path','bytes','sha256')}
def pick(p):
    if isinstance(p,dict):return compact(p)
    return ref(p,p.read_bytes())
past={r['path']:r for r in doc(doc(a['r56_V1310_to_V1312_ordinary_nested_job_and_same_W']['actual'])['ready'])['physical'][:110]}
def fixed(role,leaf):
    if leaf in now:return pick(now[leaf])
    matched,=[i for i in past.values() if Path(i['path']).name==leaf]
    return pick(matched)
r54=checked(ROOT.parent/'2026-11-17_r54'/'SOURCE_LOCK.json',literal(read(now[H]),'R54_LOCK_SHA'))
r55=checked(ROOT.parent/'2026-11-17_r55'/'R55_FINAL_SOURCE_LOCK.json',literal(read(now[H]),'R55_LOCK_SHA'))
matrix,=[item for item in doc(r54)['delivery_files'] if Path(item['path']).name=='R54_EIGHT_RESOURCE_ADMISSION_MATRIX.json']
r52=reader['R52']
wanted={'R52_SUPPLEMENTAL_TEST_PLAN.json','R52_LOCAL_FIXTURE_SPEC.json','R52_MINIMAL_RESOURCE_BUDGET.json','R52_OUTPUT_AND_CLEANUP_CONTRACT.json'}
r52rows=[r52]+[x for x in doc(r52)['delivery_files'] if Path(x['path']).name in wanted]+[doc(r52)['original28_manifest']]
assert len(r52rows)==6
reads={}
for k in ('H','L','W'):
    rows=[]
    def add(label,t):
        item=pick(t)
        p=Path(item['path'])
        if p.parent==Path(now[L]['path']).parent:
            destination=now[p.name]['future_path']
        else:destination=item['path']
        rows.append(dict(site=label,input=item,projection=destination))
    for row in roster['local'][k]:
        if Path(row['path']).name not in initial:add('nonshared',row)
    assert len(rows)=={'H':78,'L':84,'W':84}[k]
    for name in ([H] if k=='H' else [])+[V,'test_dsat_runner_poison_classification.py','run_dsat_current_build_regressions.py','run_dsat_poison28_supervisor.py','python.exe']:
        add('fixed',fixed(k,name))
    if k=='H':
        for q in (r55,r54,matrix):add('history',q)
        add('provider_binding',now[R])
    else:
        for q in r52rows:add('R52_group',q)
    if k!='W':add('provider_runtime',now[R])
    assert len(rows)==case['scenarios'][k]['full_reader_files']
    reads[k]=rows
assert sum(map(len,reads.values()))==280
nested=doc(case['nested'])
archive=Path(nested['summaries']['W']['stdout']['path']).parent/'work'
artifacts=[x for x in nested['inventory'] if Path(x['path']).parent.parent==archive]
assert len(artifacts)==76
parts={k:dict(old=objects[k],new=now[k]) for k in (H,V)}

component_scope=checked(ROOT/'G2_V1338_R56_READER_AND_GUARD_COMPARISON_V1'/'SCOPE.md','097830fea2fe770d32fee38cd7c068f926caad48552d7544a44ece5e8b1e56fd')
component=checked(ROOT/'G2_V1338_R56_READER_AND_GUARD_COMPARISON_V1'/'measure.py','934e38e647ea52f5e9f68b336dcc5c60a9e1e8e86be9bb5abebeabdf80769cd2')
base_dir=ROOT/'G2_V1338_R56_READER_AND_GUARD_COMPARISON_V1'/'actual'
image=Path(window['python'])
prior_claims=doc(doc(a['r56_V1310_to_V1312_ordinary_nested_job_and_same_W']['actual'])['ready'])
exe,=[i for i in prior_claims['physical'] if Path(i['path'])==image]
assert exe['sha256']=='50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869'
absent=[str(base_dir/('absent_'+str(j))) for j in range(20)]
plan=dict(eligible=False,reads=reads,artifacts=artifacts,extractor=baseline['verifier'],parts=parts,driver=driver,
    absent=absent,python=str(image),cwd=window['cwd'])
helper=window['helper'];basis=window['owner']
assert helper['sha256']=='a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c'
assert basis['sha256']=='e0feed5c58d7abce2d7689d5e2c5c604282f83e2dd8b17eb4ee2e2bf750f4beb'
def claims():
    rows={}
    for item in [exe,component,baseline['verifier'],*artifacts,driver,objects[V],objects[H]]+[x['input'] for v in reads.values() for x in v]:
        p=Path(item['path'])
        if p in rows:
            assert rows[p]['sha256']==item['sha256'] and rows[p]['bytes']==item['bytes']
            continue
        info=compact(item)
        if p==Path(r52rows[-1]['path']):
            assert item['sha256']==r52rows[-1]['sha256']
            info['links']=2
        if 'identity' in item:info['identity']=item['identity']
        rows[p]=info
    return rows

import ctypes,sys,subprocess,time,types
from ctypes import wintypes
from contextlib import ExitStack
mod=types.ModuleType('_fixed_read_only_claim')
mod.__file__=helper['path']
exec(compile(read(helper),mod.__file__,'exec',dont_inherit=True),mod.__dict__)
exec(compile(ast.Module([take(read(basis),k) for k in ('Handles','guard','recheck','stamp')],type_ignores=[]),'<holder>','exec'),globals())
api=ctypes.WinDLL('kernel32.dll',use_last_error=True)
api.GetProcessTimes.argtypes=[wintypes.HANDLE]+[ctypes.POINTER(ctypes.c_ulonglong)]*4
api.GetProcessTimes.restype=wintypes.BOOL
api.GetProcessId.argtypes=[wintypes.HANDLE];api.GetProcessId.restype=wintypes.DWORD
def save(leaf,obj):
    p=base_dir/leaf
    body=obj if isinstance(obj,bytes) else encode(obj)
    create(p,body)
    return ref(p,body)
def main():
    assert sys.argv[1:]==['--compare-public-reader-positions'] and not base_dir.exists()
    assert not ctypes.windll.shell32.IsUserAnAdmin()
    caller=ref(Path(__file__),Path(__file__).read_bytes())
    files=claims()
    assert len(files)==180 and sum(x['bytes'] for x in files.values())<33554432
    start=time.perf_counter_ns();until=start+90_000_000_000
    base_dir.mkdir()
    intent=save('intent.json',dict(anchor=ledger,scope=component_scope,owner=caller,component=component,worktree=staged_ref,baseline=base_ref,
        helper=helper,holder_source=basis,owner_pid=os.getpid(),ordinary_starts_limit=1,role_starts=0,protected_writes=0,
        formal_native_starts=0,formal_R56_starts=0,automatic_retries=0,start=start,deadline=until))
    result=dict(schema='g2-v1338-read-only-physical-pair/1',state='UNKNOWN_NO_RETRY',anchor=ledger,intent=intent,
                formal_native_starts=0,formal_native_remaining=1,formal_R56_starts=0,role_starts=0,protected_writes=0,
                formal_dispatch_allowed=False,automatic_retries=0,ordinary_remaining=0)
    held=[];stack=Handles()
    try:
        try:
            with stack:
                spec=save('rows.json',plan);result['spec']=spec
                for p,r in files.items():guard(stack,held,p,r)
                guard(stack,held,Path(spec['path']),spec)
                assert len(held)==len({v['identity'] for _,_,v in held})==181
                recheck(held)
                result['held_originals']=save('originals.json',[r for _,_,r in held])
                assert all(not Path(p).exists() for p in absent) and time.perf_counter_ns()<until
                cmd=[str(image),'-I','-S','-B','-X','utf8',component['path']]
                with subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=window['cwd'],
                    env={'SystemRoot':r'C:\Windows','WINDIR':r'C:\Windows'},close_fds=True,creationflags=8) as child:
                    born=stamp(child)
                    payload=dict(child=child.pid,owner=os.getpid(),plan=spec,deadline=until)
                    birth=save('birth.json',dict(intent=intent,request=payload,identity=born,at=time.perf_counter_ns()))
                    late=False
                    try:out,err=child.communicate(encode(payload),timeout=max(.1,(until-time.perf_counter_ns())/1e9))
                    except subprocess.TimeoutExpired:
                        late=True;save('timeout.json',dict(state='UNKNOWN_NO_RETRY',birth=birth))
                        out,err=child.communicate()
                    end=stamp(child)
                    eof=child.stdout.closed and child.stderr.closed
                    rc=child.returncode
                child._handle.Close()
                result['terminal']=save('terminal.json',dict(original=end,birth=birth,exit=rc,late=late,streams_ended=eof,
                    stdout=save('stdout.raw',out),stderr=save('stderr.raw',err),closed=True,at=time.perf_counter_ns()))
                recheck(held)
                result['rechecked_at']=time.perf_counter_ns()
                assert all(not Path(p).exists() for p in absent)
                assert end['pid']==born['pid'] and born['created']==end['created'] and born['exited']=='0' and int(end['exited'])>int(end['created'])
                assert not late and rc==0 and eof and not err,(rc,err[-600:])
                sample=json.loads(out)
                assert len(sample['cases'])==6 and sample['origin']==payload
                result['measurements']=[{k:x[k]for k in ('role','edition','full_input_calls','total')} for x in sample['cases']]
        finally:result.update(held=len(held),closed=len(stack.closed),ended=time.perf_counter_ns())
        assert result['held']==result['closed']==181 and result['ended']<until
        result['state']='ORDINARY_PAIRED_READER_COUNTERS_CAPTURED'
    except BaseException:
        import traceback
        result['issue']=traceback.format_exc()[-1350:]
    docref=save('outside.actual.json',result)
    print(json.dumps([docref,result['state'],result.get('issue'),result.get('measurements')]))
    return 2 if 'issue' in result else 0
if __name__=='__main__':raise SystemExit(main())
