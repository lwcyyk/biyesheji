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
ledger=checked(ROOT/"G2_V1370_PARTIAL_LEDGER_V1.json","2dad73affe8c5fa83fc46018ba8806b03422e00580ab462f71407bafa1032e25")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1370'
assert prior['acceptance']['sha256']=='8793ea7bfb4e70d4536b245025ae4105904ec542a1ef0cc1d5fbd0e56decc802'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast,types
def make(p):return ref(p,p.read_bytes())
source=checked(ROOT/'G2_V1372_R56_CURRENT_FOUR_ORIGINALS_AUDIT_V1'/'independent.json','91a9a4489e7a301a2a5ac8c34a41b208d4eaaed1b23051fe119f0f661854b478')
measured=doc(source)
assert measured['anchor']==ledger and measured['ordinary_remaining']==0 and measured['formal_credit']==0
spec=doc(measured['inputs'])
previous=doc(measured['source'])
assert spec['execution_authorized'] is False and previous['state']=='FOUR_CURRENT_SOURCE_READERS_TERMINAL'
stage=ROOT/'G2_V1373_R56_SINGLE_VERIFIED_ARCHIVE_READBACK_V1'
scope=checked(stage/'SCOPE.md','3cae5bd993961147e09072198bdab15ef4df3600ae4dc61fa959e644d69e0a21')
candidate=checked(stage/'archive_window.py','f3d61cd3933e5fc8ebeaf39458d1383582ff17a6c901f67d8bfb0e4c18efd789')
assert spec['helper']['sha256']=='a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c'
assert spec['measurement_tools']['sha256']=='e0feed5c58d7abce2d7689d5e2c5c604282f83e2dd8b17eb4ee2e2bf750f4beb'
def module(rec,name):
    lib=types.ModuleType(name)
    lib.__file__=rec['path']
    exec(compile(read(rec),lib.__file__,'exec',dont_inherit=True),lib.__dict__)
    return lib
parts={k:q['stream'] for k,q in measured['streams'].items()}
assert set(parts)=={'A','B'} and parts['A']['bytes']==429436 and parts['B']['bytes']==45213
assert sum(x['bytes'] for x in parts.values())==474649
commands=read(candidate)
tree=ast.parse(commands)
assert not any(isinstance(t,ast.Call) and ast.unparse(t.func).endswith(('read_bytes','.open_code')) for t in ast.walk(tree))

location=ROOT/'G2_V1374_R56_ARCHIVE_DRIVER_IMPORT_CORRECTION_V1'
entry_ref=checked(location/'entry_failure.json','037e365f5898d7d586af22d63947612665367ace33c9542867cff5f9817dbd28')
priorentry=doc(entry_ref)
folder=location/'actual'
report=checked(folder/'outside.actual.json','15de04981f7cb07c6818bf88a3f55670ec03474f489796352cb911c7d614ba2b')
outcome=doc(report)
intent=doc(outcome['intent'])

from collections import Counter
import os
assert not (stage/'actual').exists()
assert priorentry['state']=='PRIOR_COMMAND_FAILED_BEFORE_SUITE_CREATION' and priorentry['original_directory_absent']
assert priorentry['archived_case_starts']==0 and priorentry['prior_exit']==1
assert b'NameError' in read(priorentry['issue'])
assert read(priorentry['previous']).replace(b'import time,traceback',b'import time,traceback,sys')==read(priorentry['target'])
assert intent['caller']==priorentry['target'] and intent['source']==source and intent['component']==candidate
assert outcome['state']=='ORIGINAL_READBACK_AND_FIRST_ERRORS_CAPTURED' and outcome['input_released']==2
assert outcome['anchor']==intent['anchor']==ledger and not any(outcome[k]for k in ('formal_dispatch_allowed','ordinary_remaining',
    'automatic_retries','protected_writes','formal_credit','role_starts','formal_R56_starts','formal_native_starts'))
