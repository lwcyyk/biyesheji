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
ledger=checked(ROOT/"G2_V1361_PARTIAL_LEDGER_V1.json","7e307271f5a480f9d87e78d13a773e8a6bed699b2bac2f37950583d05d95679b")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1361'
assert prior['acceptance']['sha256']=='ffdb53bf8b4365c02fd73da677d0837ecbba26bf14bf5229bc71e684bcab43a1'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast,sys,threading
from types import SimpleNamespace as NS
assert __debug__
def current(p):return ref(p,p.read_bytes())
def pick(tree,key):return next(t for t in tree.body if getattr(t,'name',None)==key)
def assignment(tree,key):return next(t for t in tree.body if isinstance(t,ast.Assign) and any(getattr(x,'id',None)==key for x in t.targets))
def module(nodes,globs):
    exec(compile(ast.Module(nodes,type_ignores=[]),'<pinned accounting only>','exec',dont_inherit=True),globs)
    return NS(**globs)
def body(t):return ast.unparse(t)
def extract(src,cls,method):return pick(pick(src,cls),method)
route_ref=a['V1332_V1334_current_routes_and_R47_inputs']['native_route']
active=doc(route_ref)['selected_components']
instance=a['native_V1283_to_V1285_simultaneous_P14_source_views']['inputs']
test=doc(instance)
policy_ref=test['updated'][2]
policy=doc(policy_ref)
native=test['P14']
pt=ast.parse(read(native));bt=ast.parse(read(active['LateManagerPlan']))
build_ref=a['native_issuer_trace_guard_successor']['native_same_build']
supervisor=doc(build_ref)['builds']['S']
assert supervisor['binary']['sha256']==active['S']['sha256']==policy['supervision']['supervisor_source_sha256']
assert policy['source']['sha256']==native['sha256']
for who in ('S','PositiveManager','LateManagerPlan'):read(active[who])
S=read(supervisor['source']).decode()
r7=a['native_V1342_to_V1346_terminal_order_and_reservation']
bound=doc(r7['installed_floor'])
assert bound['installed']['Manager']==active['PositiveManager'] and not policy['approved']
assert all(row['approved_limit']is None for row in policy['resources'])
assert policy['resources'][5]['original_name']=='actual total cumulative payload write-byte ceiling'
assert policy['roles']==list(ast.literal_eval(assignment(pt,'ROLES').value))
scope=a['native_V1347_V1348_P14_success_content_floor']
floors=doc(scope['counter'])
joined=doc(scope['independent'])
assert floors['source']==native and floors['selected_floor']==joined['selected_P_minimum']==230363
assert bound['contract']=={'global_limit':2097152,'A':655360,'B_H':1441792}
total=bound['contract']['global_limit']
assert 'sum(limits[5]["per_role"].values()) <= limits[5]["joint_payload_bytes"] <= 2097152' in read(native).decode()

reserve=policy['supervision']['reserved_from_P']
assert reserve['payload']==775000 and 'n<C.write_cap)return fail("SUPERVISOR_PRICED_FROM_P"' in S
p=module([pick(pt,k)for k in ('Refusal','need','Meter')],{'threading':threading,'INPUT':{'calls':0,'bytes':0}})
b=module([assignment(bt,k)for k in ('OWNER_FIELDS','MANAGER_TRANSPORT_OWNER','MANAGER_RAW_STREAM_RESERVE','MANAGER_TERMINAL_RECORD_CAP')]+
  [pick(bt,k)for k in ('require','local_retention','require_manager_receipt_reservation','require_manager_transport_reservation')],{})
assert 'self.native.bytes_write(' in body(extract(pt,'Bus','send'))
assert "self.meter.take('payload', len(raw))" in body(extract(pt,'Native','bytes_write'))
for name in ('write','event'):
    assert "self.meter.take('payload', len(data))" in body(extract(pt,'Evidence',name))
child=body(pick(pt,'child_role'))
for event in ("'CHILD_SUSPENDED'","'WORKER_READY'","'HOST_BARRIER_LATCHED'","'RELAY'"):
    assert 'bus.send(handles[1], '+event in child
assert "writer.write('stdout.raw', bytes(bus.raw_out))" in body(pick(pt,'controller'))
events=floors['frame_content_floors']
trace=[]
per_role={k:0 for k in policy['roles']}
for t,order in zip(events,[['H_s'],['L_s','H_s'],['W_s','L_s','H_s'],['H_s']],strict=True):
    assert len(order)==t['relay_depth']+1 and t['bytes_each_hop'][-1]==t['outer_wire']
    for j,(role,num) in enumerate(zip(order,t['bytes_each_hop'],strict=True)):
        trace.append(dict(event=t['event'],hop=j+1,role=role,bytes=num))
        per_role[role]+=num
