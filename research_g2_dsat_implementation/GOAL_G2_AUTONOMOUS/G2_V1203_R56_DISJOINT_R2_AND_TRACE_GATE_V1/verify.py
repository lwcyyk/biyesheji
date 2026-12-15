"""Reconcile the old selected scenario before adding any distinct, frozen read sites."""
import ast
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
ledger=checked(ROOT/"G2_V1197_PARTIAL_LEDGER_V1.json","d400d1e86787731e532e1583802284b3a1ed89eb10b4f6af766ad2d065b48653")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1197'
assert prior['acceptance']['sha256']=='a774334d13f150f9dbc54382aa3d1ead5b37ebc0c27745a45cf796ab2221c88a'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError('assertions required')
local=checked(ROOT/'G2_V1202_R56_LOCAL_READER_CALL_PROJECTION_V1/reader_calls.actual.json',
     '5a9a9fd79ef7e136fadd1443eb54257fc03e697bf0975c6be5bda8d07f2c68f5')
checker=checked(ROOT/'G2_V1202_R56_LOCAL_READER_CALL_PROJECTION_V1/measure.py',
     '66530556ddb137d82724794d43e155ee40e277e73dc80eb3e136624b7e403e65')
measures=doc(local)
guard=doc(measures['trace_guard'])
assert measures['anchor']==guard['anchor']==ledger
trace=doc(measures['ordinary_W'])
prior=a['r56_V1164_required_T01_source_rows_and_R2']
old=doc(prior['report'])
v889=doc(old['sources']['V889'])
v887=doc(doc(v889['source_bound_predecessors']['V887'])['r56']['actual_comparison'])
archive=doc(v889['source_bound_predecessors']['V889_archive'])
v1002=doc(old['sources']['V1002'])
v930=doc(v1002['sources'][2])
v910=doc(next(value for k,value in v930['sources'].items() if k.endswith('r2_scenario.unapproved.json')))
v1124=doc(old['sources']['V1124'])
catalogue=doc(measures['catalogue'])
named=doc(measures['input_projection'])
shared={Path(k) for k in catalogue['proposed_shared_image_rows']}
assert len(shared)==17
holder=archive['conditional_named_R2']
historical_other=holder['new_observed_holder_calls_read_requests']-holder['old_holder_body_replaced']
assert historical_other==673880 and archive['measured_archive_requested']==179822
assert v910['prior_named_baseline']==v889['named_request_floor_with_certificate_rows'] and v910['reusable_ROOT_body_and_EOF']==69082
assert v1002['only_same_W_read_already_counted']==v910['V825_live_W_witness_requests']==128148
assert v1124['current_conditional_selected_R2']==old['previous_conditional_range']
role_reads={}
for k in ('ROOT','H','L','W'):
    group=named['L_W_shared' if k in ('W','L') else k]
    rows=group['runtime_files' if k=='ROOT' else 'files']
    role_reads[k]=sum(r['bytes']+1 for r in rows if Path(r['path']) not in shared)
    if k!='ROOT':
        nonshared=measures['measured'][k]['groups']['unshared']
        assert role_reads[k]==nonshared['read_requested']
assert sum(role_reads.values())==7341835+1425+1698*4
prefixes=v1002['role_loader_current']
assert all(trace['loader_prefix'][k]['named_loader_charge']['read_bytes']+trace['loader_prefix'][k]['loader_file_requested']==n for k,n in prefixes.items())
selection=dict(outer_intake_106=catalogue['body_and_EOF_read_requests'],earlier_holder_metadata=historical_other,
    loader_files_and_bodies=sum(prefixes.values()),earlier_mapping_metadata=v887['actual_mapping_metadata_requests'],
    role_local_runtime_bodies=sum(role_reads.values()),single_postrun_archive=archive['measured_archive_requested'],
    minimum_current_certificate_bodies=old['revised_named_body_bytes'],original_root_reuse=-v910['reusable_ROOT_body_and_EOF'],
    original_reuse_checks=v910['observed_reuse_metadata_requests'],active_W_journal_read=v910['V825_live_W_witness_requests'],
    minimum_three_final_releases=v930['three_descendant_one_poll_minimum_read_requests'])
prior_range=old['updated_conditional_range']
assert sum(selection.values())==prior_range[0]==33677202
upper_tail=prior_range[1]-prior_range[0]
assert upper_tail==12
assert measures['three_reader_calls']==4086 and measures['three_reader_requests']==7615749
extras={}
for tag,owner in measures['measured'].items():
    for key,v in owner['groups'].items():
        rows=[o for o in owner['files'] if o['group']==key]
        for typ,field in [('read_requested','read_requested'),('calls','calls')]:
            assert sum(x[typ] for x in rows)==v[field]
        if key!='unshared':extras[tag+'_'+key]=v['read_requested']
