"""Exercise actual V3 reader/recorder bodies with memory-only failure objects."""
import ast
from hashlib import sha256
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
source=HERE/'publish_frozen_v3.py';raw=source.read_bytes();tree=ast.parse(raw)
functions={'owned_read','exact','raw_record','retain_if_unknown'}
code=compile(ast.Module(body=[node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name in functions],type_ignores=[]),str(source),'exec')
class Waited(BaseException):pass
class Event:
    def wait(self):raise Waited()
class Budget:
    def __init__(self,denied):self.live_handles=0;self.retained=[];self.denied=denied;self.charges=[]
    def hold(self):self.live_handles+=1
    def released(self):self.live_handles-=1
    def charge(self,name,**kwargs):
        self.charges.append(name)
        if name==self.denied:raise RuntimeError('injected quota')
    def creation(self,*args):pass
class Stream:
    def __init__(self,fail):self.fail=fail;self.closes=0
    def read(self,count):
        if self.fail=='read':raise OSError('injected read')
        return b'abc'
    def write(self,body):return len(body)
    def fileno(self):return 123
    def close(self):
        self.closes+=1
        if self.fail=='close':raise OSError('injected close')
class FakePath:
    def __init__(self,stream,fail):self.stream=stream;self.fail=fail
    def open(self,*args,**kwargs):
        if self.fail=='open':raise OSError('injected open')
        return self.stream
def require(value,label):
    if not value:raise ValueError(label)
cases=[]
for fail in ('none','open','read','close','close_charge','record_fsync','record_close','bootstrap_close'):
    budget=Budget('owned_reader_close' if fail=='close_charge' else '')
    api=type('API',(),{'budget':budget})()
    stream=Stream('close' if fail in ('close','record_close','bootstrap_close') else fail)
    path=FakePath(stream,fail)
    retained=[]
    def fsync(fd):
        if fail=='record_fsync':raise OSError('injected fsync')
    namespace={'BOOTSTRAP_RETAINED':retained,'BOOTSTRAP_IO':{'calls':0,'requested':0},'need':require,
               'threading':type('Threads',(),{'Event':Event}), 'json':json,'print':lambda *args,**kwargs:None,
               'os':type('OS',(),{'fsync':staticmethod(fsync)})}
    exec(code,namespace)
    status='RETURNED';actual_api=None if fail=='bootstrap_close' else api
    try:
        if fail.startswith('record_'):namespace['raw_record'](api,path,b'abc')
        else:namespace['owned_read'](actual_api,path,16)
    except Exception:status='RAISED'
    should_retain=fail in ('close','close_charge','record_close','bootstrap_close')
    waited=False
    try:namespace['retain_if_unknown'](actual_api)
    except Waited:waited=True
    assert waited==should_retain,(fail,waited,budget.live_handles,len(retained))
    if fail=='close_charge':assert stream.closes==0
    if not should_retain:assert budget.live_handles==0 and not retained
    cases.append({'case':fail,'status':status,'wait_entered':waited,'close_calls':stream.closes,
                  'tracked_live':budget.live_handles,'simulation_only':True,'actual_file_writes':0})
result={'schema':'g2-v575-owned-boundary-model/1','state':'PASS_SOURCE_BACKED_OWNED_BOUNDARY_MODEL',
        'simulation_only':True,'source':{'path':str(source),'bytes':len(raw),'sha256':sha256(raw).hexdigest()},
        'cases':cases,'actual_file_writes':0,'formal_native_starts':0}
with (HERE/'owned_boundary_model.actual.json').open('x',encoding='utf-8') as out:json.dump(result,out,ensure_ascii=True,indent=2)
print(json.dumps({'state':result['state'],'cases':len(cases),'actual_file_writes':0}))
