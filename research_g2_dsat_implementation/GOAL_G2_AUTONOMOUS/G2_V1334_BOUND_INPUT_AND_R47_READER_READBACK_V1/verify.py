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

import sys,types
if not __debug__:raise RuntimeError('assertions required')
cross=a['V1325_V1326_combined_handoff_and_preread_check']
presentation=doc(cross['checked'])
controls=doc(cross['existing_control'])
assert presentation['packages_in_order']==cross['ordered']==controls['current_packages']
assert cross['verifier']['sha256']=='365009083b5d056ed0b0882cda1bd8377bc42212b22546ed1b9cea038997b74f'
checker=types.ModuleType('_verified_publication_data_only')
checker.__file__=cross['verifier']['path']
exec(compile(read(cross['verifier']),checker.__file__,'exec',dont_inherit=True),checker.__dict__)
assert checker.current==cross['ordered']
order=['V1324','V1274']
assert list(checker.current)==order
assert presentation['source_bytes']==374327
def save(path,x):
    data=x if isinstance(x,bytes) else encode(x)
    create(path,data)
    return ref(path,data)

release=checked(ROOT/'G2_V1331_TWO_PUBLISHER_CURRENT_IDENTITY_JOIN_V1'/'independent.json','60d276a7d7cf8dc42a0056ae35db5dd04ba6d7ff23ddc30520a7bb69cdc130a9')
joined=doc(release)
assert joined['anchor']==ledger
binding=checked(ROOT/'G2_V1332_CURRENT_PROTECTED_INPUT_REBIND_V1'/'current_inputs.json','b564b13eb509685602cdf6e7c8b8ff7c2e4564ae87ea1268dd5a2c653066eedc')
bound=doc(binding)
assert bound['anchor']==ledger and bound['state']=='SOURCE_WINDOW_REBOUND_BOTH_DRAFTS_CLOSED'
assert doc(bound['intent'])['release']==release and bound['held_count']==bound['released']==327
assert bound['native_unsigned_refusal']=='LATE_PLAN_EXISTING_DISPATCH_SCOPE'
scope=checked(ROOT/'G2_V1333_R47_INSTALLED_R1266_READER_WINDOW_V1'/'SCOPE.md','ef882f41ed8453b9e413cd873e1dfab5cfde74ced9ae66642eab66e2221ec7de')
reader_template=a['r47_V1162_V1163_current_origin_policy_and_selected_reads']['read_probe']
assert reader_template['sha256']=='99942f826b0ec09d4805ac6ef9041c9d3e54a09160e7ec5b745a25eae8cd27d2'
prior_reader=read(reader_template).decode()
policy=doc(bound['r47_policy'])
runtime=doc(bound['r47_runtime'])
driver_lock=doc(bound['driver_lock'])
assert policy['runtime_origin_lock']==bound['r47_runtime'] and policy['driver_execution_lock']==bound['driver_lock']
assert not any(v['approved'] or v['execution_authorized'] for v in (policy,runtime,driver_lock))
assert all(x['approval_status']=='PENDING' and x['approved_maximum'] is None for x in policy['resources'])
assert len(runtime['files'])==154 and len(driver_lock['input_pins'])==8
supervisor=joined['objects']['R47Supervisor']
driver=joined['objects']['R47Driver']
assert policy['supervisor_sha256']==supervisor['sha256'] and policy['driver_path']==driver['path']
assert runtime['published_supervisor_checked_sha256']==supervisor['sha256'] and runtime['published_driver_checked_sha256']==driver['sha256']
image=Path(policy['python_path'])
assert image==Path(r'D:\G2-CC02-FormalHostCode-V1\G2_R47_PY312_SOURCE_ONLY_V1\python.exe')
assert digest(image.read_bytes())==policy['python_sha256']
old_model=a['r47_V1269_V1270_input_window_and_pending_controls']['provisional']
projected=doc(old_model)['provisional_controls']

import ast
script=checked(ROOT/'G2_V1333_R47_INSTALLED_R1266_READER_WINDOW_V1'/'reader.py','a7fe8f5f53dfd942fdb9e901c218cc254a45441c302335a6a6c09f20e09ceb87')
original_reader=read(supervisor)
assert original_reader.splitlines()[88].startswith(b'class SECURITY_ATTRIBUTES')
compile(read(script),script['path'],'exec',dont_inherit=True)
host_controls=doc(a['r56_V1310_to_V1312_ordinary_nested_job_and_same_W']['inputs'])
helper=host_controls['helper'];basis=host_controls['owner']
assert helper['sha256']=='a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c'
assert basis['sha256']=='e0feed5c58d7abce2d7689d5e2c5c604282f83e2dd8b17eb4ee2e2bf750f4beb'
def roster():
    items={Path(r['path']):r for r in runtime['files']}
    assert len(items)==154
    for name,h in driver_lock['input_pins'].items():
        p=Path(name)
        if p in items:assert items[p]['sha256']==h
        else:items[p]=dict(path=name,sha256=h,bytes=p.stat().st_size,links=1)
    for x in [bound['r47_policy'],bound['r47_runtime'],bound['driver_lock'],script,reader_template]:
        p=Path(x['path'])
        assert p not in items
        items[p]=x
    return items

