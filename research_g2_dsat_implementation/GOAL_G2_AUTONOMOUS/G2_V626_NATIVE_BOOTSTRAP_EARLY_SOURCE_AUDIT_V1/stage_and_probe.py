"""Measure and gate the exact inherited-source loader's early named sources."""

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
V622=BASE/'G2_V622_NATIVE_OBSERVER_R7_SHARED_RECORDS_V1'
PLAN=BASE/'G2_V592_V590_MANAGEMENT_ADMISSION_BINDER_V1'/'inputs.bound.v1.json'
TOY=b"import json\nprint('BOOTSTRAP_FOOTPRINT='+json.dumps(BOOTSTRAP_FOOTPRINT,ensure_ascii=True,separators=(',',':')))\n"


def need(condition,issue):
    if not condition:
        raise ValueError(issue)


def ref(path,raw):
    return {'path':str(path),'bytes':len(raw),'sha256':sha256(raw).hexdigest()}


def pinned(path,digest):
    raw=path.read_bytes()
    need(sha256(raw).hexdigest()==digest,f'V626_REFERENCE_CHANGED:{path.name}')
    return raw


def save(path,raw):
    with path.open('xb') as f:
        need(f.write(raw)==len(raw),'V626_STAGE_WRITE')
    return ref(path,raw)


def jsonwire(data):
    return (json.dumps(data,ensure_ascii=True,separators=(',',':'))+'\n').encode('ascii')


def one(text,old,new):
    need(text.count(old)==1,f'V626_SOURCE_SITE:{old[:73]}')
    return text.replace(old,new,1)


def loader_source(raw,collector,verify):
    text=raw.decode('utf-8').replace('\r\n','\n')
    text=one(text,'def read_bootstrap_recipe():',verify.decode('utf-8').rstrip()+'\n\n\n'
             +'def read_bootstrap_recipe():')
    text=one(text,'    return capsule,driver','    return capsule,driver,verify_bootstrap_sources(plan)')
    text=one(text,'capsule,driver=read_bootstrap_recipe()','capsule,driver,footprint=read_bootstrap_recipe()')
    text=one(text,"{'__name__':'__main__','CAPSULE':capsule}",
              "{'__name__':'__main__','CAPSULE':capsule,'BOOTSTRAP_FOOTPRINT':footprint}")
    return (collector.decode('utf-8').rstrip()+'\n\n\n'+text).encode('utf-8')


def manager_source(raw,loader):
    text=raw.decode('utf-8')
    lines=text.splitlines(keepends=True)
    parsed=ast.parse(text)
    node=next(n for n in parsed.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name)
              and n.targets[0].id=='BOOT_RECIPE_LOADER')
    need(node.lineno==node.end_lineno,'V626_MANAGER_LITERAL')
    lines[node.lineno-1]='BOOT_RECIPE_LOADER='+repr(loader.decode('utf-8'))+'\n'
    return ''.join(lines).encode('utf-8')


def driver_source(raw):
    text=raw.decode('utf-8')
    marker="    result['source_consumption_scope']='open selection observed after bootstrap; dynamic generated-code and initial interpreter proof remain separate'"
    return one(text,marker,marker+"\n    result['boot_named_source_observation']=BOOTSTRAP_FOOTPRINT").encode('utf-8')


def probe_helpers():
    path=V625/'stage_and_probe.py'
    raw=pinned(path,'ec3f440c7c473d341452093b9f0cde5ce52cded6c66d531ecdc11b8cf1045875')
    funcs=ast.parse(raw)
    selected=next(n for n in funcs.body if isinstance(n,ast.FunctionDef) and n.name=='launch')
    source=ast.get_source_segment(raw.decode('utf-8'),selected)
    source=one(source,"need(out in (needle,needle.replace(b'\\r\\n',b'\\n')) and not err,",
               'need(out.startswith(needle) and not err,')
    env={'ct':ct,'wt':wt,'HERE':HERE,'os':os,'sys':sys,'subprocess':subprocess,
         'msvcrt':msvcrt,'save':save,'need':need}
    exec(compile(source,'<v626-pinned-launch-with-output-prefix>','exec'),env)
    v624=V624/'ordinary_round_trip.py'
    prior=pinned(v624,'01091a956014bf2b98fb98e7146a2056930409e46fff811ef5beb11de0553ef4')
    names={'need','bind_api','file_id','frame_fields','prefix'}
    selected=[n for n in ast.parse(prior).body if isinstance(n,ast.FunctionDef) and n.name in names]
    env.update(json=json,KERNEL=ct.WinDLL(r'C:\Windows\System32\kernel32.dll',use_last_error=True))
    exec(compile(ast.Module(body=selected,type_ignores=[]),'<v626-pinned-fixture-source-join>','exec'),env)
    return env


