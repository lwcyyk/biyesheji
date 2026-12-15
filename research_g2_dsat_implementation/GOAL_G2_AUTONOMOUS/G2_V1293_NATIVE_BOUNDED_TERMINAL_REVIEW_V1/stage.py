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

import difflib
scope=ref(HERE/'SCOPE.md',(HERE/'SCOPE.md').read_bytes())
guard="def terminal_window_bound(offsets, r8, manager_limits, observer):\n    \"\"\"Check signed relative envelopes in milliseconds. Durations are not grants.\"\"\"\n    require(type(offsets) is dict and type(r8) is dict and type(manager_limits) is dict\n            and type(observer) is dict, \"TERMINAL_CLOCK_SHAPE\")\n    local = manager_limits.get(\"R8\")\n    child = observer.get(\"observer_limits\")\n    require(type(local) is dict and type(child) is dict and type(child.get(\"R8\")) is dict,\n            \"TERMINAL_CLOCK_OWNERS\")\n    for key in (\"work_seconds\", \"tail_seconds\"):\n        require(type(local.get(key)) is int and local[key] > 0\n                and type(child[\"R8\"].get(key)) is int and child[\"R8\"][key] == local[key],\n                \"TERMINAL_CLOCK_OWNERS\")\n    work = 1000 * local[\"work_seconds\"]\n    hard = work + 1000 * local[\"tail_seconds\"]\n    require(hard <= 120000 and work < hard, \"TERMINAL_ENVELOPE\")\n    # The normal wait remains capped at 60 s unless a signed R8 row explicitly replaces it.\n    wait_limit = r8.get(\"manager_observer_wait_ms\", 60000)\n    require(type(wait_limit) is int and 0 < wait_limit <= 90000, \"TERMINAL_MANAGER_WAIT_LIMIT\")\n    margins = r8.get(\"terminal_reserve_ms\")\n    fields = {\"approval_to_subject_epoch\", \"clock_bridge\", \"observer_report\",\n              \"earliest_finalize\", \"last_approval_to_finalize\"}\n    require(type(margins) is dict and set(margins) == fields and\n            all(type(x) is int and 0 <= x < hard for x in margins.values()) and\n            all(margins[k] > 0 for k in fields if k != \"earliest_finalize\"), \"TERMINAL_COST_INPUTS\")\n    keys = (\"commit_until_ms\", \"approval_until_ms\", \"supervisor_work_ms\", \"supervisor_hard_ms\",\n            \"root_work_ms\", \"root_hard_ms\", \"entry_work_ms\", \"entry_hard_ms\", \"issuer_work_ms\",\n            \"issuer_hard_ms\", \"outer_hard_ms\")\n    require(all(type(offsets.get(k)) is int and offsets[k] > 0 for k in keys)\n            and all(offsets[x] < offsets[y] for x,y in zip(keys,keys[1:]))\n            and offsets[\"outer_hard_ms\"] <= hard and offsets[\"issuer_work_ms\"] <= work,\n            \"TERMINAL_ROLE_ORDER\")\n    approval = offsets[\"approval_until_ms\"]\n    subject = approval + margins[\"approval_to_subject_epoch\"] + margins[\"clock_bridge\"] + 30000\n    require(subject < offsets[\"supervisor_work_ms\"], \"TERMINAL_SUBJECT_CLEANUP_WINDOW\")\n    timeout = observer.get(\"terminal_timeout_ms\")\n    issuer = offsets[\"issuer_hard_ms\"]\n    first = margins[\"earliest_finalize\"]\n    last = approval + margins[\"last_approval_to_finalize\"]\n    require(type(timeout) is int and 0 < timeout < hard and first <= approval\n            and first + timeout > issuer and last + timeout < hard - 5000,\n            \"TERMINAL_OBSERVER_WAIT_RANGE\")\n    # Two serial stream joins, each up to five seconds after the issuer wait.\n    visible = issuer + 10000 + margins[\"observer_report\"]\n    fence = min(work, hard - 5000, wait_limit)\n    require(visible < fence and visible < offsets[\"outer_hard_ms\"], \"TERMINAL_OBSERVER_STREAM_COVERAGE\")\n    return {\"wait_ms\":wait_limit, \"P_cleanup_edge_ms\":subject, \"issuer_wait_earliest_end_ms\":first + timeout,\n            \"issuer_wait_latest_end_ms\":last + timeout, \"observer_data_edge_ms\":visible,\n            \"manager_fence_ms\":fence, \"manager_slack_ms\":fence - visible}\n\n\n"
wait="def wait_observer_original(process, approved):\n    \"\"\"Single wait. Never restart, extend an expired wait or consume the final reserve.\"\"\"\n    limit = approved.get(\"manager_observer_wait_ms\", 60000)\n    require(type(limit) is int and 0 < limit <= 90000, 'TERMINAL_MANAGER_WAIT_LIMIT')\n    start = sdk.moment_ns()\n    stop = min(api.budget.work_until_ns, api.budget.tail_until_ns - 5 * NANOSECONDS,\n               start + limit * 1000000)\n    ms = (stop - start) // 1000000\n    if ms < 1:\n        return False\n    returned = api.wait(process, ms, tail=True)\n    return returned and sdk.moment_ns() < stop\n\n\n"
def once(txt,x,y):
    assert txt.count(x)==1,x
    return txt.replace(x,y,1)