folder=ROOT/'G2_V1333_R47_INSTALLED_R1266_READER_WINDOW_V1'/'actual'
receipt=checked(folder/'outside.actual.json','138f7d640719c1d4a5744db97a85f5832131e0d4a18149f677843c093f7ada5d')
batch=doc(receipt)
intent=doc(batch['intent'])
birth=doc(batch['birth'])
terminal=doc(batch['terminal'])
output=doc(terminal['stdout'])
pinned=doc(batch['sources'])
source_records=output['sources']

from collections import Counter
region=doc(bound['route'])
base=doc(bound['base'])
all_rows=doc(bound['verified'])
assert doc(bound['intent'])['release']==release
assert region['anchor']==bound['anchor']==batch['anchor']==ledger
assert region['unapproved_base']==bound['base'] and region['new_publication']==release
assert bound['native_unsigned_refusal']==region['first_unsigned_plan_refusal']=='LATE_PLAN_EXISTING_DISPATCH_SCOPE'
assert bound['all_held_ns']<=bound['checked_through_ns']<=bound['closed_ns']<doc(bound['intent'])['deadline']
assert len(all_rows)==bound['released']==bound['held_count']==327
assert not base['dispatch_enabled'] and base['formal_approved_resources']==a['formal_approved_resources']
assert region['previous_route']==a['native_V1150_current_console_draft_and_ordinary_source_window']['source_route']
assert len(region['selected_components'])==34 and len(region['current_eight_role_records'])==8
assert len(base['runtime_sources'])==167 and base['driver']==joined['objects']['PositiveDriver']
def index(rows):return {x['identity']:x for x in rows}
items=index(all_rows)
assert len(items)==327 and len({Path(x['path']) for x in all_rows})==327
for subset,label in ((list(region['selected_components'].values()),'native_components'),(base['runtime_sources'],'native_runtime'),(runtime['files'],'R47')):
    verify={key:x for key,x in items.items() if label in x['groups']}
    assert len(verify)==len(subset)
    for item in subset:
        row=verify.pop(item['identity'])
        assert all(item[k]==row[k] for k in ('bytes','sha256','path'))
    assert not verify
for k,item in joined['objects'].items():
    actual=items[item['identity']]
    assert actual['links']==1 and item['descriptor_protected'] and item['eof']
    if k.startswith('R47'):
        assert item['identity'] in index(runtime['files'])
    else:
        assert region['selected_components'][k]==region['current_eight_role_records'][k]==item
for k in ('runtime_sources','observer_source_records','protected_role_objects'):
    q=index(base[k])[joined['objects']['Observer']['identity']]
    assert q['sha256']==joined['objects']['Observer']['sha256']
