"""Offline terminal and budget predicate tests. No process originals, writes to protected paths or decisions."""
import ast
from types import SimpleNamespace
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
ledger=checked(ROOT/"G2_V1173_PARTIAL_LEDGER_V1.json","c059528b3f2f016f42aacf99ed04893466ecefc5dceb3cf08ce6989bf2c07349")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1173'
assert prior['acceptance']['sha256']=='c0567c991a019e54a254a9ae55580d42b2416b0f335c380cc62c82703651b67c'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError('assertions required')
source=a['native_V1150_current_console_draft_and_ordinary_source_window']['source_route']
components=doc(source)['selected_components']
pins={name:{k:components[name][k] for k in ('path','bytes','sha256')}
      for name in ('PositiveManager','LateManagerPlan','AuthorityTerminalObservation','AuthorityCycle')}
costs=a['native_V1100_V1101_current_terminal_and_outer_reservations']
current=doc(costs['witness'])
width_ref=a['native_V1169_V1170_conditional_finalization_cost']['result_readback']
width=doc(width_ref)
assert costs['candidate']['sha256']==pins['LateManagerPlan']['sha256']
assert width['evidence']['manager']['sha256']==pins['PositiveManager']['sha256']
cycle=read(pins['AuthorityCycle']).decode('utf8')
assert 'TERMINAL_ROLES = ("observer", "issuer", "entry")' in cycle
def definitions(name,functions,constants=(),initial=None):
    source_bytes=read(pins[name])
    tree=ast.parse(source_bytes)
    defs=[n for n in tree.body if (isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name in functions) or
          (isinstance(n,ast.Assign) and len(n.targets)==1 and getattr(n.targets[0],'id',None) in constants)]
    assert len(defs)==len(functions)+len(constants)
    env=dict(initial or {})
    exec(compile(ast.Module(body=defs,type_ignores=[]),pins[name]['path'],'exec'),env)
    return env,tree

terminal,_=definitions('AuthorityTerminalObservation',('require','OriginalTerminalObservation'),('ROLES','MAX_WAIT_MS'))
roles=terminal['ROLES']
assert roles==('observer','issuer','entry')
# Test at the deadline on a synthetic monotonic nanosecond clock. The SDK is not loaded.
def projection(stop,which):
    deadline=30_000_000_000
    tick=[deadline-3_500_000]
    waits=[]
    calls=[]
    handles={k:SimpleNamespace(value=j,closed=False,role=k) for j,k in enumerate(roles,1)}
    births={k:dict(pid=j) for j,k in enumerate(roles,1)}
    def wait(h,ms,*,tail):
        assert tail and h is handles[h.role]
        waits.append(dict(role=h.role,ms=ms))
        if h.role==which and stop=='timeout':return False
        if h.role==which and stop=='at_wait':tick[0]=deadline
        return True
    def fingerprint(h,b):
        calls.append(h.role)
        return {'fixture':True,'pid':b['pid']}
    def code(h):
        if h.role==which and stop=='at_exit':tick[0]=deadline
        return 0
    fake=SimpleNamespace(wait=wait,terminal_fingerprint=fingerprint,exit_code=code,
                         budget=SimpleNamespace(tail_until_ns=deadline))
    meter=terminal['OriginalTerminalObservation'](SimpleNamespace(moment_ns=lambda:tick[0]),fake,handles,births,
                                                   lambda b:0<b['pid']<4)
    report=meter.observe_once(deadline)
    expected=list(roles) if not which else list(roles[:roles.index(which)])
    assert list(report['terminals'])==expected and report['incomplete_role']==which
    if which:
        assert report['state']=='UNKNOWN_ORIGINALS_RETAINED'
        assert report['issue']==('WAIT_TIMEOUT' if stop=='timeout' else 'TAIL_DEADLINE')
        assert (which in calls)==(stop=='at_exit')
    else:assert report['state']=='ALL_ORIGINAL_TERMINALS_OBSERVED_HANDLES_HELD'
    assert all(w['ms']==3 for w in waits) and all(not h.closed for h in handles.values())
    assert meter.spent is True
    return dict(boundary=stop,role=which,state=report['state'],issue=report['issue'],
                simulated_queries=calls,confirmed=expected,held=list(handles),waits=waits)
tests=[projection('early',None)]+[projection(mode,role) for role in roles for mode in ('timeout','at_wait','at_exit')]
# Intercept the call to Event.wait, without allocating a thread or a real event.
class Intercept(Exception):pass
class InertEvent:
    def wait(self,*args,**kw):
        assert not args and not kw
        raise Intercept()
def stop_record(*args,**kw):raise OSError('offline failure')
messages=[]
values=[]
def collect(path,value):values.append(value)
def emit(message,*,flush):
    assert flush
    messages.append(message)
env,tree=definitions('PositiveManager',('retained_report','drain_manager_capture_in_custody'),
                       initial=dict(threading=SimpleNamespace(Event=InertEvent),DIRECTORY=Path('.'),
                                    record=collect,print=emit,json=json))
sites={}
for n in ast.walk(tree):
    if isinstance(n,ast.Call) and getattr(n.func,'id',None)=='retained_report':
        val=n.args[0]
        if isinstance(val,ast.Constant):sites[val.value]=n.lineno
        else:assert isinstance(val,ast.Name) and val.id=='finalization_issue'
    if isinstance(n,ast.Assign) and any(getattr(k,'id',None)=='finalization_issue' for k in n.targets):
        sites[ast.literal_eval(n.value)]=n.lineno
