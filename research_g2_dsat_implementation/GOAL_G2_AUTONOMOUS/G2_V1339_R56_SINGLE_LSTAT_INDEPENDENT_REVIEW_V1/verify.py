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

receipt=checked(base_dir/'outside.actual.json','0cd10fe50d76e781ed8297bf838629149f404fa37399d7191131bd6afbd070e0')
physical=doc(receipt)
intent=doc(physical['intent'])
end=doc(physical['terminal'])
birth=doc(end['birth'])
sample=doc(end['stdout'])
held=doc(physical['held_originals'])

assert intent['anchor']==physical['anchor']==ledger and intent['worktree']==staged_ref and intent['baseline']==base_ref
assert intent['scope']==component_scope and intent['owner']['sha256']=='2de8415a5ed71ad7b84e9be9ce7f330692a58f377aa545487caa431c0fe01e27' and intent['component']==component
read(intent['owner'])
assert physical['state']=='ORDINARY_PAIRED_READER_COUNTERS_CAPTURED'
assert physical['role_starts']==physical['protected_writes']==physical['automatic_retries']==physical['ordinary_remaining']==0
assert physical['formal_native_starts']==physical['formal_R56_starts']==0 and not physical['formal_dispatch_allowed']
assert doc(physical['spec'])==plan and sample['origin']==birth['request'] and birth['intent']==physical['intent']
assert birth['request']['plan']==physical['spec'] and int(birth['identity']['exited'])==0
assert end['exit']==0 and end['closed'] and not end['late'] and end['streams_ended'] and read(end['stderr'])==b''
assert all(birth['identity'][k]==end['original'][k] for k in ('pid','created'))
assert birth['request']['child']==end['original']['pid'] and int(end['original']['created'])<int(end['original']['exited'])
assert intent['start']<=birth['at']<=sample['at']<=end['at']<=physical['rechecked_at']<=physical['ended']<intent['deadline']
inventory38=[receipt,physical['intent'],physical['held_originals'],physical['spec'],physical['terminal'],end['birth'],end['stdout'],end['stderr']]
assert {Path(z['path']) for z in inventory38}==set(base_dir.iterdir())
assert len(held)==len({x['identity'] for x in held})==physical['closed']==physical['held']==181
actual_files={Path(row['path']):row for row in held}
expected_files={**claims(),Path(physical['spec']['path']):physical['spec']}
assert set(expected_files)==set(actual_files)
for p,x in expected_files.items():
    row=actual_files[p]
    assert row['links']==x.get('links',1) and row['sha256']==x['sha256'] and row['bytes']==x['bytes']
    with p.open('rb',buffering=0) as f:
        st=os.fstat(f.fileno())
        assert f'{st.st_dev:016x}'+st.st_ino.to_bytes(16,'little').hex()==row['identity']
        assert st.st_size==x['bytes'] and st.st_nlink==row['links'] and st.st_mtime_ns==row['mtime']
        assert digest(f.read(st.st_size+1))==x['sha256'] and not f.read(1)
assert [Path(x['path']) for x in held if x['links']!=1]==[Path(r52rows[-1]['path'])]
assert all(not Path(p).exists() for p in absent)
assert sum(x['total']['calls'] for x in sample['cases'])==sample['measured_calls']<=24000
assert sum(x['total']['read_bytes'] for x in sample['cases'])==sample['measured_requests']<=67108864
measured={(x['role'],x['edition']):x for x in sample['cases']}
summary={};sites=Counter()
for k in ('H','L','W'):
    a0=measured[k,'old'];a1=measured[k,'new']
    controls=list(reads[k])
    if k=='W':
        controls.extend(dict(site='artifact',input=z) for z in artifacts)
        controls.extend(dict(site='variant_dir',input=dict(path=name)) for name in absent)
        controls.extend(dict(site='driver_path',input=driver) for _ in range(21))
    assert len(a0['items'])==len(a1['items'])==len(controls)
    assign=Counter()
    projections=Counter()
    for row,old_item,new_item in zip(controls,a0['items'],a1['items'],strict=True):
        path=Path(row['input']['path'])
        name=row['site'];depth=len(path.parts)
        assert old_item['path']==new_item['path']==str(path)
        assert old_item['phase']==new_item['phase']==name
        assert not old_item['exceptions']
        assert new_item['exceptions']==(['FileNotFoundError'] if name=='variant_dir' else [])
        expected={} if name in ('driver_path','variant_dir') else {'stat':2,'read.open':1,'read':1,'read.close':1}
        expected_bytes=row['input']['bytes']+1 if expected else 0
        assert old_item['requested']==new_item['requested']==expected_bytes
        count=depth*(2 if name=='artifact' else 1)
        assert old_item['sites']==dict(**expected,exists=count,lstat=count-int(name=='variant_dir'))
        assert new_item['sites']==dict(**expected,lstat=count)
        saved=count-int(name=='variant_dir')
        assert old_item['queries']-new_item['queries']==saved
        for item in (old_item,new_item):assert item['queries']==sum(item['sites'].values())
        assign[name]+=saved;sites[name]+=1
        if name=='artifact':projections[name]+=2*8
        elif name=='variant_dir':projections[name]+=6
        elif name=='driver_path':projections[name]+=5
        else:projections['selected_reads']+=len(Path(row['projection']).parts)
    for e in [a0,a1]:
        assert sum(z['queries'] for z in e['items'])==e['total']['calls']
        assert sum(z['queries'] for z in e['items'][:len(reads[k])])==e['full_input_calls']
        assert sum(z['requested'] for z in e['items'])==e['total']['read_bytes']
    assert a0['total']['read_bytes']==a1['total']['read_bytes']
    assert a0['sites']['read.close']==a1['sites']['read.close']==len(reads[k])+(76 if k=='W' else 0)
    gain=sum(assign.values());projected_saving=sum(projections.values())
    assert a0['total']['calls']-a1['total']['calls']==gain
    summary[k]=dict(old=a0['total'],current=a1['total'],saved=gain,by_site=assign,
        linked_old=case['scenarios'][k]['selected_calls'],projected_saving=projected_saving,
        projected_by_site=projections,projected_after=case['scenarios'][k]['selected_calls']-projected_saving)
