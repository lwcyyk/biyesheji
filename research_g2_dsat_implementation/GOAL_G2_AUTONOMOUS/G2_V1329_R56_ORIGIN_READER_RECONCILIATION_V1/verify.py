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
ledger=checked(ROOT/"G2_V1327_PARTIAL_LEDGER_V1.json","e2252b412c614d003a679cc098b876787e6433b88ad0b7d6f9330f9c9080ac96")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1327'
assert prior['acceptance']['sha256']=='d31d47ad835a4f49d2141f886b6c7d7cb8ca353f26cd0a486dab07d00a1d7ab4'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError('assertions required')
import ast
def method(src,k):
    return next(t for t in ast.parse(src).body if getattr(t,'name',None)==k)
def literal(src,k):
    return ast.literal_eval(next(t.value for t in ast.parse(src).body if isinstance(t,ast.Assign) and getattr(t.targets[0],'id',None)==k))
control_scope=checked(ROOT/'G2_V1328_R56_CURRENT_ORIGIN_PROFILE_WINDOW_V1'/'SCOPE.md','b65401f8b496f445a4005935d9f07da5111c0f548c49cc683e309d93e7822cdc')
prefix=a['r56_V1310_to_V1312_ordinary_nested_job_and_same_W']
assert prefix['independent']['sha256']=='4b550a65cbf39b998526cbf72a29b564c36b7629a3a4677eaf326e13d8173055'
proof=doc(prefix['independent'])
spec=doc(prefix['inputs'])
actual=doc(prefix['actual'])
assert proof['actual']==prefix['actual'] and proof['inputs']==prefix['inputs'] and proof['ordinary_remaining']==0
assert proof['counts']['variants']==20 and proof['counts']['matched_events']==1121 and actual['released']==actual['held']==134
assert not spec['approved'] and not spec['formal_dispatch_allowed'] and spec['build']==prefix['source']
stage=doc(spec['build'])
assert len(stage['files'])==22 and not stage['formal_loader_enabled'] and not stage['protected_publication_done']
current={Path(r['path']).name:r for r in stage['files']}
for x in current.values():read(x)
data=doc(actual['ready'])
phys=data['physical'][:110]
records={r['path']:{k:r[k] for k in ('path','bytes','sha256','identity')} for r in phys}
assert len(records)==len(phys)==110 and len({x['identity'] for x in phys})==110
def detail(name):return records[current[name]['path']]
loader='direct_loader.py';provider='root_provider.py';worker='targeted_validator.py';host='trusted_h.py'
names={'H':host,'L':worker,'W':worker}
profiles=spec['roles']
assert literal(read(current[loader]),'_QUALIFIED_LOADER_READY') is False
assert [len(profiles[k]) for k in names]==[93,99,99] and profiles['L']==profiles['W']
assert all([item==records[item['path']] for r in profiles.values() for item in r])
for row,subject in names.items():
    assert all(detail(f) not in profiles[row] for f in (subject,loader,provider))
for k,marker in [(provider,'DIRECT_LOADER, "--r56-role", "H"'),(host,'DIRECT_LOADER, "--r56-role", "L"'),(worker,'DIRECT_LOADER, "--r56-role", "W"')]:
    assert marker in read(current[k]).decode()
helper=spec['helper']
parent=spec['owner']
assert helper['sha256']=='a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c'
assert parent['sha256']=='e0feed5c58d7abce2d7689d5e2c5c604282f83e2dd8b17eb4ee2e2bf750f4beb'
read(helper);read(parent)
image=Path(spec['python']);cwd=Path(spec['cwd'])
assert image.is_absolute() and cwd.is_dir() and records[str(image)]['sha256']=='50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869'
def line(profile,role):
    # Local copies carry the actual target, separate from the formal SELF exception.
    baseline=profiles[role]+[detail(names[role])]
    if profile=='stage_only':return baseline
    if profile=='one_loader':return baseline+[detail(loader)]
    if profile=='joint':return baseline+[detail(loader),detail(provider)]
    raise AssertionError(profile)

