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
ledger=checked(ROOT/"G2_V1275_PARTIAL_LEDGER_V1.json","c697b1c2da22980932d80993866713d6c9325175f65317044e9c3f399a2a8069")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1275'
assert prior['acceptance']['sha256']=='253b1ac9b6e5b6e350eae5ce3b0d603f90d7b4b65d33a6e0e7f0bf57c1721aea'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
base_stage=a['r56_V1221_to_V1223_image_profile_and_staged_set']['prepared_only']
prior_stage=doc(base_stage)
boundary=a['r56_V1259_to_V1262_late_parent_mapping']['independent']
initial=a['r56_V1257_V1258_nested_prefix_origins']['audit']
study=doc(boundary)
assert study['prior']==initial and doc(initial)['build']==base_stage
assert study['comparisons']['synchronous_then_thread']['first_seen']=='single_thread_active'
assert not prior_stage['formal_loader_enabled'] and not prior_stage['protected_publication_done']
prior_files={Path(i['path']).name:i for i in prior_stage['files']}
assert len(prior_files)==22
def const(body,key):
    return ast.literal_eval(next(n.value for n in ast.parse(body).body if isinstance(n,ast.Assign)
          and any(getattr(t,'id',None)==key for t in n.targets)))
def all_functions(raw):
    return {node.name:ast.dump(node) for node in ast.parse(raw).body if isinstance(node,ast.FunctionDef)}
build=checked(ROOT/'G2_V1277_R56_RECEIPT_IMAGE_GUARD_WORKTREE_V1'/'candidate.json','7312adf7a0b240fe031e337eae6ebb123fbc527ed617b98f222e10a8490e2417')
candidate=doc(build)
assert candidate['anchor']==ledger and candidate['first_counterexample']==boundary and candidate['prior']==base_stage
assert candidate['formal_loader_enabled']==candidate['formal_dispatch_allowed']==False
assert candidate['formal_native_starts']==candidate['formal_R56_starts']==candidate['protected_writes']==0
for key in ('scope','builder','patch'):read(candidate[key])
sources={Path(row['path']).name:row for row in candidate['files']}
assert len(sources)==22 and set(sources)==set(prior_files)
for name,row in sources.items():
    assert row['parent_sha256']==prior_files[name]['sha256']
    if name.endswith('.py'):compile(read(row),row['path'],'exec')
    else:read(row)
loader=read(sources['direct_loader.py'])
assert const(loader,'_QUALIFIED_LOADER_READY') is False and all_functions(loader)['main']==all_functions(read(prior_files['direct_loader.py']))['main']
assert all((sources[n]['bytes'],sources[n]['sha256'])==(size,h) for n,size,h in const(loader,'_SPECS').values())
controls=checked(ROOT/'G2_V1278_R56_TERMINAL_GUARD_BOUNDARIES_V1'/'controls.json','be5543300d31068b2d5a89e7a04bec700404d5c5e5c805d3204b8e07e6d1b3e4')
model=doc(controls)
assert model['build']==build and model['anchor']==ledger and len(model['tests'])==27 and len(model['budget_rows'])==6

wold=doc(prior_stage['V1220'])
old_owner=doc(wold['owner'])
old_local=doc(old_owner['inside'])
previous_data=doc(old_local['intent'])
public={k:v for k,v in previous_data['inputs'].items() if k in ('fixture','manifest','Driver','proposal')}
public['candidate']=sources['targeted_validator.py']
assert len(public)==5 and const(read(public['candidate']),'DRIVER_SHA')==public['Driver']['sha256']
limits=previous_data['limited'].copy()
assert limits['win32']==512 and limits['trace']==20480 and limits['io']==10000
limits['win32']=1024
prior_set=a['r56_V1229_to_V1232_grouped_comparison']['groups']
data=doc(prior_set)
assert data['staged']==base_stage and len(data['sources'])==110
helper=data['helper']
image=Path(r'D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V2\python.exe')
cwd=ROOT.parent.parent/'auth-lifecycle'
cat=doc(prior_stage['V942'])
original_dir=Path(prior_files['direct_loader.py']['path']).parent
projected=Path(prior_files['direct_loader.py']['future_path']).parent
def local_path(z):
    p=Path(z)
    return Path(sources[p.name]['path']) if p.parent in (projected,original_dir) else p
def minimum(rows):
    return [{k:r[k] for k in ('path','identity','bytes','sha256')} for r in rows]
initial_set={Path(sources['g2_platform_abi.cp312-win_amd64.pyd']['path']) if 'g2_platform_abi.' in k else Path(k)
    for k in cat['proposed_shared_image_rows']}
