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

first=checked(ROOT/'G2_V1362_NATIVE_CROSS_OWNER_R6_BOUND_V1'/'distinct.json','3a744f4d8cc8544d91f7da66d69de2844fe8d064bb3fa98a501bdedf373a4a6b')
assert doc(first)['source']==native and doc(first)['policy']==policy_ref
import copy
from collections import Counter
from hashlib import sha256
U32=2**32-1;U64=2**64-1
width_time=-1.7976931348623157e308
assert len(json.dumps(width_time))==24
def literal(which):return ast.literal_eval(assignment(pt,which).value)
api_names=literal('PLATFORM_API_NAMES')
images=literal('PYTHON')
names=literal('FILES')
roles=literal('ROLES')
assert images==policy['python']['path'] and len(names)==8 and len(roles)==4
reserve=policy['supervision']['reserved_from_P']
prior_shape=doc(test['retired_normal_projection'])
assert prior_shape['source_sha256']!=native['sha256']
hints=prior_shape['hypotheses']
limits={name:hints[name[0]+'_native_cap'] for name in roles}
assert list(limits.values())==[240,192,191,128]
ctl=pick(pt,'controller')
def piece(name):
    return next(x for x in ctl.body if isinstance(x,ast.Assign)and body(x.targets[0])==name)

def try_memory(name,call,*args):
    try:call(*args)
    except lib.Refusal as exc:
        assert str(exc)==name,(name,str(exc))
        return str(exc)
    raise AssertionError(name)
class Sink:
    def __init__(self):
        self.parts=[]
        self.closed=False
    def write(self,b):
        assert not self.closed and type(b)is bytes
        self.parts.append(b)
        return len(b)
    def flush(self):assert not self.closed
    def close(self):assert not self.closed;self.closed=True
    def fileno(self):return -777
    def raw(self):return b''.join(self.parts)
def io(operation,f,*args):
    assert operation in ('write','write.flush','write.close','write.fsync')
    return f(*args)
def sync(n):assert n==-777
# Only invoke data formatting from the original functions. The selected suffix has no process operations.
suffix=[t for t in ctl.body if t.lineno>=1651]
assert isinstance(suffix[-1],ast.Return)
assert {body(n.func) for stmt in suffix for n in ast.walk(stmt) if isinstance(n,ast.Call)}=={
    'writer.event','writer.close_stream','writer.write','bytes','canonical','sorted'}
def build_function(name,args,statements):
    n=ast.parse('def '+name+'('+args+'):\n    pass').body[0]
    n.body=copy.deepcopy(statements)
    return ast.fix_missing_locations(n)
writer_node=copy.deepcopy(pick(pt,'Evidence'))
writer_node.body=[pick(writer_node,k)for k in ('write','event','close_stream')]
lib=module([pick(pt,k)for k in ('Refusal','need','canonical','p_control_wire_reservation','unwrap')]+[
    extract(pt,'Bus','send'),writer_node,build_function('tail',
      'writer,bus,meter,native,policy,me,children,jobs,memberships,reports,observed,exit_record,failure,local_ok',suffix)],
      dict(sys=NS(version='v'*128),json=json,os=NS(fsync=sync),io=io,PYTHON=images,SCENARIO=literal('SCENARIO')))
canonical=lib.canonical
config={'source':policy['source'],'_sha':'f'*64,'platform':policy['platform'],'run_id':'f'*64,
        'supervision':{**policy['supervision'],'supervisor_pid':U32},
        'resources':[None]*6+[{'approved_limit':{'frame_bytes':65536,'failure_reserve_bytes':0}}]}
nonce='f'*64
max_id={'pid':U32,'creation_ticks':U64,'image':images}
me=max_id
header=dict(run_id=config['run_id'],source_digest=native['sha256'],policy_digest=config['_sha'],windows_build=config['platform']['windows_build'],
            Python_version=lib.sys.version,process_arch='AMD64',controller=me)
count=dict(clock=20000,control=4,messages=1024,io=10000,read_bytes=33554432,native=240,polls=10000,payload=2097152)
zero_state='0'*64
class Meter:
    def __init__(self,role):
        self.role=role
        self.used=count.copy()
        self.actual=Counter()
        self.limits={'control':4}
    def take(self,n,amount=1):self.actual[n]+=amount
def new(actor):
    return NS(native=NS(meter=Meter(actor)),lock=threading.RLock(),identity=max_id,policy=config,nonce=nonce,sequence={})
