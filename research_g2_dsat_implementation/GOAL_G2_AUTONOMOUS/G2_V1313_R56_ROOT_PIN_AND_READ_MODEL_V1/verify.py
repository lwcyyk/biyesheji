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

import threading
from types import SimpleNamespace as NS
# Only evaluate the pure slot counters and the literal path fields.
def constants(src,names):
    tree=ast.parse(src)
    defs=[n for n in tree.body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None) in names]
    assert len(defs)==len(names)
    for node in defs:assert all(isinstance(e,(ast.Assign,ast.BinOp,ast.Add,ast.Constant,ast.Name,ast.Store,ast.Load)) for e in ast.walk(node))
    env={}
    exec(compile(ast.Module(defs,type_ignores=[]),'<pinned path expressions>','exec'),env)
    return {k:Path(env[k]) for k in names}
paths=constants(provider,('ROOT','SELF','HOST','LEAF','PYTHON','SDK'))
hpaths=constants(host,('R56_ROOT','SELF','VALIDATOR','DRIVER','RUNNER','SUPERVISOR','PYTHON'))
assert paths['ROOT']==hpaths['R56_ROOT'] and paths['HOST']==hpaths['SELF'] and paths['LEAF']==hpaths['VALIDATOR']
assert paths['PYTHON']==hpaths['PYTHON']
uses={'SELF','HOST','LEAF','PYTHON','SDK'}
declared={paths[k] for k in uses}|{v for k,v in hpaths.items() if k!='R56_ROOT'}
assert len(declared)==8
def check_lines(src,fragments):
    lines=src.splitlines()
    found={}
    for tag,s in fragments.items():
        hits=[i for i,x in enumerate(lines,1) if s in x]
        assert hits,(tag,s)
        found[tag]=hits
    return found
sites=dict(provider=check_lines(provider,dict(ordinary='self.ordinary = self.api.linked_ordinary_token',default='budget.limits.get("handles", 16)',
    release='reversed(self.pins + [self.ordinary])',slots='protection.ledger.pending_remote = 4',parents='protection.ancestors(ROOT)',
    current='protection.pin_directory(ROOT)',sources='for reference in sources.values()',members='(SELF, HOST, LEAF, SDK, PYTHON)',
    proof='proof = json.loads(protection.pin_read_source(proofs_ref))',entry='json.loads(protection.pin_read_source(entry_ref))',
    host_set='master["sources"] == manifest["host_sources"]',manifest='protection.pin_source(manifest_pin)',
    carrier='guard = protection.pin_manifest_bootstrap(',root_reuse='protection.recheck_root_source(reference, root_source_pin)',
    other='observed = protection.pin_source(reference)',runtime='shared.read_catalogue("ROOT", proofs_ref',
    master='master = json.loads(protection.pin_read_source(master_ref))',approval='approval = json.loads(protection.pin_read_source(approval_ref))',
    before_consume='protection.ledger.admit_native(9)',retain='self.pins.append(handle)',single='self.sdk.hash_and_pin(',
    protected='granted = self.api.allowed_mask(',sdk='raw = reader(SDK, SDK_BYTES)',body='request = min(65536, remaining)',
    source_end='self.api.source_end_identity(handle, facts)',early_guard='self.ledger.admit_native(_count)')),
    host=check_lines(host,dict(exact='set(sources) == set(expected)',members='expected = {SELF: None, VALIDATOR: VALIDATOR_SHA',
       remaining='SUPERVISOR: SUPERVISOR_SHA, PYTHON: PYTHON_SHA',upper='["host_handles"] <= 16',
       joint='["host_io_calls"] + inner_io')),
    catalogue=check_lines(catalogue,dict(nonshared='if path not in self.shareable:',charge='read_original(row)')),
    adapter=check_lines(adapter,dict(open='charge("CreateFileW")',hold='api.budget.hold()',released='self.api.budget.released()',
       end='api.source_end_identity(handle, before)',release='charge("CloseHandle:"',read='count = min(left, 65536)',token='return subject')),
    facade=check_lines(facade,dict(raw_id='self._info(handle, 18, 24',std='self._info(handle, 1, 24',tag='self._info(handle, 9, 8',
        minimum='read=capacity * 2',possible='file_final_path_fallback',descriptor='read=4096, calls=5',repeat='descriptor_stability_recheck',
        mask='charge("AccessCheck_maximum", read=1024)',finish='self._id_and_standard(handle, end=True)')))
