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
ledger=checked(ROOT/"G2_V1350_PARTIAL_LEDGER_V1.json","20d873d67cfcd5c4c3ad309b3942236b58c3060aca1ec3b7fefd0da7f795f498")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1350'
assert prior['acceptance']['sha256']=='55ed3fb7d96d22b59b93590b5ccc52eb5201c9d155936a46284b31b6bf99141d'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

from collections import Counter
from copy import deepcopy
import ast
assert __debug__
idx=a['V1332_V1334_current_routes_and_R47_inputs']
receipt=doc(idx['independent'])
assert receipt['R47_drafts']==idx['r47_drafts']
lock,catalogue,policy=[doc(t) for t in idx['r47_drafts']]
assert all(t.get('approved') is False and t['execution_authorized'] is False for t in (lock,catalogue,policy))
assert not any(t['approved_maximum'] for t in policy['resources'])
assert policy['driver_execution_lock']==idx['r47_drafts'][0] and policy['runtime_origin_lock']==idx['r47_drafts'][1]
base=a['r47_V1174_current_read_and_conditional_retention']
prior47=doc(base['receipt'])
old=read(prior47['source']).decode()
price=read(base['checker']).decode()
assert digest(price.encode())=='35f4feda7378d593f2801dbcc0ea842a4ec106cd17e85083ba05d026dcf9c573'
before=a['r47_V1200_R997_resource_decision_inputs']
decision=doc(before['review'])
q=doc(receipt['stdout'])
assert q['measured']==receipt['measured']
supervisor=q['supervisor']
raw=read(supervisor)
s=raw.decode('utf8')
tree=ast.parse(s)
assert supervisor['sha256']==policy['supervisor_sha256']==catalogue['supervisor_sha256']
driver=checked(Path(policy['driver_path']),catalogue['driver_sha256'])
assert supervisor['path'] in s and driver['path'] in s and driver['sha256'] in s
delta=[v.split(' = ')[0] for v,o in zip(s.splitlines(),old.splitlines(),strict=True) if v!=o]
assert sorted(delta)==['DRIVER','DRIVER_SHA','SUPERVISOR']
runtime=catalogue['files']
assert len(runtime)==154 and sum(t['bytes']for t in runtime)==47727750
assert len({Path(r['path']) for r in runtime})==len({r['identity'] for r in runtime})==154
assert len(q['sources'])==171
assert sum('system_metadata_buffer_requests' in r for r in q['sources'])==22
assert sum(t['kind']=='runtime' for t in q['sources'])==154
assert len(q['sources'])==receipt['measured']['files_opened']
source=dict(current_unsigned_policy=idx['r47_drafts'][2],current_catalogue=idx['r47_drafts'][1])
fixed=receipt['fixed_sites']
assert all(receipt['measured'][k]==v+receipt['control_sites'][k]for k,v in fixed.items())
# Only reuse the previously hashed expression and pure model definitions, with the current input rows.
def part(start,end):
    first=price.index(start)
    return price[first:price.index(end,first)]
def evaluate(start,end):
    exec(compile(part(start,end),'<pinned V1174 arithmetic>','exec'),globals())