assert outcome['end']<intent['deadline'] and intent['begin']<outcome['end'] and intent['quota_per_case']==1
assert len(outcome['cases'])==len(intent['expected'])==8 and set(outcome['cases'])==set(intent['expected'])
assert outcome['input_read_requested']==sum(x['bytes']+2 for x in parts.values())
buf={k:read(x) for k,x in parts.items()}
ordered=intent['begin']
tests={};seen=set();sums=Counter();probes=[]
for k,v in outcome['cases'].items():
    obs=doc(v)
    assert obs['name']==k and obs['issue']==intent['expected'][k] and obs['repeat_refused']
    assert ordered<=obs['begin']<=obs['pre_release_at']<=obs['at']<outcome['end']
    ordered=obs['at']
    assert obs['acquired']==obs['closed']
    successful=k=='normal'
    assert set(obs['records'])==(set('AB')if successful else {'B'})
    assert obs['post_refusal']==('ORIGINALS_CHECKED_RELEASE_PENDING'if successful else 'UNKNOWN_NO_RETRY')
    assert len(obs['history'])==int(not successful)
    if successful:assert len(obs['offered'])==obs['held_end']==obs['closed']==2
    else:assert not obs['offered']
    for group,r in obs['records'].items():
        path=folder/k/(group+'.deflate')
        data=path.read_bytes()
        size=len(buf[group])
        assert path==Path(r['path']) and path.stat().st_nlink==1
        assert r['write_requested']==size and r['write_returned']==len(data)
        expected=buf[group]
        if k=='content':expected=bytes([expected[0]^1])+expected[1:]
        if k=='short_write':expected=expected[:-1]
        assert data==expected
        first=r['facts']['initial']
        assert len(first['identity'])==48 and first['bytes']==0 and first['identity']not in seen
        seen.add(first['identity'])
        assert first['identity']!=parts[group]['identity']
        facts=r['facts']
        assert not any(i['links']!=1 for i in facts.values()) and r['metadata_bytes']==24*len(facts)
        assert all(t['identity']==first['identity'] for key,t in facts.items() if k!='handoff' or key!='read_start')
        assert sum(n['width']for n in r['reads'])==r['read_requested']
        assert sum(n['returned']for n in r['reads'])==r['read_returned']
        assert r['read_requested']<=size+1
        assert r['close_issued'] and r['closed']==(k!='close')
        if successful:
            assert set(facts)=={'initial','written','bridge','read_start','read_end','retained_end'}
            assert facts['read_start']==facts['read_end']==facts['retained_end']
            assert r['bytes_checked']==size and r['state']=='DATA_CHECKED_ORIGINAL_HELD'
            assert r['sync'] and r['bridge_closed'] and r['has_eof'] and obs['offered'][group]['sha256']==parts[group]['sha256']==digest(data)
            assert r['reads'][-1]==dict(width=1,returned=0,eof=True)
            assert [n['width']for n in r['reads'][:-1]]==[min(65536,size-at)for at in range(0,size,65536)]
            assert all(n['width']==n['returned'] and not n['eof'] for n in r['reads'][:-1])
            assert r['read_requested']==size+1 and r['read_returned']==size
            probes.append(dict(group=group,source=parts[group],verified=obs['offered'][group],writes=r['write_requested'],
                bytes_read=r['read_returned'],requested=r['read_requested'],calls=len(r['reads']),id_request_bytes=r['metadata_bytes']))
        else:
            assert r['state']=='UNKNOWN_NO_RETRY' and not r['has_eof']
            if k=='handoff':assert facts['read_start']['identity']!=first['identity'] and not r['reads']
            if k=='content':assert r['bytes_checked']==0 and data!=buf[group]
            if k=='close':assert r['sync'] and r['bridge_closed'] and not r['acquired']
            if k=='short_read':assert r['reads'][0]['returned']==size-1
            if k=='tail':assert r['reads'][-1]['returned']==1
            tests[k]=dict(issue=obs['issue'],stage=r['stage'],injected=obs['history'][0],return_bytes=r['write_returned'],
                requests=r['read_requested'],holders_closed=obs['closed'],acquired=r['acquired'],writer_close_confirmed=r['closed'],
                repeat_refused=True)
        sums.update(read=r['read_requested'],write=r['write_requested'])
assert dict(sums)==outcome['core_requests'] and sums['read']<4194304 and sums['write']<2097152
assert len(seen)==9 and len(tests)==7 and len(probes)==2
old=measured['conditional']
recheck=sum(t['requested']for t in probes)
separate=old['single_archive_readback']+old['measured_or_priced_support']['separate_full_readback_of_two_saved_streams']
assert separate==949300 and recheck==474651
removed=separate-recheck
# Price the additional creator, bridge and terminal checks even if the last observation could be shared.
ident=sum(t['id_request_bytes'] for t in probes)-2*48
# Two possible whole component reads, with one EOF probe each and six FileIdInfo charges for the additional original.
component=2*(candidate['bytes']+1)+6*24
priced=old['all_listed_terms']-removed+ident+component
adjust=dict(prior_selected=old['all_listed_terms'],previous_two_passes=separate,one_verified_pass=recheck,removed=removed,
    extra_identity=ident,component=component,selected_total=priced,selected_margin=33554432-priced,
    all_additional_paths_if_fallback=a['r56_V1355_V1356_offline_codec_and_root']['partial_read']['extra_if_all_fallback'])
