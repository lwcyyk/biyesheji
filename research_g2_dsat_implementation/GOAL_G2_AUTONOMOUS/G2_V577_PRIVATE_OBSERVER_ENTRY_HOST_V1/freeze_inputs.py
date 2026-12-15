from pathlib import Path
from hashlib import sha256
import ast
import json
import os

HERE=Path(__file__).resolve().parent;BASE=HERE.parent
CODE=Path(r'D:\G2-CC02-FormalHostCode-V1')
def ref(path):
    raw=path.read_bytes();return {'path':str(path),'bytes':len(raw),'sha256':sha256(raw).hexdigest()}
def save(path,value):
    raw=(json.dumps(value,ensure_ascii=True,indent=2)+'\n').encode('ascii')
    with path.open('xb') as out:out.write(raw)
    return {'path':str(path),'bytes':len(raw),'sha256':sha256(raw).hexdigest()}
profile=json.loads((BASE/'G2_V576_OBSERVER_RUNTIME_SOURCE_PROFILE_V1/runtime_source.actual.json').read_text(encoding='utf-8'))
back=json.loads((BASE/'G2_V575_CURRENT_BUILD_PROTECTED_PUBLICATION_V1/independent_readback.actual.json').read_text(encoding='utf-8'))
python_record=json.loads((BASE/'G2_V574_LIVE_ISSUER_CONTROLLER_V1/system_python_source.v2.actual.json').read_text(encoding='utf-8'))['source']
source_records=[]
for row in back['objects']:
    source_records.append({**row,'readback_state':'PASS','descriptor_protected':True})
sdk_row=next(row for row in profile['source_rows'] if row['path']==str(CODE/'cc02_windows_host_1a8397bec67994ad.py'))
source_records.append({**sdk_row,'role':'SDK','readback_state':'PASS'})
source_records.append(python_record)
runtime={}
for row in profile['source_rows']:
    path=Path(row['path'])
    # Manager-side profiling code is not a selected runtime source. The
    # observer's source moves to its actual new protected file object.
    if row['ordinary_write_bits']:
        continue
    runtime[os.path.normcase(str(path))]={k:row[k] for k in ('path','identity','bytes','sha256')}
for row in source_records:
    runtime[os.path.normcase(row['path'])]={k:row[k] for k in ('path','identity','bytes','sha256')}
assert len(runtime)==164,(len(runtime),len(profile['source_rows']))
driver_path=HERE/'observer_driver.py';driver=driver_path.read_bytes();ast.parse(driver)
with (HERE/'observer_driver.frozen.py').open('xb') as out:out.write(driver)
plan={'schema':'g2-v577-private-observer-entry-candidate/1','scope':'candidate-entry-birth-refusal-v577',
      'formal_native_starts':0,'maximum_observer_starts':1,'maximum_issuer_starts':1,'maximum_entry_creates':1,
      'entry_resumes_allowed':0,'maximum_ROOT_S_P_starts':0,'automatic_retries':0,
      'runtime_sources':list(runtime.values()),'runtime_source_count':len(runtime),
      'runtime_body_bytes':sum(row['bytes'] for row in runtime.values()),
      'observer_source_records':source_records,'driver':ref(HERE/'observer_driver.frozen.py'),
      'source_profile':ref(BASE/'G2_V576_OBSERVER_RUNTIME_SOURCE_PROFILE_V1/runtime_source.actual.json'),
      'published_sources':ref(BASE/'G2_V575_CURRENT_BUILD_PROTECTED_PUBLICATION_V1/independent_readback.actual.json'),
      'issuer_candidate_contract':{'schema':'g2-live-issuer-control-contract/1',
          'bootstrap_and_final_record_included':True,'work_ms':60000,'end_ms':90000,'tail_reserved_ms':30000,
          'work_polls':128,'tail_polls':128,'work_calls':3000,'tail_calls':1000},
      'formal_approved_resources':{f'R{i}':None for i in range(1,9)}}
input_ref=save(HERE/'inputs.frozen.json',plan)
source=(HERE/'management_host.py').read_text(encoding='utf-8')
source=source.replace('__INPUT_BYTES__',str(input_ref['bytes'])).replace('__INPUT_SHA__',input_ref['sha256'])
ast.parse(source)
frozen=HERE/'management_host.frozen.py'
with frozen.open('x',encoding='utf-8',newline='\n') as out:out.write(source)
result={'schema':'g2-v577-fixed-candidate-source-package/1','management_host':ref(frozen),
        'inputs':input_ref,'driver':ref(HERE/'observer_driver.frozen.py'),'scope':ref(HERE/'SCOPE.md'),
        'runtime_source_count':len(runtime),'runtime_body_bytes':plan['runtime_body_bytes'],
        'current_CPP_issuer_source_request_floor':13342047,
        'conditional_two_owner_source_read_floor':sum(row['bytes']+1 for row in runtime.values())+13342047,
        'preparation_only':True,'formal_native_starts':0,'automatic_retries':0}
save(HERE/'package.frozen.json',result)
print(json.dumps(result,ensure_ascii=True))
