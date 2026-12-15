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
ledger=checked(ROOT/"G2_V1300_PARTIAL_LEDGER_V1.json","6c0ba374fe1174a261ff2ae045ca181817f3a0ebaa5dbb19421538c329623235")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1300'
assert prior['acceptance']['sha256']=='b68a4bf63b3dd2684b1b33f9687ac6727750c951f9cdf308293dd0334551457d'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
if not __debug__:raise RuntimeError('assertions required')
scope=checked(ROOT/'G2_V1301_R56_T01_EXTENSION_READ_ATTRIBUTION_V1'/'SCOPE.md','aa354e3bc8a4873297134876c1d3d8664b521fee144b19b219412a3d32ee713f')
guard=a['r56_V1276_to_V1280_terminal_mapping_and_W']
evidence=guard['independent']
assert evidence['sha256']=='1788b9c6a81da231971b70c9a6e1aa00a0e8a5f8c1feac772ccc1dab09c3ccaa'
v=doc(evidence)
orig=doc(guard['actual'])
intent=doc(orig['intent'])
cfg=doc(orig['ready'])
assert v['owner']==guard['actual'] and v['build']==guard['candidate']==intent['build']
stage=doc(v['build'])
assert not stage['formal_loader_enabled'] and stage['formal_R56_starts']==v['formal_R56_starts']==0
files={Path(x['path']).name:x for x in stage['files']}
assert len(files)==22 and len(v['artifacts'])==77 and len(v['documents'])==37
for x in [*files.values(),*v['artifacts'],*v['documents'],intent['owner'],intent['component']]:read(x)
def const(src,key):
    return ast.literal_eval(next(n.value for n in ast.parse(src).body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None)==key))
def func(src,key):
    return next(n for n in ast.parse(src).body if getattr(n,'name',None)==key)
target='targeted_validator.py'
loader='direct_loader.py'
old=read(files[target]).decode()
assert not const(read(files[loader]),'_QUALIFIED_LOADER_READY')
assert files[target]['sha256']=='5c6feb2dbd424dfdfd81d7e7623a9dfdbe52001326524eea588a4267d6263e4f'
t01=const(old,'T01_FIXED_SOURCES')
check_name='verify_t01_extension_images'

source=ast.get_source_segment(old,func(old,check_name))
assert 'PRE_IO' not in source and 'metadata_request_bytes' in source
assert 'extension_images=target.verify_t01_extension_images(native)' in read(intent['component']).decode()
assert 'witness["T01_extension_backing"] = verify_t01_extension_images(native)' in old
assert 'for name, record in c.emissions.items():' in old and 'data = read_bytes(path, SUBJECT_CAPS[name])' in old
assert 'requested = min(before.st_size + 1, remaining)' in old
for method in [x for x in func(old,'Native').body if isinstance(x,ast.FunctionDef) and x.name in ('call','good','own','close','unmap_direct_view')]:
    assert 'PRE_IO' not in ast.unparse(method)
assert orig['held_through_end']==orig['original_close_returns']==128
assert len(cfg['physical'])==127 and len(cfg['initial'])==17 and cfg['intent']==orig['intent']
tested={}
roles=('ROOT','H','L','W')
for role in roles:
    observed=v['terminals'][role]
    terminal=doc(observed['terminal'])
    assert orig['terminals'][role]==observed['terminal']
    assert terminal['exit']==0 and terminal['streams_ended'] and terminal['close_returned'] and not terminal['late']
    inside=doc(observed['inside'])
    birth=doc(inside['intent'])
    assert birth['ready']==orig['ready'] and birth['info']['holder']==intent['holder']
    assert all(str(birth['info']['recipient'][k])==str(observed['origin'][k]) for k in ('pid','created'))
    assert inside['role']==inside['case']==role and inside['state']=='OBSERVED_TERMINAL_BACKING'
    assert inside['role_main_invocations']==inside['formal_R56_starts']==0
    catalog=doc(cfg['catalogues'][role])
    assert not catalog['formal_dispatch_allowed']
    nonshared=[x for x in catalog['rows'] if x['path'] not in {item['path'] for item in cfg['initial']}]
    assert len(nonshared)==inside['initial']['nonshared']
    explicit=sum(x['bytes']+1 for x in nonshared)
    assert explicit==inside['initial']['nonshared_requests']
    initial=inside['charged_initial']['requests']
    assert initial==explicit+inside['initial']['reserve']['native_metadata_read_bytes']+5*72
    before=inside['counter_before']['read_bytes']
    after=inside['counter_after']['read_bytes']
    assert after==observed['source']['read_bytes']==before+inside['proof']['read_reserved']
    delta=before-initial-inside['loader']['read_bytes']
    assert delta==(206494 if role=='W' else 0)
    tested[role]=dict(origin=observed['origin'],inside=observed['inside'],terminal=observed['terminal'],
        loader=inside['loader']['read_bytes'],initial=initial,increment_before_terminal=delta,
        terminal_reservation=after-before,snapshot=after)
