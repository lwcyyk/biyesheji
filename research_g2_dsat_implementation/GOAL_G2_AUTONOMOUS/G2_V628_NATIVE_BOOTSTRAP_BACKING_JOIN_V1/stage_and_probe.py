"""Exercise live mapped-image backing using the exact compact loader."""

import ast
import ctypes as ct
from ctypes import wintypes as wt
from hashlib import sha256
import json
import msvcrt
import os
from pathlib import Path
import subprocess
import sys


HERE=Path(__file__).resolve().parent
BASE=HERE.parent
V624=BASE/'G2_V624_NATIVE_BOOTSTRAP_BY_REFERENCE_V1'
V625=BASE/'G2_V625_NATIVE_COMPACT_BOOTSTRAP_ENTRY_V1'
V626=BASE/'G2_V626_NATIVE_BOOTSTRAP_EARLY_SOURCE_AUDIT_V1'
V627=BASE/'G2_V627_NATIVE_BOOTSTRAP_DLL_NAME_JOIN_V1'
PLAN=BASE/'G2_V592_V590_MANAGEMENT_ADMISSION_BINDER_V1'/'inputs.bound.v1.json'
TOY=b"import json\nprint('BOOTSTRAP_FOOTPRINT='+json.dumps(BOOTSTRAP_FOOTPRINT,ensure_ascii=True,separators=(',',':')))\n"


def require(condition,label):
    if not condition:
        raise ValueError(label)


def ref(path,body):
    return {'path':str(path),'bytes':len(body),'sha256':sha256(body).hexdigest()}


def pinned(path,digest):
    raw=path.read_bytes()
    require(sha256(raw).hexdigest()==digest,f'V628_PIN_CHANGED:{path.name}')
    return raw


def save(path,raw):
    with path.open('xb') as f:
        require(f.write(raw)==len(raw),'V628_SHORT_WRITE')
    return ref(path,raw)


def wire(value):
    return (json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode('utf-8')


def once(text,old,new):
    require(text.count(old)==1,f'V628_LOADER_SITE:{old[:68]}')
    return text.replace(old,new,1)


def loader_source(raw,cache,backing):
    text=raw.decode('utf-8')
    start=text.index('def source_file_id(stream):')
    pointer=text.index('    data=(ctypes.c_ubyte*24)()',start)
    text=text[:start]+cache.decode('utf-8').rstrip()+'\n\n\ndef source_file_id(stream):\n    query=boot_file_id_function()\n'+text[pointer:]
    text=once(text,"    stack=ctypes.WinDLL(r'C:\\Windows\\System32\\kernel32.dll',use_last_error=True)",
              "    stack=boot_kernel_library()\n"
              "    ntdll=ctypes.WinDLL(r'C:\\Windows\\System32\\ntdll.dll',use_last_error=True)")
    marker='def verify_bootstrap_sources(plan):'
    text=once(text,marker,backing.decode('utf-8').rstrip()+'\n\n\n'+marker)
    text=once(text,"    return {'code_opens':boot_code_opens,'dll_request_labels':boot_dll_requests,'named_mapped_images':images,",
              "    bindings=bind_boot_image_backings(modules[:num],images,plan,ntdll)\n"
              "    return {'code_opens':boot_code_opens,'dll_request_labels':boot_dll_requests,'named_mapped_images':images,\n"
              "            'physical_backing_bindings':bindings,")
    return text.encode('utf-8')


def helpers():
    origin=V627/'continue_probe.py'
    raw=pinned(origin,'95c848befb9d00aa81671f22c745cedb7bdda25c6d343e7b996d85193fb5f57d')
    wanted={'actual_launch','helpers','pinned','require','wire','save'}
    selected=[n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef) and n.name in wanted]
    require(len(selected)==len(wanted),'V628_PINNED_CUSTODY_HELPERS')
    env={'ct':ct,'wt':wt,'HERE':HERE,'os':os,'sys':sys,'subprocess':subprocess,'msvcrt':msvcrt,
         'json':json,'sha256':sha256,'Path':Path,'ast':ast,'ref':ref,'V625':V625,'V624':V624}
    exec(compile(ast.Module(body=selected,type_ignores=[]),'<v628-v627-custody-functions>','exec'),env)
    v626=V626/'stage_and_probe.py'
    prior=pinned(v626,'b3714ca26784e0fa1c63c19a2517c6fe9668a3c5ac2f06d4cb03a29b64f76585')
    control=env['helpers'](prior)
    control['recipe'].__globals__['TOY']=TOY
    return env['actual_launch'](),control