minimums=doc(prior_stage['minimum_lists'])
assert len(initial_set)==17 and not minimums['approved'] and not minimums['execution_authorized']
def role_paths(role):
    group=minimums['L_W_shared' if role in ('L','W') else role]
    return [local_path(row['path']) for row in group.get('files',group.get('runtime_files'))]
cases=['ROOT','H','L','W','H_extra']
expected_paths={role:role_paths(role) for role in cases[:4]}
assert [len(expected_paths[key]) for key in cases[:4]]==[91,93,99,99]
assert all(initial_set<=set(value) for value in expected_paths.values())
owner_ref=checked(ROOT/'G2_V1279_R56_RECEIPT_GUARD_LOCAL_ROLES_V1'/'observations'/'outside.actual.json','ed30ed2897e3d5487e93e61e2b0dc02c72131023c195b9275abc6cafce98ce2f')
batch=doc(owner_ref)
claim=doc(batch['intent'])
ready=doc(batch['ready'])
assert batch['anchor']==claim['anchor']==ledger and claim['build']==build and claim['controls']==controls
assert batch['state']=='LOCAL_TERMINAL_GUARD_CASES_OBSERVED' and batch['ordinary_remaining']==batch['formal_R56_starts']==batch['formal_native_starts']==0
assert claim['quota_each']==1 and claim['automatic_retries']==0 and claim['ordered_cases']==cases and claim['maximum_ordinary_children']==5
for k in ('owner','component','scope','prior_inputs'):read(claim[k])
assert ready['holder']==claim['holder'] and ready['intent']==batch['intent'] and ready['formal_role_starts']==0
assert ready['files']==sources and ready['public']==public and ready['limits']==limits

from collections import Counter
from copy import deepcopy
table={Path(x['path']):x for x in ready['physical']}
assert len(table)==len(set(x['identity'] for x in table.values()))==127
assert batch['held_through_end']==batch['original_close_returns']==len(table)+1==128
assert claim['begin']<ready['held_at']<=batch['last_identity_ns']<=batch['closed_ns']<ready['deadline_ns']==claim['deadline']
assert ready['initial']==minimum([table[p] for p in sorted(initial_set)])
for row in table.values():
    assert row['body_and_EOF_requested']==row['bytes']+1 and row['reads']==(row['bytes']+65535)//65536+1
for current in sources.values():
    item=table[Path(current['path'])]
    assert all(current[k]==item[k] for k in ('path','sha256','bytes')) and item['links']==1
for x in data['sources']:
    original=Path(x['path'])
    if original.parent!=original_dir:
        assert all(x[k]==table[original][k] for k in ('path','bytes','identity','links','sha256'))
t01=const(read(sources['targeted_validator.py']),'T01_FIXED_SOURCES')
extensions={Path(t01[k]['path']) for k in ('_bz2','_lzma')}
for x in t01.values():
    assert all(table[Path(x['path'])][k]==v for k,v in x.items())
