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
ledger=checked(ROOT/"G2_V1282_PARTIAL_LEDGER_V1.json","4c45f433949ae6381474fde3f00a2d69c86265df28dbf95fd0a98320180689a4")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1282'
assert prior['acceptance']['sha256']=='196410064bacfe295d2d46ae910860b2307c5d20964de8e1490b46a9af053cb7'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
if not __debug__:raise RuntimeError("assertions required")
selection=a['native_V1150_current_console_draft_and_ordinary_source_window']
route=doc(selection['source_route'])
units=route['selected_components']
inactive=doc(selection['unapproved_base'])
assert not inactive['dispatch_enabled'] and inactive['formal_approved_resources']==a['formal_approved_resources']
p14,=[item for item in inactive['protected_role_objects'] if item['role']=='P']
assert p14['sha256']=='7668a341d4ac3e6b716e8877342e809217a053cce5542d64848f205926529c63'
program=read(p14).decode('utf8')
def literal(src,key):
    node,=[n for n in ast.parse(src).body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None)==key]
    return ast.literal_eval(node.value)
assert literal(program,'SELF')==p14['path'] and literal(program,'ROLES')==('P','H_s','L_s','W_s')
native=a['native_issuer_trace_guard_successor']['native_same_build']
chain=doc(native)
layout=a['native_V988_current_role_R3_window']['output_layouts']
floors=doc(layout)
for role in ('S','ROOT','Entry','issuer'):
    record=chain['builds'][role]
    assert record['exit']==0 and read(record['binary'])==read(units[role])
    assert read(floors['roles'][role]['original_source'])==read(record['source'])
    prior_role,=[v for v in inactive['protected_role_objects'] if v['role']==role]
    assert all(prior_role[k]==units[role][k] for k in ('identity','bytes','sha256','path'))
super_src=read(chain['builds']['S']['source']).decode('utf8')
assert super_src.count(p14['sha256'])>=2 and 'supervisor_source_sha256' in super_src
baseline=checked(ROOT/'G2_NATIVE_INPUT_V415_PHYSICAL_DRAFT_V1'/'stage_actual.json','582d2bee927f7ea87773e02758f9a4f3053c2c06c9950981ea4f6b1815f9b454')
prior_docs=doc(baseline)['documents']
policy0=doc(prior_docs['policy_template.json'])
runtime0=doc(prior_docs['runtime_certificate.json'])
capacity0=doc(prior_docs['capacity_certificate.json'])
assert not any(x['approved'] for x in (policy0,capacity0,runtime0))
assert policy0['source']['sha256']==runtime0['source_sha256']==capacity0['source_sha256']!=p14['sha256']
assert policy0['supervision']['supervisor_source_sha256']!=units['S']['sha256']
py=policy0['python']
assert py['path']==literal(program,'PYTHON') and py['sha256']==literal(program,'PYTHON_SHA')
assert runtime0['code_archive']['sha256'] in program
def compact(info):
    return {key:info[key] for key in ('path','bytes','sha256')}
def same_bytes(info):
    return read(compact(info))
for row in (py,runtime0['frozen_code_provider'],*runtime0['files']):same_bytes(row)
assert len(runtime0['code_archive']['members'])==64
archive=next(x for x in runtime0['files'] if x['path']==runtime0['code_archive']['path'])
assert all(archive[k]==runtime0['code_archive'][k] for k in ('bytes','sha256','path'))
scope=checked(ROOT/'G2_V1283_NATIVE_CURRENT_P14_WORKSPACE_INPUTS_V1'/'SCOPE.md','9081fec63a7a0f8e4951ea6932be8cc059fee3e30764489f60e29d89f66566db')
inputs=checked(ROOT/'G2_V1283_NATIVE_CURRENT_P14_WORKSPACE_INPUTS_V1'/'current_inputs.json','20ca7d2392aa855e4994590edf36a9c77ee3615175f84990e99a65e49524d1b6')
current=doc(inputs)
assert current['anchor']==ledger and current['scope']==scope and current['P14']==p14
rt,cap,pol=current['updated']
runtime,capacity,policy=map(doc,current['updated'])
assert all(not x['approved'] and x['source_sha256']==p14['sha256'] for x in (runtime,capacity))
assert policy['runtime_certificate']==rt==capacity['runtime_certificate_ref'] and policy['capacity_certificate']==cap
assert policy['source']==compact(p14) and not policy['execution_authorized'] and not policy['approved']
assert policy['supervision']['supervisor_source_sha256']==units['S']['sha256']
assert all(r['approved_limit'] is None and r['approval_status']=='PENDING' for r in policy['resources'])
for item in current['program_inputs']:read(item)
proof=checked(ROOT/'G2_V1285_NATIVE_P14_COHABITATION_READBACK_V1'/'coexistence.actual.json','d0fe3570a64422eba86eae89230f9bff5a4914a5a9541acc1028a7efb689f6f9')
views=doc(proof)
assert views['anchor']==ledger and views['inputs']==inputs and views['state']=='FOUR_ORDINARY_HELPERS_SAME_SOURCE_VIEW_INTERVAL'
assert len(views['artifacts'])==22 and doc(views['receipt'])['role_starts']==views['formal_native_starts']==views['ordinary_remaining']==0
for f in views['artifacts']:read(f)
assert views['common_raw_bytes']==2043364 and views['simultaneous_graph_bytes']==16788680
assert views['retained_graph_per_copy']==4197170 and len(views['processes'])==4
binder=units['LateManagerPlan']
manager_work=a['native_V1237_to_V1239_return_notice']['worktree']
assert binder['sha256']=='7576fd6784144a1b0b5357797f9d381e052e5a6a4b7ef8a087a2ca26760eae56'
assert manager_work['sha256']=='916ffc1e22f4c4dd3114c47d822c9b9be403cc23fec512b22074bc469ad47862'
from types import SimpleNamespace as NS
from copy import deepcopy
def select_rules(raw,source,extra=()):
    required={'require','named_capacity_proof','require_positive_named_capacity',*extra}
    group=[v for v in ast.parse(raw).body if getattr(v,'name',None) in required or
          (isinstance(v,ast.Assign) and any(getattr(z,'id',None) in required for z in v.targets))]
    assert len(group)==len(required)
    env={}
    exec(compile(ast.Module(body=group,type_ignores=[]),source,'exec'),env)
    return NS(**{name:env[name] for name in required})
