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

def probe(m,n):
    c=observer(m,n)
    ref_c=weakref.ref(c)
    failure=None
    try:c._monitor_invocation()
    except BaseException as exc:failure=(type(exc).__name__,str(exc))
    if c.main_error is not None:failure=(type(c.main_error).__name__,str(c.main_error))
    slot=sys.monitoring.PROFILER_ID
    result=dict(limit=n,attempted_trace_charges=c.budget.used['trace'],accepted=sum(c.monitor_counts.values()),
        accepted_by_event=c.monitor_counts,returned=c.main_return,error=failure,
        observer_failure=c.observer_failure,tool_released=sys.monitoring.get_tool(slot) is None,
        restored=c.monitor_restored,prior_trace_absent=sys.gettrace() is None)
    del c
    gc.collect()
    result['observer_released']=ref_c() is None
    return result

if __name__=='__main__':
    require(__debug__ and sys.argv[1:]==['--inert-only'],'CONTROL_ONLY')
    pin,plan=ordinary_input()
    build=ref(ROOT/'G2_V1215_R56_FOUR_ROLE_CANDIDATE_AND_COST_V1/candidate_source_set.json')
    require(build['sha256']=='cd9c16be9a82bbf70458eaaa98de42c037ce4932b27432d35dc76177f8329461','CANDIDATE_PIN')
    spec=doc(build)
    require(not spec['formal_loader_enabled'] and spec['anchor']==plan['anchor'],'CLOSED_GATE')
    staged,=[x for x in spec['files'] if Path(x['path']).name=='targeted_validator.py']
    mon=sys.monitoring
    require(mon.get_tool(mon.PROFILER_ID) is None and sys.gettrace() is None,'EMPTY_TOOL')
    m=module(staged,'_trace_budget_control')
    m.sys=sys
    intent=seal('counter.intent.json',dict(build=build,source=ref(Path(__file__)),role_starts=0,
        fixed_small=8,maximum=20480,probe='inert integer loop only',automatic_retries=0))
    rows=[]
    for limit in (8,20480):
        row=probe(m,limit)
        rows.append(row)
        if not row['tool_released'] or not row['prior_trace_absent']:break
    result=dict(intent=intent,rows=rows,stage='OBSERVED_INERT_TRACE_REFUSALS',formal_R56_starts=0,
          formal_native_starts=0,formal_dispatch_allowed=False,protected_writes=0,driver_invocations=0)
    print(json.dumps([seal('counter.actual.json',result),rows]))