script=checked(ROOT/'G2_V1328_R56_CURRENT_ORIGIN_PROFILE_WINDOW_V1'/'origins.py','cb88809051ffb9ab0925b54b92b17e58aae7361b0606f496521e08fac77f984f')
observations={k:{m:line(m,k) for m in ('stage_only','one_loader','joint')} for k in names}
assert observations['L']['joint']==observations['W']['joint']
sheet=dict(candidates=observations,loader=current[loader],provider=current[provider],targets={k:current[y] for k,y in names.items()},
    formal_dispatch_allowed=False,python=str(image),cwd=str(cwd))

live=ROOT/'G2_V1328_R56_CURRENT_ORIGIN_PROFILE_WINDOW_V1'/'actual'
receipt=checked(live/'outside.actual.json','86236c11cebe0b49621e3c0f751fa980e6fd22cd52eef70a752cf23ec0544c49')
batch=doc(receipt)
start=doc(batch['intent'])
roles={k:doc(doc(r)['stdout']) for k,r in batch['terminals'].items()}

from collections import Counter
assert batch['anchor']==start['anchor']==ledger and batch['state']=='ORDINARY_ORIGIN_RESULTS_CAPTURED'
assert start['scope']==control_scope and start['owner']['sha256']=='579155427e4696830cd04bc90c5ce130ab34fecb0d4491e9388e1576b8b09452'
assert start['component']==script and start['sources']==prefix['source'] and start['nested']==prefix['independent']
assert start['ordinary_order']==list(names) and start['quota_each']==1
assert not batch['formal_dispatch_allowed'] and batch['formal_native_remaining']==1
assert batch['formal_native_starts']==batch['formal_R56_starts']==batch['protected_writes']==batch['automatic_retries']==batch['ordinary_remaining']==0
assert digest(literal(read(start['owner']),'bootstrap').encode())==start['bootstrap_sha256']
assert doc(batch['references'])==sheet
held=doc(batch['held'])
assert len(held)==batch['released']==batch['held_count']==115
assert held[:110]==phys and len({t['identity'] for t in held})==115
for rec in held:
    p=Path(rec['path'])
    with p.open('rb',buffering=0) as fd:
        st=os.fstat(fd.fileno())
        assert p.resolve()==p and st.st_nlink==rec['links'] and st.st_mtime_ns==rec['mtime']
        assert f'{st.st_dev:016x}'+st.st_ino.to_bytes(16,'little').hex()==rec['identity']
        assert digest(fd.read(st.st_size+1))==rec['sha256'] and st.st_size==rec['bytes']
