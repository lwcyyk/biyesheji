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

import ast
from collections import Counter
folder=ROOT/'G2_V1330_TWO_PUBLISHER_ORIGINALS_AND_READBACKS_V1'/'actual'
outside=checked(folder/'outside.actual.json','0af9439f5dc6553907bef4a4f679135cf6613abc0c54b8a70518e0c578ecb3dd')
batch=doc(outside)
issued=doc(batch['intent'])
assert batch['anchor']==issued['anchor']==ledger and batch['state']=='BOTH_FROZEN_INDEPENDENT_READBACKS_COMPLETED'
assert issued['checker']==cross['verifier'] and issued['wrapper']==cross['checked'] and issued['order']==order
assert issued['source']['sha256']=='b9455b905a63b7f2fbd5aee7dc14d260bb8cb11613c5036eeaff1abdb6f8e6c4' and issued['one_readback_each'] and issued['automatic_retries']==0
read(issued['source'])

from copy import deepcopy
paired_ref=checked(ROOT/'G2_V1331_TWO_PUBLISHER_CURRENT_IDENTITY_JOIN_V1'/'independent.json','60d276a7d7cf8dc42a0056ae35db5dd04ba6d7ff23ddc30520a7bb69cdc130a9')
paired=doc(paired_ref)
assert paired['anchor']==ledger and paired['source']==outside and paired['state']=='BOTH_PROTECTED_PUBLICATIONS_AND_TWO_ORIGINAL_READBACKS_CONFIRMED'
assert paired['total_body_bytes']==374327 and paired['ordered_steps']==24
read(paired['verifier'])
for item in paired['ordinary_inventory']:read(item)
new=paired['objects']
for k,package in paired['publications'].items():
    assert package['publication_starts']==package['independent_readbacks']==1
    assert package['publication_remaining']==package['independent_readback_remaining']==0
    for x in package['evidence'].values():read(x)
    assert doc(package['evidence']['readback'])['independent_exit']==package['publisher_exit']
native=a['native_V1316_V1317_seal_producer_rebinding']
previous=a['native_V1150_current_console_draft_and_ordinary_source_window']
route=doc(previous['source_route'])
draft=doc(native['draft'])
prior_plan=doc(previous['unapproved_base'])
fresh=native['components']
assert set(fresh)=={'Observer','PositiveDriver','PositiveManager','LateManagerPlan'}
assert draft['admin_console']==cross['host']==paired['publications']['V1324']['host']
assert not draft['dispatch_enabled'] and draft['formal_approved_resources']==a['formal_approved_resources']
assert draft['issuer_formal_contract']['state']=='PENDING_UNAPPROVED' and draft['issuer_formal_contract']['commit_witness'] is None
assert draft['driver']['identity'] is None
selected=deepcopy(route['selected_components'])
eight=deepcopy(route['current_eight_role_records'])
for key in fresh:
    obj=new[key]
    assert obj['identity']!=eight[key]['identity'] and obj['readback_state']=='PASS' and obj['descriptor_protected'] and obj['eof']
    assert obj['path']==fresh[key]['future_path'] and read(obj)==read(fresh[key]['local'])
    assert selected[key]==eight[key]==fresh[key]['last_published']
    selected[key]=eight[key]=obj
assert len(eight)==len({r['identity'] for r in eight.values()})==8 and len(selected)==34
assert len({r['identity'] for r in selected.values()})==34
plan=deepcopy(draft)
plan['document_state']='UNAPPROVED_MANAGER_BASE_INPUT_NOT_DISPATCHABLE'
plan['driver']=new['PositiveDriver']
for group in ('runtime_sources','protected_role_objects','observer_source_records'):
    j,=[i for i,v in enumerate(plan[group]) if v.get('sha256')==new['Observer']['sha256']]
    old=plan[group][j]
    assert old['identity'] is None and old['path']==new['Observer']['path']
    plan[group][j]={k:new['Observer'][k] for k in ('path','identity','bytes','sha256')} if group=='runtime_sources' else new['Observer']
    assert all(x['identity'] is not None for x in plan[group])
    assert len({x['path'] for x in plan[group]})==len({x['identity'] for x in plan[group]})==len(plan[group])
