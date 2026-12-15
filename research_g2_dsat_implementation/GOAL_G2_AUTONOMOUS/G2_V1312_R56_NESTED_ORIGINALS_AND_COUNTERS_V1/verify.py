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

folder=ROOT/'G2_V1311_R56_NESTED_JOB_AND_SAME_W_V1'/'observations'
observed=checked(folder/'outside.actual.json','21b2cd0769700f23c89de7224da04e6046bfbc0839d568b8763b741d51b0886e')
run=doc(observed)
start=doc(run['intent'])
ready=doc(run['ready'])
common=doc(run['common'])
inside={k:doc(run['reports'][k+'.actual.json']) for k in order}
child=inside['W']
terminal={'ROOT':doc(run['root_terminal']),**{next_role:doc(inside[role]['next_terminal']) for role,next_role in zip(order,order[1:])}}
previous=doc(old['independent'])
previous_w=doc(previous['terminals']['W']['inside'])

import re
from collections import Counter
def wire(obj):return json.dumps(obj,sort_keys=True,ensure_ascii=True,separators=(',',':')).encode('ascii')
assert start['anchor']==run['anchor']==ledger and start['inputs']==inputs
assert start['scope']==scope and start['script']==script and start['owner']['sha256']=='9fa30aa9a6585e894c9e4ec80f104dae618f10bc9db67237645e22a9fc322015'
owner_code=read(start['owner'])
for name in ('stamp','guard','recheck','Handles','save'):
    method(original_owner,name)
assert run['state']=='ORDINARY_NESTED_FOUR_AND_W_PROFILE_RETURNED'
assert run['formal_native_starts']==run['formal_R56_starts']==run['automatic_retries']==run['ordinary_remaining']==run['protected_writes']==0
assert run['formal_native_remaining']==1 and not run['formal_dispatch_allowed']
assert run['query_and_job_close_returned'] and run['held']==run['released']==134
assert start['one_batch']==1 and start['maximum_ordinary_children']==4
assert ready['intent']==run['intent'] and ready['files']==files and ready['limits']==limits
assert ready['holder']==start['holder'] and ready['public']==public and ready['initial']==initial
assert ready['formal_role_starts']==0
tracked={}
def signed(item):
    p=Path(item['path'])
    assert p.is_relative_to(folder)
    raw=read(item)
    assert p not in tracked or tracked[p]==ref(p,raw)
    tracked[p]=ref(p,raw)
    return raw
def jsonref(item):return json.loads(signed(item))
def fixed(path):
    raw=path.read_bytes();signed(ref(path,raw))
    return raw
for item in (observed,run['intent'],run['ready'],run['common']):signed(item)
held=jsonref(run['held_records'])
assert len(held)==len({x['identity'] for x in held})==len({x['path'] for x in held})==134
assert held[:124]==ready['physical'] and held[:110]==current
for item in held:
    assert item['body_and_EOF_requested']==item['bytes']+1 and item['reads']==(item['bytes']+65535)//65536+1
    path=Path(item['path'])
    with path.open('rb',buffering=0) as fd:
        st=os.fstat(fd.fileno())
        assert path.resolve()==path and st.st_nlink==item['links'] and st.st_mtime_ns==item['mtime']
        assert f'{st.st_dev:016x}'+st.st_ino.to_bytes(16,'little').hex()==item['identity'], path
        raw=fd.read(item['bytes']+1)
        assert len(raw)==st.st_size==item['bytes'] and digest(raw)==item['sha256']
        other_stat=os.fstat(fd.fileno())
        assert all(getattr(other_stat,k)==getattr(st,k) for k in ('st_dev','st_ino','st_nlink','st_mtime_ns','st_size','st_mode'))
    if path.is_relative_to(folder):signed(item)
pin={Path(x['path']):x for x in held}
assert set(pin)==set(index)|{Path(row['path']) for row in (script,start['owner'],scope,inputs,helper,kernel_source,suite['candidate'],*public.values())}|{
    folder/(k+'.'+s) for k in order for s in ('catalogue.json','offer.raw','owner.json')}|{folder/'ready.json',folder/'common.json'}
