"""Compare raw W counters with the R52 limit and exercise only the exact scalar counter."""
import ast,base64
from collections import Counter
from types import SimpleNamespace
from types import MethodType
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
refs={}
ref1164=a['r56_V1164_required_T01_source_rows_and_R2']['report']
refs['reconciliation']=ref1164
basis=doc(ref1164)['sources']
current=doc(basis['V942'])
wfile,=[r for r in current['source_rows'] if Path(r['path']).name=='targeted_validator.py']
refs['worker']={k:wfile[k] for k in ('path','bytes','sha256')}
code=read(refs['worker']).decode('utf8')
tree=ast.parse(code)
def constant(name):
    n,=[v for v in tree.body if isinstance(v,ast.Assign) and getattr(v.targets[0],'id',None)==name]
    return ast.literal_eval(n.value)
def node(parent,name):
    item,=[v for v in parent.body if getattr(v,'name',None)==name]
    return item
path=ROOT.parent/'2026-11-17_r52'/'SOURCE_LOCK.json'
refs['R52_lock']=checked(path,constant('R52_LOCK_SHA'))
lock=doc(refs['R52_lock'])
refs['R52_budget'],=[r for r in lock['delivery_files'] if Path(r['path']).name=='R52_MINIMAL_RESOURCE_BUDGET.json']
budget=doc(refs['R52_budget'])
r1=budget['resources'][0]
assert r1['resource_id']=='R1' and r1['approved_maximum'] is None and r1['approval_status']=='PENDING'
maximum=r1['proposed_maximum']
cap=maximum['trace_callbacks']
assert cap==20480 and 'require(value <= original["proposed_maximum"][key], "FROZEN_RESOURCE_SCOPE_EXCEEDED")' in code
assert 'proposed = inputs["R52_MINIMAL_RESOURCE_BUDGET.json"]' in code
assert 'trace=rows[0]["approved_maximum"]["trace_callbacks"]' in code
run=ast.get_source_segment(code,node(tree,'run_worker'))
assert run.count('budget = Budget(')==1 and run.index('budget = Budget(')<run.index('for test_id, suffixes in CASE_VARIANTS:')
assert 'function(policy, budget, suffix)' in run
variants=[test+'/'+tag for test,suffixes in constant('CASE_VARIANTS') for tag in suffixes]
for test,_ in constant('CASE_VARIANTS'):
    assert 'return exercise(policy, budget,' in ast.get_source_segment(code,node(tree,'case_T'+test[-2:]))
target_case=node(node(tree,'Subject'),'trace')
body=ast.get_source_segment(code,target_case)
assert body.index('self.budget.take("trace")')<body.index('code is not self.main_code')
assert code.count('self.budget.take("trace")')==1 and 'sys.settrace(self.trace)' in code
v1002=doc(basis['V1002'])
samples={'V947':doc(v1002['sources'][7])['sources'][0],
         'V1127':a['r56_V1126_V1128_current_four_role_same_issuer_and_W']['actual_fixture'],
         'V1136':a['r56_V1136_V1137_same_issuer_postbirth_manifest_full_W']['actual_fixture']}
deps=a['r56_V1175_V1177_same_branch_control_and_stream_requests']['receipt']
refs['source_refs']=deps
deps=doc(doc(deps)['workload_refs'])
assert deps['worker_source']['sha256']==refs['worker']['sha256']
refs.update(workload=deps['payload'],fixture_budget=deps['workload_helper'])
fixture=read(refs['fixture_budget']).decode('utf8')
harness=read(refs['workload']).decode('utf8')
assert '"trace": 10000000' in fixture and 'budget = Budget()' in harness
assert 'target.exercise(policy, budget, test_id, suffix)' in harness
observations={}
for name,record in samples.items():
    original=doc(record)
    w=original['roles']['W']
    ss=w['streams']
    assert ss['stdout_EOF'] and ss['stderr_EOF'] and not base64.b64decode(ss['stderr_b64'],validate=True)
    frame=base64.b64decode(ss['stdout_b64'],validate=True)
    value=json.loads(frame)
    assert value==w['role_receipt'] and value['role']=='W'
    assert value['prefix']['file']==refs['worker']['path'] and value['prefix']['formal_role_main_called'] is False
    start=w['connected']['birth']
    stop=w['original_end']['terminal']
    assert all(start[k]==stop[k] for k in ('pid','created')) and int(stop['exited'])>int(start['created'])
    assert w['original_end']['original_closed'] and w['original_end']['exit_code']==0
    work=value['workload']
    assert work['formal_role_called'] is False and work['variants']==variants
    tally=work['budget']
    events=Counter()
    content=read(work['witness'])
    lines=list(map(json.loads,content.splitlines()))
    assert [row['variant_id'] for row in lines]==variants
    for row in lines:
        assert row['result']['status']=='PASS' and row['witness']['observation_complete']
        seq=row['witness']['events']
        assert [e['seq'] for e in seq]==list(range(1,len(seq)+1))
        events.update(e['event'] for e in seq)
    counts=dict(deterministic_fault_raises=events['INJECTED_FAILURE'],execution_variants=len(lines),
        synthetic_callback_invocations=events['SYNTHETIC_CALLBACK'],trace_callbacks=tally['trace'],
        persisted_milestones=sum(events.values()))
    assert (counts['deterministic_fault_raises'],counts['synthetic_callback_invocations'],counts['persisted_milestones'])==(
            tally['faults'],tally['callbacks'],tally['milestones'])==(37,66,1121)
    assert len(lines)==20 and len({v.split('/')[0] for v in variants})==14
    delta={key:maximum[key]-n for key,n in counts.items()}
    assert {k for k,n in delta.items() if n<0}=={'trace_callbacks'}
    observations[name]=dict(raw_source=record,original=start,exit=0,stdout_sha256=digest(frame),
                     witness=work['witness'],counts=counts,margin_to_R52=delta)