assert len(plan['runtime_sources'])==plan['runtime_source_count']==167
assert set(k for k,value in plan.items() if value!=prior_plan[k])=={'driver','runtime_sources','observer_source_records','protected_role_objects'}
assert set(plan)==set(prior_plan)
for k in fresh: assert fresh[k]['last_published']['identity'] not in json.dumps(plan)
for key in ('S','ROOT','Entry','issuer'):
    assert selected[key]==route['selected_components'][key]
base_r47=a['r47_V1269_V1270_input_window_and_pending_controls']
references=base_r47['drafts']
packet,origin,policy=[doc(y) for y in references]
r47pair=doc(a['r47_V1265_to_V1268_output_preflight_and_custody']['candidate'])
assert all(not v['approved'] and not v['execution_authorized'] for v in (packet,origin,policy))
assert not origin['closure_verified'] and not origin['G4_resolution_approved']
assert policy['driver_execution_lock']==references[0] and policy['runtime_origin_lock']==references[1]
assert policy['supervisor_sha256']==origin['supervisor_sha256']==new['R47Supervisor']['sha256']
assert policy['driver_path']==new['R47Driver']['path']
assert packet['input_pins'][policy['driver_path']]==origin['driver_sha256']==new['R47Driver']['sha256']
assert policy['runner_path']==r47pair['frozen_runner']['path'] and packet['input_pins'][policy['runner_path']]==origin['runner_sha256']==r47pair['frozen_runner']['sha256']
assert tuple(policy['child_argv'][-3:])==(policy['driver_path'],'--execution-lock',references[0]['path'])
assert all(u['approval_status']=='PENDING' and u['approved_maximum'] is None for u in policy['resources'])
assert len(origin['files'])==154 and len(policy['test_ids'])==28 and packet['test_IDs']==policy['test_ids']
assert all(policy[k] is None for k in ('approval_record','pre_qpc_accounting_limits','resource_bound_certificate','evidence_bound_certificate','observer','t20_parent_readback_limits'))
for k in (packet['output_root'],policy['output_root']):assert not Path(k).exists()
rebuilt=deepcopy(origin)
for k in ('R47Driver','R47Supervisor'):
    item=new[k]
    row,=[z for z in rebuilt['files'] if z['path']==item['path']]
    assert all(row[q]==item[q] for q in ('bytes','sha256')) and row['identity'] is row['links'] is None
    assert Path(item['path']).stat().st_nlink==1
    row.update(links=1,identity=item['identity'])
    ref_name='driver' if k=='R47Driver' else 'supervisor'
    rebuilt['published_'+ref_name+'_checked_sha256']=item['sha256']
    src,=[o for o in doc(paired['publications']['V1274']['evidence']['readback'])['objects'] if o['role']==k]
    rebuilt['receipt_selected_'+ref_name]=src
assert rebuilt['files'][:152]==origin['files'][:152] and len({x['identity'] for x in rebuilt['files']})==154
rebuilt.update(state='RECEIPT_JOINED_UNAPPROVED',
    scope='Both R1266 files are joined to original publication receipts. The retained 152 input rows are preserved. Runtime mapping, resource approval and external supervision remain unproved.')
assert all(x['identity'] for x in rebuilt['files'])
assert sum(r['bytes'] for r in rebuilt['files'])==47727750

scope=checked(ROOT/'G2_V1332_CURRENT_PROTECTED_INPUT_REBIND_V1'/'SCOPE.md','5937c5b82eba2f369d153bb4003a676c5c13b182a91fd1f1c7c600395987a8c7')
r56basis=doc(a['r56_V1310_to_V1312_ordinary_nested_job_and_same_W']['inputs'])
helper=r56basis['helper'];prev_helper=r56basis['owner']
assert helper['sha256']=='a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c'
assert prev_helper['sha256']=='e0feed5c58d7abce2d7689d5e2c5c604282f83e2dd8b17eb4ee2e2bf750f4beb'
objects={};where={};single_total=0
sources={'native_components':list(selected.values()),'native_runtime':plan['runtime_sources'],'R47':rebuilt['files']}
for group,items in sources.items():
    assert len({x['identity'] for x in items})==len(items)
    for r in items:
        item={k:r[k] for k in ('path','identity','bytes','sha256')}
        ident=item['identity']
        if ident in objects:
            assert all(objects[ident][k]==item[k] for k in item)
        else:objects[ident]=item
        if 'links' in r:
            assert r['links'] in (1,2)
            objects[ident]['links']=r['links']
        where.setdefault(ident,[]).append(group)
        single_total+=r['bytes']+1