assert 'return self.files.source_end_identity' in adapter and 'read=4096)' in facade and 'self.api.descriptor(handle)' in provider
env=dict(threading=threading)
exec(compile(ast.Module([method(provider,k) for k in ('need','Bridge','joint_named_read_snapshot')],type_ignores=[]),'<counter replay>','exec'),env)
def projected(path):
    p=Path(path)
    return Path(files[p.name]['future_path']) if p.parent==Path(files['root_provider.py']['path']).parent else p
assert projected(files['root_provider.py']['path'])==paths['SELF']
catalog={projected(r['path']):r for r in current}
assert len(catalog)==110 and declared<=catalog.keys()
root_items=[projected(z['path']) for z in profiles['ROOT'] if z not in initial]
assert len(root_items)==len(set(root_items))==74 and root_items.count(paths['SELF'])==1
assert all(catalog[p]['links']==1 for p in set(root_items)|declared)
assert {paths['SELF']}==set(root_items)&declared
assert len(paths['ROOT'].parents)==2
def replay(limit,carrier,source_count=8):
    bridge=env['Bridge'](None,None,NS(handles=set()),dict(handles=limit))
    checkpoints=[]
    requested=0
    def count(label,n,permanent=True):
        nonlocal requested
        start=bridge.live_handles
        requested=bridge.live_handles+bridge.pending_remote+n
        checkpoints.append(dict(stage=label,pins=start,remote=bridge.pending_remote,incoming=n,required=requested))
        if not permanent:
            bridge.admit_native(n)
        else:
            for unused in range(n):
                bridge.admit_native(1)
                bridge.hold()
    try:
        count('ordinary_reference',1)
        bridge.pending_remote=4
        count('root_and_ancestors',1+len(paths['ROOT'].parents))
        count('manifest_source_set',source_count)
        count('manifest',1)
        count('entry_receipt',1)
        if carrier:count('carrier',1)
        count('resource_proof',1)
        count('catalogue_after_self_reuse',len(root_items)-1)
        count('master',1)
        count('approval',1)
        count('pre_consumption_check',9,False)
        state='PREFIX_SLOT_CHECK_ONLY';issue=None
    except RuntimeError as exc:
        assert str(exc)=='ROOT_JOINT_NATIVE_SLOTS'
        state='REFUSED';issue=str(exc)
    return dict(cap=limit,stdin_carrier=carrier,steps=checkpoints,status=state,issue=issue,
       last_step=checkpoints[-1]['stage'],owned_before_return=bridge.live_handles,remote=bridge.pending_remote,
       next_minimum=bridge.live_handles+bridge.pending_remote+(9 if checkpoints[-1]['stage']=='pre_consumption_check' else 1))
controls={}
for carrier in (False,True):
    needed=1+4+3+8+1+1+int(carrier)+1+73+1+1+9
    cases=[replay(c,carrier) for c in range(1,needed+2)]
    assert all(k['status']=='REFUSED' for k in cases[:needed-1])
    assert all(k['status']=='PREFIX_SLOT_CHECK_ONLY' for k in cases[needed-1:])
    assert cases[15]['last_step']=='manifest' and cases[15]['next_minimum']==17
    assert cases[-3]['last_step']=='pre_consumption_check' and cases[-3]['next_minimum']==needed
    assert replay(needed,carrier,9)['status']=='REFUSED'
    controls['carrier' if carrier else 'fixed_argument']=dict(minimum=needed,default=cases[15],one_short=cases[-3],exact=cases[-2],
        count=len(cases),ninth_source_required=replay(needed+1,carrier,9)['next_minimum'])