evaluate('prior_inputs={}','prior_source=read')
evaluate('scripts={915:',"runtime=catalogue['files']")
assert prior_inputs==prior47['basis']
evaluate("varying=['policy'","# Read both V1070")
body=read(decision['refs']['normal_original'])
frames=[json.loads(line) for line in body.splitlines()]
opening,closing=frames[0],frames[-1]
assert opening['stage']=='ADMITTED' and closing['stage']=='FINAL_RECEIPT'
assert all(n['seq']==i for i,n in enumerate(frames,1))
assert all(x['sha256']==y['previous_sha256'] for x,y in zip(frames,frames[1:]))
assert all(x['sha256']==digest(json.dumps({k:v for k,v in x.items() if k!='sha256'},sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode()) for x in frames)
evaluate("params=terminal.model_path","# Widths on current R997")
shape=admit.byte_envelope(opening,caps,controls,len(runtime),system_upper,names,columns)
evaluate("fees=samples.sample_caps","assert peak(summary)")

# Isolate the wait, sample and witness functions. All native and file bindings are inert in this namespace.
import hashlib
from types import SimpleNamespace as NS
def pick(tree,k):return next(x for x in tree.body if getattr(x,'name',None)==k)
def pieces(name,keys):
    node=deepcopy(pick(tree,name))
    node.body=[pick(node,n)for n in keys.split()]
    return node
fields=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None)=='IO_FIELDS')
def counters():return NS(**dict.fromkeys(fields,0))
def memory():return NS(PeakWorkingSetSize=4096,WorkingSetSize=4096,PrivateUsage=4096,PeakPagefileUsage=4096)
mock=NS(byref=lambda v:v,sizeof=lambda v:1)
fn=dict(ctypes=mock,LARGE_INTEGER=lambda:NS(value=0),DWORD=lambda:NS(value=0),IO_FIELDS=fields,IO_COUNTERS=counters,
        PROCESS_MEMORY_COUNTERS_EX=memory,JOBOBJECT_BASIC_AND_IO_ACCOUNTING_INFORMATION=lambda:NS(IoInfo=counters(),BasicInfo=NS(ActiveProcesses=1,TotalProcesses=1)),
        JOBOBJECT_EXTENDED_LIMIT_INFORMATION=lambda:NS(PeakJobMemoryUsed=4096,PeakProcessMemoryUsed=4096),
        READ_SECONDS=115,WORK_SECONDS=90,HARD_SECONDS=120,CLEANUP_API_RESERVE=32,
        os=NS(fsync=lambda n:None),hashlib=hashlib,json=json)
nodes=[pick(tree,n) for n in ('AdmissionError','require','canonical','require_t20_terminal_api_headroom')]
nodes.extend([pieces('DeadlineController','now elapsed_ticks remaining_ticks admit wait_ms'),
          pieces('JobController','accounting terminate'),pieces('ChildProcessController','wait terminate_owned'),
          pieces('OutputController','__init__ confirmed sequence head append drain'),
          pieces('ResourceObserver','process_snapshot sample')])
body_loop,=[n for n in ast.walk(pick(tree,'supervise')) if isinstance(n,ast.While) and ast.unparse(n.test)=='not child.exited']
nodes.append(ast.parse('def outer_loop(child,job,deadline,output,observer,policy):\n    pass').body[0])
nodes[-1].body=[body_loop]
exec(compile(ast.fix_missing_locations(ast.Module(nodes,type_ignores=[])),'<memory loop>', 'exec'),fn)
class Clock:
    def __init__(self,first,success_at):
        self.tick=first
        self.target=success_at
        self.log=Counter()
        self.waits=[]
        self.counts=self.log
        self.max_calls=8192
    def check(self,name,*args,cleanup=False):
        self.log[name]+=1
        if name=='QueryPerformanceCounter':
            args[0].value=self.tick
            self.tick+=1
        else:assert name in ('GetProcessIoCounters','K32GetProcessMemoryInfo','QueryInformationJobObject','GetExitCodeProcess','TerminateJobObject')
    def call(self,name,*args,cleanup=False):
        self.log[name]+=1
        if name=='PeekNamedPipe':return True,0
        assert name=='WaitForSingleObject'
        self.waits.append(args[1])
        self.tick+=args[1]*10000
        return (0 if len(self.waits)==self.target else 258),0
class IO:
    uncertain_serialized=0
    persisted_serialized=0
    def call(self,name,action,f,*args,**kwargs):return f(*args)
