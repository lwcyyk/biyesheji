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
ledger=checked(ROOT/"G2_V1309_PARTIAL_LEDGER_V1.json","4274799a56b4b2647c604f1227c7e505de6fff4ca15a4ae36bb43177c9f08941")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1309'
assert prior['acceptance']['sha256']=='24db34f8a387ddc0aadbff7249df6c63003840c78dfb34dd2af366bd305c62d7'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
if not __debug__:raise RuntimeError('assertions required')
scope=checked(ROOT/'G2_V1310_R56_NESTED_INPUT_WINDOW_V1'/'SCOPE.md','47077eb01c5d080c78eeea8e23ec2fc4dbbb2d66d4c891746d284211e0789368')
old=a['r56_V1276_to_V1280_terminal_mapping_and_W']
suite=a['r56_V1301_to_V1305_extension_request_accounting']
study=doc(a['r56_V1259_to_V1262_late_parent_mapping']['independent'])
assert study['comparisons']['synchronous_then_thread']['first_seen']=='single_thread_active'
assert doc(a['r56_V1257_V1258_nested_prefix_origins']['audit'])['terminal_module_list_contains_unlisted']
assert suite['candidate']['sha256']=='3760ea422395c10cff08ce9baffcc17da0c420938cd24e197ea734ced9a2b96e'
staged=doc(suite['candidate'])
files={Path(x['path']).name:x for x in staged['files']}
assert not staged['formal_loader_enabled'] and not staged['protected_publication_done'] and len(files)==22
for f in files.values():read(f)
assert b'_QUALIFIED_LOADER_READY = False' in read(files['direct_loader.py'])
assert doc(suite['independent'])['measurements']['extension_request_bytes']==43204
batch=doc(old['actual'])
past=doc(batch['ready'])
context=doc(batch['intent'])
assert context['component']['sha256']=='19bba286393305bb61297de17a5a7e4e73b77ee7f501cbbbf0392abf5d83da0d'
assert context['owner']['sha256']=='e0feed5c58d7abce2d7689d5e2c5c604282f83e2dd8b17eb4ee2e2bf750f4beb'
original_exercise=read(context['component']).decode()
original_owner=read(context['owner']).decode()
helper=doc(context['prior_inputs'])['helper']
assert helper['sha256']=='a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c'
kernel_source=checked(ROOT/'G2_V657_NATIVE_R5_LIVE_JOB_CONTROLS_V1'/'run_r5_probe.py','55663d9d8389e63ad738592f48a4ea73a35bbb5152f08740401502ee07e0b36d')
read(helper)
recent=doc(suite['actual'])
current=doc(recent['ready'])['originals'][:110]
assert len(current)==110 and len({r['identity'] for r in current})==110
index={Path(r['path']):r for r in current}
def substitute(path):
    p=Path(path)
    if p.parent==Path(past['files']['direct_loader.py']['path']).parent:
        p=Path(files[p.name]['path'])
    return p
for p in past['physical'][:110]:
    x=index[substitute(p['path'])]
    if x['path']==p['path']:assert all(x[k]==p[k] for k in ('bytes','identity','sha256'))
    else:assert files[Path(x['path']).name]['parent_sha256']==p['sha256']
assert sum(r['body_and_EOF_requested'] for r in current)==24731436
def minimum(rows):return [{k:r[k] for k in ('path','identity','bytes','sha256')} for r in rows]
order=('ROOT','H','L','W')
profiles={role:minimum(index[substitute(x['path'])] for x in doc(past['catalogues'][role])['rows']) for role in order}
initial=minimum(index[substitute(x['path'])] for x in past['initial'])
assert len(initial)==17 and [len(x) for x in profiles.values()]==[91,93,99,99]
assert all(all(x in profile for x in initial) for profile in profiles.values())
assert profiles['W']==profiles['L']
image=Path(past['python'])
assert image==Path(r'D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V2\python.exe') and index[image]['sha256']=='50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869'
cwd=ROOT.parent.parent/'auth-lifecycle'
assert cwd.is_dir()
public={**past['public'],'candidate':files['targeted_validator.py']}
for item in public.values():read(item)
limits=past['limits']
assert limits==dict(io=10000,faults=37,callbacks=66,trace=20480,milestones=1280,directories=22,payload=2097152,win32=1024,handles=16)
job_settings=dict(flags=0x308,active=4,per_process=134217728,aggregate=268435456,ws_min=204800,ws_max=67108864)

inputs=checked(ROOT/'G2_V1310_R56_NESTED_INPUT_WINDOW_V1'/'inputs.json','850322988fff75d6116dd233653d762244675baa072b357d70dba3c94621e137')
spec=doc(inputs)
assert spec['anchor']==ledger and spec['scope']==scope and spec['roles']==profiles and spec['initial']==initial
assert spec['physical']==recent['ready'] and spec['build']==suite['candidate'] and spec['R5']==job_settings
assert not spec['approved'] and not spec['formal_dispatch_allowed'] and spec['quota']==1
read(spec['source'])

