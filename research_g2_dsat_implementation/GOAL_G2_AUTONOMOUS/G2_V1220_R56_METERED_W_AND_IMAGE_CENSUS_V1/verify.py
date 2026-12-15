"""Verify two W samples and the separate outer custody record. Archive reads only."""
import ast,re,json
from collections import Counter
from copy import deepcopy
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
ledger=checked(ROOT/"G2_V1205_PARTIAL_LEDGER_V1.json","07a67ba5d59ca3ab76d870c986c264c530df78f08c7e38a1129f963e9d3a0148")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1205'
assert prior['acceptance']['sha256']=='cf4556a791e99d44fdcdd8ba9fc454f7fadf140f20c60ee79afb87906aa028a2'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError('assertions required')
def wire(row):return (json.dumps(row,ensure_ascii=True,sort_keys=True,separators=(',',':'))+'\n').encode()
outside_ref=checked(ROOT/'G2_V1219_R56_TERMINAL_GUARD_AND_IMAGE_ORDER_V1/outside.actual.json',
  '6f934adb89327b67cda62f969bd2918342552cc447e124191babe44512d78135')
outside=doc(outside_ref)
birth=doc(outside['birth'])
start=birth['birth']
intent=doc(outside['intent'])
ready=doc(outside['ready'])
raw=doc(outside['inside'])
spec=doc(raw['intent'])
assert outside['state']=='ORDINARY_W_TERMINAL_AND_GUARDS_CONFIRMED' and outside['exit_code']==0
assert outside['original_close_returned'] and outside['pipes_closed'] and outside['communicate_returned']
assert read(outside['stderr'])==b'' and json.loads(read(outside['stdout']))['receipt']==outside['inside']
assert start['pid']==raw['host_pid']==spec['host_pid'] and int(start['exited'])==0
assert all(start[k]==outside['terminal'][k] for k in ('pid','created'))
assert int(outside['terminal']['exited'])>int(start['created'])
assert birth['intent']==ready['intent']==outside['intent']
assert intent['before_ns']<=ready['at']<birth['at']<outside['termination_seen_ns']<=outside['sources_final_ns']<=outside['close_end_ns']
assert outside['close_end_ns']-intent['before_ns']<30_000_000_000
assert ready['actor']!=start['pid'] and ready['component']==intent['source']==spec['checker']
assert spec['build']==intent['build'] and intent['anchor']==ledger
plan=doc(spec['build'])
assert plan['anchor']==ledger and plan['worktree']==ready['candidate']==spec['inputs']['candidate']
binding=doc(plan['previous'])
oldbuild=doc(doc(binding['V1214'])['source_binding'])
assert oldbuild['worktree']==plan['prior_worktree'] and binding['anchor']==ledger
first=doc(oldbuild['prior_review'])
old_component=doc(doc(binding['V1214'])['component'])
ledger_controls=checked(ROOT/'G2_V1218_R56_FINAL_DELIVERY_BOUND_CONTROLS_V1/checks.actual.json',
 'd1bcb3cfc77047f7c4baa3547dfe98c67748140b71af5b702608c152fbc6c3dc')
terminal_controls=doc(ledger_controls)
assert doc(terminal_controls['intent'])['build']==spec['build'] and terminal_controls['passed']
first_failures=doc(plan['controls'])['rows']
assert [x['attempted_trace_charges']-x['limit'] for x in first_failures]==[4,4]
assert [x['attempted_trace_charges'] for x in terminal_controls['rows']]==[8,20480,3,3,2]
assert [x['returned'] for x in terminal_controls['rows']]==[None,None,17,17,None]
assert all(x['tool_released'] and x['restored'] and x['observer_released'] for x in terminal_controls['rows'])
assert terminal_controls['spent_before_install']=='TRACE_BUDGET_NOT_AVAILABLE'
assert [r['trace'] for r in raw['rows']]==[r['trace'] for r in old_component['rows']]
assert raw['before_T01_image_names']['API_calls']==20
assert raw['before_T01_image_names']['additional_metadata_outside_PRE_IO']==40964
assert first['candidate']==oldbuild['previous']
prior=doc(first['component'])
assert raw['source_handles_closed'] and raw['sources_rechecked'] and raw['tool_free']
assert raw['native']['state']=='RELEASE_CONFIRMED' and not raw['native']['ownership_unknown']
assert all(raw['native'][key]==0 for key in ('views','handles','return_slots','calls'))
assert raw['remaining']==outside['ordinary_component_remaining']==outside['automatic_retries']==0
assert not raw['formal_loader_entry_called'] and raw['formal_R56_starts']==0
for info in [intent['source'],intent['owner'],intent['scope'],intent['image'],intent['helper'],plan['scope'],oldbuild['patch']]:
    read(info)