def exercise(target,initial=1_000_000):
    clk=Clock(10_000_000+initial,target)
    timed=fn['DeadlineController']()
    timed.api=clk;timed.start=10_000_000;timed.frequency=10_000_000
    config={'_explicit_io':IO(),'observer':{'max_samples':128,'max_drain_chunks':4,'poll_ms':1000},
        'resources':[None]*4+[{'approved_maximum':{'child_peak_working_set_bytes':268435456,'supervisor_peak_working_set_bytes':268435456}}],
        'evidence':{'witness_bytes':524288,'failure_reserve_bytes':98304,'max_record_bytes':98304}}
    stream=fn['OutputController'](clk,timed,config)
    stream.stream=NS(write=len,flush=lambda:None,fileno=lambda:0)
    stream.handles={'stdout_read':1,'stderr_read':2}
    parent=fn['ResourceObserver']()
    parent.samples=0;parent.first=parent.last=None;parent.last_good_memory={}
    parent.api=clk;parent.deadline=timed;parent.policy=config;parent.parent=0
    job=fn['JobController']();job.api=clk;job.handle=3;job.termination_requested=False
    child=fn['ChildProcessController']()
    child.api=clk;child.process=4;child.job=job;child.exited=False;child.resumed=True;child.member=True
    state='UNFINISHED'
    try:
        stream.append('RESOURCE_BEFORE',parent.sample(child,job))
        start=sum(clk.log.values())
        fn['outer_loop'](child,job,timed,stream,parent,config)
        assert child.exited
        at_return=sum(clk.log.values())
        stream.append('RESOURCE_AFTER_EXIT',parent.sample(child,job,after_exit=True))
        state='AFTER_EXIT_SELECTED_ONLY'
    except fn['AdmissionError'] as exc:
        state=str(exc)
    after=sum(clk.log.values())
    return dict(target=target,outcome=state,waits=len(clk.waits),zero_waits=clk.waits.count(0),first_wait_ms=clk.waits[0],
        relative_end_tick=clk.tick-timed.start,samples=parent.samples,selected_work=after,calls=dict(clk.log),sample_bytes=stream.confirmed,
        before_cutoff=clk.tick-timed.start<900000000,termination_requested=job.termination_requested)
results=[exercise(t)for t in (1,2,90,115,126,127,128)]
zero=exercise(128,900000000-9999)

assert all(row['before_cutoff'] and not row['termination_requested'] for row in results+[zero])
assert all(row['samples']==row['target']+2 and row['selected_work']==29+23*row['target'] for row in results[:5])
assert all(x['outcome']=='SAMPLE_LIMIT'and x['samples']==128 for x in [*results[-2:],zero])
assert results[4]['samples']==128 and results[4]['zero_waits']==36 and zero['zero_waits']==127
assert zero['first_wait_ms']==0 and zero['relative_end_tick']<900000000
def room(x):
    try:fn['require_t20_terminal_api_headroom'](NS(counts={'prefix':x},max_calls=8192),270)
    except fn['AdmissionError'] as exc:
        assert str(exc)=='T20_PARENT_QPC_ALLOWANCE'
        return str(exc)
    return 'SLOT_ARITHMETIC_ONLY'
edge=8192-32-278
assert room(edge)=='SLOT_ARITHMETIC_ONLY' and room(edge+1)=='T20_PARENT_QPC_ALLOWANCE'
def cost_at(n):
    micro=29+23*n
    minimum=clock_upper+micro+278+32
    return dict(waits=n,selected_calls=micro,total_with_preflight_T20_and_cleanup=minimum,remaining=8192-minimum,
                status=room(clock_upper+micro))
timing=dict(period_ms=1000,frequency=10_000_000,outer_start=10_000_000,first_elapsed=1_000_000,
    ticks_per_qpc=1,repeat_cost=23,selected_cases=results,last_9999_ticks=zero,readback_slot_boundary=edge,
    last_wait_count_if_preflight_at_upper_excluding_other_costs=(edge-clock_upper-29)//23,
    selected_projections=[cost_at(n)for n in (90,115,116,126)])
