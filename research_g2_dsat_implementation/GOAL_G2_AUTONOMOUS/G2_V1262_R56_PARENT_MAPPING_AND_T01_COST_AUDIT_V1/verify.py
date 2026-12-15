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
ledger=checked(ROOT/"G2_V1256_PARTIAL_LEDGER_V1.json","1f51b79886d6758b9367716d48374fa0ab361346ad5803139b94b32df7130832")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1256'
assert prior['acceptance']['sha256']=='8a4f2d54cc91e874c1d7dce3d073e3e05ed715ca86a5c02682d4c1ffd346eed7'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError('assertions required')
staged=a['r56_V1221_to_V1223_image_profile_and_staged_set']['prepared_only']
bundle=doc(staged)
assert staged['sha256']=='7da02379d1e41eab7e2fbb614ebe94075f4ae7d501b63385d5dbde6b6dcb18d6'
assert not bundle['formal_loader_enabled'] and not bundle['protected_publication_done']
catalogue=doc(bundle['V942'])
lock=a['r56_V1229_to_V1232_grouped_comparison']['groups']
manifest=doc(lock)
assert lock['sha256']=='de5d96e673de42f3b984bea5abaf978f295c92d430814d0151da08005c28dda3' and manifest['staged']==staged
records=manifest['sources']
inputs={Path(r['path']):r for r in records}
assert len(inputs)==len({r['identity'] for r in records})==110
files={Path(x['path']).name:x for x in bundle['files']}
assert len(files)==22
for key,row in files.items():
    assert all(inputs[Path(row['path'])][k]==row[k] for k in ('bytes','sha256'))
abi=Path(files['g2_platform_abi.cp312-win_amd64.pyd']['path'])
shared={abi if 'g2_platform_abi.' in name else Path(name) for name in catalogue['proposed_shared_image_rows']}
extra=Path(catalogue['exact_apphelp_source']['path'])
assert len(shared)==17 and extra not in shared and inputs[extra]['links']==2 and extra.name.lower()=='apphelp.dll'
def select(paths):return [{k:inputs[path][k] for k in ('path','bytes','identity','sha256')} for path in sorted(paths)]
sets={'fixed_17':select(shared),'fixed_18':select(shared|{extra})}
t01=select({Path(o['path']) for o in catalogue['current_T01_originals']})
assert len(t01)==6 and all(inputs[Path(r['path'])]['links']==1 for r in t01)
python=Path(r'D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V2\python.exe')
assert inputs[python]['sha256']=='50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869'
project=ROOT.parent.parent/'auth-lifecycle'
assert project==Path(r'D:\毕业设计\auth-lifecycle') and project.is_dir()
owner=checked(ROOT/'G2_V1257_R56_STAGED_NESTED_PREFIX_AND_T01_V1'/'actual'/'outside.actual.json',
 'aa296b3e9e979e045e2b4e229865469c259d453f57c30c93adcef18139c8665d')