assert len(sites)==10
report_shapes={}
for reason,line in sorted(sites.items()):
    for fail in (False,True):
        values.clear()
        messages.clear()
        env['record']=stop_record if fail else collect
        try:env['retained_report'](reason)
        except Intercept:pass
        else:raise AssertionError('expected an unbounded wait invocation')
        assert len(messages)==1 and len(values)==int(not fail)
        assert json.loads(messages[0])=={'state':'UNKNOWN_RETAINED_NO_RETRY','reason':reason}
        report_shapes[reason]=dict(line=line,stdout_ascii_with_CRLF=len(messages[0].encode('ascii'))+2,
                                    record_success_and_failure_both_request_untimed_wait=True)
for pending in (False,True):
    capture=SimpleNamespace(drain=lambda:None)
    try:env['drain_manager_capture_in_custody'](capture,SimpleNamespace(pending=object() if pending else None))
    except Intercept:assert pending
    else:assert not pending
# Probe the original arithmetic predicates in isolation. No live input document is created.
guards,_=definitions('LateManagerPlan',('require','local_retention','retention_proof','require_retention',
        'require_native_joint_bh','require_manager_receipt_reservation'),
        ('MANAGER_RAW_STREAM_RESERVE','MANAGER_TERMINAL_RECORD_CAP','AUTHORITY_AND_MANAGER_KNOWN_OUTER_RESERVE','BH_NONLOCAL_GROUPS'))
cap=guards['MANAGER_TERMINAL_RECORD_CAP']
outer=guards['AUTHORITY_AND_MANAGER_KNOWN_OUTER_RESERVE']
groups=current['six_nonlocal_groups_in_current_selected_cap_scenario']
ml=current['selected_manager_local_retention_bytes']
ol=current['selected_observer_local_retention_bytes']
total=ml+ol+sum(groups.values())
assert total==current['selected_joint_retention_bytes'] and cap==524288 and groups['authority_and_outer_records']==outer
def joint(n,outer_amount):
    return guards['require_native_joint_bh'](
        dict(joint_retained_bytes=n,nonlocal_retained_bytes={**groups,'authority_and_outer_records':outer_amount}),
        {'R7':{'retained_bytes':ml}},{'R7':{'retained_bytes':ol}})
def local(n):
    guards['require_manager_receipt_reservation'](dict(manager_limits={'R7':{'retained_bytes':ml},
        'R2':{'owners':{'manager':{'write_bytes':ml+1}}}},r7_manager_unknown_reserve_bytes=n))
def refused(f,*args):
    try:f(*args)
    except ValueError as e:return str(e)
    raise AssertionError('expected refusal')
reference=current['historical_B_H_reference_bytes']
control=dict(at_selected_capacity=joint(total,outer),one_under=refused(joint,total-1,outer),
             at_historical_reference=refused(joint,reference,outer),
             replace_outer_cap_with_positive_shape=refused(joint,total,outer-cap+width['positive_upper_bytes']),
             replace_unknown_cap_with_compact_error=refused(local,width['compact_guard_error_upper_bytes']))
local(cap)
assert control['one_under']==control['at_historical_reference']=='NATIVE_BH_JOINT_CAPACITY'
assert control['replace_outer_cap_with_positive_shape']=='LATE_PLAN_KNOWN_AUTHORITY_AND_MANAGER_OUTER_RESERVE'
assert control['replace_unknown_cap_with_compact_error']=='LATE_PLAN_MANAGER_UNKNOWN_RECEIPT_RESERVE'
result=dict(schema='g2-v1176-native-conditional-terminal-controls/1',
    state='OFFLINE_TIME_BOUNDARY_AND_RETENTION_CONTROL_ONLY',anchor=ledger,route=source,selected_components=pins,
    V1100=costs['witness'],V1170=width_ref,surrogate_terminal_checks=tests,retained_stdout=report_shapes,
    max_explicit_retained_stdout_bytes_if_CRLF=max(x['stdout_ascii_with_CRLF'] for x in report_shapes.values()),
    intercepted_no_deadline_wait_requests={'report':2*len(sites),'pending_capture':1,'clear_capture':0},
    R7_controls=control,selected_joint_bytes=total,historical_reference=reference,proof_gap=total-reference,
    limits=['All terminal roles and clock inputs here are in-memory test doubles. No original handle or stream was acquired.',
            'Only stdout reason labels from the retained-report call sites are sized. The payload extra was omitted for this label test. Errors, traceback stderr, the UNKNOWN file, and full program output need separate bounds.',
            'An untimed wait request was intercepted, not entered. There is no wall duration observation and no evidence of an actual hang.',
            'The three-role authority observation excludes Manager and its capture thread. A finite owner handoff with original-handle and pending-I/O custody evidence remains necessary.',
            'The selected capacity test covers the six groups and two locals in the reference scenario only. Extra archives, writes and failures remain unproved.'],
    formal_native_starts=0,formal_native_remaining=1,formal_approved_resources=a['formal_approved_resources'],
    formal_dispatch_allowed=False,actual_formal_overrun='UNKNOWN',post_commit_decision=None,role_starts=0,protected_writes=0)

target=HERE/'terminal_controls.actual.json'
body=encode(result)
if target.exists():assert target.read_bytes()==body
else:create(target,body)
print(json.dumps([ref(target,body),ref(Path(__file__),Path(__file__).read_bytes()),result['max_explicit_retained_stdout_bytes_if_CRLF']]))