script=checked(ROOT/'G2_V1311_R56_NESTED_JOB_AND_SAME_W_V1'/'exercise.py','36216ae2afd7afec84faa1aa685eab06fc22cc5059e7c6a5f37118a31f01104e')
code=read(script).decode()
def method(src,key):
    return next(n for n in ast.parse(src).body if getattr(n,'name',None)==key)
for name in ('owner_budget','workload','stamp','wire','census'):
    assert ast.dump(method(code,name))==ast.dump(method(original_exercise,name))

audit=checked(ROOT/'G2_V1312_R56_NESTED_ORIGINALS_AND_COUNTERS_V1'/'independent.json','4b550a65cbf39b998526cbf72a29b564c36b7629a3a4677eaf326e13d8173055')
nested=doc(audit)
assert nested['anchor']==ledger and nested['inputs']==inputs and nested['build']==suite['candidate']
assert nested['counts']==dict(templates=14,variants=20,faults=37,callbacks=66,matched_events=1121,
    trace_callbacks=6618,real_driver_source_uses=20)
assert nested['held']==nested['released']==134 and nested['ordinary_remaining']==0
read(nested['verifier'])
for x in nested['inventory']:read(x)
provider=read(files['root_provider.py']).decode()
host=read(files['trusted_h.py']).decode()
adapter=read(files['direct_sdk.py']).decode()
facade=read(files['file_facade.py']).decode()
worker=read(files['targeted_validator.py']).decode()
catalogue=read(files['shared_runtime_catalogue.py']).decode()
def seal(name,obj):
    output=HERE/name
    raw=encode(obj)
    if output.exists():assert output.read_bytes()==raw
    else:create(output,raw)
    print(json.dumps(ref(output,raw)))

import re
conditions=checked(ROOT/'G2_V1313_R56_ROOT_PIN_AND_READ_MODEL_V1'/'root_conditions.json','1eb954eb099e4352b63c56f85a57c2bb22a758cfadf69becc42a4429dee44fc3')
study=doc(conditions)
assert study['nested']==audit and study['anchor']==ledger and study['build']==suite['candidate']
paper=checked(HERE/'G2_NESTED_EVIDENCE_V22.md','f33e5f8e8b928f21678474675ab4d8010c05e2045ea053353ba3f5f4074d0ed4')
previous=a['thesis_V1308_request_accounting']['paper']
read(previous)
material=read(paper).decode()
actual=doc(nested['actual'])
intent=doc(actual['intent'])
w_ref=actual['reports']['W.actual.json']
w=doc(w_ref)
index=dict(V1310=inputs,V1311=nested['actual'],V1312=audit,V1313=conditions,scope=scope,common=actual['common'],W=w_ref,witness=w['witness'])
checks=dict(V1310=spec['source'],V1311=intent['owner'],V1311_process=script,V1312=nested['verifier'],V1313=study['verifier'])
for row in (*index.values(),*checks.values()):read(row)
links=[(HERE/x).resolve() for x in re.findall(r'\]\(([^)]+)\)',material)]
assert len(links)==len(set(links))==9 and set(links)=={Path(t['path']) for t in (previous,*index.values())}
for role,row in nested['summaries'].items():
    assert row['exit']==0 and row['stderr']['bytes']==0
    assert f"| {role} | {row['original']['pid']} | {row['initial']} | {row['terminal']} | {row['stdout']['bytes']} | 0 | {row['common']['working_set']:,} |" in material
    assert all(row['streams'][s]['eof']>0 for s in ('stdout','stderr'))
q=nested['R5']
r=nested['R2']
t=study['read_model']
n=nested['output']
assert len(nested['inventory'])==129 and sum(n['changed_artifacts'].values())==31
for val in (q['working_set_samples'],q['private_samples'],q['job_peak_job'],q['job_peak_process'],q['first_job_peak'],
    q['job_peak_job']-q['first_job_peak'],q['root_begin_to_assignment_observation_ns'],q['snapshot_width_ns'],
    r['core_role_reservations'],r['held_primary'],r['scope_sum'],r['baseline_gap'],r['prior_conditional_gap'],r['extended_gap'],
    n['charged'],n['retained'],n['charged']-n['retained'],t['selected_total_with_primary'],t['selected_gap'],t['change_vs_V1311']):
    assert f'{val:,}' in material,val
assert study['conditions']['carrier']['minimum']==104 and study['conditions']['fixed_argument']['minimum']==103
assert all(z['formal_native_starts']==0 and z['formal_native_remaining']==1 and not z['formal_dispatch_allowed'] for z in [actual,nested,study])
assert actual['ordinary_remaining']==nested['ordinary_remaining']==0
assert nested['actual_formal_overrun']==study['actual_formal_overrun']=='UNKNOWN'
seal('evidence_index.json',dict(schema='g2-v1314-nested-ordinary-result-and-projection/1',anchor=ledger,
    paper=paper,refs=index,checkers=checks,previous=previous,links=len(links),
    scope='Deterministic evidence check only. Ordinary V1302 nested prefix and local W, no protected role or signed authorization.',
    verifier=ref(Path(__file__),Path(__file__).read_bytes()),formal_dispatch_allowed=False,
    formal_native_starts=0,formal_native_remaining=1,formal_R56_starts=0,goal_complete=False))
