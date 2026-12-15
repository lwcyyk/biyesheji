"""Finish the named boot-source join without retrying the preserved V626 slot."""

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
V622=BASE/'G2_V622_NATIVE_OBSERVER_R7_SHARED_RECORDS_V1'
PLAN=BASE/'G2_V592_V590_MANAGEMENT_ADMISSION_BINDER_V1'/'inputs.bound.v1.json'


def require(value,issue):
    if not value:
        raise ValueError(issue)


def pinned(path,digest):
    raw=path.read_bytes()
    require(sha256(raw).hexdigest()==digest,f'V627_PIN_CHANGED:{path.name}')
    return raw


def ref(path,raw):
    return {'path':str(path),'bytes':len(raw),'sha256':sha256(raw).hexdigest()}


def save(path,raw):
    with path.open('xb') as f:
        require(f.write(raw)==len(raw),'V627_SHORT_WRITE')
    return ref(path,raw)


def wire(value):
    return (json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode('utf-8')


def helpers(raw):
    names={'need','pinned','ref','save','one','jsonwire','loader_source','manager_source','driver_source','recipe'}
    selected=[n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef) and n.name in names]
    require(len(selected)==len(names),'V627_EXACT_COMPONENT_HELPERS')
    env={'Path':Path,'sha256':sha256,'json':json,'ast':ast,'HERE':HERE}
    exec(compile(ast.Module(body=selected,type_ignores=[]),'<v627-frozen-v626-functions>', 'exec'),env)
    return env


def actual_launch():
    v625=V625/'stage_and_probe.py'
    raw=pinned(v625,'ec3f440c7c473d341452093b9f0cde5ce52cded6c66d531ecdc11b8cf1045875').decode('utf-8')
    statement=next(n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef) and n.name=='launch')
    task=ast.get_source_segment(raw,statement)
    expected="need(out in (needle,needle.replace(b'\\r\\n',b'\\n')) and not err,"
    require(task.count(expected)==1,'V627_HARNESS_EXPECTED_PREFIX')
    task=task.replace(expected,'need(out.startswith(needle) and not err,',1)
    gate="    need(same and 0<created<exited and code==expected,'V625_FIXTURE_ORIGINAL_EXIT:'+lane)"
    require(task.count(gate)==1,'V627_HARNESS_TERMINAL_SITE')
    task=task.replace(gate,"    save(HERE/(lane+'.terminal.json'),(json.dumps(result,indent=2)+'\\n').encode('utf-8'))\n"+gate,1)
    env={'ct':ct,'wt':wt,'HERE':HERE,'os':os,'sys':sys,'subprocess':subprocess,'msvcrt':msvcrt,
         'save':save,'need':require,'json':json}
    exec(compile(task,'<v627-pinned-v625-terminal-probe>','exec'),env)
    prior=V624/'ordinary_round_trip.py'
    prev=pinned(prior,'01091a956014bf2b98fb98e7146a2056930409e46fff811ef5beb11de0553ef4')
    names={'need','bind_api','file_id','frame_fields','prefix'}
    picked=[n for n in ast.parse(prev).body if isinstance(n,ast.FunctionDef) and n.name in names]
    require(len(picked)==len(names),'V627_PINNED_IDENTITY_AND_RECIPE_HELPERS')
    env.update(KERNEL=ct.WinDLL(r'C:\Windows\System32\kernel32.dll',use_last_error=True))
    exec(compile(ast.Module(body=picked,type_ignores=[]),'<v627-pinned-v624-identity>', 'exec'),env)
    return env


def check_labels(source):
    env={'os':os}
    exec(compile(source,'<v627-exact-dll-match-predicate>','exec'),env)
    match=env['identify_bootstrap_dll']
    standard=r'C:\Windows\System32\kernel32.dll'
    allowed={os.path.normcase(os.path.normpath(standard))}
    trials=[
        ('extensionless_unique','kernel32',{'kernel32.dll':1},True),
        ('extensionless_ambiguous','kernel32',{'kernel32.dll':2},False),
        ('extensionless_absent','kernel32',{},False),
        ('relative_path_refused',r'sub\kernel32',{'kernel32.dll':1},False),
        ('absolute_in_catalogue',standard,{},True),
        ('absolute_wrong_location',r'C:\other\kernel32.dll',{'kernel32.dll':1},False),
    ]
    for name,path,counts,want in trials:
        require(match(path,allowed,counts)==want,'V627_DLL_NAME_CONTROL:'+name)
    return {name:want for name,_,_,want in trials}


