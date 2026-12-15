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
ledger=checked(ROOT/"G2_V1290_PARTIAL_LEDGER_V1.json","b6c437890fe59f45dec69853e42538738a96029d173ca2aa19686f62955a304c")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1290'
assert prior['acceptance']['sha256']=='e24c631bd36aecad099ee328c6e40684be5d54e49ff505da9077b9be619da0f7'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
if not __debug__:raise RuntimeError('assertions required')
selection=a['native_V1150_current_console_draft_and_ordinary_source_window']
units=doc(selection['source_route'])['selected_components']
driver=units['PositiveDriver'];sdk_ref=units['WindowsHostSDK']
assert driver['sha256']=='0f301c8030bdd4d016d97abdbcaf33bfdb645887749d3f576339cf26ad10a9c6'
assert sdk_ref['sha256']=='1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d'
raw=read(driver)
tree=ast.parse(raw)
ack_fn,=[n for n in tree.body if getattr(n,'name',None)=='wait_management_ack']
require_fn,=[n for n in tree.body if getattr(n,'name',None)=='require']
assert 'range(64)' in ast.unparse(ack_fn) and 'time.sleep(0.01)' in ast.unparse(ack_fn)
timing=a['native_V1172_in_person_comparison_and_R8']['readback']
prior_time=doc(timing)
assert prior_time['observation']['duration_ns']==19249198100 and prior_time['post_commit_decision'] is None
assert units['Observer']['sha256']==prior_time['components']['Observer']['sha256']
candidate_ref=a['native_V1286_to_V1288_common_barrier_reservation']['candidate']
candidate=doc(candidate_ref)
assert not candidate['protected_published']
mgr=candidate['components']['manager']['local']
binder=candidate['components']['binder']['local']
earlier=a['native_V1252_to_V1254_joint_clock_and_control_width']['independent']
joint=doc(earlier)
assert joint['measurements']['issuer']['clock_reads']==384
measured=checked(ROOT/'G2_V1291_NATIVE_ADOPTION_POLL_BOUNDARY_V1'/'actual.json','23d7417a026bf764c44693a507e18a326e588695e3ff0bb2ff872cb54b2bff81')
control=doc(measured)
intent=doc(control['intent'])
assert intent['anchor']==control['anchor']==ledger and intent['source']==driver and intent['sdk']==sdk_ref
read(intent['scope']);read(intent['program']);read(sdk_ref)
assert control['state']=='OBSERVED_LAST_QUERY_AND_POST_QUERY_REFUSAL'
assert control['ordinary_remaining']==control['role_starts']==control['formal_native_starts']==control['protected_writes']==control['automatic_retries']==0
assert control['meter']['live_handles']==control['meter']['process_starts']==0

from types import SimpleNamespace as NS
import copy
build=a['native_issuer_trace_guard_successor']['native_same_build']
native=doc(build)
original=a['native_V1283_to_V1285_simultaneous_P14_source_views']['inputs']
P=doc(original)['P14']
p_body=read(P).decode()
s=read(native['builds']['S']['source']).decode()
source=read(mgr).decode()
obs=read(units['Observer']).decode()
late=read(binder).decode()
assert P['sha256'] in s and 'capture_policy_clock()' in s and 'GetTickCount64()' in s
assert 'policy_monotonic_epoch' in s and 'external_start_monotonic' in s
assert 'self.start = policy["external_start_monotonic"]' in p_body and 'bound = 30 if cleanup else 25 if collection else 20' in p_body
assert 'if not wait_tail(p,60000)' in source and 'adapter.work_fence = api.budget.work_until_ns' in source
assert 'def remaining_seconds(maximum,tail=False,reserve=5):' in source
assert 'started + 640_000_000' in raw.decode()
assert 'capture.done.wait(5)' in obs and 'for capture in self.captures' in obs
assert 'EventCapture(self.api,pout,16384,events=True),EventCapture(self.api,perr,8192)' in obs
def extract(item,names,constants=(),ctx=None):
    code=ast.parse(read(item))
    nodes=[node for node in code.body if getattr(node,'name',None) in names or
           isinstance(node,ast.Assign) and getattr(node.targets[0],'id',None) in constants]
    assert len(nodes)==len(names)+len(constants)
    ctx={'json':json} if ctx is None else ctx
    exec(compile(ast.Module(body=nodes,type_ignores=[]),item['path'],'exec'),ctx)
    return NS(**{k:ctx[k] for k in names})
measure=extract(mgr,('require_clock','clock_json','manager_clock_window'),('NANOSECONDS','ROLE_FIELDS'))
project=extract(units['Observer'],('require','observer_clock_work_deadline'))
coverage=extract(binder,('require','require_native_receive_horizon'))
T=prior_time['clock_model']
ns=1000000
origin=T['epoch_ns']
budget=NS(limits={'R8':dict(work_seconds=T['work_s'],tail_seconds=T['tail_s'])},
          work_until_ns=origin+T['work_s']*1000*ns,tail_until_ns=origin+(T['work_s']+T['tail_s'])*1000*ns)