old_calls=sum(r['old']['calls'] for r in summary.values())
new_calls=sum(r['current']['calls'] for r in summary.values())
read_width=sum(r['current']['read_bytes'] for r in summary.values())
assert (old_calls,new_calls,read_width)==(8162,4981,8057371)
assert sum(x['projected_by_site']['selected_reads'] for x in summary.values())==case['request_pair_counts']['inputs']==1396
assert sum(x['projected_saving'] for x in summary.values())==sum(case['request_pair_counts'].values())==2837
projected_total=sum(r['projected_after'] for r in summary.values())
assert projected_total==8205 and case['selected_conditional_calls']==11042

def instrument(raw,role):
    h=role=='H'
    keys=('AdmissionError','require','io_call')+(('safe_path','bounded_read','pinned') if h else ('checked_path','read_bytes','read_pin'))
    env=dict(Path=Path,stat=stat,os=os,hashlib=hashlib,ACTIVE_BUDGET=None)
    code=[x for x in ast.parse(raw).body if (isinstance(x,ast.Assign) and x.lineno<24) or getattr(x,'name',None) in keys]
    assert {x.name for x in code if hasattr(x,'name')}==set(keys)
    exec(compile(ast.Module(code,type_ignores=[]),'<read-only-methods>','exec',dont_inherit=True),env)
    counter={'calls':0,'read_bytes':0,'budget':None}
    env['IO_STATE' if h else 'PRE_IO']=counter
    original=env['io_call']
    calls=[]
    def meter(name,fn,*args,**kw):
        observed=getattr(fn,'__self__',None)
        obj=observed if isinstance(observed,Path) else None
        row=dict(site=name,object=str(obj) if obj is not None else None,ok=False)
        calls.append(row)
        try:
            x=original(name,fn,*args,**kw)
            row['ok']=True
            if name=='read':row.update(n=args[0],returned=len(x))
            if name=='lstat':row.update(regular=stat.S_ISREG(x.st_mode),directory=stat.S_ISDIR(x.st_mode),links=x.st_nlink)
            return x
        except BaseException as exc:
            row['failure']=type(exc).__name__;raise
    env['io_call']=meter
    return NS(context=env,counter=counter,calls=calls,check=env[keys[3]],read=env[keys[5]])

def boundary(role,version,case_name,position=0,required=True):
    src=objects if version=='old' else now
    env=instrument(read(src[H if role=='H' else V]),role)
    absolute=Path(driver['path'])
    seq=list(reversed((absolute,*absolute.parents)))
    probe=[]
    def metadata(site,op,*args,**kw):
        assert site in ('lstat','exists')
        p=op.__self__;idx=seq.index(p)
        probe.append((idx,site))
        if site=='exists':
            return not (case_name in ('absent','dangling') and idx==position)
        if idx==position:
            if case_name=='absent':raise FileNotFoundError(str(p))
            if case_name=='denied':raise PermissionError(str(p))
            if case_name=='io':raise OSError('control')
            if case_name=='unknown':return None
        mode=stat.S_IFREG if p==absolute else stat.S_IFDIR
        if idx==position and case_name in ('link','dangling'):mode=stat.S_IFLNK
        flag=0x400 if idx==position and case_name=='reparse' else 0
        return NS(st_mode=mode,st_file_attributes=flag,st_dev=8,st_ino=idx+1)
    env.context['io_call']=metadata
    issue=None
    try:
        answer=env.check(absolute,access='source' if role=='H' else 'input',exists=required)
    except env.context['AdmissionError'] as exc:issue=str(exc)
    except (OSError,AttributeError) as exc:issue=type(exc).__name__
    else:assert answer==absolute
    return issue,probe