dep=doc(intent['dependency'])
cat=doc(dep['current_catalogue'])
controls=checked(ROOT/'G2_V1212_R56_DRIVER_IDENTITY_CONTROLS_V1/actual.json',
  'c46b3b275f3ad1572125e8f07539f1fbb5e825f767019f145a9f8b30c607e6b9')
negative=doc(controls)
assert doc(negative['intent'])['build']==doc(binding['V1214'])['source_binding'] and len(negative['rejections'])==4
assert negative['repeated']['read']==2*59735 and negative['retained']['read']==59735+7*48
assert len(ready['records'])==len({x['identity'] for x in ready['records']})==outside['handle_closes']==outside['all_rechecked_after_terminal']==112
expected=cat['source_rows']+intent['new_files_outside_106']
assert len(expected)==112
for row,exp in zip(ready['records'],expected,strict=True):
    assert all(row[k]==exp[k] for k in ('path','bytes','sha256'))
    assert row['body_and_EOF_requested']==row['bytes']+1 and row['reads']==(row['bytes']+65535)//65536+1
    if 'identity' in exp:assert row['identity']==exp['identity']
    assert row['links']==exp.get('links',1)
assert sum(row['body_and_EOF_requested'] for row in ready['records'])==outside['body_and_EOF_requested']
assert sum(row['reads'] for row in ready['records'])==outside['body_and_EOF_calls']
assert outside['file_id_requests']==112*3*24
held={Path(r['path']):r for r in ready['records']}
for name,info in spec['inputs'].items():
    row=held[Path(info['path'])]
    assert row['sha256']==info['sha256']
    stat=raw['source_stats'][name]
    assert stat[2]==row['bytes'] and stat[4]==row['links']==1
    assert int(row['identity'][:16],16)==stat[0]
    assert int.from_bytes(bytes.fromhex(row['identity'][16:]),'little')==stat[1]
driver=spec['inputs']['Driver']
window=raw['driver_window']
driver_identity=held[Path(driver['path'])]['identity']
original=bytes.fromhex(window['original'])
assert f'{int.from_bytes(original[:8],"little"):016x}'+original[8:].hex()==driver_identity
assert window['original_closed'] and window['body_released'] and window['finished'] and window['uses']==20
assert window['peak_driver_handles']==2 and window['body_requests']==driver['bytes']+1==59735
assert window['identity_requests']==(20*2+3)*48==2064
assert raw['driver_initial_delta']==59735+96
earlier_source=read(oldbuild['previous']).decode('utf8')
current_source=read(plan['worktree']).decode('utf8')
def positions(text):
    tree=ast.parse(text)
    subject,=[n for n in tree.body if getattr(n,'name',None)=='Subject']
    return {n.name:(n.lineno,ast.dump(n)) for n in subject.body if isinstance(n,ast.FunctionDef)}