def record(role,num,operation=None):
    # Width sentinels may dominate true values. They are never issued as system calls.
    return dict(api=operation or max(api_names,key=len),sequence=num,role=role,returned=U64,read_handle=U64,
            cleanup=False,admitted_monotonic=width_time,returned_monotonic=width_time,last_error=U32)
assert 'self.meter.used[\'native\'] + 96 < self.meter.limits[\'native\']' in body(extract(pt,'Native','call'))
assert "self.good('WriteFile'" in body(extract(pt,'Native','bytes_write'))
assert "self.native.bytes_write(" in body(extract(pt,'Bus','send'))
assert body(pick(pt,'resume')).count("'ResumeThread'")==1
assert "r['api'] == 'ResumeThread'" in body(pick(pt,'child_role'))
assert "len(raw).to_bytes(4, 'little') + raw" in body(extract(pt,'Bus','send'))
assert 'native.log[:]' in body(pick(pt,'child_role'))
def prefix(r):
    # Any seq up to the local cap fits three digits. Successful transmission consumes at least one non-cleanup native slot.
    return [record(r,999) for _ in range(limits[r]-97)]
def encode_messages():
    see={k:new(k)for k in roles}
    seen={}
    def add(tag,r,label,data,up=True):
        s=see[r]
        def take(fd,raw):
            assert len(raw)-4==int.from_bytes(raw[:4],'little')
            assert tag not in seen
            seen[tag]=(r,raw)
        s.native.bytes_write=take
        lib.send(s,1 if up else 2,label,data)
        return seen[tag][1]
    def boot(tag,role,child):
        return add(tag,role,'BOOTSTRAP',dict(child=max_id,role=child,P=me),False)
    def suspended(tag,role,child,job):
        return add(tag,role,'CHILD_SUSPENDED',dict(child=max_id,role=child,job=job,job_handle_in_parent=U64,parent=max_id,native_prefix=prefix(role)))
    def relay(tag,role,packet):
        return add(tag,role,'RELAY',dict(wire_hex=packet.hex(),relay_identity=max_id,
            descendant_resume_returned=False,resume_native_records=[record(role,999,'ResumeThread')],provenance='PINNED_CHILD_NATIVE_PREFIX'))
    boot('P_BOOT','P','H_s')
    h=suspended('H_CHILD','H_s','L_s','O')
    add('P_RESUME_L','P','RESUME',dict(role='L_s',identity=max_id),False)
    boot('H_BOOT_L','H_s','L_s')
    l=suspended('L_CHILD','L_s','W_s','I')
    hl=relay('H_RELAY_L','H_s',l)
    add('P_RESUME_W','P','RESUME',dict(role='W_s',identity=max_id),False)
    add('H_FORWARD_W','H_s','RESUME',dict(role='W_s',identity=max_id),False)
    boot('L_BOOT_W','L_s','W_s')
    w=add('W_READY','W_s','WORKER_READY',dict(phase='READY_WAITING',native_prefix=prefix('W_s')))
    lw=relay('L_RELAY_W','L_s',w)
    hw=relay('H_RELAY_W','H_s',lw)
    add('P_ARM','P','ARM_BARRIER',dict(worker=max_id),False)
    bar=add('H_BARRIER','H_s','HOST_BARRIER_LATCHED',dict(phase='NO_PROGRESS_REGION',child=max_id,native_prefix=prefix('H_s')))
    assert [q.native.meter.actual['control']for q in see.values()]==[4,6,3,1]
    received=[h,hl,hw,bar]
    unpacked=[lib.unwrap(json.loads(x[4:]),config)for x in received]
    assert [c for v,c in unpacked]==[[],['H_s'],['H_s','L_s'],[]]
    assert [t['event']for t,c in unpacked]==['CHILD_SUSPENDED','CHILD_SUSPENDED','WORKER_READY','HOST_BARRIER_LATCHED']
    return seen,received,unpacked
frames,received,unpacked=encode_messages()
sizes={k:len(v[1])for k,v in frames.items()}
sent=[packet for actor,packet in frames.values()if actor=='P']
role_writes={r:sum(len(raw)for act,raw in frames.values()if act==r) for r in roles}
assert len(frames)==14 and len(sent)==4
ctrl=lib.p_control_wire_reservation(config,Meter('P'))
assert ctrl>=sum(map(len,sent))