requests=sum(q['bytes']+1 for q in objects.values())
assert len(objects)==len(set(Path(i['path']) for i in objects.values()))==327
assert requests==65792086 and requests<=67108864
assert all(q.get('links',1)==1 for q in new.values())
assert all(x['identity'] in objects for x in new.values())
assert sum(len(v) for v in where.values())==355
code=read(new['PositiveManager'])
def select(src,fields):
    return [s for s in ast.parse(src).body if getattr(s,'name',None) in fields]
pins=select(code,('require','codec_authority'))
owners=next(x for x in ast.parse(code).body if isinstance(x,ast.Assign) and getattr(x.targets[0],'id',None)=='SD_OWNERS')
def check_read_only_mappings():
    assert len(pins)==2
    env=dict(os=os,PYTHON=Path(selected['PythonInterpreter']['path']),SD_OWNERS=ast.literal_eval(owners.value))
    exec(compile(ast.Module(pins,type_ignores=[]),new['PositiveManager']['path'],'exec'),env)
    guards=env['codec_authority'](plan)
    assert len(guards)==8 and guards[os.path.normcase(new['Observer']['path'])]==new['Observer']
    assert new['Observer']['sha256'].encode() in read(new['PositiveDriver'])
    assert new['PositiveDriver']['sha256'].encode() in code and new['Observer']['sha256'].encode() in code
    assert all(x['identity'] in objects for x in plan['observer_source_records'])
    binder=new['LateManagerPlan']
    module=types.ModuleType('_declared_unapproved_input_checker')
    module.__file__=binder['path']
    exec(compile(read(binder),module.__file__,'exec',dont_inherit=True),module.__dict__)
    encoded=encode(plan)
    try:module.bind_manager_plan(None,None,None,encoded,digest(encoded),None,None,None,None)
    except ValueError as exc:refusal=str(exc)
    else:raise AssertionError('DRAFT_ADMITTED')
    assert refusal=='LATE_PLAN_EXISTING_DISPATCH_SCOPE'
    return refusal
out=Path(references[1]['path']).parent
assert out==ROOT.parent/'2026-12-12_r1266' and out.is_dir() and not out.lstat().st_file_attributes & 0x400
r47runtime=out/'runtime.origin.r1266.v1332.unapproved.json'
r47policy=out/'supervisor.policy.r1266.v1332.unapproved.json'
native_path=ROOT/'G2_V1332_CURRENT_PROTECTED_INPUT_REBIND_V1'/'manager_base.v1332.unapproved.json'
route_path=ROOT/'G2_V1332_CURRENT_PROTECTED_INPUT_REBIND_V1'/'protected_source_route.v1332.unapproved.json'
projection=deepcopy(policy)
projection['runtime_origin_lock']=ref(r47runtime,encode(rebuilt))
assert all(projection[k]==policy[k] for k in policy if k!='runtime_origin_lock')
assert len(encode(plan))<=131072

# Preserve both previously held OS files with two names, without granting a new accepted profile.
legacy=doc(previous['evidence'])
assert 'require_unique_link=codec is not None' in code.decode()
for ix,dll in enumerate(('psapi.dll','userenv.dll')):
    old,=[z for z in legacy['distinct_source_files'] if Path(z['path'])==Path(r'C:\Windows\System32')/dll]
    record=objects[old['identity']]
    assert all(old[t]==record[t] for t in ('path','identity','sha256','bytes'))
    assert where[old['identity']]==['native_runtime']
    assert Path(old['path']).stat().st_nlink==2
    record['links']=2
assert all(Path(z['path']).stat().st_nlink==z.get('links',1) for z in objects.values())
assert all(objects[x['identity']].get('links',1)==1 for x in selected.values())

