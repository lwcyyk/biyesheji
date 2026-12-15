from pathlib import Path
from _sha2 import sha256
import os,sys,json,types,time
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
def require(ok,msg):
    if not ok:raise RuntimeError(msg)
def ref(p):
    raw=p.read_bytes()
    return dict(path=str(p.resolve()),bytes=len(raw),sha256=sha256(raw).hexdigest())
def read(row):
    p=Path(row['path'])
    with p.open('rb',buffering=0) as fd:
        raw=fd.read(row['bytes']+1)
        require(len(raw)==row['bytes'] and sha256(raw).hexdigest()==row['sha256'],'PIN_'+p.name)
    return raw
def doc(row):return json.loads(read(row))
def seal(name,data):
    path=HERE/name
    wire=(json.dumps(data,indent=2,ensure_ascii=True)+'\n').encode()
    with path.open('xb',buffering=0) as fd:
        require(fd.write(wire)==len(wire),'RECEIPT_SHORT')
        fd.flush()
        os.fsync(fd.fileno())
    require(path.read_bytes()==wire,'READBACK_CHANGED')
    return ref(path)
def ordinary_input():
    require(sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode,'PY312_FLAGS')
    path=ROOT/'G2_V1207_R56_LOCAL_TRACE_WORKTREE_V1/build.json'
    pin=ref(path)
    require(pin['sha256']=='54a035a72d8eb425ae1ce0bd00b97e083eb1e1620c563fa86cfa4a9f726eb38b','V1207_INPUT')
    plan=doc(pin)
    require(not plan['formal_dispatch_allowed'] and not plan['driver_modified'],'LIMITED')
    binary=doc(doc(plan['features'])['intent'])['inputs']
    require(Path(binary[0]['path'])==Path(sys.executable),'PY312_IMAGE')
    for row in binary:read(row)
    return pin,plan
def module(row,key):
    mod=types.ModuleType(key)
    mod.__file__=row['path']
    sys.modules[key]=mod
    exec(compile(read(row),mod.__file__,'exec',dont_inherit=True),mod.__dict__)
    return mod

import gc,weakref

def run_loop():
    total=0
    for number in range(30000):
        total+=number
    return total

def pure_io1():return 1
def pure_io2():return 2

def observer(m,limit):
    caller=m.Subject.__new__(m.Subject)
    caller.module=types.SimpleNamespace(main=run_loop)
    caller.main_code=run_loop.__code__
    caller.operation_codes={pure_io1.__code__:{},pure_io2.__code__:{}}
    caller.lines=dict.fromkeys(('imports_done','capture','store','store_return','attach_return','call'),-1)
    caller.observer_failure=caller.main_error=caller.main_return=None
    caller.last_lines={}
    caller.events=[]
    caller.budget=m.Budget.__new__(m.Budget)
    caller.budget.limits={'trace':limit,'milestones':1280}
    caller.budget.used={'trace':0,'milestones':0}
    caller.budget.current_row={}
    return caller

def probe(m,n,case):
    c=observer(m,n)
    if case=='small':
        c.main_code=small.__code__
        c.module=types.SimpleNamespace(main=small)
    ref_c=weakref.ref(c)
    failure=None
    try:c._monitor_invocation()
    except BaseException as exc:failure=(type(exc).__name__,str(exc))
    if c.main_error is not None:failure=(type(c.main_error).__name__,str(c.main_error))
    slot=sys.monitoring.PROFILER_ID
    result=dict(test_case=case,limit=n,attempted_trace_charges=c.budget.used['trace'],accepted=sum(c.monitor_counts.values()),
        accepted_by_event=c.monitor_counts,returned=c.main_return,error=failure,
        observer_failure=c.observer_failure,tool_released=sys.monitoring.get_tool(slot) is None,
        restored=c.monitor_restored,prior_trace_absent=sys.gettrace() is None)
    del c
    gc.collect()
    result['observer_released']=ref_c() is None
    return result


def small():
    return 17

if __name__=='__main__':
    require(__debug__ and sys.argv[1:]==['--terminal-tests-only'],'CONTROL_ONLY')
    base,plan=ordinary_input()
    build=ref(ROOT/'G2_V1217_R56_TRACE_TERMINAL_RESERVATION_V1/build.json')
    require(build['sha256']=='ec118d038b8ea953b1c9ab13df02705c27dd1802d9873370977dc8a84f40bb6b','BUILD')
    selected=doc(build)
    read(selected['scope'])
    m=module(selected['worktree'],'_terminal_probe')
    m.sys=sys
    intent=seal('intent.json',dict(build=build,source=ref(Path(__file__)),role_starts=0,
        expected=['limit8','limit20480','short_function','exact_return','before_return','spent'],automatic_retries=0))
    checks=[]
    for n in (8,20480):
        checks.append(probe(m,n,'long'))
    ordinary=probe(m,64,'small')
    checks.append(ordinary)
    maximum=ordinary['attempted_trace_charges']
    checks.append(probe(m,maximum,'small'))
    checks.append(probe(m,maximum-1,'small'))
    spent=observer(m,8)
    spent.budget.used['trace']=8
    exhausted=None
    try:spent._monitor_invocation()
    except m.AdmissionError as exc:exhausted=str(exc)
    passed=(all(x['tool_released'] and x['restored'] and x['prior_trace_absent'] and x['observer_released']
                and x['attempted_trace_charges']<=x['limit'] for x in checks)
            and all(x['returned']==17 and x['error'] is None for x in checks[2:4])
            and all(x['error'] is not None and x['observer_failure'] and x['returned'] is None and
                    x['attempted_trace_charges']==x['limit'] for x in (checks[0],checks[1],checks[4]))
            and exhausted=='TRACE_BUDGET_NOT_AVAILABLE' and spent.budget.used['trace']==8)
    result=dict(intent=intent,rows=checks,spent_before_install=exhausted,passed=bool(passed),
                formal_native_starts=0,formal_R56_starts=0,driver_invocations=0,role_starts=0)
    print(json.dumps([seal('checks.actual.json',result),checks,exhausted,passed]))