assert len({r['witness']['sha256'] for r in observations.values()})==1 and all(r['witness']['bytes']==128147 for r in observations.values())
assert len({r['original']['created'] for r in observations.values()})==3
# Exercise just the pinned callback accounting on an unselected synthetic code identity.
# No sys.settrace, target module, dispatcher, PID, oracle, or actual role invocation.
env={}
defs=[node(tree,'AdmissionError'),node(tree,'require'),node(node(tree,'Budget'),'take'),target_case]
exec(compile(ast.Module(body=defs,type_ignores=[]),refs['worker']['path'],'exec'),env)
counter=SimpleNamespace(limits={'trace':cap},used={'trace':0})
counter.take=MethodType(env['take'],counter)
dummy=SimpleNamespace(budget=counter,main_code=object(),operation_codes=(),observer_failure=None)
frame=SimpleNamespace(f_code=object())
for j in range(cap):
    assert env['trace'](dummy,frame,'call',None) is None
assert counter.used['trace']==cap and dummy.observer_failure is None
try:env['trace'](dummy,frame,'call',None)
except env['AdmissionError'] as error:
    assert str(error)=='RESOURCE_BUDGET_EXCEEDED' and dummy.observer_failure=='TRACE_OR_ORACLE_FAILURE'
    boundary=dict(accepted=cap,first_refusal=counter.used['trace'],issue=str(error),observer_failure=dummy.observer_failure)
else:raise AssertionError('expected fixed counter refusal')
amounts=[obs['counts']['trace_callbacks'] for obs in observations.values()]
assert amounts==[31856,32036,32116]
result=dict(schema='g2-v1201-archived-w-trace-ceiling/1',anchor=ledger,state='TRACE_GUARD_CONFLICT_IF_OBSERVED_COUNTS_RECUR',
       sources=refs,current_worker_path=refs['worker']['path'],R52_proposed_only=maximum,R52_approved=r1['approved_maximum'],
       archived_ordinary_results=observations,witness_bytes_equal=True,trace_counts=amounts,
       differences=[c-cap for c in amounts],spread=max(amounts)-min(amounts),counter_boundary=boundary,
       observed_maximum_not_upper_bound=max(amounts),resource_vote_ready=False,
       actual_formal_overrun='UNKNOWN',formal_R56_starts=0,formal_native_starts=0,formal_native_remaining=1,
       formal_dispatch_allowed=False,formal_28_54='NOT_RUN',new_experiment_starts=0,protected_writes=0,
       limits=['Only the aggregate W counter is recorded; the failing variant and distribution by frame are unknown.',
               'The three 128147-byte ordinary journals are byte-identical despite different global trace counts.',
               'The worker charges every delivered callback before its frame filter and uses one budget for the suite.',
               'The approved maximum remains null. The pinned R52 input limits a future value to 20480. A larger value alone would fail the source guard.',
               'Observed ordinary costs are not a formal worst-case bound. No approval, worker invocation or historical run was repeated.'])

target=HERE/'trace_guard.actual.json'
raw=encode(result)
if target.exists():assert target.read_bytes()==raw
else:create(target,raw)
print(json.dumps([ref(target,raw),ref(Path(__file__),Path(__file__).read_bytes()),amounts,boundary]))