witness='NATIVE_CALL_WITNESS.jsonl'
lock='SOURCE_AND_PLATFORM_LOCK.json'
def archive(pair_bytes,caps=None):
    w=lib.Evidence.__new__(lib.Evidence)
    w.streams={n:dict(stream=Sink(),close_attempted=False) for n in names}
    w.meter=Meter('P')
    w.witness=w.streams[witness]['stream']
    w.prefix={'confirmed':0,'unknown':0}
    w.context=header.copy()
    w.records={}
    w.policy=config
    w.lock=threading.RLock()
    w.caps=caps or dict.fromkeys(names,total)
    context=eval(compile(ast.Expression(piece('lock_record').value),'<source context>','eval'),
        {'policy':config,'nonce':nonce,'sys':lib.sys,'me':me,'SCENARIO':literal('SCENARIO')})
    empty_width=len(canonical(dict(header,**context)))
    assert 0<empty_width<=4096
    context['original_policy_hex']='ab'*pair_bytes
    log=[record('P',j)for j in range(1,241)]
    # Each row occurs once. Order cannot enlarge these counters or change the sum.
    for z in log[:4]:w.event(dict(origin='P_NATIVE',record=z))
    w.write(lock,canonical(context))
    for z in log[4:]:w.event(dict(origin='P_NATIVE',record=z))
    reports=[]
    for raw,(v,sequence) in zip(received,unpacked,strict=True):
        reports.append({'provenance':'CHILD_PROTOCOL_STATEMENT','relay_chain':sequence,'record':v})
        w.event(dict(origin='P_RECEIVED_CHILD_FRAME',wire_hex=raw.hex(),record=v))
    kids=[dict(role=r,process=U64,identity=max_id,P_resume_permit_issued=True,exit_observed=True,exit_code=1,
        lifetime_memory=dict(peak_working=U64,current_working=U64,peak_commit=U64,current_private=U64))for r in roles[1:]]
    kids[0].update(thread=U64,input=U64,output=U64,error=U64,resumed=True)
    # 1 outside, 1 H, 3 L, 4 W, 1 controller and 3 children again at the barrier.
    groups=[dict(actual=False,expected=False,process_handle=U64,job_handle=U64,provenance='P_NATIVE_QUERY') for _ in range(13)]
    jobs={'R':U64,'I_query':U64,'O_query':U64}
    stop={'TERMINATION_REQUESTED':True,'TERMINATION_API_RETURNED':True,'error':None}
    status=dict(TERMINATION_REQUESTED=True,TERMINATION_API_RETURNED=True,PROCESS_EXIT_OBSERVED=True,
        JOB_EMPTY_CONFIRMED=True,CLEANUP_CONFIRMED=True,errors=[],abi_return_slot_recovery=[],
        readers=[dict(name=name,alive=False,handle=U64) for name in ('R58-H_s.err','R58-H_s')],
        job_final=dict(active=0,total=U32,limit_terminated=U32,pids=[],atomic_snapshot=False),
        P_OUTSIDE_R_CONFIRMED_BEFORE_CHILD=True)
    # Independent per-header overestimates, plus the sum of returned octets, with all EOF slots included.
    rx=[dict(operation='ReadFile',handle=U64,requested=U32,returned=U32,last_error=U32,payload_hex='UNKNOWN')for _ in range(236)]
    for item,packet in zip(rx[:4],received):item['payload_hex']+=packet.hex()
    tx=[dict(operation='WriteFile',handle=U64,requested=U32,returned=U32,original_payload_hex=packet.hex(),last_error=U32) for packet in sent]
    mock=NS(log=log,io_results=rx+tx,fatal=[],deadline_stop=False,stop_requests={U64:stop},owned={},pending={},quarantined=set())
    bus=NS(raw_out=b''.join(received),raw_err=b'',emergency=[])
    assert lib.tail(w,bus,w.meter,mock,config,me,kids,jobs,groups,reports,True,status,None,True)==0
    assert all(z['stream'].closed and z['close_attempted'] for z in w.streams.values())
    data={key:obj['stream'].raw() for key,obj in w.streams.items()}
    sizes={k:len(x) for k,x in data.items()}
    assert len(data[witness].splitlines())==245
    assert sizes[witness]==w.prefix['confirmed'] and w.prefix['unknown']==0
    assert sizes[lock]==empty_width+2*pair_bytes
    assert sum(sizes.values())==w.meter.actual['payload']
    assert data['stdout.raw']==b''.join(received) and data['stderr.raw']==b''
    assert len(json.loads(data['OWNERSHIP_LEDGER.json'])['explicit_IO_P'])==240
    return sizes,empty_width,{k:digest(v) for k,v in data.items()}