adjust['after_fallback']=adjust['selected_margin']-adjust['all_additional_paths_if_fallback']
print(adjust)

priorcalls=a['r56_V1355_V1356_offline_codec_and_root']['partial_calls']
prior_reader=a['r56_V1336_V1339_single_metadata_and_current_profile']['actual']
inputs=doc(prior_reader)
paths=doc(inputs['spec'])['reads']
old_reports=doc(doc(inputs['terminal'])['stdout'])['cases']
grps=doc(measured['inputs'])['group_inputs']
all_items={t['path']:t for vals in grps.values()for t in vals}
assert len(all_items)==79
studied=doc(a['r56_V1310_to_V1312_ordinary_nested_job_and_same_W']['actual'])
by_role={}
for role in ('H','L','W'):
    reader,=[v for v in old_reports if v['edition']=='new' and v['role']==role]
    keys=set()
    reduction=0
    for item,statement in zip(reader['items'][:len(paths[role])],paths[role],strict=True):
        assert item['path']==statement['input']['path']
        if item['path'] not in all_items:continue
        assert item['phase']in ('nonshared','fixed') and item['path']not in keys
        keys.add(item['path'])
        assert item['requested']==all_items[item['path']]['bytes']+1
        assert item['queries']==len(Path(item['path']).parts)+5
        reduction+=len(Path(statement['projection']).parts)+5
    assert keys==set(all_items)
    held=measured['sites'][role]
    native=doc(studied['reports'][role+'.actual.json'])['used']['win32']
    before=priorcalls['roles'][role]
    by_role[role]=dict(earlier=before,removed=reduction,measured_data_calls=held['calls'],current_partial=before-reduction+held['calls'],
        native_component=native,extra_identity_queries=held['identity_calls'],native_after_id=native+held['identity_calls'])
joined=sum(t['current_partial']for t in by_role.values())
native_cap=doc(a['r56_V1310_to_V1312_ordinary_nested_job_and_same_W']['inputs'])['limits']['win32']
assert native_cap==1024 and by_role['W']['native_after_id']==1128
projection=dict(calls=by_role,total=joined,remaining_if_reference=10000-joined,ordinary_prior_native=native_cap,
     W_gap=by_role['W']['native_after_id']-native_cap,
     excluded='Additional opens and closes, telemetry, deadlines, loader, control, first errors, outer and ROOT are not fully counted. Only the 324 attribute calls are added to the previous Win32 sensitivity. No dedicated payment in previous basic Python path reads.')
print(projection)

inventory=[make(p) for p in sorted(folder.rglob('*')) if p.is_file()]
assert len(inventory)==19
record=dict(schema='g2-v1375-original-cross-read/1',state='ORDINARY_PIN_ONCE_VERIFIED_W_BUDGET_UNRESOLVED',anchor=ledger,
    verifier=make(Path(__file__)),scope=scope,component=candidate,source=source,exit_before_creation=entry_ref,actual=report,
    inventory=inventory,probes=probes,first_faults=tests,output_ids=len(seen),total=outcome['core_requests'],
    source_replay_fixture_only=outcome['input_read_requested'],released=outcome['input_released'],new_owner_model=adjust,
    calls=projection,ordinary_remaining=0,role_starts=0,automatic_retries=0,protected_writes=0,
    formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,formal_R56_starts=0,formal_credit=0,
    limits=['V1374 imported sys to pass the command parser. The earlier V1373 command stopped before creation. Its diagnostic remains in the archive.',
    'Nine new ordinary files. The seven negative paths use test-only I/O adapters. A short write or read was made with a shorter real request than the request seen by the candidate. No kernel failure is inferred.',
    'Separate stages. The new one-pass component is not the creator of the historical V1371 streams. No saving was posted to a formal run.',
    'Prior V1356 111-input and V1371 controls are conditional comparison inputs. This excludes further loading, the artifact and first-failure envelope, an authenticated original holder and formal custody.',
    '1024 is the previous ordinary test limit, not a current approval. Only comparable selected call sites were combined.'],
    actual_formal_overrun='UNKNOWN')
dest=HERE/'independent.json'
create(dest,encode(record))
print(make(dest))