before,after=positions(earlier_source),positions(current_source)
assert before.keys()==after.keys()
assert {k for k in before if before[k][1]!=after[k][1]}=={'_monitor_invocation','assemble'}
assert 'raw = self.budget.driver_source.for_module()' in current_source and 'raw = read_bytes(DRIVER, 59734)' in earlier_source
delta=after['fire'][0]-before['fire'][0]
old_lines=earlier_source.splitlines()
new_lines=current_source.splitlines()
def canonical_trace(txt):
    def offset(match):
        line=int(match.group(1))
        prior_line=line-delta if line>=after['__init__'][0] else line
        assert new_lines[line-1]==old_lines[prior_line-1]
        return 'File "'+oldbuild['previous']['path']+'", line '+str(prior_line)
    return re.sub('File "'+re.escape(plan['worktree']['path'])+'", line ([0-9]+)',offset,txt)
def adjust(obj):
    if type(obj)==dict:return {k:canonical_trace(v) if k=='full_traceback' else adjust(v) for k,v in obj.items()}
    if type(obj)==list:return [adjust(z) for z in obj]
    return obj
lines=read(raw['witness']).splitlines(keepends=True)
previous=read(prior['witness']).splitlines(keepends=True)
oldest=read(first['earlier']['witness']).splitlines(keepends=True)
root=Path(raw['witness']['path']).parent
root_old=Path(prior['witness']['path']).parent
seen=set()
events=Counter()
trace=Counter()
artifacts={}
cumulative=0
changed=Counter()
for j,(line,refline,baseline,meta) in enumerate(zip(lines,previous,oldest,raw['rows'],strict=True),1):
    value=json.loads(line)
    old=json.loads(refline)
    originalrow=json.loads(baseline)
    assert wire(value)==line and meta['sha256']==digest(line) and meta['journal_bytes']==len(line)
    variant=value['variant_id']
    assert variant==meta['variant']==old['variant_id']==originalrow['variant_id'] and variant not in seen
    seen.add(variant)
    assert value['result']==old['result']==originalrow['result'] and value['result']['status']=='PASS'
    record=value['witness']
    assert record['events']==old['witness']['events']==originalrow['witness']['events']
    assert record['result_statuses']==old['witness']['result_statuses']
    assert record['observation_complete'] and adjust(record['descriptors'])==old['witness']['descriptors']
    assert meta['imports']==1 and meta['restored'] and meta['subject_released']
    assert meta['driver_main_code']==driver['path'] and meta['call_line']==1058
    assert meta['main_exception_sites']==([] if variant.startswith('R52-MF-T14/') else [1058])
    assert meta['source_uses']==j and meta['identity_requests']==(j*2+2)*48
    events.update(x['event'] for x in record['events'])
    trace.update(meta['events'])
    cumulative+=meta['trace']
    assert meta['trace']==sum(meta['events'].values()) and meta['trace_cumulative']==cumulative
    for leaf,billed in record['output_charges'].items():
        rel=variant.replace('/','__')+'/'+leaf
        assert rel not in artifacts
        f=root/rel
        data=f.read_bytes()
        prev=(root_old/rel).read_bytes()
        assert digest(prev)==first['variant_files'][rel]['sha256'] and f.stat().st_nlink==1
        if len(data)!=billed:
            assert rel in ('R52-MF-T06__BASE/RESULTS.json','R52-MF-T09__BASE/STATE_WITNESS.json') and len(data)==0
        if data!=prev:
            changed[leaf]+=1
            newvalue=json.loads(data)
            priorvalue=json.loads(prev)
            if leaf=='SOURCE_LOCK.json':
                assert newvalue['input_pins'].pop(plan['worktree']['path'])==plan['worktree']['sha256']
                newvalue['input_pins'][oldbuild['previous']['path']]=oldbuild['previous']['sha256']
            elif leaf=='RESOURCE_LEDGER.json':
                label='source_output_charges_before_ledger_write'
                for path,n in newvalue[label].items():
                    assert n==record['output_charges'][path] and priorvalue[label][path]==old['witness']['output_charges'][path]
                newvalue[label]=priorvalue[label]
            else:
                assert leaf in ('RESULTS.json','EARLY_FAILURE.json')
                newvalue=adjust(newvalue)
            assert newvalue==priorvalue
        artifacts[rel]=dict(bytes=len(data),sha256=digest(data),charged=billed)
