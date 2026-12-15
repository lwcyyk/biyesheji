"""Freeze the current engineering candidate and summarize scoped raw facts."""
from pathlib import Path
from hashlib import sha256
import ast
import json
import shutil
import struct

HERE=Path(__file__).resolve().parent

def ref(path):
    data=path.read_bytes()
    return {'path':str(path),'bytes':len(data),'sha256':sha256(data).hexdigest()}

def dump(path,value):
    with path.open('x',encoding='utf-8',newline='\n') as out:
        json.dump(value,out,ensure_ascii=False,indent=2);out.write('\n')

build=json.loads((HERE/'ISSUER/build.10.actual.json').read_text(encoding='utf-8'))
assert ref(HERE/'ISSUER/live_issuer.c')==build['source']
assert ref(HERE/'ISSUER/g2_native_source_issuer_v572.exe')==build['binary']
assert ref(HERE/'g2_live_entry_controller_v2.h')==build['shared_controller']
ast.parse((HERE/'independent_observer.py').read_text(encoding='utf-8'))
frozen=HERE/'FROZEN'
frozen.mkdir()
names=['g2_live_entry_controller_v2.h','independent_observer.py','SCOPE.md']
for name in names:shutil.copyfile(HERE/name,frozen/name)
(frozen/'ISSUER').mkdir()
for path in (HERE/'ISSUER').iterdir():
    if path.suffix in ('.c','.h','.inc') or path.name in (
        'g2_native_source_issuer_v572.exe','build.10.actual.json','compiler.10.stdout.raw','compiler.10.stderr.raw'):
        shutil.copyfile(path,frozen/'ISSUER'/path.name)
binary=(frozen/'ISSUER/g2_native_source_issuer_v572.exe').read_bytes()
pe=struct.unpack_from('<I',binary,0x3c)[0]
image_bytes=struct.unpack_from('<I',binary,pe+24+56)[0]
manifest={'schema':'g2-v574-fixed-source-snapshot/1','scope':'compiled engineering candidate; privileged entry not executed',
          'files':[ref(path) for path in sorted(frozen.rglob('*')) if path.is_file()],
          'formal_native_starts':0,'formal_native_remaining':1,'PE_image_bytes':image_bytes,
          'historical_build_note':'Intermediate build metadata records observations made then. Earlier same-named workspace outputs were replaced during source iteration and are not available as immutable artifacts. Only this final snapshot and actual control build.2 are current frozen references.'}
dump(HERE/'frozen.manifest.json',manifest)
normal=json.loads((HERE/'CONTROL/normal/observer.actual.json').read_text(encoding='utf-8'))
refusal=json.loads((HERE/'CONTROL/refusal/observer.actual.json').read_text(encoding='utf-8'))
native_normal=json.loads((HERE/'CONTROL/normal/controller.stdout.raw').read_bytes().splitlines()[-1])
native_refusal=refusal['controller_result']
accounts=[]
for name,outer,native in [('normal',normal,native_normal),('refusal',refusal,native_refusal)]:
    path=HERE/'CONTROL'/name
    raw_refs=[]
    for lane,filename in [('stdout','entry.status.raw'),('stderr','entry.stderr.raw')]:
        actual=ref(path/filename)
        assert actual['bytes']==native[lane+'_bytes'] and actual['sha256']==native[lane+'_sha256']
        raw_refs.append(actual)
    observed=sum(outer['observer_snapshot_before_final_record']['calls'].values())
    archive=[ref(path/leaf) for leaf in ('observer.slot.json','controller.stdout.raw',
                                      'controller.stderr.raw','observer.actual.json')]
    accounts.append({'input':name,'outer_state':outer['state'],'native_state':native['state'],
        'selected_work':native['work_calls'],'selected_tail':native['tail_calls'],
        'direct_work':native['direct_work_calls'],'direct_tail':native['direct_tail_calls'],
        'selected_and_direct_subtotal':sum(native[key] for key in ('work_calls','tail_calls','direct_work_calls','direct_tail_calls')),
        'known_report_c_stdio_calls_actual':4,'observer_input_C_calls':{'fgets':1,'sscanf_s':1},
        'source_declared_report_bound':6,'source_declared_input_C_calls':2,
        'C_stdio_scope':'Library calls are separated from selected Win32/native-entry counts; underlying CRT I/O awaits pricing.',
        'named_observer_prefix_operations':observed,'named_observer_final_record_suffix':4,
        'observer_operations_scope':'Named Python/ctypes operations only. Popen internals, CRT, read_bytes and interpreter startup are outside this subtotal.',
        'native_read_requests':native['source_requests'],'native_write_requests':native['write_requests'],
        'raw_records':raw_refs,'outer_known_record_files':archive,
        'outer_known_record_bytes':sum(row['bytes'] for row in archive),
        'same_attempt_lifetimes':{'creates':native['create_calls'],'resumes':native['resume_calls'],
            'stops':native['stop_calls'],'exit':native['child_exit'],'terminal':native['original_terminal'],
            'stdout_eof':native['stdout_eof'],'stderr_eof':native['stderr_eof'],
            'originals_released':native['originals_released']},
        'current_v2_coverage':'V1 primitive evidence only; V2 adds custody fixes and remains source/model qualified.'})
layout=json.loads((HERE/'layout.actual.json').read_text(encoding='utf-8'))
account={'schema':'g2-v574-scoped-delta-account/1','accounts':accounts,'compiled_layout':layout,
    'delta':{'issuer_previous_preparation_bytes':198656,'issuer_current_controller_bytes':len(binary),
        'issuer_file_delta':len(binary)-198656,'trace_capacity_previous':1536,'trace_capacity_current':4096,
        'trace_row_bytes':56,'trace_storage_delta':(4096-1536)*56,'PE_image_bytes':image_bytes},
    'candidate_ceilings_only':{'selected_work_max':3000,'selected_tail_max':1000,'source_read_bytes':33554432,
        'write_bytes':1048576,'owned_handles':128,'trace_rows':4096,
        'R8':'actual protected approved contract required; bootstrap30s cannot authorize live dispatch'},
    'formal_approved_resources':{f'R{i}':None for i in range(1,9)},
    'R7_previous_failure_proof_gap':11041,'R7_actual_overrun':'UNKNOWN',
    'formal_native_starts':0,'formal_native_remaining':1,'new_protected_publications':0,
    'new_privileged_role_runs':0,'whole_owner_normal_failure_unknown_budget':'OPEN',
    'model_v1':'Failed unreset fixture context; raw record preserved; actual child starts0.',
    'model_v2':ref(HERE/'MODEL_V2/model.actual.json')}
dump(HERE/'delta.account.actual.json',account)
print(json.dumps({'frozen':ref(HERE/'frozen.manifest.json'),'delta_account':ref(HERE/'delta.account.actual.json'),
                  'binary':manifest['files'][next(i for i,row in enumerate(manifest['files'])
                                               if row['path'].endswith('g2_native_source_issuer_v572.exe'))]},ensure_ascii=True))