def recipe(plan,driver,plan_bytes,file_id,prefix):
    dynamic={'directory':str(HERE),'private_sddl':'ordinary_fixture_scope',
             'contract_ref':{'scope':'no roles'},'ack_read_handle':'200',
             'shared_deadline':{'--work-until':'124000','--tail-until':'134000'}}
    frame=prefix(plan_bytes,dynamic)+TOY
    return jsonwire({'schema':'g2-v625-observer-bootstrap-source-recipe/1',
                     'plan':{'bytes':len(plan_bytes),'sha256':sha256(plan_bytes).hexdigest(),'identity':file_id(plan)},
                     'driver':{'bytes':len(TOY),'sha256':sha256(TOY).hexdigest(),'identity':file_id(driver)},
                     'expanded':{'bytes':len(frame),'sha256':sha256(frame).hexdigest()},'dynamic':dynamic})


def main():
    slot=HERE/'probe.intent.json'
    need(not slot.exists(),'V626_ORDINARY_PROBE_ALREADY_USED')
    v625=V625/'bootstrap_loader.py.txt'
    original=pinned(v625,'03f609bbaaf019ae4268261def11cecae3bdf90a988febe9938699b1bf421677')
    audit=HERE/'startup_audit.py.txt'
    verify=HERE/'verify_startup.py.txt'
    loader=loader_source(original,audit.read_bytes(),verify.read_bytes())
    manager=V625/'management_host.clock_candidate_v625.py'
    manager_raw=pinned(manager,'5987ec2c8358e767d3d4c99b3f5a96eae47adb77fbbac6932fd784e96423111e')
    candidate=manager_source(manager_raw,loader)
    driver=V622/'observer_driver.source.v622.py'
    driver_raw=pinned(driver,'1f3a1d786f303529cdaab1788715e44332c45b18a21616d838ff4ae3877a274a')
    dr=driver_source(driver_raw)
    for program in (loader,candidate,dr):
        compile(program,'<v626-current-source-only>', 'exec')
    plan_raw=pinned(PLAN,'f4467419dadcb44451f2440f62ec1822d3b3ce3d9c6a1e43685eda1c8a4f784f')
    settings=json.loads(plan_raw)
    exe=Path(sys.executable)
    displaced=[row for row in settings['runtime_sources'] if Path(row['path'])==exe]
    need(len(displaced)==1,'V626_CURRENT_EXE_IS_CATALOGUED')
    displaced[0]['path']=str(HERE/'ordinary-nonexistent-replacement.exe')
    excluded=HERE/'ordinary_catalogue_missing_python.json'
    excluded_raw=jsonwire(settings)
    toy=HERE/'ordinary_driver.py.txt'
    save(excluded,excluded_raw)
    save(toy,TOY)
    trial=save(slot,jsonwire({'ordinary_processes_max':2,'formal_roles':0,'automatic_retries':0}))
    options=probe_helpers()
    launch,file_id,prefix=(options[n] for n in ('launch','file_id','prefix'))
    with PLAN.open('rb',buffering=0) as original_plan,toy.open('rb',buffering=0) as inert:
        wire=recipe(original_plan,inert,plan_raw,file_id,prefix)
        positive=launch(loader,wire,original_plan,inert,'ordinary_named_prefix_pass',0,b'BOOTSTRAP_FOOTPRINT=')
        with excluded.open('rb',buffering=0) as wrong:
            alternate=recipe(wrong,inert,excluded_raw,file_id,prefix)
            negative=launch(loader,alternate,wrong,inert,'ordinary_missing_python_refused',1,b'BOOT_RECIPE_UNLISTED_MAPPED_IMAGE')
    stdout=Path(positive['stdout']['path']).read_bytes()
    footprint=json.loads(stdout.split(b'=',1)[1])
    need(any(Path(path)==exe for path in footprint['named_mapped_images']),'V626_CURRENT_EXE_OBSERVED')
    need(footprint['selected_native_calls']==2+len(footprint['named_mapped_images']),'V626_NAMESPACE_CALL_COUNT')
    result={'schema':'g2-v626-native-bootstrap-early-source-audit/1','state':'ORDINARY_NAMED_PREFIX_VERIFIED_AND_EXCLUSION_REFUSED',
            'attempt':trial,'V625_loader':ref(v625,original),'loader':save(HERE/'bootstrap_loader_v626.py.txt',loader),
            'manager_candidate':save(HERE/'management_host.clock_candidate_v626.py',candidate),
            'driver_candidate':save(HERE/'observer_driver.source.v626.py',dr),
            'ordinary_manifest':ref(PLAN,plan_raw),'positive_terminal':positive,'excluded_python_terminal':negative,
            'ordinary_footprint':footprint,'formal_role_starts':0,'formal_native_remaining':1,'protected_writes':0,
            'formal_loaded_source_identity_proved':False,'qualified_for_dispatch':False}
    save(HERE/'early_audit.actual.json',(json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode())
    print(json.dumps({'state':result['state'],'code_opens':len(footprint['code_opens']),
                      'named_images':len(footprint['named_mapped_images']),'named_native_calls':footprint['selected_native_calls']}))


if __name__=='__main__':
    main()