intake=bound['merged_inputs']
assert sum(x['reads'] for x in all_rows)==intake['body_and_eof_calls']==1561
assert sum(x['body_and_EOF_requested'] for x in all_rows)==intake['distinct_body_and_eof_requests']==65792086
assert sum((len(x['groups'])-1)*(x['bytes']+1) for x in all_rows)==intake['repeated_body_reference']==26510763
assert sum(len(x['groups']) for x in all_rows)==355
assert bound['ordinary_remaining']==batch['ordinary_remaining']==bound['automatic_retries']==batch['automatic_retries']==0
assert batch['intent']==birth['intent'] and terminal['birth']==batch['birth'] and intent['drafts']==binding
assert intent['source']['sha256']=='be5c96f5d4df3f44e9f7363a7e241d064763453782f852e00d5c4b346aeff52b' and intent['component']==script and intent['release']==release
read(intent['source'])
assert batch['state']=='UNAPPROVED_POLICY_REFUSED_SELECTED_R1266_SOURCES_MEASURED'
assert output['child']==terminal['identity']['pid'] and output['holder']==intent['holder'] and output['policy']==bound['r47_policy']
assert all(terminal['identity'][k]==birth['identity'][k] for k in ('pid','created'))
assert birth['identity']['exited']=='0' and int(terminal['identity']['exited'])>int(terminal['identity']['created'])
assert terminal['exit']==0 and terminal['original_closed'] and terminal['streams_ended'] and not terminal['late'] and read(terminal['stderr'])==b''
assert intent['start']<=birth['at']<output['end']<=terminal['at']<=batch['last_observed']<=batch['closed']<intent['end']
inventory=[receipt,batch['sources'],batch['intent'],batch['birth'],batch['terminal'],terminal['stdout'],terminal['stderr']]
assert {Path(r['path']) for r in inventory}==set(folder.iterdir())
assert batch['held']==batch['released']==len(pinned)==len(index(pinned))==164
assert len(source_records)==171 and len(runtime['files'])==154
assert output['refusal']=='RESOURCE_LIMIT_NOT_APPROVED' and not output['approved'] and len(output['first_read'])==1
assert output['first_read'][0]==source_records[0]
assert output['test_ids']==driver_lock['test_IDs']==policy['test_ids'] and len(set(output['test_ids']))==28
assert output['unsigned_gate']['files_opened']==1 and output['unsigned_gate']['read_requested']==source_records[0]['read_requested']
assert not Path(policy['output_root']).exists() and not Path(driver_lock['output_root']).parent.exists()
pins={Path(x['path']):x for x in pinned}
assert set(pins)==set(roster())
for p,expected in roster().items():
    record=pins[p]
    assert all(record[k]==expected[k] for k in ('sha256','bytes'))
    assert record['links']==expected.get('links',1)
    if 'identity' in expected:
        assert expected['identity']==record['identity']
        assert items[record['identity']]['path']==record['path']
    with p.open('rb',buffering=0) as f:
        s=os.fstat(f.fileno())
        assert (s.st_nlink,s.st_size,s.st_mtime_ns)==(record['links'],record['bytes'],record['mtime'])
        assert f'{s.st_dev:016x}'+s.st_ino.to_bytes(16,'little').hex()==record['identity']
        assert digest(f.read(s.st_size+1))==record['sha256'] and f.read(1)==b''
        assert os.fstat(f.fileno()).st_mtime_ns==s.st_mtime_ns
manifest,=[Path(k) for k in driver_lock['input_pins'] if Path(k).name.endswith('R42_28_TEST_MANIFEST.json')]
ordered=[Path(bound[k]['path']) for k in ('r47_policy','r47_runtime')]+[Path(obj['path']) for obj in runtime['files']]
ordered+=[Path(policy['runner_path']),Path(driver['path']),image,image,Path(supervisor['path']),manifest,
          Path(bound['driver_lock']['path']),*map(Path,driver_lock['input_pins'])]
assert len(ordered)==171
totals=output['snapshot']['totals']
call_sites=output['snapshot']['callsites']
for field,value in totals.items():
    assert sum(x[field] for x in call_sites.values())==value
assert all(totals[k]==0 for k in ('write_requested','write_accepted','failures','refusals','unknown_read_returns','unknown_write_returns','result_unconfirmed'))
assert all(totals[k]==value for k,value in batch['measured'].items()) and output['measured']==batch['measured']
assert totals['attempts']==totals['successes']==4742
assert totals['files_opened']==171 and totals['metadata_attempts']==3363
expected_total=Counter()
system_count=0
projected_fixed=Counter()
for j,(p,row) in enumerate(zip(ordered,source_records,strict=True),1):
    assert row['path_sha256']==digest(str(p).encode()) and row['read_id']==j and row['close_status']=='RETURNED_SUCCESS'
    ref0=pins[p]
    n=ref0['bytes']
    admin=ref0['links']==2
    extra=0
    if j==160:
        assert p==image and row['kind']=='pe' and row['state']=='PE_HEADER_VERIFIED_NOT_FULL_HASH'
        assert row['read_calls']==2 and row['read_returned']==row['read_requested']==70 and not row['hash_complete'] and not row['eof']
        attempts=5
    else:
        assert row['kind']==('runtime' if 3<=j<=156 else 'control')
        assert row['state']=='VERIFIED' and row['hash_complete'] and row['eof'] and row['metadata_matched']
        assert row['read_returned']==row['file_size_before']==row['hashed_bytes']==n and row['sha256']==ref0['sha256']
        assert row['read_requested']==n+1+int(n%65536!=0)
        assert row['read_calls']==(n+65535)//65536+1
        if admin:
            assert row['file_identity']==ref0['identity']
            system_count+=1
            extra=96
        else:assert row['file_identity']=='PATH_CHECKS_ONLY_NATIVE_FILE_ID_UNKNOWN'
        attempts=3*len(p.parts)+6+row['read_calls']+4*int(admin)
    piece=dict(attempts=attempts,files_opened=1,read_requested=row['read_requested']+extra,read_returned=row['read_returned']+extra)
    expected_total.update(piece)
    if j not in (1,2,163):projected_fixed.update(piece)
