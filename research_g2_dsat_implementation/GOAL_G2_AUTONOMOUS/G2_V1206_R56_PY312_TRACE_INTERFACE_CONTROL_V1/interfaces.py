"""Existing Python runtime interfaces on private synthetic objects. No R56 role import."""
import sys,os,json
from pathlib import Path
from _sha2 import sha256
HERE=Path(__file__).resolve().parent
def save(name,obj):
    p=HERE/name
    raw=(json.dumps(obj,ensure_ascii=False,indent=2)+'\n').encode('utf8')
    with p.open('xb') as f:
        assert f.write(raw)==len(raw)
        f.flush()
        os.fsync(f.fileno())
    assert p.read_bytes()==raw
    return reference(p)
def reference(p):
    b=p.read_bytes()
    return {'path':str(p),'bytes':len(b),'sha256':sha256(b).hexdigest()}

def leaf():
    return None
def fanout(n):
    for _ in range(n):leaf()
def seeded(error):
    raise error
def subject(n,error,marks):
    fanout(n)
    try:
        seeded(error)
    except Exception:
        marks.append('caught')
    finally:
        marks.append('finally')
    return 7

def run(interface,kind,n):
    signal=ValueError('public') if kind=='caught' else SystemExit(17)
    marks=[]
    rows=[]
    events={}
    def observe(name,frame,value):
        events[name]=events.get(name,0)+1
        if frame.f_code is not subject.__code__:return
        tb=signal.__traceback__
        target_lines=[]
        while tb:
            if tb.tb_frame is frame:target_lines.append(tb.tb_lineno)
            tb=tb.tb_next
        rows.append(dict(event=name,line=frame.f_lineno,same_signal=value is signal,already=list(marks),
                         traceback_in_frame=target_lines))
    def trace(frame,event,arg):
        observe(event,frame,arg[1] if event=='exception' else None)
        return trace if frame.f_code is subject.__code__ else None
    def callback(name):
        def collect(code,offset,*args):
            observe(name,sys._getframe(1),args[-1] if args else None)
        return collect
    prior=sys.gettrace()
    assert prior is None
    result=None
    propagated=False
    mon=sys.monitoring
    slot=mon.PROFILER_ID
    assert mon.get_tool(slot) is None
    if interface=='settrace':
        sys.settrace(trace)
    else:
        mon.use_tool_id(slot,'g2-temporary-interface-check')
        global_labels=('RAISE','PY_UNWIND','RERAISE','EXCEPTION_HANDLED')
        local_labels=('PY_START','LINE','PY_RETURN')
        for name in global_labels+local_labels:
            mon.register_callback(slot,getattr(mon.events,name),callback(name))
        mon.set_local_events(slot,subject.__code__,sum(getattr(mon.events,k) for k in local_labels))
        mon.set_events(slot,sum(getattr(mon.events,k) for k in global_labels))
    try:
        result=subject(n,signal,marks)
    except BaseException as error:
        if error is not signal:raise
        propagated=True
    finally:
        if interface=='settrace':sys.settrace(prior)
        else:
            mon.set_events(slot,0)
            mon.set_local_events(slot,subject.__code__,0)
            for name in global_labels+local_labels:mon.register_callback(slot,getattr(mon.events,name),None)
            mon.free_tool_id(slot)
    assert mon.get_tool(slot) is None and sys.gettrace() is prior
    assert propagated==(kind=='uncaught') and (result==7)==(kind=='caught')
    assert marks==(['caught','finally'] if kind=='caught' else ['finally'])
    call=subject.__code__.co_firstlineno+3
    matched=[r for r in rows if r['same_signal'] and r['line']==call and not r['already']]
    signal.__traceback__=None
    return dict(n=n,interface=interface,case=kind,counts=events,total=sum(events.values()),target_rows=rows,
                call_line=call,exact_before_store_at_call=[r['event'] for r in matched],restored=True,marks=marks,
                propagated=propagated)

if __name__=='__main__':
    if not __debug__ or sys.argv[1:]!=['--stdlib-only']:raise SystemExit('CONTROL_ONLY')
    assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode
    assert sys.version_info[:2]==(3,12)
    runtime=Path(sys.executable).parent
    binaries=[reference(runtime/name) for name in ('python.exe','python312.dll','python312._pth')]
    assert [r['sha256'] for r in binaries]==['50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869','2282a411081ddcb1a0ccac97b9bf9cdc1ab2b0d2976a7aeb5b3985096be92597','dcaaeb85c6c5e7f2a339aa0d2e82e7d0ea12abae357552aa7b8a223e8ae1ead6']
    intent=save('intent.json',dict(scope=reference(HERE/'SCOPE.md'),probe=reference(Path(__file__)),inputs=binaries,
        cases=['caught','uncaught'],batch=1,roles=0,formal_native_starts=0,automatic_retries=0))
    result=dict(intent=intent,version=sys.version,rows=[],formal_native_starts=0,formal_R56_starts=0,
                role_starts=0,formal_dispatch_allowed=False,protected_writes=0)
    for kind in ('caught','uncaught'):
        for mode in ('settrace','monitoring'):
            for n in (0,4096):result['rows'].append(run(mode,kind,n))
    result['state']='OBSERVED_ORDINARY_INTERFACE_EVENTS_ONLY'
    report=save('events.actual.json',result)
    print(json.dumps([report,[(x['case'],x['interface'],x['n'],x['total'],x['exact_before_store_at_call']) for x in result['rows']]]))