folder=Path(owner_ref['path']).parent
refs=[owner_ref,batch['intent'],batch['ready'],*ready['catalogues'].values()]
seen=set()
observations={}
cursor=ready['held_at']
def canonical(value):return json.dumps(value,ensure_ascii=True,sort_keys=True,separators=(',',':')).encode('ascii')
for tag in cases:
    role='H' if tag=='H_extra' else tag
    catalog=doc(ready['catalogues'][role])
    assert catalog==dict(formal_dispatch_allowed=False,role=role,ordinary=True,rows=minimum([table[p] for p in expected_paths[role]]))
    terminal_ref=batch['terminals'][tag]
    t=doc(terminal_ref);start=doc(t['birth'])
    birth=start['identity'];end=t['original']
    assert start['ready']==batch['ready'] and start['owner']==claim['holder']
    assert birth['pid']==end['pid'] and birth['created']==end['created'] and birth['exited']=='0'
    assert int(end['exited'])>int(end['created'])>int(claim['holder']['created'])
    assert (birth['pid'],birth['created']) not in seen
    seen.add((birth['pid'],birth['created']))
    assert t['close_returned'] and t['streams_ended'] and not t['late'] and t['exit']==0 and not read(t['stderr'])
    stdout=doc(t['stdout']);result=doc(stdout['receipt']);entered=doc(result['intent'])
    assert stdout['case']==result['case']==entered['case']==tag and stdout['state']==result['state'] and stdout['issue'] is None
    assert cursor<=start['start']<=start['observed']<=entered['begin']<result['end']<=t['observed']<=batch['last_identity_ns']
    cursor=t['observed']
    refs.extend([terminal_ref,t['birth'],t['stdout'],t['stderr'],stdout['receipt'],result['intent']])
    assert entered['ready']==batch['ready'] and entered['info']==dict(holder=claim['holder'],recipient={k:birth[k] for k in ('pid','created')})
    assert entered['attempt']==digest(canonical(entered['info'])+tag.encode()+bytes.fromhex(batch['ready']['sha256']))
    assert result['formal_R56_starts']==result['role_main_invocations']==result['protected_writes']==result['automatic_retries']==0
    assert result['second_refused'] and not (result['handles'] or result['views'])
    start_guard=result['initial']
    assert start_guard['opened']==start_guard['closed']==start_guard['final_ack']==17
    assert start_guard['nonshared']==len(expected_paths[role])-17
    assert start_guard['nonshared_requests']==sum(table[p]['bytes']+1 for p in expected_paths[role] if p not in initial_set)
    assert result['charged_initial']==dict(win32=259,io=259+3*start_guard['nonshared'],requests=43548+360+start_guard['nonshared_requests'])
    assert result['loader']['read_bytes']+sources['direct_loader.py']['bytes']+1==candidate['candidate_loader_requests'][role]
    final_set=initial_set|extensions if role=='W' else initial_set
    n=len(final_set)
    charges=3+13*n
    size=6148+2200*n
    assert all(result['used'][k]-result['before'][k]==charges for k in ('io','win32'))
    assert result['used']['win32']+result['cleanup_reserve']<=limits['win32']
    assert result['counter_after']['read_bytes']-result['counter_before']['read_bytes']==size
    assert result['counter_after']['calls']-result['counter_before']['calls']==charges
    assert result['counter_after']['read_bytes']<=33554432 and result['used']['io']<=10000
    if role!='W':
        assert result['ledger_rows']==[dict(operation='terminal_mapping_reservation',calls=charges,read=size,write=0,tail=False)]
    if tag=='H_extra':
        assert result['terminal_state']=='UNKNOWN_NO_RETRY' and result['state']=='OBSERVED_REJECTION'
        assert result['first_refusal']=='R56_SERIAL_LIVE_SET_CHANGED' and 'proof' not in result
        later=set(map(Path,result['extra_census_outside_budget']))
        assert len(later)==18 and later-initial_set=={Path(doc(study['extra_input'])['late']['path'])}
        assert result['identity_observations']==4
    else:
        z=result['proof']
        assert result['state']=='OBSERVED_TERMINAL_BACKING' and result['terminal_state']=='ROLE_SUCCESS_CUSTODY_CHECKED'
        assert result['identity_observations']==5 and z['source_epoch_rechecked'] and z['role']==role
        assert z['recipient']==entered['info']['recipient'] and z['attempt']==entered['attempt'] and z['holder']==claim['holder']
        assert z['matched']==z['release_returns']==n and z['peak_local_handles']==2
        assert z['calls_reserved']==charges and z['calls_observed']==2+13*n
        assert z['read_reserved']==size and z['read_observed']==4100+2200*n
        assert z['ordered_identity_sha256']==digest(''.join(table[p]['identity'] for p in sorted(final_set,key=lambda x:str(x).lower())).encode('ascii'))
    observations[tag]=dict(origin=end,exit=t['exit'],terminal=terminal_ref,inside=stdout['receipt'],initial=start_guard,
       terminal_status=result['terminal_state'],proof=result.get('proof'),refusal=result.get('first_refusal'),
       before=result['before'],usage=result['used'],source=result['counter_after'],checks=result['identity_observations'])
assert len(refs)==37 and {Path(x['path']) for x in refs}=={p for p in folder.iterdir() if p.is_file()}
w=doc(observations['W']['inside'])
assert w['driver_window']['uses']==20 and w['driver_window']['original_closed'] and w['driver_window']['body_released']
assert w['driver_window']['body_requests']==59735 and w['driver_window']['identity_requests']==2064
assert w['T01']['consumed']==old_local['T01']['consumed'] and w['T01']['loaded']==old_local['T01']['loaded']
assert w['T01']['extension_images']['rows']==old_local['T01']['extension_images']['rows']
assert w['T01']['extension_images']['enumerated_modules']==19 and w['T01']['extension_images']['metadata_request_bytes']==43204
old_traces=read(wold['witness']).splitlines(keepends=True)
traces=read(w['witness']).splitlines(keepends=True)
assert len(w['rows'])==len(traces)==len(old_traces)==20
new_path=sources['targeted_validator.py']['path'];old_path=wold['worktree']['path']
def normalized(desc):
    result=deepcopy(desc)
    for obj in result:
        if 'full_traceback' in obj:
            obj['full_traceback']=obj['full_traceback'].replace(new_path,old_path).replace('_r56_target_W.','_worktree_observation_component.')
    return result