def project_deadlines(offsets,bounds):
    encoded=measure.manager_clock_window(budget,T['frequency'],offsets,T['sample_ns'])
    data=json.loads(encoded)
    observed=project.observer_clock_work_deadline(data,T['frequency'],budget,T['sample_ns'])
    assert observed==tuple(origin+offsets[key]*ns for key in ('issuer_work_ms','commit_until_ms','approval_until_ms'))
    result=coverage.require_native_receive_horizon(offsets,{'receive_ready_ms':bounds})
    return dict(controls=data,body_bytes=len(encoded),windows=result)
def old_wait(start):
    waits=[]
    clock=NS(moment_ns=lambda:origin+start*ns)
    api=NS(budget=budget,wait=lambda process,timeout,tail:waits.append((timeout,tail)) or False)
    selected=extract(mgr,('require','remaining_seconds','wait_tail'),ctx={'sdk':clock,'api':api})
    assert not selected.wait_tail(None,60000)
    assert len(waits)==1 and waits[0][1] is True
    return waits[0][0]
gap_ref=checked(ROOT/'G2_V1292_NATIVE_ACK_CLOCK_AND_POLICY_EPOCH_AUDIT_V1'/'timing_gaps.json','8fc3aed26ecdd28438ed2c1091822d8091742faee73ad69dc653ad0a9f4e7eaf')
observed=doc(gap_ref)
assert observed['anchor']==ledger and observed['measured']==measured and observed['basis']==timing and observed['manager']==mgr
assert observed['conditional_gap_vs_S_ms']=={'work':15000,'read':20000,'hard':25000}
assert observed['selected_manager_example_ms']['gap_even_before_ancestor_finalization']==6500
for rec in observed['actual_reader'].values():read(rec['input']);read(rec['raw'])
pair_ref=checked(ROOT/'G2_V1293_NATIVE_BOUNDED_TERMINAL_REVIEW_V1'/'pair.json','bc378f8b8a5e7f0469d0ef9507ae34883f4a0c52e3e3af20ac46c386d7409bbf')
proposal=doc(pair_ref)
assert proposal['anchor']==ledger and proposal['earlier_pair']==candidate_ref and proposal['case']==gap_ref and not proposal['protected_published']
for k in ('builder','diff','scope'):read(proposal[k])
new_mgr=proposal['components']['manager']['local']
new_binder=proposal['components']['binder']['local']
assert all(r['future_identity'] is None for r in proposal['components'].values())
calc_ref=checked(ROOT/'G2_V1294_NATIVE_CLOCK_SCENARIO_AND_ORIGINAL_WAIT_CHECKS_V1'/'conditional.json','3d670f13e47576b6b4f92c4ae62b12d7044f1bb6989ada04f0ebc3e12c5432ff')
calc=doc(calc_ref)
assert calc['anchor']==ledger and calc['worktree']==pair_ref and calc['old']==gap_ref
assert calc['formal_R8_approval'] is None and calc['formal_native_starts']==0 and not calc['formal_dispatch_allowed']
assert calc['manager_default_ms']==60000 and len(calc['rejections'])==20 and len(calc['wait_stubs'])==7
header_refs=prior_time['header_refs'][:3]
assert [Path(x['path']).name for x in header_refs]==['g2_issuer_clock_bound_v1.h','g2_qpc_window_v1.h','g2_post_commit_poll_v1.h']
for header in header_refs:
    selected,=[row['candidate'] for row in native['staged_sources'] if Path(row['candidate']['path'])==Path(header['path'])]
    assert read(selected)==read(header)
clock_ref=checked(ROOT/'G2_V1295_NATIVE_HEADER_AND_WAIT_CLOCK_CONTROL_V1'/'control'/'clock.actual.json','71e3865ac068c9a1f1c5f8c4421b69374d1b7535532c31cd5a32430afbf15518')
tested=doc(clock_ref)
compilation=doc(tested['intent'])
assert tested['anchor']==ledger and compilation['inputs']==calc_ref and tested['state']=='NUMERIC_HEADER_BOUNDARIES_CHECKED'
assert tested['first_refused_ms']==1500 and tested['passing_tail_ms']==[1,1499] and tested['ordinary_remaining']==0
for x in ('checker','compiler','program'):read(compilation[x])
for current,ref0 in zip(compilation['headers'],header_refs,strict=True):assert read(current)==read(ref0)
for owner in ('compile','test'):
    run=tested[owner]
    assert not run['late'] and run['stream_reads_ended'] and run['original_close_returned'] and run['exit']==0
    for k in ('entry','stdout','stderr'):read(run[k])