assert start['begin']<ready['held_at']<run['assigned']['at']<common['before']['at']<=common['after']['at']<run['job_finished']['at']<=run['last_identity_ns']<=run['closed_ns']<start['deadline']
def check_job(job,members):
    assert all(job[key]==job_settings[key] for key in ('per_process','aggregate','active','flags'))
    assert job['members']==sorted(members)
    assert 0<=job['peak_process']<=job['peak_job']<=job['aggregate'] and job['peak_process']<=job['per_process']
def ws_readback(sid,j):
    assert j['birth']==sid and j['ws']['minimum']==204800 and j['ws']['maximum']==67108864
    assert j['ws']['flags']&4 and not j['ws']['flags']&8
    assert 0<j['working_set']<=j['peak_ws'] and j['private']>0 and j['peak_commit']>0
check_job(run['job_created'],[])
check_job(run['assigned'],[terminal['ROOT']['original']['pid']])
check_job(run['job_finished'],[])
before,after=common['before'],common['after']
assert common['offers']==run['offers'] and child['sample_bound']==run['common']
mark=jsonref(common['mark'])
assert mark['used']==child['before'] and mark['receipt']==child['witness']
assert fixed(folder/'W.at_barrier')==fixed(folder/'W.release')==b''
previous_role=start['holder'];members=[];prior_exit=2**64
windows=[];summary={};timing=[run['job_created'],run['assigned']]
for ix,role in enumerate(order):
    assert fixed(folder/(role+'.born'))==fixed(folder/(role+'.issued'))==b''
    x=jsonref(run['reports'][role+'.actual.json'])
    issue=jsonref(run['offers'][role])
    receipt=jsonref(run['root_terminal'] if role=='ROOT' else inside[order[ix-1]]['next_terminal'])
    assert receipt==terminal[role] and receipt['birth']==issue['birth']
    born=jsonref(receipt['birth'])
    if role=='ROOT':assert run['root_birth']==receipt['birth']
    else:assert run['descendant_stamps'][role]==receipt['original']
    request=jsonref(x['intent'])
    assert request['info']==born['info']==issue['info']
    info=born['info'];who=info['recipient']
    assert info['role']==role and info['parent']==previous_role and info['holder']==start['holder']
    assert issue['ready']==born['ready']==request['ready']==run['ready']
    assert not issue['formal_authority'] and issue['member'] and x['outer_record']==run['offers'][role]
    assert born['original']=={**who,'exited':'0'} and receipt['original']=={**who,'exited':receipt['original']['exited']}
    assert int(previous_role['created'])<=int(who['created'])<int(receipt['original']['exited'])<=prior_exit
    members.append(who['pid'])
    assert len(set(members))==ix+1
    check_job(issue['job'],members);timing.append(issue['job'])
    ws_readback(who,issue['initial']);ws_readback(who,common['window'][role])
    assert born['began']<=born['observed']<=issue['initial']['begin']<=issue['initial']['end']<=issue['issued']<mark['at']
    if ix>0:
        assert born['began']>doc(inside[order[ix-1]]['intent'])['begin']
        assert receipt['observed']<inside[order[ix-1]]['end']
    assert request['begin']<mark['at']<before['at']<=common['window'][role]['begin']<=common['window'][role]['end']<=after['at']<x['end']<=receipt['observed']
    assert x['end']-request['begin']<20*10**9
    assert receipt['exit']==0 and not receipt['late'] and receipt['closed'] and receipt['stdin_bytes']==len(wire(info))
    out=jsonref(receipt['stdout'])
    assert out['receipt']==run['reports'][role+'.actual.json'] and out['issue'] is None
    assert signed(receipt['stderr'])==b''
    for key,row in receipt['streams'].items():
        assert x['end']<=row['eof']<=receipt['observed'] and row['read_calls']>=1
        assert not row['overflow'] and receipt[key]['bytes']==row['returned']<=row['requests']
    token=digest(wire(info)+role.encode()+bytes.fromhex(run['ready']['sha256']))
    assert issue['attempt']==request['attempt']==x['proof']['attempt']==token
    certificate=ready['catalogues'][role]
    assert jsonref(certificate)==dict(role=role,ordinary=True,formal_dispatch_allowed=False,rows=profiles[role])
    offered=dict(schema='r56-shared-runtime-images/1',role=role,attempt=token,
         holder=start['holder'],recipient=who,certificate=certificate,files=initial)
    assert signed(issue['offer'])==wire(offered)
    assert x['role']==x['case']==role and x['terminal_state']=='ROLE_SUCCESS_CUSTODY_CHECKED'
    assert x['state']=='OBSERVED_TERMINAL_BACKING' and x['identity_observations']==5 and x['second_refused']
    assert x['handles']==x['views']==x['role_main_invocations']==x['formal_R56_starts']==x['automatic_retries']==0
    startguard=x['initial']
    assert startguard['opened']==startguard['closed']==startguard['final_ack']==17
    other=[z for z in profiles[role] if z not in initial]
    assert len(other)==startguard['nonshared'] and sum(z['bytes']+1 for z in other)==startguard['nonshared_requests']
    assert x['charged_initial']['requests']==startguard['nonshared_requests']+43548+360
    proof=x['proof']
    bindings=initial+([pin[Path(row['path'])] for row in child['T01']['extension_images']['rows']] if role=='W' else [])
    assert {Path(n) for n in x['terminal_names']}=={Path(y['path']) for y in bindings}
    n=len(bindings)
    assert n==len(x['terminal_names'])==proof['release_returns']==proof['matched']
    ordered=''.join(y['identity'] for y in sorted(bindings,key=lambda y:os.path.normcase(os.path.normpath(y['path']))))
    assert digest(ordered.encode('ascii'))==proof['ordered_identity_sha256']
    assert proof['holder']==start['holder'] and proof['recipient']==who and proof['source_epoch_rechecked']
    assert proof['calls_reserved']==proof['calls_observed']+1==3+13*n
    assert proof['read_reserved']==proof['read_observed']+2048==6148+2200*n
    assert x['counter_after']['read_bytes']==x['counter_before']['read_bytes']+proof['read_reserved']
    assert x['counter_after']['calls']==x['counter_before']['calls']+proof['calls_reserved']
    assert x['loader']['read_bytes']+files['direct_loader.py']['bytes']+1==staged['candidate_loader_requests'][role]
    assert x['used']['win32']+x['cleanup_reserve']<=limits['win32'] and x['used']['io']<=limits['io']
    assert x['counter_after']['read_bytes']<=33554432
    summary[role]=dict(original=receipt['original'],exit=receipt['exit'],initial=17,terminal=n,
        counter=x['counter_after'],used=x['used'],startup=issue['initial'],common=common['window'][role],
        stdout=receipt['stdout'],stderr=receipt['stderr'],streams=receipt['streams'],
        local_observations=x['identity_observations'],attempt=token,terminal_record=receipt['observed'])
    previous_role=who;prior_exit=int(receipt['original']['exited'])
    windows.append([request['begin'],x['end']])
