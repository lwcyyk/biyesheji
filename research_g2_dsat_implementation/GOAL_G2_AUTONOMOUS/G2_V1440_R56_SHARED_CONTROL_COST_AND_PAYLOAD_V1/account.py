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
ledger=checked(ROOT/"G2_V1437_PARTIAL_LEDGER_V1.json","eee0ce3b92060b826d08c4288ae85c19e172ea784713acdcf557f2ac632987a7")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1437'
assert prior['acceptance']['sha256']=='9c125d589c04b8023109113600c6dec128f5662e49872b223d6130dca576fc48'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
def make(p):return ref(p,p.read_bytes())
def d(n):
    p,=[p for p in ROOT.glob(f'G2_V{n}_*')if p.is_dir()];return p
def at(n,name):return (d(n)/name).read_text('utf8')
def pick(t,k):return next(n for n in t.body if getattr(n,'name',None)==k)
def show(s,i,j):print('\n'.join(f'{n} {t[:180]}' for n,t in enumerate(s.splitlines(),1)if i<=n<=j))
def match(s,*terms):return [(n,t[:160]) for n,t in enumerate(s.splitlines(),1)if any(k in t for k in terms)]

def acc(match):
    v,=[v for k,v in a.items() if match in k]
    return v

v1399=acc('r56_V1398')
v1401=acc('r56_V1400')
v1393=acc('r56_V1393')

state=doc(v1401['independent'])
sources=state['source_programs']
tree89=acc('r56_V1389')
trial=doc(tree89['actual'])
observed=doc(tree89['independent'])
current=doc(v1393['account'])
cfg=json.loads(at(1400,'actual/config.json'))
sdk=read(sources['direct_sdk']).decode()
facade=read(sources['file_facade']).decode()
header=read(cfg['source_batch']).decode()

index=doc(acc('thesis_V1436')['index'])
refs=index['refs']
new={k:doc(v) for k,v in refs.items()}
eof=new['V1427'];desc=new['V1429'];site=new['V1431'];stream=new['V1432'];previous=new['V1434'];merged=new['V1435']
assert merged['source']==index['checkers']['candidate']
program=read(merged['source']).decode()
prev_audit=doc(v1399['independent'])
previous_header=doc(doc(prev_audit['actual'])['config'])
precedent=doc(new['V1433']['config'])

m38=checked(d(1438)/'actual/outside.actual.json','e541eb7d3ad664abb892b35fadbad3fc79541c6190606b4218a25cbd6c2654a3')
run=doc(m38)
held=doc(run['held_records'])
init=doc(run['intent'])
common=doc(run['common'])
config=doc(run['config'])
terms={k:doc(t)for k,t in run['terminals'].items()}
proofs={k:json.loads(read(t['stdout']).splitlines()[1])for k,t in terms.items()}
def compact(x):return json.dumps(x,sort_keys=True,ensure_ascii=True,separators=(',',':')).encode('ascii')

m39=checked(d(1439)/'independent.json','95e04393e26736cdcf6a9104f2ffe253386602d564b7f2ce1bd54c8d54377325')
r39=doc(m39)
assert r39['actual']==m38 and r39['anchor']==ledger
history={k:doc(trial['reports'][k+'.actual.json'])for k in terms}