scope=doc(owner)
intent=doc(scope['intent']);cfg=doc(scope['ready'])
assert scope['state']=='NESTED_PREFIX_OBSERVATIONS_RECORDED' and intent['anchor']==ledger
assert scope['remaining']==scope['automatic_retries']==scope['formal_R56_starts']==scope['formal_native_starts']==scope['driver_invocations']==0
assert not scope['formal_dispatch_allowed'] and scope['formal_native_remaining']==1
assert intent['inputs']==lock and intent['build']==staged and intent['quota_per_prefix']==1
for k in ('owner','helper','scope','script'):read(intent[k])
assert cfg['intent']==scope['intent'] and cfg['loader']==files['direct_loader.py'] and cfg['script']==intent['script']
assert cfg['cwd']==str(project) and cfg['abi']==str(abi) and cfg['python']==str(python)
assert cfg['fixed_17']==sets['fixed_17'] and cfg['fixed_18']==sets['fixed_18'] and cfg['t01']==t01
assert cfg['formal_role_starts']==0 and cfg['mode']=='ordinary_component_only'
prior_proof=checked(ROOT/'G2_V1258_R56_NESTED_PREFIX_INDEPENDENT_WINDOW_V1'/'nested.actual.json','a4e5eacbb68af23860add3bf4b2729504cfb6535fa6d16dd14a3905966f2012c')
observed=doc(prior_proof)
assert observed['anchor']==ledger and observed['owner']==owner and observed['ordinary_remaining']==0
for item in observed['inventory']:read(item)
assert not observed['terminal_backing_confirmed_in_these_parents']
assert observed['initial_identity_matches']==68
kernel=Path(r'C:\Windows\System32\kernel.appcore.dll')
assert kernel==Path(observed['extra_terminal_only_name']) and kernel not in inputs
literal=Path(r'C:\Windows\SYSTEM32\kernel.appcore.dll')
assert literal==kernel
assert all([str(literal)]==observed['terminals'][key]['later_names'] for key in ('ROOT','H','L'))
source58=checked(ROOT/'G2_V1259_R56_LATE_PARENT_IMAGE_INPUT_V1'/'ordinary_input.json','1c74f3afafe1ccb0c8c9220ed2ce87761e45c81627f44c343b180c2febde78d6')
frozen=doc(source58)
assert frozen['anchor']==ledger and frozen['prior']==prior_proof and frozen['source_lock']==lock
assert not frozen['formal_binding'] and frozen['before']==sets['fixed_17']
assert frozen['second_name']==str(literal) and frozen['second_identity']==frozen['late']['identity']
assert frozen['late']['links']==2 and Path(frozen['late']['path'])==kernel
for k in ('scope','reader','control','previous_verifier'):read(frozen[k])
obs60=checked(ROOT/'G2_V1260_R56_PARENT_IMAGE_BOUNDARY_V1'/'actual'/'outside.actual.json','498d92ab5d9ba6efe4795393c566f4604b3f1375d1031c134362fb35ce77be32')
old60=doc(obs60)
assert old60['remaining']==0 and old60['state']=='PARENT_CREATION_BOUNDARIES_RECORDED'
assert doc(old60['intent'])['addendum']==source58 and doc(old60['intent'])['anchor']==ledger
terminal60=doc(old60['H'])
h60=doc(doc(terminal60['stdout'])['result'])
assert [len(x['paths']) for x in h60['samples']]==[17,17,17,17,18] and h60['expanded_at_end']['state']=='CONFIRMED_LOCAL_BACKING'
obs61=checked(ROOT/'G2_V1261_R56_SYNCHRONOUS_DRAIN_AND_THREAD_BOUNDARY_V1'/'actual'/'outside.actual.json','f1ed6adcb7087366233b0b39f4e02a90b11127ccd327461bd339876eba5bb3e5')
assert doc(obs61)['state']=='SYNCHRONOUS_AND_THREAD_BOUNDARIES_RECORDED' and doc(doc(obs61)['intent'])['compare_to']==obs60

import ast
def confirmed(obj,rows):
    expected={Path(x['path']):x['identity'] for x in rows}
    count=len(rows)
    assert obj['state']=='CONFIRMED_LOCAL_BACKING' and obj['counters']==dict(acquisitions=count,releases=count,live=0)
    p=obj['proof']
    assert p['all_leases_closed'] and p['local_mapped_source_handle_peak']==2
    assert len(p['matched'])==p['acquired_leases']==len(expected)==count and p['explicit_full_body_read_requests']==0
    assert {Path(x['path']):x['identity'] for x in p['matched']}==expected
    assert all(x['lease_closed'] and x['status']==0 for x in p['matched'])
    assert p['named_native_calls']==2+12*count and p['named_native_metadata_requests']==4100+2200*count
    return dict(count=count,calls=p['named_native_calls'],metadata=p['named_native_metadata_requests'])
