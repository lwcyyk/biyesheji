"""Real SDK budget clock boundary plus source-backed wait-time injection."""
import ast
import json
from pathlib import Path
from hashlib import sha256
import sys
import types

HERE=Path(__file__).resolve().parent
sdk_path=Path(r'D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py')
raw=sdk_path.read_bytes();assert sha256(raw).hexdigest()=='1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d'
sdk=types.ModuleType('_v577_tail_sdk');sdk.__file__=str(sdk_path);sys.modules[sdk.__name__]=sdk
exec(compile(raw,str(sdk_path),'exec'),sdk.__dict__)
now=sdk.moment_ns();budget=sdk.Budget(sdk.default_limits(),now-1,now+10_000_000_000)
rejected=False
try:budget.charge('expired_work_control')
except RuntimeError:rejected=True
assert rejected
budget.cleanup=True;budget.charge('tail_finalization_control')
assert budget.calls==0 and budget.tail_calls==1

def require(value,label):
    if not value:raise ValueError(label)
records=[]
for filename,names,requested in (
    ('management_host.frozen.v4.py',{'remaining_seconds','wait_tail'},60000),
    ('observer_driver.frozen.v4.py',{'tail_seconds','wait_tail'},45000)):
    path=HERE/filename;raw=path.read_bytes();tree=ast.parse(raw)
    code=compile(ast.Module(body=[node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name in names],type_ignores=[]),str(path),'exec')
    calls=[];clock=[59_000_000_000]
    fake_sdk=types.SimpleNamespace(moment_ns=lambda:clock[0])
    fake_api=types.SimpleNamespace(budget=types.SimpleNamespace(work_until_ns=60_000_000_000,tail_until_ns=90_000_000_000),
        wait=lambda process,milliseconds,tail:(calls.append(milliseconds) or True))
    namespace={'sdk':fake_sdk,'api':fake_api,'require':require}
    exec(code,namespace)
    assert namespace['wait_tail'](object(),requested) and calls==[26000]
    clock[0]=84_000_000_000;assert namespace['wait_tail'](object(),requested) and calls[-1]==1000
    clock[0]=86_000_000_000;refused=False
    try:namespace['wait_tail'](object(),requested)
    except ValueError:refused=True
    assert refused and calls==[26000,1000]
    records.append({'source':str(path),'bytes':len(raw),'sha256':sha256(raw).hexdigest(),
                    'requested':requested,'issued_at_59s':26000,'issued_at_84s':1000,'refused_at_86s':True,
                    'simulation_only':True})
result={'schema':'g2-v577-tail-deadline-controls/1','state':'PASS_SCOPED_TAIL_BUDGET_AND_WAIT_MODELS',
        'sdk_work_expired_rejected':rejected,'sdk_cleanup_admitted_tail_call':True,
        'sdk_clock_scope':'real SDK clock with deliberately past work budget; no OS operation dispatched',
        'wait_models':records,'actual_role_starts':0,'formal_native_starts':0}
with (HERE/'tail_deadline.controls.actual.json').open('x',encoding='utf-8') as out:json.dump(result,out,ensure_ascii=True,indent=2)
print(json.dumps({'state':result['state'],'actual_role_starts':0,'wait_models':len(records)}))