assert set(first['variant_files'])==set(artifacts)
assert {f for f in root.rglob('*') if f.is_file()}=={root/k for k in artifacts}|{Path(raw['witness']['path'])}
assert len(seen)==20 and len({k.split('/')[0] for k in seen})==14
assert events['INJECTED_FAILURE']==37 and events['SYNTHETIC_CALLBACK']==66 and sum(events.values())==1121
assert sum(trace.values())==raw['budget']['trace']==cumulative==6138
assert all(value<=spec['limited'][k] for k,value in raw['budget'].items())
assert len(artifacts)==76
manifest=raw['T01']
before_obs=raw['T01_image_names']
assert before_obs==raw['terminal_image_names']
paths={Path(p) for p in before_obs['paths']}
shared={Path(p) for p in cat['proposed_shared_image_rows']}
active={Path(row['path']) for row in manifest['extension_images']['rows']}
assert len(paths)==20 and len(shared)==17 and len(active)==2
before_names={Path(n) for n in raw['before_T01_image_names']['paths']}
assert len(before_names)==18 and paths-before_names==active and before_names<paths
assert shared<before_names and len(before_names-shared)==1
added=paths-(shared|active)
assert len(added)==1 and next(iter(added)).name.lower()=='apphelp.dll'
assert all(h in held for h in paths) and held[next(iter(added))]['links']==2
for row in manifest['extension_images']['rows']:
    assert row['identity']==held[Path(row['path'])]['identity'] and row['source_closed']
    assert row['same_ntstatus']==0 and row['unmap_returned']
for row in manifest['consumed'].values():
    assert row['identity']==held[Path(row['path'])]['identity'] and row['sha256']==held[Path(row['path'])]['sha256']
    assert row['source_closed']
assert len(manifest['consumed'])==4 and prior['T01']==manifest
retained=sum(t['bytes'] for t in artifacts.values())+raw['witness']['bytes']
charged=sum(t['charged'] for t in artifacts.values())+raw['witness']['bytes']
assert charged==raw['budget']['payload']==192743 and retained==190141
assert charged-retained==sum(t['charged'] for t in artifacts.values() if t['bytes']==0)
previous_cost=20*(driver['bytes']+1)
now=window['body_requests']+window['identity_requests']
saving=previous_cost-now
assert saving==1132901
read_delta=prior['source_meter']['read_bytes']-raw['source_meter']['read_bytes']
assert first['retained_payload']==189283 and read_delta==saving-(retained-first['retained_payload'])
name_cost=2*before_obs['additional_metadata_outside_PRE_IO']+raw['before_T01_image_names']['additional_metadata_outside_PRE_IO']
assert name_cost==131084
assert raw['budget']['win32']-prior['budget']['win32']==(2+20*2+43*2+1)+2*before_obs['API_calls']+raw['before_T01_image_names']['API_calls']
assert raw['budget']['io']-prior['budget']['io']==raw['source_meter']['calls']-prior['source_meter']['calls']==-48
# The old conditional scenario already included one W journal reread. It never paid
# the other nineteen Driver body reads. None of the new saving can be directly subtracted there.
old_projection=a['r56_V1201_to_V1203_trace_ceiling_and_disjoint_reads']['joint_read_comparison']
base=doc(old_projection)
terms=base['reconstructed_V1164_minimum']
body_after_loader=raw['source_meter']['read_bytes']-raw['loader']['read_bytes']
active_W_extra=body_after_loader-terms['active_W_journal_read']
one_output_read=retained+len(artifacts)+1
post_cost=one_output_read-terms['single_postrun_archive']
increment=active_W_extra+post_cost+manifest['extension_images']['metadata_request_bytes']
projected=[n+increment for n in base['current_selected_range']]
nominal_gap=[n-base['reference_bytes'] for n in projected]
selected=dict(outer_bodies_and_eof=outside['body_and_EOF_requested'],outer_ID_requests=outside['file_id_requests'],
              W_source_meter=raw['source_meter']['read_bytes'],W_extension_metadata=manifest['extension_images']['metadata_request_bytes'],
              extra_names_three_snapshots=name_cost,W_13_file_guard_reads=sum(t['bytes']+1 for t in spec['inputs'].values()))