check_job(before,members);check_job(after,members)
timing.extend([before,after,run['job_finished']])
for key in ('peak_job','peak_process','at'):
    assert [t[key] for t in timing]==sorted(t[key] for t in timing)
assert sum(t['terminal'] for t in summary.values())==70
assert mark['info']['recipient']==previous_role

def setting(src,key):
    return ast.literal_eval(next(n.value for n in ast.parse(src).body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None)==key))
old_target=past['files']['targeted_validator.py']
new_target=files['targeted_validator.py']
old_body=read(old_target).decode()
new_body=read(new_target).decode()
variants=setting(new_body,'CASE_VARIANTS')
assert variants==setting(old_body,'CASE_VARIANTS') and len(variants)==14
expected=[name+'/'+part for name,parts in variants for part in parts]
assert len(expected)==len(set(expected))==20
assert child['T01']==previous_w['T01'] and child['driver_window']==previous_w['driver_window']
assert child['driver_window']['uses']==20 and child['driver_window']['original_closed']
assert 'return bytes(ident)' in new_body and 'original=(self.original.hex()' in new_body
raw_id=bytes.fromhex(child['driver_window']['original'])
assert len(raw_id)==24
driver_id=f"{int.from_bytes(raw_id[:8],'little'):016x}"+raw_id[8:].hex()
assert driver_id==pin[Path(public['Driver']['path'])]['identity']
for key,info in setting(new_body,'T01_FIXED_SOURCES').items():
    assert all(pin[Path(info['path'])][k]==info[k] for k in ('bytes','identity','sha256'))
    assert Path(child['T01']['loaded'][key])==Path(info['path'])
    if key in ('_bz2','_lzma'):
        row,=[r for r in child['T01']['extension_images']['rows'] if r['path']==info['path']]
        assert row['identity']==info['identity'] and row['same_ntstatus']==0 and row['source_closed'] and row['unmap_returned']
    else:
        record=child['T01']['consumed'][key]
        assert record['identity']==info['identity'] and record['source_closed']