assert start['begin']<batch['ready_at']<batch['last_identity_at']<batch['closed_ns']<start['end']
cursor=batch['ready_at']
traces=[receipt,batch['references'],batch['intent'],batch['held']]
summary={};actual_origins={};identities=set()
for k in names:
    body=roles[k];ts=batch['terminals'][k]
    end=doc(ts);birth=doc(end['birth'])
    traces.extend([ts,end['birth'],end['stdout'],end['stderr']])
    before=birth['original'];after=end['original'];inv=birth['request']
    assert not end['late'] and end['closed'] and end['streams_ended'] and end['exit']==0 and read(end['stderr'])==b''
    assert before['exited']=='0' and int(after['exited'])>int(after['created']) and before['pid']==after['pid'] and before['created']==after['created']
    assert inv['role']==k==body['role'] and inv['references']==body['references']==batch['references']
    assert inv['parent']==body['parent']==start['holder'] and inv['child']==body['child']=={s:before[s] for s in ('pid','created')}
    assert cursor<=birth['at']<=body['at']<=body['end']<=end['at']<batch['last_identity_at']
    assert body['SELF']==current[names[k]]['future_path'] and body['role_target']==current[names[k]]['path']
    assert body['formal_R56_starts']==body['role_main']==body['formal_native_starts']==0
    cursor=end['at'];identities.add((before['pid'],before['created']))
    checks=[]
    for j,sample in enumerate(body['checks']):
        origins={s[1] for s in sample['modules'] if s[1] and Path(s[1]).is_absolute()}
        caches=[s[2] for s in sample['modules'] if s[2]]
        assert len(caches)==len(set(caches))
        assert len(origins)==(79 if j==0 else 85 if k=='W' else 80)
        assert all(z in records for z in origins)
        assert body['role_target'] in origins and current[loader]['path'] in origins
        assert (current[provider]['path'] in origins)==(k in ('H','L') and j==1)
        statuses={}
        for key,out in sample['probes'].items():
            allow={x['path'] for x in observations[k][key]}
            missing=sorted(origins-allow)
            assert len(missing)<=1
            assert out['calls']==len(out['cache']) and all(seen is False for path,seen in out['cache'])
            assert [row[0] for row in out['cache']]==caches[:out['calls']]
            first=out['issue']
            if missing:
                assert missing==[current[loader if j==0 else provider]['path']]
                assert first['reason']==('RUNTIME_ORIGIN_UNKNOWN' if k=='H' else 'IMPORTED_ORIGIN_NOT_PINNED')
            else:
                assert first is None and out['calls']==len(caches)
            statuses[key]=dict(missing=missing,first=first,queries=out['calls'])
        assert not statuses['joint']['missing'] and len(caches)==(50 if j and k=='W' else 46)
        checks.append(dict(phase=sample['phase'],origin_count=len(origins),cache_queries=len(caches),results=statuses))
        actual_origins[k,sample['phase']]=origins
    assert len(checks)==2 and checks[0]['results']['stage_only']['first']
    summary[k]=dict(original=after,exit=end['exit'],checks=checks,stdout=end['stdout'],stderr=end['stderr'],elapsed_ns=body['end']-body['at'])
assert len(identities)==3 and len(traces)==16
assert {Path(x['path']) for x in traces}==set(live.iterdir())
for i in traces:read(i)
assert set(roles['W']['T01'].values())==actual_origins['W','with_six_modules']-actual_origins['W','initial']
shared={k:[x for x in observations[k]['joint'] if x['path']!=current[names[k]]['path']] for k in names}
assert shared['W']==shared['L']
assert [len(x)for x in shared.values()]==[95,101,101]
for k,rows in shared.items():
    assert len({x['identity'] for x in rows})==len(rows)
    assert all(x in rows for x in profiles[k])
    assert all(x in rows for x in spec['initial'])
    assert len(rows)==len(profiles[k])+2
    for (r,phase),origin_set in actual_origins.items():
        if r==k:assert origin_set-{current[names[k]]['path']}<={x['path'] for x in rows}
def project(rows):
    result=[]
    for item in rows:
        p=Path(item['path'])
        if p.parent==Path(current[loader]['path']).parent:
            assert item['sha256']==current[p.name]['sha256']
            result.append(dict(path=current[p.name]['future_path'],bytes=item['bytes'],sha256=item['sha256'],identity=None))
        else:result.append(item)
    return result
projection={k:project(v) for k,v in dict(ROOT=profiles['ROOT'],**shared).items()}
assert projection['L']==projection['W'] and all(len({row['path'] for row in r})==len(r) for r in projection.values())
extra_bytes={role:sum(detail(k)['bytes']+1 for k in (loader,provider)) for role in names}
assert sum(extra_bytes.values())==236220

reader_ref=a['r56_V1201_to_V1203_trace_ceiling_and_disjoint_reads']['reader_measurement']
reader=doc(reader_ref)
assert reader_ref['sha256']=='5a9a9fd79ef7e136fadd1443eb54257fc03e697bf0975c6be5bda8d07f2c68f5'
assert reader['three_reader_calls']==4086
host_src=read(current[host]).decode()
worker_src=read(current[worker]).decode()
for expr in ('module_origins(runtime_certificate)','module_origins(master["_runtime"])',
  'master.get("late_binding_fields") == ["host_guard", "approval_record"]','inner["runtime_certificate"]',
  'pinned(master["ROOT_provider"])','raw = pinned(reference)','<= rows[1]["approved_limit"]["joint_explicit_calls"] <= 10000'):
    assert expr in host_src