def main():
    intent=HERE/'probe.intent.json'
    require(not intent.exists(),'V628_PROBE_SLOT_ALREADY_USED')
    previous=V627/'bootstrap_loader_v627.py.txt'
    raw=pinned(previous,'f6b93794c045a9727da97527fc90cb6f94e4fb2267c7f29c1a56b4dd749f78d2')
    cache=HERE/'cache_bootstrap_win32.py.txt'
    backing=HERE/'bind_image_backing.py.txt'
    loader=loader_source(raw,cache.read_bytes(),backing.read_bytes())
    manager_path=V627/'management_host.clock_candidate_v627.py'
    manifest=V627/'named_sources.actual.json'
    known=pinned(manifest,'77aad3b4c44ee627351908d2ee9a80328e4b88e0cff0598fd0fd68590db28ee2')
    historical=json.loads(known)
    manager=pinned(manager_path,historical['manager_candidate']['sha256'])
    api,callers=helpers()
    candidate=callers['manager_source'](manager,loader)
    compile(loader,'<v628-native-backing-loader>','exec')
    compile(candidate,'<v628-staged-manager-candidate>','exec')
    original=pinned(PLAN,'f4467419dadcb44451f2440f62ec1822d3b3ce3d9c6a1e43685eda1c8a4f784f')
    simulation=json.loads(original)
    expected=[row for row in simulation['runtime_sources'] if Path(row['path'])==Path(sys.executable)]
    require(len(expected)==1,'V628_CURRENT_FIXED_IMAGE_ROW')
    expected[0]['identity']='0'*48
    wrong=wire(simulation)
    other=HERE/'ordinary_catalogue_wrong_image_id.json'
    toy=HERE/'ordinary_driver.py.txt'
    save(other,wrong)
    save(toy,TOY)
    save(intent,wire({'ordinary_test_children_max':2,'formal_roles':0,'retries':0}))
    with PLAN.open('rb',buffering=0) as plan,toy.open('rb',buffering=0) as probe:
        prepare=callers['recipe']
        bound=prepare(plan,probe,original,api['file_id'],api['prefix'])
        positive=api['launch'](loader,bound,plan,probe,'backing_match',0,b'BOOTSTRAP_FOOTPRINT=')
        with other.open('rb',buffering=0) as alternative:
            invalid=prepare(alternative,probe,wrong,api['file_id'],api['prefix'])
            negative=api['launch'](loader,invalid,alternative,probe,'catalogue_id_refused',1,b'BOOT_MAPPED_CATALOGUE_FILE_ID_OR_LENGTH')
    footprint=json.loads(Path(positive['stdout']['path']).read_bytes().split(b'=',1)[1])
    proof=footprint['physical_backing_bindings']
    require(len(proof['objects'])==len(footprint['named_mapped_images'])==27 and
            all(row['same_ntstatus']==0 and row['file_and_section_closed'] for row in proof['objects']),
            'V628_PHYSICAL_MAPPED_JOIN_SET')
    require(proof['selected_native_calls']==297 and proof['metadata_requested_bytes']==2592 and
            proof['peak_query_and_section_handles']==2,'V628_RESOURCE_COUNTERS')
    explicit_absolute=sum(name.casefold()==r'c:\windows\system32\kernel32.dll' for name in footprint['dll_request_labels'])
    require(explicit_absolute==1 and sum(name.casefold()==r'c:\windows\system32\ntdll.dll'
                    for name in footprint['dll_request_labels'])==1,'V628_EARLY_LIBRARY_REQUESTS')
    record={'schema':'g2-v628-native-bootstrap-actual-image-backing/1','state':'ORDINARY_ALL_27_IMAGE_BACKINGS_MATCH',
            'prior':ref(manifest,known),'original_catalogue':ref(PLAN,original),
            'loader':save(HERE/'bootstrap_loader_v628.py.txt',loader),
            'manager_candidate':save(HERE/'management_host.clock_candidate_v628.py',candidate),
            'positive_terminal':positive,'wrong_id_terminal':negative,'footprint':footprint,
            'ordinary_kernel32_explicit_absolute_requests':explicit_absolute,'formal_source_read_credit':0,
            'formal_runtime_authority_proved':False,'formal_native_starts':0,'formal_native_remaining':1,
            'protected_writes':0,'qualified_for_dispatch':False}
    save(HERE/'image_backing.actual.json',wire(record))
    print(json.dumps({'state':record['state'],'mapped_objects':len(proof['objects']),
                      'new_binding_calls':proof['selected_native_calls'],'metadata_requests':proof['metadata_requested_bytes']}))


if __name__=='__main__':
    main()