def verify(ref0,nested):
    q=doc(ref0)
    receipt=doc(q['intent'])
    ready=doc(q['ready'])
    assert q['remaining']==q['formal_native_starts']==q['formal_R56_starts']==q['driver_invocations']==q['automatic_retries']==0
    assert receipt['anchor']==ledger and receipt['inputs']==lock and receipt['build']==staged and receipt['addendum']==source58
    assert ready['intent']==q['intent'] and ready['end']==receipt['end'] and ready['script']==receipt['script']
    assert ready['before']==frozen['before'] and ready['later']==frozen['later'] and ready['formal_role_starts']==0
    assert ready['abi']==str(abi) and ready['cwd']==str(project) and ready['loader']==files['direct_loader.py']
    for k in ('scope','owner','script','helper'):read(receipt[k])
    rows=ready['records']
    expected=[*records,receipt['script'],receipt['owner'],receipt['scope'],receipt['helper'],staged,lock,frozen['late'],frozen['reader'],source58]
    assert len(rows)==len({r['identity'] for r in rows})==q['all_held_at_last_recheck']==q['original_close_returns']==119
    for row,claim in zip(rows,expected,strict=True):
        assert all(row[k]==claim[k] for k in ('path','bytes','sha256','identity','links') if k in claim)
        assert row['body_and_EOF_requested']==row['bytes']+1
    directory=Path(ref0['path']).parent
    h=doc(q['H']);born=doc(h['birth']);start=born['stamp'];last=h['terminal']
    assert h['exit']==0 and h['original_closed'] and h['stdout_read_to_end'] and h['stderr_read_to_end'] and not h['late']
    assert born['owner']==receipt['fixture_pid'] and born['ready']==q['ready'] and read(h['stderr'])==b''
    msg=doc(h['stdout']);host=doc(msg['result']);inside=doc(host['issued'])
    assert host['parent']==inside['parent']==receipt['fixture_pid']
    assert inside['ready']==q['ready'] and msg['role']=='H' and host['state']==msg['state']=='RECORDED_PREFIX_ONLY'
    assert host['pid']==msg['pid']==inside['pid']==start['pid']==last['pid']
    assert start['created']==last['created'] and start['exited']=='0' and int(last['exited'])>int(last['created'])
    assert host['formal_R56_starts']==host['formal_native_starts']==host['role_mains']==host['automatic_retries']==0
    assert host['loader_charge']==observed['terminals']['H']['loader']
    assert receipt['begin']<ready['held_at']<=inside['begin']<=host['end']<=h['observed']<=q['terminal_recheck_at']<=q['after_close']<receipt['end']
    assert ready['held_at']<=born['observed']<h['observed']
    first=doc(host['birth'])
    child=host['child']
    a0=first['original'];b0=child['terminal']
    assert first['parent']==host['pid'] and a0['pid']==b0['pid']!=host['pid'] and a0['created']==b0['created']
    assert int(start['created'])<=int(a0['created'])<int(b0['exited'])<=int(last['exited']) and int(a0['exited'])==0
    assert child['exit']==0 and child['closed'] and child['streams_ended'] and not child['late']
    assert read(child['stdout'])==b'OK' and read(child['stderr'])==b''
    inventory=[ref0,q['intent'],q['ready'],q['H'],h['birth'],h['stdout'],h['stderr'],host['issued'],msg['result'],host['birth'],child['stdout'],child['stderr']]
    assert len(inventory)==12 and {Path(f['path']) for f in inventory}==set(directory.iterdir())
    phases=['runtime_ready','entry_backing_checked','before_child','after_create']
    phases+=['after_creation_stamp','after_stdin_close','after_synchronous_wait','after_synchronous_eof','after_original_close',
       'after_two_raw_archives','after_synchronous_backing_check','thread_constructed','single_thread_active','after_thread_join'] if nested else ['after_termination']
    samples=host['samples']
    assert [s['step'] for s in samples]==phases
    ticks=inside['begin']
    first_seen=None;series=[]
    for ix,sample in enumerate(samples):
        assert ticks<=sample['begin']<=sample['end']<host['end']
        ticks=sample['end']
        actual={Path(s) for s in sample['paths']}
        assert len(actual)==len(sample['paths']) and shared<=actual
        assert actual-shared==({kernel} if ix>=(12 if nested else 4) else set())
        if first_seen is None and kernel in actual:first_seen=sample['step']
        series.append(dict(step=sample['step'],count=len(actual),elapsed_ns=sample['end']-sample['begin']))
    assert samples[3]['end']<=first['observed']<=samples[4]['begin']
    startproof=confirmed(host['entry'],frozen['before'])
    if nested:
        assert host['thread_joined'] and host['observed_thread']>0
        assert confirmed(host['synchronous_at_end'],frozen['before'])==startproof
    assert host['prior_at_end']==dict(state='REFUSED',issue='R56_SERIAL_LIVE_SET_CHANGED',counters=dict(acquisitions=0,releases=0,live=0))
    endproof=confirmed(host['expanded_at_end'],frozen['later'])
    return dict(source=ref0,inventory=inventory,holder=receipt['fixture_pid'],h=last,child=b0,initial=startproof,expanded=endproof,
        rejection=host['prior_at_end'],series=series,first_seen=first_seen,child_sha=host['child_code_sha256'],
        original_close_returns=q['original_close_returns'],late_id=frozen['late']['identity'],final_scope='physical backing checked at final sample only')