def price(p,kind):
    size=catalog[p]['bytes']
    expected=chr(92)*2+'?'+chr(92)+str(p)
    width=min(512,len(expected.encode('utf-16-le'))//2+1)*2
    assert width<1024
    identity=24+24+8+width
    acl=4096*2+1024
    source_end=48
    if kind=='same_original':
        ids=1;last=1;body=0;opens=0
    else:
        ids=2;last=int(kind!='pinned_read');body=size+1;opens=1
    chunks=(size+65535)//65536 if opens else 0
    total=ids*identity+acl+last*source_end+body
    calls=opens*2+ids*4+7+last*2+chunks+opens
    return dict(projected_path=str(p),kind=kind,base=catalog[p]['path'],body_and_eof=body,named_file_information=ids*identity,
       last_check=source_end*last,descriptor_and_access=acl,selected_calls_including_close=calls,selected_requests=total,
       additional_if_each_name_falls_back=ids*1024)
assert 'requested = size + 1' in provider and 'self.sdk.hash_and_pin(' in provider
assert 'if capacity < 512 and count >= capacity:' in facade
fixed=[price(p,'pinned_read' if p==paths['HOST'] else 'hash_and_pin') for p in sorted(declared)]
runtime=[price(p,'same_original' if p==paths['SELF'] else 'hash_and_pin') for p in root_items]
def sums(items):
    return {k:sum(x[k] for x in items) for k in ('body_and_eof','named_file_information','last_check',
         'descriptor_and_access','selected_calls_including_close','selected_requests','additional_if_each_name_falls_back')}
fixed_cost=sums(fixed)
runtime_cost=sums(runtime)
old_cost=nested['R2']
assert sum(catalog[p]['bytes']+1 for p in root_items)==1843325
removed=1843325
reused=catalog[paths['SELF']]['bytes']+1
assert runtime_cost['body_and_eof']==removed-reused
extra_sdk=catalog[paths['SDK']]['bytes']+1
replacement=fixed_cost['selected_requests']+runtime_cost['selected_requests']+extra_sdk
extra=replacement-removed
initial=nested['summaries']
children={k:initial[k]['counter']['read_bytes'] for k in ('H','L','W')}
core=initial['ROOT']['counter']['read_bytes']
snapshot=env['joint_named_read_snapshot']
model=snapshot(core+extra,children)
assert model['state']=='PARTIAL_WITH_EXTERNAL_UNKNOWN' and model['named_charge_total']==old_cost['core_role_reservations']+extra
assert snapshot(core,{**children,'W':None})['state']=='UNKNOWN'
assert snapshot(core,dict(children,W=33554432))['state']=='KNOWN_CHARGE_EXCEEDS_LIMIT'
reference=old_cost['reference']
with_outside=model['named_charge_total']+old_cost['held_primary']
assert with_outside-reference==old_cost['baseline_gap']+extra
pricing=dict(manifest_inputs=fixed_cost,root_profile=runtime_cost,SDK_initial_read=extra_sdk,removed_standalone_74=removed,
    avoided_repeated_root_body=reused,change_vs_V1311=extra,remaining_sources_and_roles_frozen=model,
    external_primary=old_cost['held_primary'],selected_total_with_primary=with_outside,reference=reference,
    selected_gap=with_outside-reference,fallback_sensitivity=fixed_cost['additional_if_each_name_falls_back']+runtime_cost['additional_if_each_name_falls_back'])
def seal(name,obj):
    output=HERE/name
    raw=encode(obj)
    if output.exists():assert output.read_bytes()==raw
    else:create(output,raw)
    print(json.dumps(ref(output,raw)))

def constant(src,key):return ast.literal_eval(next(n.value for n in ast.parse(src).body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None)==key))
for k in ('DRIVER','VALIDATOR','RUNNER','SUPERVISOR','PYTHON'):
    assert constant(host,k+'_SHA')==catalog[hpaths[k]]['sha256']
for k in ('PYTHON','SDK'):assert constant(provider,k+'_SHA')==catalog[paths[k]]['sha256']
assert not paths['ROOT'].exists()
assert controls['fixed_argument']['minimum']==103 and controls['carrier']['minimum']==104
assert extra==1703462 and pricing['selected_gap']==1767729
record=dict(schema='g2-v1313-observed-window-to-root-slot-floor/1',anchor=ledger,
    build=suite['candidate'],nested=audit,sites=sites,verifier=ref(Path(__file__),Path(__file__).read_bytes()),
    state='ROOT_DEFAULT_REFUSAL_REPRODUCED_SLOT_FLOORS_CONDITIONAL',conditions=controls,
    sources=fixed,profile=runtime,read_model=pricing,worktree_published=False,formal_R56_starts=0,formal_native_starts=0,
    formal_native_remaining=1,formal_dispatch_allowed=False,formal_approved_resources=a['formal_approved_resources'],
    actual_formal_overrun='UNKNOWN',role_starts=0,automatic_retries=0,
    limitations=['Slot replay uses original Bridge counter methods only. The second column assumes the current direct digest input on stdin.',
       'Eight is the minimum source union of mandatory ROOT and H records. One additional distinct manifest source requires one further slot under this policy.',
       'Counts include the ordinary reference, three namespace pins, four outstanding remote slots and pre-consumption check of nine. Later peaks and temporary handles may cost more.',
       'The reference value 16 is a ROOT default and is separately a cap in H. Extending H is not implied.',
       'The role read calculation replaces 74 local reads, reusing the original ROOT pin. Same other components, projected paths, no fallback and successful metadata only.',
       'The four-role snapshot excludes the outside holder. The combined sum compares two scopes against a historical line, not proof of a formal overrun or permission to change a limit.',
       'No protected operations, generated authority statement, authorization, credentials, new role or repeated experiment.'])
seal('root_conditions.json',record)