def functions(txt):
    return {n.name:ast.dump(n) for n in ast.parse(txt).body if isinstance(n,(ast.ClassDef,ast.FunctionDef))}
def stage(s,role):
    pos='def configure_positive_manager(' if role=='manager' else 'def bind_manager_plan('
    out=once(s,pos,guard+(wait if role=='manager' else '')+pos)
    if role=='manager':
        calls='    require_positive_named_capacity(candidate, selected)\n'
        out=once(out,calls,calls+'    terminal_window_bound(candidate.get("r8_window_offsets_ms"), resources["R8"], selected, formal)\n')
        out=once(out,"if not wait_tail(p,60000):return retain_with_streams('OBSERVER_TERMINAL_TIMEOUT')",
            """if not wait_observer_original(p,plan['formal_approved_resources']['R8']):
            return retain_with_streams('OBSERVER_TERMINAL_TIMEOUT')""")
    else:
        calls='    require_native_receive_horizon(plan.get("r8_window_offsets_ms"), resources["R8"])\n'
        out=once(out,calls,calls+'    terminal_window_bound(plan.get("r8_window_offsets_ms"), resources["R8"], plan["manager_limits"], formal)\n')
    compile(out,role,'exec')
    was=functions(s);is_now=functions(out)
    changed={k for k in was if is_now.get(k)!=was[k]}
    assert changed==({'run_positive_manager','configure_positive_manager'} if role=='manager' else {'bind_manager_plan'})
    assert set(is_now)-set(was)==({'terminal_window_bound','wait_observer_original'} if role=='manager' else {'terminal_window_bound'})
    assert len(out.encode())<=131072
    return out
updated={'manager':stage(source,'manager'),'binder':stage(late,'binder')}
assert functions(updated['manager'])['terminal_window_bound']==functions(updated['binder'])['terminal_window_bound']
assert 'wait_tail(p,5000)' in updated['manager'] and 'if not wait_tail(p,60000)' not in updated['manager']
assert all('require_active_named_window(candidate, named)' in item for item in updated.values())
def keep(target,data):
    if target.exists():assert target.read_bytes()==data
    else:create(target,data)
    return ref(target,data)
pair={};patch=''
for role,prior_file in [('manager',mgr),('binder',binder)]:
    old=read(prior_file)
    changed=updated[role].encode()
    filename=Path(prior_file['path']).name.replace('v1287','v1293')
    assert 'v1293' in filename
    local=keep(HERE/filename,changed)
    pair[role]=dict(local=local,prior=prior_file,delta=len(changed)-len(old),prior_published=candidate['components'][role]['last_published'],
        future_path=str(Path(candidate['components'][role]['future_path']).parent/filename),future_identity=None)
    patch+=''.join(difflib.unified_diff(old.decode().splitlines(True),changed.decode().splitlines(True),prior_file['path'],local['path']))
report=dict(schema='g2-v1293-finite-common-clock-candidate/1',anchor=ledger,scope=scope,earlier_pair=candidate_ref,
    builder=ref(Path(__file__),Path(__file__).read_bytes()),case=gap_ref,components=pair,diff=keep(HERE/'changes.patch',patch.encode()),
    manager_default_wait_ms=60000,possible_explicit_bound_ms=90000,formal_R8_approval=None,
    approved_fields_supplied=0,formal_native_starts=0,formal_native_remaining=1,protected_writes=0,
    role_starts=0,formal_dispatch_allowed=False,protected_published=False,automatic_retries=0,
    limits=['The upper test ceiling is an opt-in proposal only. No approved input, signature, role launch or change to the current protected files.',
       'A full declaration must include evidence of the monotonic bridge, activation, earliest finalize, observer close, scheduler and resource limits. The candidate checks declared intervals only.'])
print(json.dumps([keep(HERE/'pair.json',encode(report)),pair['manager']['local'],pair['binder']['local']]))