assert read(tested['test']['stdout']).split()==[b'1499',b'3',b'1500'] and read(tested['test']['stderr'])==b''
read(tested['binary'])

import difflib
scope=ref(HERE/'SCOPE.md',(HERE/'SCOPE.md').read_bytes())
test="def require_issuer_tail_room(offsets, contract):\n    \"\"\"Reject impossible relative windows. The issuer must still verify its exact local QPC bounds.\"\"\"\n    require(type(offsets) is dict and type(contract) is dict, \"ISSUER_TAIL_SHAPE\")\n    local = tuple(contract.get(k) for k in (\"work_ms\", \"end_ms\", \"tail_reserved_ms\"))\n    require(all(type(v) is int for v in local), \"ISSUER_TAIL_LOCAL_LIMITS\")\n    work, end, tail = local\n    require(0 < work <= 120000 and work < end <= 180000 and 0 < tail <= end - work,\n            \"ISSUER_TAIL_LOCAL_LIMITS\")\n    shared = tuple(offsets.get(k) for k in (\"entry_hard_ms\", \"issuer_work_ms\", \"issuer_hard_ms\"))\n    require(all(type(v) is int for v in shared), \"ISSUER_TAIL_ROLE_ORDER\")\n    entry_end, issuer_work, issuer_end = shared\n    require(0 < entry_end < issuer_work < issuer_end, \"ISSUER_TAIL_ROLE_ORDER\")\n    latest = min(issuer_work, issuer_end - tail)\n    require(entry_end < latest, \"ISSUER_TAIL_REMOVES_ENTRY_WINDOW\")\n    return latest - entry_end\n\n\n"
def store_file(p,b):
    if p.exists():assert p.read_bytes()==b
    else:create(p,b)
    return ref(p,b)
stopped=checked(HERE/'stage_and_check.py','9e3d83e924d2ad1cf766fd809299bcc264394a5428df32dd59f1a14071c0ea04')
held_binder=checked(HERE/'late_bound_manager_plan_v1296.py','0a6be689347c119330fc152c07ebacf561835c5c2ecc09c53385bd98fd62d7cc')
def shape(src,key):
    return ast.dump(next(x for x in ast.parse(read(src)).body if getattr(x,'name',None)==key))
def revisions(blob):
    return {n.name:n for n in ast.parse(blob).body if isinstance(n,ast.FunctionDef)}
def modify(k,old):
    raw=read(old).decode()
    entry='configure_positive_manager' if k=='manager' else 'bind_manager_plan'
    head='def terminal_window_bound('
    assert raw.count(head)==1
    revised=raw.replace(head,test+head)
    point=next(l for l in raw.splitlines() if l.startswith('    terminal_window_bound('))
    assert raw.count(point)==1
    target='candidate' if k=='manager' else 'plan'
    line='    require_issuer_tail_room('+target+'.get("r8_window_offsets_ms"), contract)'
    assert raw.index('contract')<raw.index(point) and 'contract=' in raw[:raw.index(point)].replace(' ','')
    revised=revised.replace(point,point+'\n'+line,1)
    tree0=revisions(raw);tree1=revisions(revised)
    assert set(tree1)-set(tree0)=={'require_issuer_tail_room'}
    called=[i for i,node in enumerate(tree1[entry].body) if isinstance(node,ast.Expr) and isinstance(node.value,ast.Call)
            and getattr(node.value.func,'id',None)=='require_issuer_tail_room']
    assert len(called)==1
    tree1[entry].body.pop(called[0])
    assert all(ast.dump(v)==ast.dump(tree1[name]) for name,v in tree0.items())
    compile(revised,'<guard-only>','exec')
    return revised
assert 'hard_bound - tail_reserve' in read(header_refs[0]).decode() and 'entry_end < work_bound' in read(header_refs[0]).decode()
assert 'tail_ms>end_ms-work_ms' in read(native['builds']['issuer']['source']).decode()
paths={};compared={};diff=''
for key,file in [('binder',new_binder),('manager',new_mgr)]:
    before=read(file).decode('utf8')
    candidate_body=modify(key,file)
    fn=Path(file['path']).name.replace('v1293','v1296')
    assert 'v1296' in fn
    stored=store_file(HERE/fn,candidate_body.encode())
    paths[key]=dict(local=stored,previous=file,last_published=proposal['components'][key]['prior_published'],
        future_path=str(Path(proposal['components'][key]['future_path']).parent/fn),future_identity=None,
        incremental_bytes=stored['bytes']-file['bytes'])
    diff+=''.join(difflib.unified_diff(before.splitlines(True),candidate_body.splitlines(True),file['path'],stored['path']))
    compared[key]=extract(stored,('require','require_issuer_tail_room','terminal_window_bound'))
    assert shape(stored,'terminal_window_bound')==shape(file,'terminal_window_bound')
    assert shape(stored,'require_active_named_window')==shape(file,'require_active_named_window')