kept=Counter();changed=Counter();charged=0
delta=Counter();old_charges=Counter()
ordered=[];counter=0
totals=Counter()
workspace=Path(w['witness']['path']).parent
inventory=[w['witness']]
miss={}
for i,(line,before,row,oldrow) in enumerate(zip(traces,old_traces,w['rows'],old_local['rows'],strict=True),1):
    body=json.loads(line)
    ref0=json.loads(before)
    key=body['variant_id']
    assert key==ref0['variant_id']==row['variant']==oldrow['variant']
    assert len(line)==row['journal_bytes'] and digest(line)==row['sha256']
    assert row['restored'] and row['subject_released'] and row['source_uses']==i and row['imports']==1
    assert row['main_exception_sites']==oldrow['main_exception_sites'] and row['call_line']==oldrow['call_line']
    assert row['driver_main_code']==oldrow['driver_main_code']==public['Driver']['path']
    assert body['result']==ref0['result'] and body['result']['status']=='PASS'
    current=body['witness'];oldw=ref0['witness']
    assert current['events']==oldw['events'] and current['result_statuses']==oldw['result_statuses']
    assert current['observation_complete'] and current['variant_id']==key and current.keys()==oldw.keys()
    assert normalized(current['descriptors'])==oldw['descriptors'],key
    if current['descriptors']!=oldw['descriptors']:changed['traceback_source_and_module']+=1
    if current['output_charges']!=oldw['output_charges']:changed['output_charges']+=1
    if 'V760_t01' in current:assert i==1 and current['V760_t01']==w['T01']
    ordered.extend(current['events'])
    body_changes=Counter({k:row['events'][k]-oldrow['events'][k] for k in row['events']})
    assert all(body_changes[k]==0 for k in ('call','line','return'))
    assert body_changes['exception']==18 and body_changes['unwind']==6
    delta.update(body_changes);totals.update(row['events'])
    counter+=row['trace']
    assert row['trace']==sum(row['events'].values()) and row['trace_cumulative']==counter
    local=workspace/key.replace('/','__')
    expected=current['output_charges']
    old_charges.update(oldw['output_charges'])
    kept.update(expected)
    assert {p.name for p in local.iterdir()}==set(expected)
    for leaf,count in expected.items():
        path=local/leaf
        data=path.read_bytes()
        assert path.stat().st_nlink==1 and len(data)<=count
        inventory.append(ref(path,data))
        if len(data)!=count:miss[key+'/'+leaf]=dict(charged=count,retained=len(data))
assert len(ordered)==1121 and len(inventory)==77 and {Path(z['path']) for z in inventory}=={p for p in workspace.rglob('*') if p.is_file()}
assert len(set(x['variant'].split('/')[0] for x in w['rows']))==14
assert miss=={'R52-MF-T06/BASE/RESULTS.json':{'charged':2598,'retained':0},
              'R52-MF-T09/BASE/STATE_WITNESS.json':{'charged':16,'retained':0}}
used=w['used']
retained=sum(r['bytes'] for r in inventory)
assert sum(kept.values())+w['witness']['bytes']==used['payload']==193225
assert retained==190611 and used['payload']-retained==sum(v['charged'] for v in miss.values())
assert used['faults']==37 and used['callbacks']==66 and used['milestones']==1121
assert counter==used['trace']==6618 and sum(delta.values())==480
assert used['win32']==804 and observations['W']['before']['win32']==554
assert used['win32']-w['charged_initial']['win32']-w['proof']['calls_reserved']==295
assert used['io']==5071 and w['counter_after']['read_bytes']==2500545
trace=dict(templates=14,variants=20,events_matched=1121,verdict_matches=20,faults=37,callbacks=66,
    telemetry=totals,delta=delta,total=counter,margin=limits['trace']-counter,first_observed_delta_per_variant=24,
    witness_changed_fields=changed,traceback_adjustments=['staged source path','module name'],causal_attribution='UNKNOWN',
    actual_W=w['proof']['recipient'],Driver=w['driver_window'],T01=w['T01'])
payload=dict(retained=retained,charged=used['payload'],short_files=miss,delta_charged=used['payload']-wold['charged'],
    delta_retained=retained-wold['retained'],delta_journal=w['witness']['bytes']-wold['witness']['bytes'],
    delta_by_name={k:v-old_charges[k] for k,v in kept.items()})