prior_lines=read(previous_w['witness']).splitlines(keepends=True)
lines=signed(child['witness']).splitlines(keepends=True)
assert len(lines)==len(prior_lines)==len(child['rows'])==20
old_folder=Path(previous_w['witness']['path']).parent
new_folder=Path(child['witness']['path']).parent
previous_items={Path(r['path']).relative_to(old_folder):r for r in previous['artifacts'][1:]}
assert len(previous_items)==76
def rebase(t):
    def change(m):
        source_line=int(m.group(1))
        moved=source_line+9
        assert old_body.splitlines()[source_line-1]==new_body.splitlines()[moved-1]
        return 'File "'+new_target['path']+'", line '+str(moved)
    return re.sub(r'File "'+re.escape(old_target['path'])+r'", line (\d+)',change,t)
telemetry=Counter();event_types=Counter();charges=Counter()
per_case=[]
artifacts=[];mismatches={};diff_counts=Counter()
for k,(key,row,raw,prior_raw) in enumerate(zip(expected,child['rows'],lines,prior_lines,strict=True),1):
    assert row['variant']==key and row['sha256']==digest(raw) and row['journal_bytes']==len(raw)
    assert row['imports']==1 and row['restored'] and row['subject_released'] and row['source_uses']==k and row['driver_main_code']==public['Driver']['path']
    ledger_row=json.loads(raw);history=json.loads(prior_raw)
    assert ledger_row['variant_id']==history['variant_id']==key and ledger_row['result']==history['result']
    assert ledger_row['result']['status']=='PASS' and ledger_row['result']['original28_and54']=='NOT_RUN'
    item=ledger_row['witness'];old_item=history['witness']
    assert item['events']==old_item['events'] and item['observation_complete']
    assert [event['seq'] for event in item['events']]==list(range(1,len(item['events'])+1))
    events=Counter(event['event'] for event in item['events']);event_types.update(events)
    assert sum(row['events'].values())==row['trace']
    telemetry.update(row['events'])
    assert sum(telemetry.values())==row['trace_cumulative']
    for descriptor in old_item['descriptors']:
        if 'full_traceback' in descriptor:descriptor['full_traceback']=rebase(descriptor['full_traceback'])
    prior_charges=old_item.pop('output_charges')
    amounts=item.pop('output_charges')
    assert ledger_row==history
    assert amounts.keys()==prior_charges.keys()
    charges.update(amounts)
    case_dir=key.replace('/','__')
    assert {p.name for p in (new_folder/case_dir).iterdir()}==set(amounts)
    for name,width in amounts.items():
        path=Path(case_dir)/name
        assert width-prior_charges[name] in (0,1)
        old_data=read(previous_items.pop(path))
        actual=fixed(new_folder/path)
        artifacts.append(tracked[new_folder/path])
        if len(actual)!=width:mismatches[key+'/'+name]=dict(requested=width,retained=len(actual))
        if old_data!=actual:
            x,y=json.loads(old_data),json.loads(actual)
            if name=='SOURCE_LOCK.json':
                assert x['input_pins'].pop(old_target['path'])==old_target['sha256']
                assert y['input_pins'].pop(new_target['path'])==new_target['sha256']
            elif name=='RESOURCE_LEDGER.json':
                old_fee=x['source_output_charges_before_ledger_write']
                assert old_fee['EARLY_FAILURE.json']==prior_charges['EARLY_FAILURE.json']
                old_fee['EARLY_FAILURE.json']=amounts['EARLY_FAILURE.json']
            elif name=='EARLY_FAILURE.json':x['full_traceback']=rebase(x['full_traceback'])
            elif name=='RESULTS.json':
                failure=x['cases'][1]['failure']
                failure['full_traceback']=rebase(failure['full_traceback'])
            else:raise AssertionError(name)
            assert x==y
            diff_counts[name]+=1
    per_case.append(dict(variant=key,events=len(item['events']),faults=events['INJECTED_FAILURE'],callbacks=events['SYNTHETIC_CALLBACK'],
        trace=row['trace'],prior_sha=digest(prior_raw),journal_sha=digest(raw),verdict='PASS',ordered_events_matched=True))