assert timing['last_wait_count_if_preflight_at_upper_excluding_other_costs']==115
assert timing['selected_projections'][-1]['remaining']==-236
assert max_inner==512076 and peak(summary)==420273 and peak(summary)<nonfinal_room and max_final<reserve
assert peak(wider)>nonfinal_room and limit==128
def current_ref(path):return ref(path,path.read_bytes())
proj=dict(prior47['selected_slot_reservations'])
scope_notes=[
  'Only 154 currently bound inputs and the V1334 ordinary read sites were observed physically. Seven control files <=2 MiB, paths <=10 components and 50 extra read attempts define the conditional upper case.',
  'V914-V919 narrow branch and numeric shape assumptions retained. This is supervisor witness space only. Driver failure, larger diagnostics, external receipts and persistence errors still need coverage.',
  'The model counts existing R1266 predicates and serialized samples with in-memory I/O, two silent pipes and a deterministic clock. It is not a measurement of real wait resolution or reachable Windows scheduling.',
  'Timing arithmetic omits process creation, earlier witness records, EOF settlement, setup, raw frames and other owners. A positive residual is not permission. The projected 236-call deficit combines upper slots and is not evidence of actual overrun.',
  'Only review values, never authorization or a request to execute. No per-field approval supplied. Every historical UNKNOWN retained.']
updated=deepcopy(decision['candidate_numbers'])
assert sum(len(v)for v in updated.values())==36
updated['R2'].update(pre_qpc_runtime_files=154,pre_qpc_runtime_source_bytes=47727750)
assert (updated['R2']['pre_qpc_io_attempts'],updated['R2']['pre_qpc_read_requested_bytes'])==(8192,67108864)
assert updated['R7']['supervisor_witness_bytes']==524288
assert all(r['approved_maximum'] is None for r in policy['resources'])
policy_review=dict(schema='r47-current-review-only/1',source=before['review'],measured_dimensions=['pre_qpc_runtime_files','pre_qpc_runtime_source_bytes'],
     based_on_old_draft_except_these_two_fields=updated,limits={**before['limits'],
        'R2':'Preflight counts and witness revalued. Rolling API headroom for all approved sample paths remains open. Driver fields inherited as hypotheses only.',
        'R8':'The real floor-to-integer wait expression can request zero ms repeatedly on the selected synthetic monotonic clock. 128 samples do not follow from the ideal 1 s waiting argument.'},
     closed=False,execution_authorized=False,automatic_retries=0,approval_record=None,formal_approved_resources=a['formal_approved_resources'])
def report():
    request=HERE/'resource_inputs.review_only.json'
    create(request,encode(policy_review))
    notes=dict(schema='g2-v1358-r47-current-coupled-cost-review/1',anchor=ledger,state='R1266_CONDITIONAL_WITNESS_FITS_POLL_AND_JOINED_API_OPEN',
       scope=current_ref(HERE/'SCOPE.md'),program=current_ref(Path(__file__)),supervisor=supervisor,driver=driver,control=idx['r47_drafts'],
       actual=idx['independent'],raw=receipt['stdout'],original=base['receipt'],original_checker=base['checker'],reused=prior_inputs,
       retained_normal=decision['refs']['normal_original'],changed_top_level_fields=delta,review=current_ref(request),
       verified_runtime=receipt['checks'],actual_meter=receipt['measured'],conditional_preflight=read_scope,fixed_widths=maxima,
       path_readback=params,admitted=shape,branches=summary,final=branches,nonfinal_peak=peak(summary),success_and_failure_reserve=reserve,
       nonfinal_room=nonfinal_room,nonfinal_slack=nonfinal_room-peak(summary),final_peak=max_final,final_slack=reserve-max_final,
       conditional_total=max_inner,conditional_room=524288-max_inner,no_clock_subtraction=peak(wider),timing=timing,
       decisionable_complete=False,limits=scope_notes,formal_native_starts=0,formal_native_remaining=1,formal_R47_starts=0,
       formal_dispatch_allowed=False,formal_approved_resources=a['formal_approved_resources'],actual_formal_overrun='UNKNOWN',
       protected_writes=0,role_starts=0,automatic_retries=0)
    dest=HERE/'reconciliation.json'
    create(dest,encode(notes))
    print(current_ref(dest),notes['review'],notes['nonfinal_slack'],notes['final_slack'],timing['selected_projections'])
if __name__=='__main__':report()