def produce(bounds,windows,limit):
    return dict(native_named_data=dict(owner_bytes=deepcopy(bounds),windows=deepcopy(windows)),manager_limits={'R3':{'named_bytes':limit}})
def group(members):return {name:1 for name in members}
def expect_refused(fn,plan,expected):
    try:fn(plan)
    except ValueError as exc:
        assert str(exc)==expected,(str(exc),expected)
        return str(exc)
    raise AssertionError('unexpected acceptance')
binder_fields={'NATIVE_CURRENT_ROLE_R3_FLOORS','require_current_native_named_reservation'}
old_impl=select_rules(read(binder),binder['path'],binder_fields)
old_mgr=select_rules(read(manager_work),manager_work['path'])
native_floors={k:r['selected_named_and_stack_reservation_bytes'] for k,r in floors['roles'].items()}
assert native_floors==old_impl.NATIVE_CURRENT_ROLE_R3_FLOORS and sum(native_floors.values())==9023857
roles=literal(program,'ROLES')
chosen={'manager':32768+8192,'observer':16384+8192,'authority':524288+65536,**native_floors,
        **dict.fromkeys(roles,views['retained_graph_per_copy'])}
active=['manager','observer','authority',*native_floors,*roles]
assert len(set(active))==len(chosen)==11
split={'registration':group(active[:3]),'release':group(native_floors),
       **{k+'_isolated':{k:1} for k in roles}}
together={'barrier':group(active)}
small=sum(native_floors.values())
combined=sum(chosen.values())
assert combined==26467897

paths={'P':p14,'manager':manager_work,'observer':units['Observer'],'driver':units['PositiveDriver'],
       'authority':units['AuthorityCycle'],'authority_wait':units['AuthorityTerminalObservation'],
       'stream_consumer':units['AuthorityTerminalStreamEvidence'],'binder':binder}
for k in native_floors:paths[k]=chain['builds'][k]['source']
paths['entry_wait'],=[x['candidate'] for x in chain['staged_sources'] if Path(x['candidate']['path']).name=='g2_native_entry_dispatch_v3.h']
texts={k:read(row).decode('utf8') for k,row in paths.items()}
sites={}
def ordering(key,terms):
    src=texts[key];lo=0;found=[]
    for term in terms:
        left=src.index(term,lo)
        found.append(dict(line=src.count('\n',0,left)+1,check=term))
        lo=left+len(term)
    sites[key]=found
ordering('P',['def admit(args):','_source_view_prepare(origin)','def controller(policy, meter):','children.append(hs)',
              'children.append(ls)','children.append(ws)','event["event"] == "WORKER_READY"',
              'event["event"] == "HOST_BARRIER_LATCHED"','for child in children:', 'CHILD_EXITED_BEFORE_ROOT_TERMINATION',
              'observed = True','def entered_main(argv):','policy = admit(args)','return controller(policy, meter)','return child_role(args, policy, meter)'])
ordering('S',['static BOOL run_subject(BOOL component)','!create_child(command)','!resume_child()',
              'while(!C.child.terminal','ACTUAL_WHOLE_TREE','int wmain','ok=run_subject(component)'])