assert not previous_items
assert len(tracked)==129 and set(tracked)=={p for p in folder.rglob('*') if p.is_file()}
assert event_types['INJECTED_FAILURE']==child['used']['faults']==37
assert event_types['SYNTHETIC_CALLBACK']==child['used']['callbacks']==66
assert sum(event_types.values())==child['used']['milestones']==1121 and sum(telemetry.values())==child['used']['trace']==6618
assert mismatches=={'R52-MF-T06/BASE/RESULTS.json':dict(requested=2599,retained=0),'R52-MF-T09/BASE/STATE_WITNESS.json':dict(requested=16,retained=0)}
assert sum(charges.values())+child['witness']['bytes']==child['used']['payload']==193256
retained=sum(x['bytes'] for x in artifacts)+child['witness']['bytes']
assert retained==190641 and child['used']['payload']-retained==sum(x['requested'] for x in mismatches.values())

decomp=dict(driver=sum(child['driver_window'][k] for k in ('body_requests','identity_requests')),
    four_sources=sum(x['source_read_request']+x['native_metadata_request'] for x in child['T01']['consumed'].values()),
    extensions=child['T01']['extension_images']['metadata_request_bytes'],
    artifact_reads=sum(x['bytes']+1 for x in artifacts))
assert decomp==dict(driver=61799,four_sources=87391,extensions=43204,artifact_reads=57319)
for role,x in inside.items():
    assert x['counter_before']['read_bytes']==x['loader']['read_bytes']+x['charged_initial']['requests']+(sum(decomp.values()) if role=='W' else 0)
reference=33554432
core=sum(x['counter_after']['read_bytes'] for x in inside.values())
outer=sum(x['body_and_EOF_requested'] for x in held[:110])
gap=outer+core-reference
assert gap==64267
prior_gap=suite['conditional_gap_110_three_substitutions']
assert gap-prior_gap==decomp['artifact_reads']-doc(suite['attribution'])['components']['artifact_readbacks']==15
guards=dict(held_controls=sum(x['body_and_EOF_requested'] for x in held[110:]),
    readiness_documents=4*(run['ready']['bytes']+1),
    offer_headers=sum(x['bytes']+1 for x in run['offers'].values()),
    raw_offers=sum(doc(x)['offer']['bytes']+1 for x in run['offers'].values()),
    component_loader=4*(files['direct_loader.py']['bytes']+1),
    catalogues=sum(x['bytes']+1 for x in ready['catalogues'].values()),
    local_host=files['trusted_h.py']['bytes']+1,
    two_local_providers=2*(files['root_provider.py']['bytes']+1),
    fixture_and_manifest=sum(public[k]['bytes']+1 for k in ('fixture','manifest')),
    startup_inputs=4*1025,
    raw_lanes=sum(z['requests'] for t in terminal.values() for z in t['streams'].values()),
    local_parent_child_receipts=sum(run['reports'][k+'.actual.json']['bytes']+1 for k in order[1:]),
    common_window_read=run['common']['bytes']+1)
