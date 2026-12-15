from pathlib import Path
from hashlib import sha256
import ast
import json

HERE=Path(__file__).resolve().parent
def ref(path):
    raw=path.read_bytes();return {'path':str(path),'bytes':len(raw),'sha256':sha256(raw).hexdigest()}
def save(path,value):
    raw=(json.dumps(value,ensure_ascii=True,indent=2)+'\n').encode('ascii')
    with path.open('xb') as out:out.write(raw)
    return {'path':str(path),'bytes':len(raw),'sha256':sha256(raw).hexdigest()}
driver=(HERE/'observer_driver.py').read_bytes();ast.parse(driver)
driver_path=HERE/'observer_driver.frozen.v2.py'
with driver_path.open('xb') as out:out.write(driver)
plan=json.loads((HERE/'inputs.frozen.json').read_text(encoding='utf-8'))
plan['driver']=ref(driver_path)
plan['protocol_qualification']={'ACK_read_consumption':'same original CPP stdin peek-only duplicate',
    'pass_gate':'empty native issue and two distinct completed native control reads of exact ACK/refusal lengths',
    'management_ack_window_ms':640,'CPP_control_frame_poll_window_ms':3200,
    'Python_deadlines':'shared management start60s/end90s; native issuer own start60s/end90s'}
input_ref=save(HERE/'inputs.frozen.v2.json',plan)
host=(HERE/'management_host.py').read_text(encoding='utf-8')
host=host.replace("INPUTS=HERE/'inputs.frozen.json'", "INPUTS=HERE/'inputs.frozen.v2.json'")
host=host.replace('__INPUT_BYTES__',str(input_ref['bytes'])).replace('__INPUT_SHA__',input_ref['sha256'])
ast.parse(host)
host_path=HERE/'management_host.frozen.v2.py'
with host_path.open('x',encoding='utf-8',newline='\n') as out:out.write(host)
package={'schema':'g2-v577-fixed-candidate-source-package/2','management_host':ref(host_path),
    'driver':ref(driver_path),'inputs':input_ref,'scope_predecessor':ref(HERE/'SCOPE.md'),
    'maximum_observer_starts':1,'maximum_issuer_starts':1,'maximum_entry_creates':1,'entry_resumes':0,
    'formal_native_starts':0,'automatic_retries':0,'source_code_change_scope':[
        'explicit stdin inheritance readback','ACK consumption and native trace proof',
        'actual EOF after suspended disposal','known precreate failure terminal','shared Python60/90 deadlines'],
    'current_profile_body_bytes':plan['runtime_body_bytes'],'formal_resource_approvals':'UNCHANGED_NULL'}
save(HERE/'package.frozen.v2.json',package)
print(json.dumps(package,ensure_ascii=True))