scope=checked(HERE/'SCOPE.md','82debcaa31a09fd17b38f0ac4d554f7c79c285be7d5c3152176aec204bf3e266')
prior39=doc(v1399['independent'])
old=prior39['projection']
z,=[p for p in observed['inventory']if Path(p['path']).name=='group_control.z']
codec=observed['codec']
env={};exec(compile(read(codec),'<original bounded data formatter>','exec'),env)
opened=env['control_unpack'](read(z),z['sha256'])
old_cfg=json.loads(opened)
assert old_cfg['archives']==config['archives'] and old_cfg['groups']==config['groups']
assert set(old_cfg)-set(config)=={'scope'}
assert set(k for k in old_cfg if k in config and old_cfg[k]!=config[k])=={'holder','end'}
raw=read(run['config'])
sealed=env['control_pack'](raw)
assert len(sealed)==6477 and env['control_unpack'](sealed,digest(sealed))==raw and len(raw)==26808
assert digest(sealed)=='790e3ca50b95debdf87109fd69f56f860814e8466529a06f82cb75ca1e0c764f'
assert digest(raw)==run['config']['sha256']
old_control_cost=0
rows={}
for k,receipt in history.items():
    charge=receipt['group_receipt']
    cur=proofs[k]
    assert charge['part']==cur['request']['parts']
    units=charge['measure']
    counters=[x['counts']for x in charge['part'].values()]
    data=sum(c['body_requests']+c['metadata']for c in counters)
    calls=sum(sum(c[key] for key in ('lstat','opened','closed','identity_calls','body_calls'))for c in counters)
    n=len(charge['pairs'])
    assert len(cur['observations'])==n+1
    assert units['io']==calls+7*n+6
    assert units['read_bytes']==data+72*n+(cfg['source_batch']['bytes']+1)+(z['bytes']+1)
    old_control_cost+=z['bytes']+1
    # Keep the V1389 group control charge in the scenario. Its scope binding is absent from V1438.
    events=r39['receipts'][k]['group_calls']
    new=events+7*len(cur['observations'])+6
    assert current['role_details'][k]['io']==receipt['used']['io']
    rows[k]=dict(prior=receipt['used']['io'],previous_group=units['io'],new_position_calls=events,
        including_pairs_and_two_files=new,current_if_unchanged_rest=receipt['used']['io']-units['io']+new,
        added_last_pair_bytes=72,observed_group=charge['measure']['read_bytes'],A_B_body_and_metadata=data)
assert old_control_cost==4*5664
assert current['production_sensitivity']['if_catalogue_only']['retained_primary_and_single_archive_read']==24754233+454123
assert sum(x['body_and_EOF_requested']for x in held[:114])==24754233
assert sum(x['bytes']+1 for x in config['archives'].values())==454123
assert cfg['source_batch']['bytes']==10749
# Historical projection books four base program reads for subjects, plus the
# growth of five copies, but its owner subtotal included only primary and archive.
covered_program=4*(cfg['source_batch']['bytes']+1)+old['component_delta_if_five_copies']+merged['new_five_deltas']
program_delta=r39['charges']['program_request_subset']-covered_program
assert program_delta==10750
combined_controls=5*(len(raw)+1)
prior_controls=old['additional_if_four_config_reads']+previous['selected_additional']['four_control_requests']
config_delta=combined_controls-prior_controls
assert (combined_controls,prior_controls,config_delta)==(134045,120572,13473)
assert all(sum(name==run['config']['path'] and value==len(raw)+1 for name,value in pr['helpers'])==1 for pr in proofs.values())
assert sum(x['path']==run['config']['path'] for x in held)==1
assert 4*2*4097+4*4097==49164
limits=12*4097
old_limits=previous['selected_additional']['nine_input_frame_ceilings']
assert old_limits==9*4097
extra_pair=sum(x['added_last_pair_bytes']for x in rows.values())
last_delta=r39['root_cost']['last']['read']-eof['phase_costs']['last']['read']
assert last_delta==1552
other=dict(configuration_difference=config_delta,previous_owner_reader=program_delta,
      extra_frame_ceilings=limits-old_limits,final_observation_pairs=extra_pair,
      five_additional_last_checks=last_delta)