assert sum(payload['delta_by_name'].values())+payload['delta_journal']==payload['delta_charged']==482
base_roles=[observations[k] for k in cases[:4]]
four=sum(v['source']['read_bytes'] for v in base_roles)
explicit=sum(v['usage']['win32'] for v in base_roles)
assert four==8843344 and explicit==2538
held_primary=sum(row['body_and_EOF_requested'] for row in ready['physical'][:110])
assert all(local_path(row['path'])==Path(actual['path']) for row,actual in zip(doc(prior_set)['sources'],ready['physical'][:110],strict=True))
assert held_primary==24731086
other=int(len(read(batch['ready'])))+1+sum(x['body_and_EOF_requested'] for x in ready['physical'][110:])
entries=4*(sources['direct_loader.py']['bytes']+1)
explicit_cert=sum(row['bytes']+1 for row in ready['catalogues'].values())
control_reads=sum(ready['public'][k]['bytes']+1 for k in ('fixture','manifest'))
charges=dict(four_read_snapshots=four,original_110_file_single_intake=held_primary,
    other_held_inputs_including_control=other,four_loader_EOF=entries,four_certificate_reads=explicit_cert,
    W_fixture_and_manifest=control_reads)
reference=33554432
joint=dict(selected=charges,reference=reference,room_role_snapshots_only=reference-four,
           gap_if_adding_first_110_held=held_primary+four-reference,
           selected_control_inclusive=sum(charges.values()),conditional_gap_if_all_selected=sum(charges.values())-reference,
           four_roles_win32_counter_sum=explicit,
           comparison_excludes=['H_extra control counter','actual control protocol and final grant handoffs','other startup controls and outer script reads',
             'implicit file activity and close traffic','additional first-failure costs'])
assert joint['gap_if_adding_first_110_held']==19998
result=dict(schema='g2-v1280-ordinary-receipt-window/1',state='ORDINARY_17_PLUS_REQUIRED_T01_FINAL_IMAGES_CHECKED_EXTRA_REFUSED',
  anchor=ledger,owner=owner_ref,build=build,offline=controls,prior_work=prior_stage['V1220'],trigger=boundary,
  initial_verifier=checked(HERE/'verify.py','6ce40c96b7e0fd58bc81680706818fc3c55d0247dea0d58aa27312a097c6f3a3'),initial_verifier_exit=1,
  correction='The last cost join had shadowed its catalogue variable with artifact bytes. Read through the pinned input descriptor again. No additional fixture starts.',
  documents=refs,artifacts=inventory,terminals=observations,transfers=trace,W_bytes=payload,
  four_role_selected_cost=joint,held_count=batch['original_close_returns'],established_source_identity_matches=17*4,
  terminal_backing_matches=sum(x['proof']['matched'] for x in base_roles),
  positive_ordinary_checks=4,rejected_extra_profile=1,unexpected_retained_handles=0,approved_profile_changes=0,
  scope=['Five sequential ordinary child controls under one parent, not the formal nested tree. The four normal slots used a local prefix and the exact terminal predicates. Only W executed the synthetic variants.',
   'The loader remained disabled. The local input directory and ordinary test metadata were changed for the workspace controls. No formal approval, authority, protected publication or offer exchange.',
   'Initial transfer and release callbacks were local fixture calls. Original checks used the live parent and current process, real read-only files and actual self-image comparison. Rejection is mandatory for an unlisted late mapping.',
   'Counts use the explicit component budget of 1024 for Win32 operations including stage allowances. Neither that budget nor additional reads are formal approved limits. No claims about OS memory or continuous mapping between checks.',
   'The W journal was compared to the retained V1219 witness. Verdict and ordered event lists matched directly. Source path and module name were normalized for diagnostic descriptor comparison only. Attribution of the extra 480 delivered trace callbacks remains open.',
   'The 32 MiB comparison has distinct scopes. The four role snapshots exclude controller intake. The selected read arithmetic cannot determine actual formal overrun.'],
  ordinary_remaining=0,formal_dispatch_allowed=False,formal_native_starts=0,formal_native_remaining=1,formal_R56_starts=0,
  formal_28_54='NOT_RUN',formal_approved_resources=a['formal_approved_resources'],actual_formal_overrun='UNKNOWN',protected_writes=0,automatic_retries=0)
target=HERE/'terminal_and_workload.json'
data_bytes=encode(result)
if target.exists():assert target.read_bytes()==data_bytes
else:create(target,data_bytes)
print(json.dumps([ref(target,data_bytes),ref(Path(__file__),Path(__file__).read_bytes()),joint,payload,result['terminal_backing_matches']]))