assert sum(extras.values())==measures['source_bodies_outside_unshared_lists']
controller=read(measures['sources']['H']).decode('utf8')
target=read(measures['sources']['L_W']).decode('utf8')
assert controller.count('pinned(master["ROOT_provider"])')==1 and controller.count('raw = pinned(reference)')==1
assert 'reference = master["ROOT_provider"]' in controller and 'reference["path"] == ROOT_PROVIDER_PATH' in controller
assert 'matrix = document(matrix_ref)' in controller
assert target.count('inputs = read_r52()')==1 and 'helper = successor_provider(policy)' in target
assert 'raw = read_pin(reference)' in target
assert 'policy = validate_policy(args.policy, args.mode)' in target and 'input' in target
assert 'self.take("io", IO_STATE["calls"])' in controller and 'self.take("io", PRE_IO["calls"])' in target
assert 'and rows[1]["approved_limit"]["joint_explicit_calls"] <= 10000' in controller
h54,=[r for r in measures['measured']['H']['files'] if r['leaf']=='SOURCE_LOCK.json']
matrix,=[r for r in doc({k:h54[k] for k in ('path','sha256')}|{'bytes':h54['size']})['delivery_files']
          if Path(r['path']).name=='R54_EIGHT_RESOURCE_ADMISSION_MATRIX.json']
read(matrix)
extras['H_R54_matrix']=matrix['bytes']+1
extras['H_second_ROOT_provider']=measures['sources']['ROOT']['bytes']+1
assert extras['H_second_ROOT_provider']==extras['H_root_provider']==extras['L_root_provider']==69082
assert sum(extras.values())==2196072
combined=[sum(selection.values())+sum(extras.values())+tail for tail in (0,upper_tail)]
cap=old['historical_reference_bytes']
gap=[n-cap for n in combined]
assert combined==[35873274,35873286] and gap==[2318842,2318854]
root_source=read(measures['sources']['ROOT'])
ast_root=ast.parse(root_source)
function,=[n for n in ast_root.body if getattr(n,'name',None)=='joint_named_read_snapshot']
ns={}
exec(compile(ast.Module(body=[function],type_ignores=[]),'root_read_arithmetic_only','exec'),ns)
predicate=ns['joint_named_read_snapshot']
assert predicate(1,dict(H=1,L=1,W=cap-3))['state']=='PARTIAL_WITH_EXTERNAL_UNKNOWN'
assert predicate(1,dict(H=1,L=1,W=cap-2))['state']=='KNOWN_CHARGE_EXCEEDS_LIMIT'
assert predicate(1,dict(H=1,L=1))['state']=='UNKNOWN'
# Only explicit sampled call sites are added. Driver I/O in the ordinary helper is not a second PRE_IO.
probe=measures['measured']['H']['groups']['root_provider']
matrix_calls=2*len(Path(matrix['path']).parts)+5
prior_calls=measures['selected_three_role_io_if_same_W_component_reproduced']
calls=prior_calls+probe['calls']+matrix_calls
assert calls==8343
coverage=dict(basis_ordinary_reader_calls=measures['three_reader_calls'],loader_calls=measures['three_prefix_calls'],
   ordinary_W_selected=measures['W_workload_io_for_sensitivity'],matrix_predicted=matrix_calls,
   H_second_provider_predicted=probe['calls'],selected_if_component_cost_recurs=calls,
   remaining_before_other_costs=10000-calls)
r1=guard['archived_ordinary_results']
assert all(len(read(row['witness']))==128147 for row in r1.values())
assert [row['counts']['trace_callbacks']-guard['R52_proposed_only']['trace_callbacks'] for row in r1.values()]==guard['differences']
result=dict(schema='g2-v1203-r56-route-partition/1',anchor=ledger,
    state='R1_CONFLICT_AND_R2_CROSS_OWNER_PROOF_GAP_OPEN',reader_measurement=local,measurement_source=checker,
    R54_matrix=matrix,source_basis=prior['report'],trace_basis=measures['trace_guard'],
    reference_bytes=cap,role_unshared_body_and_eof=role_reads,reconstructed_V1164_minimum=selection,
    prior_interval=prior_range,new_distinct_read_sites=extras,additional_conditional_bytes=sum(extras.values()),
    current_selected_range=combined,current_proof_gap=gap,explicit_call_sensitivity=coverage,
    R1_observed=guard['trace_counts'],R1_trace_cap=guard['R52_proposed_only']['trace_callbacks'],
    R1_first_refused=guard['counter_boundary']['first_refusal'],R1_peak_observed_difference=max(guard['differences']),
    scope=['The original ROOT pin reuse applies only to its own reference. H validation and H helper loading each pin the provider, and L loads it once.',
           'V1202 measured the public readers separately. H matrix and second provider are conditional site charges. The model assumes one EOF request byte when room is available.',
           'The historical 32 MiB scenario includes an external source holder and archive. The actual ROOT receipt accepts ROOT,H,L,W snapshots only and keeps external and implicit I/O UNKNOWN. These scopes cannot be substituted.',
           'The 10000-call sensitivity is H,L,W only, uses one V1136 workload charge and excludes signed runtime inputs, grant costs and unmeasured launch and tail work.',
           'A range across this scenario is not a worst-case bound or evidence of a live formal overrun. No new conformance run, approval or role launch.'],
    formal_R56_starts=0,formal_R56_read_cap=None,formal_28_54='NOT_RUN',formal_native_starts=0,
    formal_native_remaining=1,formal_dispatch_allowed=False,protected_writes=0,actual_formal_overrun='UNKNOWN')

target=HERE/'selection.actual.json'
data=encode(result)
if target.exists():assert target.read_bytes()==data
else:create(target,data)
print(json.dumps([ref(target,data),ref(Path(__file__),Path(__file__).read_bytes()),combined,gap,coverage]))