pair={'communicate':verify(obs60,False),'synchronous_then_thread':verify(obs61,True)}
assert pair['communicate']['child_sha']==pair['synchronous_then_thread']['child_sha']
assert len({(p[key]['pid'],p[key]['created']) for p in pair.values() for key in ('h','child')})==4
old=doc(bundle['V1220'])
history=doc(old['owner'])
component=doc(history['intent'])['source']
prior_case=doc(history['inside'])
assert read(component).decode('utf8').count('local_image_names(native,target)')==4
assert 'win32=512,handles=16' in read(component).decode('utf8')
assert 'self.budget.take("win32", 1)' in read(files['r56_native_direct.py']).decode('utf8')
startup=read(files['shared_runtime_startup.py']).decode()
assert '"native_calls": 3 + 12 * count' in startup and '"native_metadata_read_bytes": 6148 + 2200 * count' in startup
old_amount=old['new_role_workload']['counts']['win32']
diagnostic={k:prior_case[k]['API_calls'] for k in ('before_T01_image_names','T01_image_names','terminal_image_names')}
assert all(diagnostic[k]==len(prior_case[k]['paths'])+2 for k in diagnostic)
assert sum(diagnostic.values())==64 and old_amount==prior_case['budget']['win32']==360
# Subtract all three purely diagnostic name enumerations. Keep both T01 checks and prior original holds.
net=old_amount-sum(diagnostic.values())
count=observed['T01']['extensions']['enumerated_modules']
assert count==19
call_projection=dict(reference_only=512,measured_V1219=old_amount,removed_name_only_calls=diagnostic,
    other_measured_calls=net,post_T01_mapping_count=19,
    if_full_terminal_serial_check_in_same_meter=net+2+12*count,
    if_full_terminal_serial_reservation_in_same_meter=net+3+12*count,
    terminal_metadata_bytes_only=4100+2200*count,terminal_metadata_with_extra_name=6148+2200*count)
assert call_projection['if_full_terminal_serial_check_in_same_meter']==526
original_byte_cost=frozen['intake']['body_and_EOF_requested']
assert original_byte_cost==132577
extensions_together=observed['T01_extension_metadata']
assert extensions_together==43204
census_projection={'separate_hypothetical_late_image_body_and_EOF':original_byte_cost,
   'three_parent_18_image_final_checks_if_same_profile':3*(4100+2200*18),
   'one_worker_19_image_final_check_if_same_profile':4100+2200*19}
census_projection['total_extra_sites']=sum(census_projection.values())
anchors=a['r56_V1229_to_V1232_grouped_comparison']['readback']
prior_scenarios=doc(anchors)['scenarios']['unchanged_17_assumption']['models']
gaps={k:[x+census_projection['total_extra_sites'] for x in v['signed_gap']] for k,v in prior_scenarios.items()}
assert all(min(v)>0 for v in gaps.values())
summary=dict(schema='g2-v1262-different-parent-image-phases/1',anchor=ledger,
    state='OBSERVED_17_UNTIL_THREAD_START_18_WHILE_LIVE_AND_AFTER_JOIN',prior=prior_proof,extra_input=source58,
    comparisons=pair,earlier_component=component,earlier_measurement=bundle['V1220'],
    component_calls_conditional=call_projection,additional_bytes_if_checking_all_at_end=census_projection,prior_request_model=anchors,
    conditional_gaps_if_added=gaps,approved_image_changes=0,formal_R56_starts=0,protected_writes=0,ordinary_remaining=0,
    limitations=['Two different original parents are compared. The two new terminal physical matches do not retroactively qualify the previous three parent mappings.',
      'The first observed extra name between thread construction and its activity is specific to this test. A similar name elsewhere, causality, pre-start residency and continuous absence between samples remain unproved.',
      'The ordinary prefix, fixed two-byte child and transport do not reproduce actual full-role creation or a formal 20-variant run. No alternative list was made eligible for automatic acceptance.',
      'The cost case is hypothetical and uses a single 512-call component counter, not an approved ceiling. Existing temporal scopes and the terminal verifier do not share this counter today. Adding a second full census is not assumed necessary.',
      'The byte comparison adds one explicitly held source and selected terminal metadata only. Original measured T01 and check charges were not discounted. Other origins, leases and authority transfers are unpriced.'],
    formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,formal_approved_resources=a['formal_approved_resources'],
    formal_28_54='NOT_RUN',automatic_retries=0,actual_formal_overrun='UNKNOWN')
target=HERE/'boundary.actual.json'
data=encode(summary)
if target.exists():assert target.read_bytes()==data
else:create(target,data)
print(json.dumps([ref(target,data),ref(Path(__file__),Path(__file__).read_bytes()),call_projection,census_projection,gaps]))
