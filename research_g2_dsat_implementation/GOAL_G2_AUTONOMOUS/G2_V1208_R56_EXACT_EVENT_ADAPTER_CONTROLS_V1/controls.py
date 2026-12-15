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

from types import SimpleNamespace
import gc,weakref

def quiet():
    return 1
def calls(n):
    for _ in range(n):quiet()
def injected(exc):
    raise exc
def operator():return 2
def second():return 5

def test(m,n,kind):
    error=SystemExit(17) if kind=='exit' else ValueError('synthetic signal')
    marks=[]
    def top():
        calls(n)
        try:
            injected(error)
        except Exception:
            marks.append('handler')
        finally:
            marks.append('finish')
        return 0
    obj=m.Subject.__new__(m.Subject)
    obj.module=SimpleNamespace(main=top)
    obj.operation_codes={operator.__code__:{},second.__code__:{}}
    obj.main_code=top.__code__
    obj.lines=dict.fromkeys(('imports_done','capture','store','store_return','attach_return'),-1)
    obj.lines['call']=top.__code__.co_firstlineno+3
    obj.last_lines={}
    obj.case_error=error
    obj.observer_failure=obj.main_error=obj.main_return=None
    obj.events=[]
    budget=m.Budget.__new__(m.Budget)
    budget.current_row={}
    budget.used={'trace':0,'milestones':0}
    budget.limits={'trace':20480,'milestones':1280}
    obj.budget=budget
    obj._monitor_invocation()
    require(obj.monitor_restored and obj.observer_failure is None,'INCOMPLETE')
    require(obj.main_exception_sites==[obj.lines['call']] and len(obj.events)==1,'EXCEPTION_LOCATION')
    require(obj.events[0]['ERROR_KNOWN']==(kind=='error') and obj.events[0]['kind']==type(error).__name__,'CASE_ERROR')
    require(budget.used['trace']==sum(obj.monitor_counts.values()) and budget.current_row['driver_main_entry_observed'],'METER')
    require((obj.main_error is error)==(kind=='exit') and marks[-1]=='finish','OUTCOME')
    require(sys.gettrace() is None and sys.monitoring.get_tool(sys.monitoring.PROFILER_ID) is None,'TOOL_RELEASE')
    row=dict(kind=kind,unrelated=n,callbacks=budget.used['trace'],detail=obj.monitor_counts,events=obj.events,
             caller_line=obj.main_exception_sites[0],restored=obj.monitor_restored)
    pointer=weakref.ref(obj)
    error.__traceback__=None
    del obj
    gc.collect()
    require(pointer() is None,'REFERENCE_LEAK')
    return row

def busy(m):
    mon=sys.monitoring
    slot=mon.PROFILER_ID
    mon.use_tool_id(slot,'ordinary-occupied-control')
    try:
        try:m.Subject.__new__(m.Subject)._monitor_invocation()
        except m.OracleError as exc:
            require(str(exc)=='TRACE_TOOL_OCCUPIED' and mon.get_tool(slot)=='ordinary-occupied-control','WRONG_REFUSAL')
            return str(exc)
        raise AssertionError('occupied tool accepted')
    finally:mon.free_tool_id(slot)

if __name__=='__main__':
    pin,plan=ordinary_input()
    source=plan['worktree']
    m=module(source,'_adaptor_control')
    m.sys=sys
    cases=[test(m,n,k) for k in ('error','exit') for n in (0,4096)]
    for j in (0,2):require(cases[j]['callbacks']==cases[j+1]['callbacks'],'UNRELATED_COST')
    report=dict(build=pin,code=ref(Path(__file__)),cases=cases,busy=busy(m),
        state='OBSERVED_PY312_ADAPTER_CONTROL_ONLY',driver_invocations=0,formal_native_starts=0,formal_R56_starts=0)
    print(json.dumps([seal('controls.actual.json',report),[r['callbacks'] for r in cases],report['busy']]))