w=inside
assert w['witness']==v['artifacts'][0]
rows=read(w['witness']).splitlines(keepends=True)
work=Path(w['witness']['path']).parent
by_path={Path(x['path']):x for x in v['artifacts'][1:]}
assert len(rows)==len(w['rows'])==20 and len(by_path)==76
charges=[]
for encoded,slot in zip(rows,w['rows'],strict=True):
    entry=json.loads(encoded)
    variant=slot['variant']
    assert entry['variant_id']==variant and digest(encoded)==slot['sha256']
    responses=entry['witness']['output_charges']
    observations=[]
    for leaf,amount in responses.items():
        q=work/variant.replace('/','__')/leaf
        item=by_path.pop(q)
        assert item['bytes']==amount or item['bytes']==0 and v['W_bytes']['short_files'][variant+'/'+leaf]['charged']==amount
        observations.append(dict(input=item,request=item['bytes']+1))
    charges.append(dict(variant=variant,reads=observations,subtotal=sum(x['request'] for x in observations)))
assert not by_path
driver=w['driver_window'];tm=w['T01'];images=tm['extension_images']
assert driver['uses']==20 and driver['original_closed'] and driver['identity_requests']==w['rows'][-1]['identity_requests']+48
assert len(tm['consumed'])==4 and set(tm['loaded'])==set(t01)
for name,row in tm['consumed'].items():
    assert row['source_closed'] and row['source_read_request']==row['bytes']+1 and row['native_metadata_request']==96
    assert all(row[k]==t01[name][k] for k in ('bytes','identity','sha256','path'))
assert images['enumerated_modules']==19 and len(images['rows'])==2
assert {x['path'] for x in images['rows']}=={t01[x]['path'] for x in ('_bz2','_lzma')}
for x in images['rows']:
    assert x['same_ntstatus']==0 and x['unmap_returned'] and x['source_closed']
extra=4100+images['enumerated_modules']*2048+96*len(images['rows'])
assert extra==images['metadata_request_bytes']==43204
explanation=dict(driver=driver['body_requests']+driver['identity_requests'],
    four_sources=sum(x['source_read_request']+x['native_metadata_request'] for x in tm['consumed'].values()),
    artifact_readbacks=sum(x['subtotal'] for x in charges))
assert sum(explanation.values())==tested['W']['increment_before_terminal']
assert tested['W']['terminal_reservation']==6148+2200*19==47948
usage=v['four_role_selected_cost']
assert usage==guard['R2_component']
selected=usage['selected']
assert sum(t['snapshot'] for t in tested.values())==selected['four_read_snapshots']
assert sum(p['body_and_EOF_requested'] for p in cfg['physical'][:110])==selected['original_110_file_single_intake']
assert sum(selected.values())==usage['selected_control_inclusive']
reference=usage['reference']
assert reference==33554432
def costs(n):
    common=selected['four_read_snapshots']+selected['original_110_file_single_intake']+n
    full=sum(selected.values())+n
    return dict(four_role_component=selected['four_read_snapshots']+n,plus_110=common,
        gap_plus_110=common-reference,selected_with_controls=full,selected_gap=full-reference)
separate=dict(ready_documents=sum(orig['ready']['bytes']+1 for role in roles),
    startup_pipe_maximums=1025*len(roles),component_host=files['trusted_h.py']['bytes']+1,
    component_providers=2*(files['root_provider.py']['bytes']+1))
assert all(x in read(intent['component']).decode() for x in ('cfg=doc(ready)','sys.stdin.buffer.read(1025)',"module(cfg['files']['trusted_h.py']","module(cfg['files']['root_provider.py']"))
def seal(name,obj):
    output=HERE/name
    raw=encode(obj)
    if output.exists():assert output.read_bytes()==raw
    else:create(output,raw)
    print(json.dumps(ref(output,raw)))

record=dict(schema='g2-v1301-same-w-extension-attribution/1',anchor=ledger,scope=scope,original=evidence,
    verifier=ref(Path(__file__),Path(__file__).read_bytes()),worktree=v['build'],role_inputs=tested,
    source=files[target],control=intent['component'],W_readbacks=charges,components=explanation,extension=images,
    gap_to_recorded_increment=tested['W']['increment_before_terminal']-sum(explanation.values()),missing_request=extra,
    named_checks=dict(first_17=43548,T01_extension_only=extra,final_19=47948),
    baseline=usage,corrected_comparison=costs(extra),additional_local_fixture_only=separate,
    expanded_selected_fixture=costs(extra)['selected_with_controls']+sum(separate.values()),
    expanded_gap=costs(extra)['selected_gap']+sum(separate.values()),
    reserve_before_any_call=4100+512*2048+192,excess_on_19_modules=2048*(512-19),
    state='EXTENSION_METADATA_ABSENT_FROM_PRE_IO_INCREMENT',
    limits=['V1279 ordinary input only. Four separate successful processes and one common holder. Excludes H_extra.',
            'The 76 actual artifact widths include two zero lengths. One extra requested byte per read. The journal is separate.',
            'The 32 MiB reference and selected request sums are conditional. An added charge is not an additional OS read.',
            'Local fixture inputs are not formal publication costs. Other reads, startup, failure, grant and custody remain incomplete.'],
    formal_native_starts=0,formal_native_remaining=1,formal_R56_starts=0,formal_R56_limit=None,
    formal_dispatch_allowed=False,actual_formal_overrun='UNKNOWN',reexecutions=0)
seal('same_w.json',record)