record=dict(schema='g2-v1220-final-window-comparison-and-originals/1',state='VERIFIED_SINGLE_HELD_INPUT_AND_TRACE_COMPONENT',
    anchor=ledger,previous_readback=oldbuild['prior_review'],terminal_tests=ledger_controls,initial_names=raw['before_T01_image_names']['paths'],source_binding=spec['build'],counter_controls=controls,
    owner=outside_ref,owner_ready=outside['ready'],process=outside['terminal'],exit=outside['exit_code'],
    elapsed_outer_source_close_ns=outside['close_end_ns']-intent['before_ns'],held_files=112,
    confirmed_handle_closes=outside['handle_closes'],component=outside['inside'],driver=driver,
    driver_held_identity=driver_identity,driver_use=window,worktree=plan['worktree'],
    loaded_paths_at_T01_and_end=before_obs['paths'],extra_path_beyond_prior_17_plus_T01=str(next(iter(added))),
    T01_origins_same=True,all_module_paths_in_current_roster=True,additional_image_current_identity=held[next(iter(added))]['identity'],
    new_role_workload=dict(templates=14,variants=20,counts=raw['budget'],trace_categories=trace,
        exact_event_matches_with_V1136=sum(events.values()),verdict_matches_with_V1136=len(lines),
        trace_remaining=spec['limited']['trace']-cumulative,unchanged_driver_source=driver['sha256']),
    witness=raw['witness'],output_inventory=artifacts,changed_by_leaf=changed,retained=retained,charged=charged,
    R2_same_input_comparison=dict(previous_20_body_requests=previous_cost,new_body_plus_identity=now,
        saving_this_slice=saving,actual_W_PRE_IO_reduction=read_delta,added_output_read_cost=retained-first['retained_payload'],
        extra_enumeration_charges=name_cost,change_in_W_source_plus_enumerations=-(read_delta-name_cost),
        extra_win32_calls=raw['budget']['win32']-prior['budget']['win32'],explicit_io_change=-48),
    measured_selected=selected,measured_selected_sum=sum(selected.values()),older_R2=old_projection,
    existing_build_sensitivity=dict(added_W_after_seed_and_old_journal=active_W_extra,archive_read_delta=post_cost,
        W_T01_metadata=manifest['extension_images']['metadata_request_bytes'],net_increase=increment,
        conditional_selected_range=projected,conditional_gap=nominal_gap,driver_saving_discount_from_prior_projection=0),
    exclusions=['One ordinary W. V941 protected modules are still unchanged. The unapproved candidate is held as an additional workspace source.',
        'Only 17 source image paths plus the two T01 extensions were expected by the old W control comparison. Apphelp is in the outer 106; the extra image was already present before T01 in V1219. Earlier entry time or live backing still requires independent proof.',
        'The three image-name snapshots are additional work outside PRE_IO. Selected totals exclude fixture setup, caller-side readbacks and implicit I/O.',
        'The existing-build sensitivity retains historical holder and older source widths. No rebased source-size cost, H/L/ROOT integration, unpriced role overhead or formal approval is inferred.',
        'The application and trace protocol comparisons cover the observed input, not a worst-case resource limit.'],
    formal_native_starts=0,formal_native_remaining=1,formal_R56_starts=0,formal_dispatch_allowed=False,
    formal_28_54='NOT_RUN',actual_formal_overrun='UNKNOWN',ordinary_remaining=0,protected_writes=0)

target=HERE/'current_w.actual.json'
raw_bytes=encode(record)
if target.exists():assert target.read_bytes()==raw_bytes
else:create(target,raw_bytes)
print(json.dumps([ref(target,raw_bytes),ref(Path(__file__),Path(__file__).read_bytes()),record['existing_build_sensitivity']]))