add=sum(other.values());assert add==38354
wire={k:[len(b)for b in read(t['stdout']).splitlines(keepends=True)]for k,t in terms.items()}
assert all(len(v)==2 and v[0]<=4097 for v in wire.values())
floor=sum(v[1]for v in wire.values())
assert floor==105369 and sum(sum(v)for v in wire.values())==106767
compressed_delta=5*(len(raw)-len(sealed))
assert compressed_delta==101655
joined={}
for k,old_cost in merged['pricing'].items():
    adjusted=old_cost['if_together']+add
    with_second=adjusted+floor
    alternate=with_second-compressed_delta
    joined[k]=dict(previous=old_cost['if_together'],revised=adjusted,remaining=33554432-adjusted,
        with_final_return_width=with_second,room_after_return=33554432-with_second,packet_comparison=alternate,
        room_if_already_qualified_codec=33554432-alternate,
        room_if_also_pricing_five_codec_reads=33554432-alternate-5*(codec['bytes']+1))
inner=sum(rows[k]['current_if_unchanged_rest'] for k in ('H','L','W'))
all_four=inner+rows['ROOT']['current_if_unchanged_rest']

assert inner==8983 and all_four==10498
selected=joined['hypothetical_grouped_endpoint']
assert selected['remaining']==2454 and selected['room_after_return']==-102915
assert selected['room_if_already_qualified_codec']==-1260 and selected['room_if_also_pricing_five_codec_reads']==-8085
# Inspect the effective H scope separately from a stricter aggregate interpretation.
terms_body=read(config['H']).decode()
assert 'inner_io = sum(inner_capacity["allocations"][owner]["io"] for owner in ("launcher", "worker"))' in terms_body
assert 'rows[1]["approved_limit"]["host_io_calls"] + inner_io' in terms_body
assert 'rows[1]["approved_limit"]["joint_explicit_calls"] <= 10000' in terms_body
assert 'helper.Protection(bounded_read' in terms_body
assert run['config']['bytes']==26808 and r39['charges']['selected_total']==30226757
create(HERE/'control.bin',sealed)
account=dict(schema='g2-v1440-rebased-four-data-positions/1',state='COST_SENSITIVITY_NOT_APPROVED',anchor=ledger,
    input=m39,prior=refs['V1435'],previous_roles=tree89['actual'],role_pricing=v1393['account'],scope=scope,
    verifier=make(Path(__file__)),comparison_codec=codec,compressed_control=make(HERE/'control.bin'),preserved_scope=z,
    earlier_control_bytes=old_control_cost,selected_control_bytes=combined_controls,extra_charges=other,adjustment=add,
    wire=wire,final_width_lower=floor,control_sensitivity=compressed_delta,scenarios=joined,
    prior_reads=site['scenarios'],io_rebase=rows,role_call_scenarios=dict(H_L_W_only=inner,if_shared_with_ROOT=all_four,
       selected_previous=10290,root_component_if_added_separately=1827,root_results_extra_if_charged=1155),
    limits=['The combined window is not a role run. Four earlier group receipts with equal item totals are used only for a conditional site substitution. Distinct ROOT pins, endpoint calls, returns and custody fall outside this partial call table.',
      'Add the observed second output lines only in the scenario retaining them as additional diagnostic returns. Their lengths give lower bounds on write and returned payload; actual request ceilings, implicit loads, final confirmation and failure path remain open.',
      'The program rebase only prices the missing original holder copy and changed control widths. Older role allocations were not waived. Keep previous source scope and payload controls independent.',
      'The codec was tested offline. It does not change the original readable file, prior receipts, source requirements or deadline. Previous descriptor sensitivities are not subtracted. Scope and holder evidence remain necessary.',
      'Signed margins compare these selected scenarios only. Negative values describe a proof gap and actual formal overrun remains UNKNOWN.'],
    role_starts=0,protected_writes=0,formal_approved_resources=a['formal_approved_resources'],formal_dispatch_allowed=False,formal_credit=0,
    formal_native_starts=0,formal_native_remaining=1,formal_R56_starts=0,automatic_retries=0,actual_formal_overrun='UNKNOWN')
create(HERE/'costs.json',encode(account))
print(make(HERE/'costs.json'),selected)