errors=[]
for role in ('H','W'):
    label='MISSING_PATH' if role=='H' else 'PATH_PARENT_MISSING'
    reject='REPARSE_REJECTED' if role=='H' else 'REPARSE_PATH_REJECTED'
    for n in range(5):
        for required in (True,False):
            for fault,expected in [('link',reject),('reparse',reject),('absent',None if not required and n>=3 else label),
                    ('denied','PermissionError'),('io','OSError'),('unknown','AttributeError'),('dangling',reject)]:
                first,calls=boundary(role,'new',fault,n,required)
                previous,old_probe=boundary(role,'old',fault,n,required)
                assert first==expected,(role,n,fault,first)
                if first:assert calls[-1]==(n,'lstat')
                if fault!='dangling':assert first==previous
                if first is None:assert previous is None and fault=='absent' and n in (3,4) and not required
                errors.append(dict(role=role,position=n,required=required,case=fault,new=first,old=previous))
    q=instrument(read(now[H if role=='H' else V]),role)
    for name in ('invalid:component','CON','..','bad.','bad '):
        raw=str(Path(driver['path']).parent)+'\\'+name
        try:q.check(raw,access='source' if role=='H' else 'input')
        except q.context['AdmissionError'] as exc:
            errors.append(dict(role=role,case='invalid_path',component=name,new=str(exc)))
        else:raise AssertionError('FORBIDDEN_COMPONENT')
    assert not q.calls
    base=Path(q.context['BASE' if role=='H' else 'RESEARCH'])
    test=Path(str(base).swapcase())/'a.json'
    marker=[]
    def aliases(site,fn):
        p=fn.__self__
        assert site=='lstat'
        marker.append(str(p))
        return NS(st_mode=stat.S_IFDIR,st_file_attributes=0,st_dev=1,st_ino=(100 if str(p)==str(base) else 1))
    q.context['io_call']=aliases
    try:q.check(test,access='source' if role=='H' else 'input')
    except q.context['AdmissionError'] as exc:
        assert 'ALIAS' in str(exc) and str(base) in marker
        errors.append(dict(role=role,case='different_case_alias',new=str(exc)))
    else:raise AssertionError('ALIAS')
assert len(errors)==152
def seal(name,obj):
    output=HERE/name
    raw=encode(obj)
    if output.exists():assert output.read_bytes()==raw
    else:create(output,raw)
    print(json.dumps(ref(output,raw)))

result=dict(schema='g2-v1339-paired-reader-results/1',anchor=ledger,scope=component_scope,ordinal=receipt,baseline=base_ref,
    verifier=ref(Path(__file__),Path(__file__).read_bytes()),build=staged_ref,profile=staged['catalogue'],prior=inventory['independent'],
    state='PAIRED_POSITION_COST_AND_REJECTION_BOUNDARIES_VERIFIED',inventory=inventory38,
    original=end['original'],exit=end['exit'],held=physical['held'],closed=physical['closed'],
    source_sites=280,all_sites=sites,by_role=summary,measured=dict(old_calls=old_calls,new_calls=new_calls,
      saved=old_calls-new_calls,read_requests_each=read_width,original_calls_and_candidate=sample['measured_calls'],
      total_requests=sample['measured_requests'],file_reads_each=sum(x['sites']['read'] for x in measured.values())//2),
    conditional_compare=dict(prior=case['selected_conditional_calls'],reference=case['explicit_reference'],new=projected_total,
       saved=case['selected_conditional_calls']-projected_total,partial_room=case['explicit_reference']-projected_total,
       initial_full_reader_saving=1396,driver_and_output_saving=1441,cache_checks_unchanged=1276),
    isolated_outcomes=errors,total_predicate_cases=len(errors),expected_refusals=sum(bool(x['new'])for x in errors),
    expected_permitted_missing=sum(x['new'] is None for x in errors),kept_historical_link=actual_files[Path(r52rows[-1]['path'])],
    limits=['Ordinary CPython 3.12 reads. Original and candidate predicates saw identical data paths and bodies in the same interpreter.',
            'The 76 artifacts are existing files. Test exercised path/read logic, not executions or new emitted results.',
            '152 isolated cases include modeled metadata failures, not physical creation of links. Four expected absent names are permitted. Cache observations were not cached or removed.',
            'The selected projection uses the V1329 schedule and projected path depths. It excludes other controls, protected startup, supervision and failure terms and authorizes nothing.'],
    formal_R56_starts=0,formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,
    protected_writes=0,role_starts=0,ordinary_remaining=0,actual_formal_overrun='UNKNOWN')
seal('independent.json',result)