assert 'info=json.loads(sys.stdin.buffer.read(1025))' in code and 'require(Path(payload' in code
polls=sum(z['peeks'] for t in terminal.values() for z in t['streams'].values())
peaks=dict(job_peak_job=timing[-1]['peak_job'],job_peak_process=timing[-1]['peak_process'],
    first_job_peak=run['assigned']['peak_job'],common_before=before,common_after=after,history=timing,
    headroom_job=job_settings['aggregate']-timing[-1]['peak_job'],headroom_process=job_settings['per_process']-timing[-1]['peak_process'],
    snapshot_width_ns=after['at']-before['at'],common_prefix_overlap_ns=min(w[1] for w in windows)-max(w[0] for w in windows),
    working_set_samples=sum(row['working_set'] for row in common['window'].values()),
    private_samples=sum(row['private'] for row in common['window'].values()),
    max_individual_peak_ws=max(row['peak_ws'] for row in common['window'].values()),
    elapsed_ns=run['closed_ns']-start['begin'],root_begin_to_assignment_observation_ns=run['assigned']['at']-jsonref(run['root_birth'])['began'])
reads=dict(core_role_reservations=core,held_primary=outer,scope_sum=outer+core,prior_conditional_gap=prior_gap,baseline_gap=gap,
    ordinary_controls=guards,extended_sum=core+outer+sum(guards.values()),extended_gap=gap+sum(guards.values()),stream_poll_calls=polls,
    reference=reference,workload_components=decomp,initial_and_terminal_reservations_included=True,
    exclusions=['Read-all operations without explicit maxima','outer lifetime and Job supervision, source rechecks and ABI metadata',
       'marker checks, start and terminal binding, directory operations, readback verification','issuer grants and return lanes, authority and first failures'])
def seal(name,obj):
    output=HERE/name
    raw=encode(obj)
    if output.exists():assert output.read_bytes()==raw
    else:create(output,raw)
    print(json.dumps(ref(output,raw)))

result=dict(schema='g2-v1312-nested-current-profiles/1',anchor=ledger,scope=scope,inputs=inputs,build=suite['candidate'],
    actual=observed,prior=old['independent'],verifier=ref(Path(__file__),Path(__file__).read_bytes()),
    inventory=[tracked[k] for k in sorted(tracked)],source_records=run['held_records'],held=run['held'],released=run['released'],
    state='ORDINARY_NESTED_PROFILES_SAME_W_AND_JOB_TERMINALS_VERIFIED',summaries=summary,R5=peaks,R2=reads,
    ordinary_limits=job_settings,initial_total=68,final_total=70,trace=telemetry,events=event_types,variants=per_case,
    counts=dict(templates=len(variants),variants=len(lines),faults=event_types['INJECTED_FAILURE'],callbacks=event_types['SYNTHETIC_CALLBACK'],
        matched_events=sum(event_types.values()),trace_callbacks=sum(telemetry.values()),real_driver_source_uses=child['driver_window']['uses']),
    raw_driver_identity=raw_id.hex(),driver_file_id=driver_id,output=dict(charged=child['used']['payload'],retained=retained,
        unchanged_artifacts=len(artifacts)-sum(diff_counts.values()),changed_artifacts=diff_counts,short_files=mismatches),
    comparison=['Direct verdict and event comparison against the retained V1279 journal.',
        'Only traceback paths and line references moved by 9 lines in matching source statements, validator path and hash in manifests, and known output charges differ.',
        'Driver identity uses raw little-endian volume field. Converted the first 8 bytes to the same numeric form as FileIdInfo, preserving all 16 file ID bytes.'],
    limitations=['Ordinary owner-issued unsigned input under a new local nested Job. No formal main, signed grant, production channel or formal approval.',
       'Initial and terminal mappings were checked at discrete times with locally opened original files. The outer 134 objects remain separate from remote serial leases.',
       'Working-set hard maximum verified before candidate loading and in the common window. ROOT interpreter started before Job assignment. Outer observer and its own tree accounting are separate.',
       'Sample sums span several calls and do not establish a simultaneous process memory maximum. Actual Job peak is for the new test Job only.',
       'The 32 MiB historical comparison includes reservations. The selected control sum is not a formal limit or a complete failure upper bound.'],
    actual_formal_overrun='UNKNOWN',formal_native_starts=0,formal_native_remaining=1,formal_R56_starts=0,
    protected_writes=0,ordinary_remaining=0,automatic_retries=0,formal_dispatch_allowed=False,
    formal_approved_resources=a['formal_approved_resources'])
seal('independent.json',result)