assert worker_src.count('verify_loaded_origins(policy["_runtime"])')==3 and 'verify_loaded_origins(runtime_lock)' in worker_src
assert worker_src.count('checked_path(DRIVER, access="input")')==2 and worker_src.count('checked_path(self.root, exists=False)')==1
assert 'path = checked_path(c.root / name)' in worker_src and 'data = read_bytes(path, SUBJECT_CAPS[name])' in worker_src
assert 'read_pin(reference)' in worker_src
for x in (host_src,worker_src):
    assert 'io_call("cache.exists", Path(cached).exists)' in x
    assert 'if not io_call("exists", item.exists)' in x and 'info = io_call("lstat", item.lstat)' in x
    assert 'for item in reversed((path, *path.parents))' in x
    assert x.count('io_call("stat", path.stat)')>=2 and 'io_call("read.close", stream.close)' in x
r54=checked(ROOT.parent/'2026-11-17_r54'/'SOURCE_LOCK.json',literal(host_src,'R54_LOCK_SHA'))
matrix,=[z for z in doc(r54)['delivery_files'] if Path(z['path']).name=='R54_EIGHT_RESOURCE_ADMISSION_MATRIX.json']
read(matrix)
assert len(Path(matrix['path']).parts)==5 and len(Path(current[provider]['future_path']).parts)==4
prior_charge=proof['R2']
workdir=Path(prefix['raw_witness']['path']).parent
old_size=len(workdir.parts)
new_size=len((ROOT.parent/'2026-11-17_r52'/'verification_runs'/'main_fault_001').parts)
assert old_size-new_size==1
leaves=[x for x in proof['inventory'] if Path(x['path']).parent.parent==workdir]
assert len(leaves)==76
for row in leaves:read(row)
variants=proof['counts']['variants']
assert variants==20 and proof['counts']['real_driver_source_uses']==variants
outer=read(doc(actual['intent'])['script']).decode()
for part in ('component.output.mkdir','suite.witness.open','suite.witness.write','suite.witness.flush','suite.witness.fsync','suite.witness.close'):
    assert outer.count("'"+part+"'")==1
assert 'io=calls+local.nonshared*3' in outer and 'budget.take(\'io\',io)' in outer
assert 3*variants+3==63
artifact_shift=(old_size-new_size)*(2*len(leaves)+variants)*2
census={'H':[1,1],'L':[1,1],'W':[2,variants]}
totals={}
for k in names:
    obs=doc(actual['reports'][k+'.actual.json'])
    group=reader['measured'][k]
    old_local=project([z for z in profiles[k] if z not in spec['initial']])
    assert obs['initial']['nonshared']==len(old_local)==group['groups']['unshared']['files']
    assert Counter((Path(z['path']).name,len(Path(z['path']).parts)) for z in old_local)==Counter(
        (z['leaf'],len(Path(z['path']).parts)) for z in group['files'] if z['group']=='unshared')
    original_io=group['explicit_calls']
    assert sum(g['calls'] for g in group['groups'].values())==original_io
    unshared=sum(2*len(Path(x['path']).parts)+5 for x in old_local)
    assert unshared==group['groups']['unshared']['calls']
    stub=len(old_local)*3
    assert obs['charged_initial']['io']==stub+259
    fix=2*len(Path(current[loader]['future_path']).parts)+5+2*len(Path(current[provider]['future_path']).parts)+5
    normal_calls=original_io+fix+(28 if k=='H' else 0)
    normal_files=sum(x['files'] for x in group['groups'].values())+2+(2 if k=='H' else 0)
    lookups=sum(m*v['cache_queries'] for m,v in zip(census[k],summary[k]['checks'],strict=True))
    out_remove=(3*variants+3+artifact_shift) if k=='W' else 0
    rest=obs['used']['io']-stub-out_remove
    recomposed=rest+normal_calls+lookups
    totals[k]=dict(observed_component_io=obs['used']['io'],standalone_read_substitution=stub,
        component_only_journal_and_depth=out_remove,comparable_component_remainder=rest,
        original_group=original_io,new_source_rows=fix,extra_control_sites=28 if k=='H' else 0,
        selected_full_reader_calls=normal_calls,full_reader_files=normal_files,
        cache_checks=lookups,origin_passes=sum(census[k]),selected_calls=recomposed)