import time,ctypes
from contextlib import ExitStack
mod=types.ModuleType('_g2_readonly_fixed_original')
mod.__file__=helper['path']
exec(compile(read(helper),mod.__file__,'exec',dont_inherit=True),mod.__dict__)
funcs=select(read(prev_helper),('Handles','guard','recheck'))
assert len(funcs)==3
exec(compile(ast.Module(funcs,type_ignores=[]),'<linked-originals>', 'exec',dont_inherit=True),globals())
def main():
    assert sys.argv[1:]==['--one-unapproved-source-window'] and not ctypes.windll.shell32.IsUserAnAdmin()
    marker=HERE/'intent.json'
    assert not any(p.exists() for p in (marker,r47runtime,r47policy,native_path,route_path,HERE/'current_inputs.json'))
    initial=time.perf_counter_ns()
    deadline=initial+90_000_000_000
    intent=save(marker,dict(anchor=ledger,scope=scope,program=ref(Path(__file__),Path(__file__).read_bytes()),release=paired_ref,
        api=helper,holder=prev_helper,earlier=previous['evidence'],prior_route=previous['source_route'],native_draft=native['draft'],
        earlier_r47=references,begin=initial,deadline=deadline,ordinary_quota=1,max_handles=336,max_selected_source_requests=67108864,
        automatic_retries=0,formal_native_starts=0,protected_writes=0))
    out=dict(anchor=ledger,schema='g2-v1332-one-ordinary-input-window/1',intent=intent,state='UNKNOWN_NO_RETRY',
        formal_dispatch_allowed=False,formal_native_starts=0,formal_native_remaining=1,formal_R47_starts=0,formal_R56_starts=0,
        ordinary_remaining=0,automatic_retries=0,protected_writes=0,formal_approved_resources=a['formal_approved_resources'])
    stack=Handles()
    held=[]
    try:
        try:
            with stack:
                for record in objects.values():
                    assert time.perf_counter_ns()<deadline
                    guard(stack,held,Path(record['path']),record)
                out['all_held_ns']=time.perf_counter_ns()
                assert len(held)==len(set(x['identity'] for _,_,x in held))==327
                recheck(held)
                usage=sum(x['body_and_EOF_requested'] for _,_,x in held)
                assert usage==requests
                rows=[dict(**r,groups=where[r['identity']]) for _,_,r in held]
                out['verified']=save(HERE/'originals.json',rows)
                refused=check_read_only_mappings()
                out['native_unsigned_refusal']=refused
                assert time.perf_counter_ns()<deadline
                out['base']=save(native_path,plan)
                route_object=dict(schema='g2-v1332-physical-source-route-before-admission/1',anchor=ledger,
                    state='EIGHT_CURRENT_ORIGINALS_AND_REBOUND_PLAN_CHECKED_UNAPPROVED',previous_route=previous['source_route'],
                    new_publication=paired_ref,original_window=out['verified'],selected_components=selected,current_eight_role_records=eight,
                    unapproved_base=out['base'],first_unsigned_plan_refusal=refused,
                    formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,formal_R56='NOT_RUN',formal_28_54='NOT_RUN')
                out['route']=save(route_path,route_object)
                assert save(r47runtime,rebuilt)==projection['runtime_origin_lock']
                out['r47_runtime']=projection['runtime_origin_lock']
                out['r47_policy']=save(r47policy,projection)
                out['driver_lock']=references[0]
                out['merged_inputs']=dict(native_components=34,native_runtime=167,r47=154,distinct=len(held),
                   distinct_body_and_eof_requests=usage,summed_request_reference=single_total,overlapping_rows=355-len(held),
                   repeated_body_reference=single_total-usage,body_and_eof_calls=sum(r['reads'] for _,_,r in held),
                   shared_counts={'+'.join(parts):sum(x==parts for x in where.values()) for parts in where.values()})
                recheck(held)
                out['checked_through_ns']=time.perf_counter_ns()
        finally:out.update(closed_ns=time.perf_counter_ns(),held_count=len(held),released=len(stack.closed))
        assert out['closed_ns']<deadline and out['held_count']==out['released']==327
        out['state']='SOURCE_WINDOW_REBOUND_BOTH_DRAFTS_CLOSED'
    except BaseException:
        import traceback
        out['issue']=traceback.format_exc()[-1400:]
    out['limitations']=['Source files, checksums, links and original identities rechecked together. Not runtime imports or a grant.',
        'Bodies count once per held original within this ordinary inspection only. Control preparation, script byte checks and verification beyond the window are separate.',
        'Two Windows files in the Native runtime list had two links. This does not relax protected source or R47 checks.',
        'All resource and approval values remain pending. Publication budget is separate.']
    result=save(HERE/'current_inputs.json',out)
    print(json.dumps([result,out['state'],out.get('issue'),out.get('merged_inputs')]))
    return 2 if out.get('issue') else 0
if __name__=='__main__':raise SystemExit(main())