ordering('ROOT',['!root_prepare_S_suspended(', '!root_resume_prepared_S(', 'while(!C.child.terminal','ok=C.child.terminal&&C.child.exit==0'])
ordering('Entry',['static BOOL entry_run_formal_transition(void)','return g2_dispatch_protected_entry(', 'ok = entry_run_formal_transition()'])
ordering('entry_wait',['static BOOL g2_dispatch_protected_entry(', 'g2_resume_verified_root(', 'observed = g2_entry_wait_root(', 'g2_entry_finish_terminal_custody('])
ordering('issuer',['!g2_live_resume(&entry_live', '!issuer_release_bound_supervisor(', 'g2_live_wait_step(&entry_live)',
                   'if(!entry_live.terminal || entry_live.exit_code || !root_terminal || !supervisor_terminal'])
ordering('manager',["offer=captures[0].event('OWNED_TREE_OFFER'",'register_issuer_witness(issuer_witness_registrar,',
                    "api.write(ack_writer,b'A')",'if not wait_tail(p,60000)',"result['observer_exit']=api.exit_code(p)"])
ordering('observer',['def finalize(self,timeout_ms):','self.api.wait(self.process,timeout_ms','self.api.terminal_fingerprint(self.entry,','self.api.terminal_fingerprint(self.process,'])
ordering('driver',['def continue_positive(', 'session.start_after_decision(', 'result = session.finalize(terminal_timeout_ms)',
                   'wait_management_ack()', 'terminal_record=continue_positive('])
ordering('authority',['self.session.serve_once()', 'self.terminal_observer.observe_once(', 'self.manager_reference('])
ordering('authority_wait',['ROLES = ("observer", "issuer", "entry")','def observe_once(', 'for role in ROLES:', 'self.api.wait(original,'])
ordering('stream_consumer',['contents = bytearray() if document else None','size = min(left, 65536)','contents.extend(chunk)',
                           'self.verify(manager_reference, "management.result.json", 512 * 1024, document=True)'])
assert 'stdout_capture.pipe, 32768' in texts['manager'] and 'stderr_capture.pipe, 8192' in texts['manager']
assert 'pout,16384' in texts['observer'] and 'perr,8192' in texts['observer']
assert 'INPUT["_source_lines"] = view' in program
assert 'C.guardian_total!=(component?1u:4u)' in texts['S']
assert 'require_current_native_named_reservation(plan)' in texts['binder']
assert 'require_positive_named_capacity(candidate, selected)' in texts['manager']
small_plan=produce(chosen,split,small)
full_plan=produce(chosen,together,combined)
old=old_impl.require_current_native_named_reservation(small_plan)
assert old==old_mgr.require_positive_named_capacity(small_plan,small_plan['manager_limits'])
assert old['remaining_named_bytes']==0 and old['capacity_satisfied']
actual=old_impl.require_current_native_named_reservation(full_plan)
assert actual['required_named_bytes']==combined and actual['remaining_named_bytes']==0
refusal=expect_refused(old_impl.require_current_native_named_reservation,produce(chosen,together,combined-1),'POSITIVE_MANAGER_NAMED_JOINT_CAPACITY')
raw_only=sum(native_floors.values())+views['common_raw_bytes']
study=ref(HERE/'SCOPE.md',(HERE/'SCOPE.md').read_bytes())
result=dict(schema='g2-v1286-role-peak-overlap/1',state='SPLIT_RESERVATION_ACCEPTED_BY_EXISTING_SECTIONS',anchor=ledger,
   inputs=inputs,measured=proof,source_files=paths,required_order=sites,scope=study,prior_check=old,
   complete_declaration=actual,full_minus_one=refusal,split=split,together=together,owners=chosen,active_owner_names=active,
   four_compiled_total=small,selected_control_sum=combined,omitted_declarations=combined-small,
   four_native_plus_raw_input_copies_only=raw_only,all_formal_maxima_known=False,
   caveats=['Both sets are local numerical controls, without role launches, approvals or actual issuer signals. The original sections validate a given set of windows. They accept the same owner allocations split apart.',
       'On a successful full path the controller holds the three live original children at the barrier. The upstream process chain waits for their subtree. This is a source-derived dependency, not a record of live process overlap.',
       'The three Python transport and authority numbers are illustrative same-owner reservations for capture limits and a document plus a chunk. They are not simultaneous measured allocations or complete memory bounds.',
       'The four source-view numbers are a proxy obtained in four ordinary helpers. They price retained Python object graphs, not RSS. Additional work, outer controls, system buffers, independent decision process and other allocations remain outside.'],
   formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,role_starts=0,protected_writes=0,formal_approved_resources=a['formal_approved_resources'],
   actual_formal_overrun='UNKNOWN')
target=HERE/'split_windows.json'
body=encode(result)
if target.exists():assert target.read_bytes()==body
else:create(target,body)
print(json.dumps([ref(target,body),ref(Path(__file__),Path(__file__).read_bytes()),small,combined,combined-small,raw_only]))