combined=sum(x['selected_calls'] for x in totals.values())
assert sum(x['cache_checks'] for x in totals.values())==1276
assert sum(x['selected_full_reader_calls'] for x in totals.values())==4192
assert combined==11042 and combined-10000==1042
# Count currently successful paired path probes. No blanket reduction of cache checks or missing file probes.
read_pairs=sum((x['selected_full_reader_calls']-5*x['full_reader_files'])//2 for x in totals.values())
work_pairs=(new_size+2)*2*len(leaves)+new_size*variants+(variants+1)*len(Path(spec['public']['Driver']['path']).parts)
assert read_pairs==1396 and work_pairs==1441
def seal(name,obj):
    output=HERE/name
    raw=encode(obj)
    if output.exists():assert output.read_bytes()==raw
    else:create(output,raw)
    print(json.dumps(ref(output,raw)))

proposed=dict(schema='g2-v1329-local-origin-coverage-draft/1',anchor=ledger,base=prefix['inputs'],build=prefix['source'],
    local=shared,projected=projection,explicitly_added=[detail(loader),detail(provider)],dispatch_enabled=False,
    approved=False,formal_native_starts=0,formal_R56_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False)
file=HERE/'catalogue.unapproved.json';data=encode(proposed)
if file.exists():assert file.read_bytes()==data
else:create(file,data)
record=dict(schema='g2-v1329-actual-module-origins-and-count-join/1',anchor=ledger,scope=control_scope,actual=receipt,
    verifier=ref(Path(__file__),Path(__file__).read_bytes()),state='MISSING_LOADER_AND_PROVIDER_REPRODUCED_IN_ORDINARY_INTERPRETERS',
    catalogue=ref(file,data),nested=prefix['independent'],reader=reader_ref,inventory=traces,roles=summary,
    held=batch['held_count'],closed=batch['released'],conditional_added_read_requests_by_role=extra_bytes,
    scenarios=totals,cache_queries_if_repeated=1276,role_initial_orders=census,profile_files={k:len(r) for k,r in projection.items()},
    original_variants=variants,original_output_files=len(leaves),explicit_reference=10000,selected_conditional_calls=combined,
    selected_conditional_gap=combined-10000,request_pair_counts=dict(inputs=read_pairs,worker_paths=work_pairs),
    limitations=['Three ordinary isolated interpreter processes, one each for H, L and W. No qualified launch or workload repeat.',
      'Each control explicitly covers the local target path. The formal SELF exception was not changed. The loader was registered at its actual staged path.',
      'The planned deployment projects the loader and provider into each non-ROOT profile. L and W share an inner certificate. File IDs of all projected replacements are pending.',
      'Counts combine V1311 reservations, V1202 reader sites at matching path depths and measured cache counts applied to the specified normal-path profile. They are neither one measured run nor an upper bound.',
      'No extra workload cache changes, startup policy control reads, transfer and host monitoring, failure or archival costs are covered by these conditional figures. ROOT and external owner are separate.'],
    formal_dispatch_allowed=False,actual_formal_overrun='UNKNOWN',ordinary_remaining=0,automatic_retries=0,
    formal_native_starts=0,formal_native_remaining=1,formal_R56_starts=0,protected_writes=0)
seal('independent.json',record)
