"""Pure memory API models for the frozen guard-path snapshot domain."""
import ast,ctypes,json
from ctypes import wintypes
from pathlib import Path
from types import SimpleNamespace
R=Path(__file__).resolve().parent;D=R/'R56_NAMED_RECEIPT_V3_SNAPSHOT_ACCOUNT_CANDIDATE_V1'
source=(D/'supervisor.py').read_text();tree=ast.parse(source)
functions=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('snapshot','snapshot_charge')]
original=(R/'R56_ISSUER_PROTECTED_DEPS_IMPORT_FIXTURE_V1'/'supervisor_v2.py.txt').read_text()
old_node=next(n for n in ast.parse(original).body if isinstance(n,ast.FunctionDef) and n.name=='snapshot')
new_code=compile(ast.fix_missing_locations(ast.Module(body=functions,type_ignores=[])),'<candidate snapshot model>','exec')
old_code=compile(ast.fix_missing_locations(ast.Module(body=[old_node],type_ignores=[])),'<original snapshot model>','exec')
build=json.loads((D/'build_actual.json').read_bytes());path=build['protected_binary_path']
assert len(path.encode('utf-16-le'))//2<512
rows=[]
def evaluate(code,image=path,failure=None,terminal=False):
    state={'error':0,'calls':[],'capacities':[]}
    def set_time(pointer,value):
        pointer._obj.dwLowDateTime=value&0xffffffff;pointer._obj.dwHighDateTime=value>>32
    def times(handle,*pointers):
        state['calls'].append('GetProcessTimes')
        if failure=='times':state['error']=5;return 0
        for ptr,value in zip(pointers,(134405999899173488,134405999902518678 if terminal else 0,0,0)):set_time(ptr,value)
        return 1
    def image_query(handle,flags,buffer,width):
        state['calls'].append('QueryFullProcessImageNameW');state['capacities'].append(width._obj.value)
        if failure=='image':state['error']=31 if terminal else 5;return 0
        units=len(image.encode('utf-16-le','surrogatepass'))//2
        if units>=width._obj.value:state['error']=122;return 0
        buffer.value=image;width._obj.value=units;return 1
    def job(handle,parent,out):
        state['calls'].append('IsProcessInJob')
        if failure=='job':state['error']=5;return 0
        out._obj.value=True;return 1
    env={'wintypes':wintypes,'ctypes':SimpleNamespace(byref=ctypes.byref,create_unicode_buffer=ctypes.create_unicode_buffer,
      get_last_error=lambda:state['error']),'k':SimpleNamespace(GetProcessTimes=times,QueryFullProcessImageNameW=image_query,IsProcessInJob=job),
      'snapshot_query_cost':{'native_calls':0,'read_requests':0,'limit_calls':12,'limit_requests':4240}}
    exec(code,env);result=env['snapshot'](SimpleNamespace(pid=77,_handle=520))
    return result,state,env
for name,image,failure,terminal in [('current_guard',path,None,False),('current_guard_terminal',path,None,True),
 ('times_failure',path,'times',False),('terminal_image_31',path,'image',True),('job_failure',path,'job',False),
 ('unicode_path',str(Path('D:/研究') / ('汉'*90) / 'guard.exe'),None,False),('boundary_511','x'*511,None,False)]:
    old,oldstate,_=evaluate(old_code,image,failure,terminal);new,newstate,env=evaluate(new_code,image,failure,terminal)
    assert old==new and oldstate['calls']==newstate['calls']
    assert oldstate['capacities']==[32768] and newstate['capacities']==[512]
    assert env['snapshot_query_cost']['native_calls']==3 and env['snapshot_query_cost']['read_requests']==1060
    rows.append({'name':name,'same_output':True,'actual_API_model_calls':3,'charged_calls':3,'charged_requests':1060,'Windows_calls':0})
old,_,_=evaluate(old_code,'x'*512);new,_,_=evaluate(new_code,'x'*512)
assert old.get('image')=='x'*512 and new.get('image_error')==122 and 'image' not in new
rows.append({'name':'outside_current_frozen_path_domain_512','outcome':'bounded candidate returns image_error 122; no fallback','Windows_calls':0})
_,_,env=evaluate(new_code)
count=env['snapshot_query_cost'];count.update(native_calls=12,read_requests=4240)
before=dict(count)
try:env['snapshot_charge'](32)
except RuntimeError as error:assert str(error)=='SNAPSHOT_QUERY_BUDGET'
else:raise AssertionError('BUDGET_ACCEPTED')
assert count==before
rows.append({'name':'limit_rejects_before_charge_or_dispatch','Windows_calls':0})
result={'schema':'r56-v3-snapshot-static-controls/1','state':'PASS_PURE_FROZEN_PATH_DOMAIN_CONTROLS','cases':rows,'case_count':len(rows),
 'current_path_utf16_units':len(path.encode('utf-16-le'))//2,'new_path_capacity_utf16':512,
 'old_general_helper_preserved':True,'candidate_domain':'current frozen guard image path, at most 511 UTF-16 units',
 'new_meter_counts_previous_unmetered_calls':True,'normal_two_snapshot_calls':6,'normal_two_snapshot_requests':2120,
 'old_two_snapshot_unmetered_requests':131144,'reduction_against_corrected_old_request_envelope':129024,
 'native_call_delta':0,'Windows_calls':0,'candidate_or_receiver_starts':0,'formal_native_starts':0}
with (D/'controls_actual.json').open('x') as f:json.dump(result,f,indent=2);f.write('\n')
print(json.dumps({'state':result['state'],'cases':len(rows),'normal_new_request_charge':2120,'runtime_starts':0}))