per_role['P']=sum(floors['selected_bytes']['components'].values())
assert per_role['H_s']==floors['selected_bytes']['raw']==36017
peers=sum(q['bytes']for q in trace)
assert peers==50742 and len(trace)==7
def meter(role,maximum):
    # The two empty vectors are counters only. No grant or runnable resource object is constructed.
    vector={r:{k:w+1 for k,w in reserve.items()if k!='payload'} for r in per_role}
    rows=[{'approved_limit':vector},{'approved_limit':{r:{} for r in per_role}},{'approved_limit':None},{'approved_limit':None},{'approved_limit':None},
          {'approved_limit':{'per_role':{role:maximum}}}]
    return p.Meter({'resources':rows,'supervision':policy['supervision'],'external_start_monotonic':0},role)
def denied(action,error,kind=ValueError):
    try:action()
    except kind as exc:
        assert str(exc)==error,repr(exc)
        return str(exc)
    raise AssertionError(error)
checks={}
for role,bill in per_role.items():
    chunks=[row['bytes'] for row in trace if row['role']==role] if role!='P' else list(floors['selected_bytes']['components'].values())
    cap=bill+(reserve['payload'] if role=='P' else 0)
    def replay(limit):
        m=meter(role,limit)
        for x in chunks:m.take('payload',x)
        assert m.limits['payload']==m.used['payload']==bill
    replay(cap)
    checks[role]=dict(selected=bill,including_supervisor=cap,one_short=denied(lambda:replay(cap-1),'RESOURCE_BUDGET_EXCEEDED/payload',p.Refusal))
# The result and the UNKNOWN file use separate slots under the installed binder.
C=b.MANAGER_TERMINAL_RECORD_CAP
M=2*C+b.MANAGER_RAW_STREAM_RESERVE
assert M==bound['manager']['mandatory']
def check_bound(w,budget):
    row={k:0 for k in b.OWNER_FIELDS}
    row['instances']=1
    limits={'R6':{'write_bytes':budget},'R7':{'retained_bytes':M},
       'R2':{**row,'owners':{'manager':{**row,'write_bytes':w},b.MANAGER_TRANSPORT_OWNER:row}}}
    b.require_manager_receipt_reservation({'manager_limits':limits,'r7_manager_unknown_reserve_bytes':C})
    b.require_manager_transport_reservation(limits)
check_bound(M+1,M+1)
checks['manager']=dict(minimum=M+1,
    ack=denied(lambda:check_bound(M,M+1),'LATE_PLAN_MANAGER_RECEIPT_WRITE_RESERVE'),
    joint=denied(lambda:check_bound(M+1,M),'LATE_PLAN_JOINT_TRANSPORT_RESERVATION'))
selected=per_role['P']+peers
p_all=selected+reserve['payload']
integrated=p_all+M+1
assert integrated==2145642 and integrated-total==48490
assert total-selected-(M+1)==726510
account=dict(ceiling=total,selected_P_files=per_role['P'],child_writes=peers,distinct_P_and_children=selected,
             S_in_P=reserve['payload'],subtotal_with_S=p_all,room_without_manager=total-p_all,
             installed_manager_with_ack=M+1,combined_if_additive=integrated,conditional_gap=integrated-total,
             max_disjoint_additional_S_after_manager=total-selected-M-1,max_new_manager_with_S=total-p_all,
             if_only_four_files_and_S_and_manager=per_role['P']+reserve['payload']+M+1,
             selected_only_gap_without_S=selected+M+1-total)

result=dict(schema='g2-v1362-native-distinct-request-ledgers/1',anchor=ledger,scope=current(HERE/'SCOPE.md'),verifier=current(Path(__file__)),
    state='P14_PEER_SENDS_CHANGE_SELECTED_ADDITIVE_R6_FEASIBILITY',route=route_ref,source=native,inputs=instance,policy=policy_ref,
    binder=active['LateManagerPlan'],manager=active['PositiveManager'],supervisor=supervisor['source'],build=build_ref,previous=scope['counter'],
    independent=scope['independent'],installed=r7['installed_floor'],per_role=per_role,requests=trace,boundaries=checks,
    selected=account,actual_formal_overrun='UNKNOWN',
    limitations=['P14 success lower bounds plus installed Manager admission minima under additive disjoint owner accounting. Distinct reservation is an explicit scenario. The SDK checks manager limits and the P14 source independently checks its four roles.',
        'S is counted once in the unsigned P vector. This is not a claim of an immutable minimum for S. No R7 fee is added again. Aggregation concerns the requested allocations, not simultaneous actual consumption.',
        'Four P files only. Omits the inline source document and three other files, downward messages, direct control, Observer, pipe and other terminal charges. A one-short test is local to its counter, not a full input.'],
    role_starts=0,protected_writes=0,formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,
    formal_approved_resources=a['formal_approved_resources'])
target=HERE/'distinct.json'
create(target,encode(result))
print(current(target),account)