assert shape(paths['binder']['local'],'require_issuer_tail_room')==shape(paths['manager']['local'],'require_issuer_tail_room')
assert shape(paths['manager']['local'],'wait_observer_original')==shape(new_mgr,'wait_observer_original')
offsets=calc['control_offsets_ms']
local_owner=dict(R8=dict(work_seconds=90,tail_seconds=30))
observer=dict(observer_limits=copy.deepcopy(local_owner),terminal_timeout_ms=72500)
conditional=dict(terminal_reserve_ms=calc['proposed_intervals_only'],manager_observer_wait_ms=90000)
for unit in compared.values():
    assert unit.terminal_window_bound(offsets,conditional,local_owner,observer)==calc['arithmetic']
def applicable(p,terms):
    values=[]
    for obj in compared.values():
        try:r=obj.require_issuer_tail_room(p,terms)
        except ValueError as issue:r=str(issue)
        values.append(r)
    assert len(values)==2 and values[0]==values[1]
    return values[0]
terms=dict(work_ms=90000,end_ms=95000,tail_reserved_ms=1000)
answers=[applicable(offsets,{**terms,'tail_reserved_ms':n}) for n in range(1,5001)]
assert all(type(x) is int and x==min(500,1500-i) for i,x in enumerate(answers[:1499],1))
assert set(answers[1499:])=={'ISSUER_TAIL_REMOVES_ENTRY_WINDOW'}
negative={}
for name,kw in [('zero',{'work_ms':0}),('too_long',{'work_ms':120001}),('late',{'end_ms':180001}),
              ('missing',{'end_ms':None}),('overlap',{'end_ms':90999}),('bool',{'tail_reserved_ms':True}),
              ('empty',{'tail_reserved_ms':0}),('float',{'tail_reserved_ms':1000.0})]:
    negative[name]=applicable(offsets,{**terms,**kw})
assert set(negative.values())=={'ISSUER_TAIL_LOCAL_LIMITS'}
assert applicable(offsets,{})=='ISSUER_TAIL_LOCAL_LIMITS'
assert applicable({**offsets,'entry_hard_ms':77000},terms)=='ISSUER_TAIL_ROLE_ORDER'
assert applicable(offsets,terms)==500
assert all(v['local']['bytes']<=131072 for v in paths.values())
totals={k:dict(prior=v['previous']['bytes'],current=v['local']['bytes'],
          published=v['last_published']['bytes'],blocks_64k=(v['local']['bytes']+65535)//65536)
        for k,v in paths.items()}
assert totals['manager']['blocks_64k']==2 and totals['binder']['blocks_64k']==1
increases=sum(paths[k]['local']['bytes']-candidate['components'][k]['prior']['bytes'] for k in paths)
rec=dict(schema='g2-v1296-issuer-time-necessary-condition/1',anchor=ledger,scope=scope,old=pair_ref,analytical=calc_ref,
    compiled=clock_ref,source=ref(Path(__file__),Path(__file__).read_bytes()),components=paths,
    diff=store_file(HERE/'tail.patch',diff.encode()),state='STAGED_BOTH_INPUTS_REJECT_TAIL_CONFLICT',
    first_checker=stopped,first_checker_exit=1,first_binder=held_binder,first_issue="Missing shape helper during local AST comparison. Retained initial binder checked in place. No physical test was repeated.",
    header_agreement=dict(tested=5000,numeric_pass=1499,rejected=3501,first_rejected=1500,margin_at_1499_ms=answers[1498]),
    local_limit_refusals=negative,assumption_only=terms,work_room_ms=applicable(offsets,terms),
    source_widths=totals,width_delta_if_replacing_prior_two_inputs_once=increases,
    reference_work_reads_if_only_two_substitutions=joint['owners']['manager']['charged']['work_read_bytes']+increases,
    eligibility=['Only a necessary relative millisecond test. The actual QPC clock, role deadlines, active sources and full issuer contract must be checked independently.',
     'A longer local limit or a smaller declared tail cannot be used to infer complete cleanup. The sampled term is unapproved and the true required reserve is unknown.'],
    formal_R8_approval=None,formal_dispatch_allowed=False,formal_native_starts=0,formal_native_remaining=1,protected_writes=0,
    role_starts=0,automatic_retries=0,formal_actual_overrun='UNKNOWN')
print(json.dumps([store_file(HERE/'preflight_pair.json',encode(rec)),totals,increases,rec['header_agreement']]))