def main():
    intent=HERE/'probe.intent.json'
    require(not intent.exists(),'V627_ORDINARY_SLOT_ALREADY_USED')
    old_stdout=V626/'ordinary_named_prefix_pass.stdout.raw'
    old_stderr=V626/'ordinary_named_prefix_pass.stderr.raw'
    failed=pinned(old_stderr,'b3d1a8d7d85c75c6945ca31d5b459db0389cb8c7621c49c84ee4f9daba3df408')
    require(old_stdout.read_bytes()==b'' and b'BOOT_RECIPE_DLL_REQUEST_UNRESOLVED' in failed,
            'V627_V626_FAILURE_ORIGINAL')
    v626=V626/'stage_and_probe.py'
    source=pinned(v626,'b3714ca26784e0fa1c63c19a2517c6fe9668a3c5ac2f06d4cb03a29b64f76585')
    reuse=helpers(source)
    one=reuse['one']
    base_loader=V625/'bootstrap_loader.py.txt'
    raw=pinned(base_loader,'03f609bbaaf019ae4268261def11cecae3bdf90a988febe9938699b1bf421677')
    collector=V626/'startup_audit.py.txt'
    verification=V626/'verify_startup.py.txt'
    current=pinned(verification,'619871a6f31ee820d4dafed50b4640357c83057626605b0a9c05aed9c34379cd').decode('utf-8')
    rule=HERE/'dll_name_join.py.txt'
    extension=rule.read_bytes()
    verify=one(current,'        identified=key(path) in allowed if os.path.isabs(path) else names.get(key(path))==1\n'
               '        require_boot(identified,\'BOOT_RECIPE_DLL_REQUEST_UNRESOLVED\')',
               '        require_boot(identify_bootstrap_dll(path,allowed,names),\'BOOT_RECIPE_DLL_REQUEST_UNRESOLVED:\'+path)')
    verify=(extension.decode('utf-8').rstrip()+'\n\n\n'+verify).encode('utf-8')
    loader=reuse['loader_source'](raw,collector.read_bytes(),verify)
    manager=V625/'management_host.clock_candidate_v625.py'
    manager_raw=pinned(manager,'5987ec2c8358e767d3d4c99b3f5a96eae47adb77fbbac6932fd784e96423111e')
    candidate=reuse['manager_source'](manager_raw,loader)
    driver=V622/'observer_driver.source.v622.py'
    dr=pinned(driver,'1f3a1d786f303529cdaab1788715e44332c45b18a21616d838ff4ae3877a274a')
    driver_candidate=reuse['driver_source'](dr)
    for part in (loader,candidate,driver_candidate):
        compile(part,'<v627-staged-source>', 'exec')
    labels=check_labels(extension)
    original=pinned(PLAN,'f4467419dadcb44451f2440f62ec1822d3b3ce3d9c6a1e43685eda1c8a4f784f')
    plan=json.loads(original)
    python_path=Path(sys.executable)
    remove=[row for row in plan['runtime_sources'] if Path(row['path'])==python_path]
    require(len(remove)==1,'V627_CURRENT_TIME_PINNED_EXE')
    remove[0]['path']=str(HERE/'inert-negative-only.exe')
    altered=reuse['jsonwire'](plan)
    excluded=HERE/'ordinary_catalogue_missing_python.json'
    toy=HERE/'ordinary_driver.py.txt'
    raw_toy=pinned(V626/'ordinary_driver.py.txt',
                   sha256(b"import json\nprint('BOOTSTRAP_FOOTPRINT='+json.dumps(BOOTSTRAP_FOOTPRINT,ensure_ascii=True,separators=(',',':')))\n").hexdigest())
    reuse['recipe'].__globals__['TOY']=raw_toy
    save(excluded,altered)
    save(toy,raw_toy)
    save(intent,wire({'scope':'ordinary independent validation only','processes_max':2,'formal_role_starts':0,'retries':0}))
    api=actual_launch()
    launch,identity,prefix=(api[name] for name in ('launch','file_id','prefix'))
    with PLAN.open('rb',buffering=0) as catalogue,toy.open('rb',buffering=0) as driver_file:
        good=reuse['recipe'](catalogue,driver_file,original,identity,prefix)
        normal=launch(loader,good,catalogue,driver_file,'ordinary_catalogue_pass',0,b'BOOTSTRAP_FOOTPRINT=')
        with excluded.open('rb',buffering=0) as wrong:
            bad=reuse['recipe'](wrong,driver_file,altered,identity,prefix)
            refused=launch(loader,bad,wrong,driver_file,'missing_python_refused',1,b'BOOT_RECIPE_UNLISTED_MAPPED_IMAGE')
    footprint=json.loads(Path(normal['stdout']['path']).read_bytes().split(b'=',1)[1])
    require(any(Path(path)==python_path for path in footprint['named_mapped_images']) and
            footprint['selected_native_calls']==2+len(footprint['named_mapped_images']) and
            any(str(path).casefold()=='kernel32' for path in footprint['dll_request_labels']),
            'V627_ACTUAL_EXTENSIONLESS_JOIN_EVIDENCE')
    result={'schema':'g2-v627-native-bootstrap-named-DLL-join/1','state':'ORDINARY_EARLY_SOURCE_JOIN_PASS_AND_EXCLUSION_REFUSED',
            'V626_original_failed_stdout':ref(old_stdout,b''),'V626_original_failed_stderr':ref(old_stderr,failed),
            'V626_original_terminal_receipt_available':False,'loader':save(HERE/'bootstrap_loader_v627.py.txt',loader),
            'manager_candidate':save(HERE/'management_host.clock_candidate_v627.py',candidate),
            'driver_candidate':save(HERE/'observer_driver.source.v627.py',driver_candidate),
            'catalogue':ref(PLAN,original),'basename_predicate_controls':labels,
            'observed_bootstrap_footprint':footprint,'ordinary_normal_terminal':normal,'ordinary_refusal_terminal':refused,
            'actual_formal_runtime_identity_certified':False,'qualified_for_dispatch':False,
            'formal_native_starts':0,'protected_writes':0,'formal_native_remaining':1}
    save(HERE/'named_sources.actual.json',wire(result))
    print(json.dumps({'state':result['state'],'code_opens':len(footprint['code_opens']),
                      'named_images':len(footprint['named_mapped_images']),
                      'selected_native_calls':footprint['selected_native_calls']}))


if __name__=='__main__':
    main()