assert system_count==22 and all(totals[k]==v for k,v in expected_total.items())
assert dict(projected_fixed)==projected['fixed']
variables={k:expected_total[k]-v for k,v in projected_fixed.items()}
assert variables==dict(attempts=69,files_opened=3,read_requested=55334,read_returned=55328)
def seal(name,obj):
    output=HERE/name
    raw=encode(obj)
    if output.exists():assert output.read_bytes()==raw
    else:create(output,raw)
    print(json.dumps(ref(output,raw)))

template=a['r47_V1200_R997_resource_decision_inputs']['conditional_values']['R2']
assert template['pre_qpc_runtime_files']==152 and template['pre_qpc_runtime_source_bytes']==47549520
source_count=len(runtime['files'])
source_width=sum(x['bytes'] for x in runtime['files'])
assert source_count==projected['runtime_rows']==154
assert source_width==projected['runtime_source_bytes']==47727750
assert joined['publications']['V1274']['body_bytes']==source_width-template['pre_qpc_runtime_source_bytes']==178230
counts=dict(files=source_count,bytes=source_width,added_files=source_count-template['pre_qpc_runtime_files'],
           added_source_bytes=source_width-template['pre_qpc_runtime_source_bytes'])
# Pure numeric predicates taken from the protected validator with an inert receiver.
from types import SimpleNamespace as NS
cls=next(n for n in ast.parse(original_reader).body if getattr(n,'name',None)=='PolicyValidator')
validator=next(n for n in cls.body if getattr(n,'name',None)=='validate')
tests={n.value.args[1].value:n.value.args[0] for n in validator.body if isinstance(n,ast.Expr) and isinstance(n.value,ast.Call)
       and getattr(n.value.func,'id',None)=='require' and len(n.value.args)==2 and isinstance(n.value.args[1],ast.Constant)}
def test_rows(files,capacity):
    env=dict(runtime=runtime,self=NS(io=NS(limits={'runtime_files':files,'runtime_source_bytes':capacity})))
    return {key:eval(compile(ast.Expression(tests[key]),'<resource dimensions only>','eval'),env)
            for key in ('RUNTIME_CATALOGUE_LIMIT','RUNTIME_SOURCE_BYTES_LIMIT')}
boundaries=[dict(files=i,bytes=n,accepted_predicates=test_rows(i,n))
    for i,n in ((152,47549520),(153,47727750),(154,47727749),(154,47727750))]
assert [list(x['accepted_predicates'].values())for x in boundaries]==[[False,False],[False,True],[True,False],[True,True]]
status=dict(schema='g2-v1334-installed-r1266-inputs-and-native-window/1',anchor=ledger,verifier=ref(Path(__file__),Path(__file__).read_bytes()),
   binding=binding,release=release,scope=scope,control=receipt,prior_controls=old_model,state='ACTUAL_REFERENCE_JOIN_AND_INSTALLED_INPUT_SITES_RECONCILED',
   original=terminal['identity'],exit=terminal['exit'],stdout=terminal['stdout'],stderr=terminal['stderr'],inventory=inventory,
   metadata_window=bound['verified'],native_route=bound['route'],native_base=bound['base'],R47_drafts=[bound[k] for k in ('driver_lock','r47_runtime','r47_policy')],
   R47_refusal=output['refusal'],native_refusal=bound['native_unsigned_refusal'],coverage=intake,clock_ns=bound['checked_through_ns']-bound['all_held_ns'],
   held=batch['held'],released=batch['released'],checks=counts,old_dimensions=dict(files=152,bytes=47549520),isolated_boundaries=boundaries,
   measured=batch['measured'],full_hash_eof=170,partial_pe_reads=1,system_file_identity_count=system_count,
   unsigned_first=output['unsigned_gate'],control_sites=variables,fixed_sites=dict(projected_fixed),remaining_approvals=None,
   actual_formal_overrun='UNKNOWN',formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,
   formal_R56_starts=0,formal_R47_starts=0,ordinary_remaining=0,automatic_retries=0,protected_writes=0,
   limits=['The 327-object source check and the separate protected reader measurement have independent counters, not one launch.',
      'The tested 171 sites include three current unsigned controls. The first-rejection policy read is counted separately, never added twice.',
      'Reader sample used original documentation and source readers outside a real approval. PE header was partial, not a completed digest. Source closure and runtime mapping remain open.',
      'Only two numeric predicates tested on the current catalogue. All other gates, formal resources and full failure costs remain unapproved.'])
seal('independent.json',status)