maximum=policy['cc01_profile']['raw_pair_max_bytes']
assert maximum==128000
artifacts,empty,sigs=archive(maximum)
limits_for_test={k:max(1,n) for k,n in artifacts.items()}
assert archive(maximum,limits_for_test)[0]==artifacts
shortfalls={}
for k,width in artifacts.items():
    if width==0:continue
    short=limits_for_test.copy()
    short[k]=width-1
    err='WITNESS_CAPACITY_OR_PREFIX_UNKNOWN' if k==witness else 'ARTIFACT_CAPACITY_UNPROVEN'
    shortfalls[k]=try_memory(err,archive,maximum,short)
used=sum(artifacts.values())
files_other=used-artifacts[lock]
liability=files_other+ctrl+sum(role_writes[r]for r in roles if r!='P')+reserve['payload']+1
assert ctrl>=role_writes['P']
def describe(pair):
    size,ctx,_=archive(pair)
    assert ctx==empty
    return dict(raw_pair=pair,inline=ctx+2*pair,P_artifacts=sum(size.values()),
        P_and_peer_request_shape=sum(size.values())+sum(role_writes.values()),
        including_S_and_minimum_stderr_and_control_reserve=liability+ctx+2*pair,
        signed_gap=liability+ctx+2*pair-total)

# Actual fragmentation identity: the same n returned bytes are reassembled exactly once.
fragmentation=[]
for raw in received:
    segment=raw[4:]
    n=len(segment)
    joined=segment[:1].hex()+segment[1:].hex()
    assert bytes.fromhex(joined)==segment and len(joined)==2*n
    fragmentation.append(dict(n=n,independent_upper=2*(n+n-1),reassembled=len(joined),avoided=2*(n-1)))
scope_conditions=['Ordinary in-memory width model, not an active resource plan. Native calls, Windows resources, real files for the candidate and approvals are not performed.',
   'Original P14 data-only FORMAT and final block. Field combinations intentionally overstate realizable values. Counter widths, ANSI-escaped version<=128, fixed path width and supplied policy supervision keys as specified. No out-of-band diagnostics, extra native return information or stderr bytes.',
   'Ordered 14-message successful exchange with 4 received frames. The fragment sum and 240 total P native positions apply to this path only. No first-failure proof.',
   'Neither per-file sufficiency in the operating system, pipe delivery, coverage of all producers, independent dispatch, nor timing was inferred. S is counted exactly once, the Manager is absent from the selected R6 estimate.']
def publish(result):
    dest=HERE/'normal.json'
    create(dest,encode(result))
    print(current(dest),result['projections'],result['B_H_after_selected_P'])
def summary():
    assert all(z<=65536 for z in [q-4 for q in sizes.values()])
    assert sizes['H_RELAY_L']==max(sizes.values())
    assert set(artifacts)==set(names) and len(shortfalls)==7
    assert archive(0)[1]==empty and maximum==128000
    assert len(canonical(record('P',999)))<=len(canonical(record('H_s',999)))
    assert sum(role_writes.values())==sum(sizes.values())
    return dict(schema='g2-v1363-p14-current-serialization/1',anchor=ledger,scope=current(HERE/'SCOPE.md'),verifier=current(Path(__file__)),
        state='CONDITIONAL_NORMAL_SHAPE_ALL_FILES_ALL_MESSAGES',policy=policy_ref,build=build_ref,
        P14=native,lower=first,retired_projection=test['retired_normal_projection'],caps=limits,counter_widths=count,
        assumed_version_escaped=128,synthetic_clock_chars=24,roles=roles,base_context=empty,
        head_counts=dict(H_CHILD=95,L_CHILD=94,W_READY=31,H_BARRIER=95),
        largest_header_record_with_lf=len(canonical(record('H_s',999))),
        draft_S_in_P=reserve['payload'],files=artifacts,shape_digests=sigs,witness_lines=245,
        P_ledger_header_slots=dict(read=236,write=4),wire_sizes=sizes,writes_by_owner=role_writes,
        pipe_P_reservation=ctrl,fragment_examples=fragmentation,
        B_H_after_selected_P=bound['contract']['B_H']-files_other-1,one_short=shortfalls,
        projections=[describe(x) for x in (0,12000,maximum)],limits=scope_conditions,
        actual_formal_overrun='UNKNOWN',formal_approved_resources=a['formal_approved_resources'],
        formal_native_starts=0,formal_native_remaining=1,role_starts=0,protected_writes=0,formal_dispatch_allowed=False)
if __name__=='__main__':publish(summary())
