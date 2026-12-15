"""Hold the real V592 source set across one ordinary V628 bootstrap."""

import ast
import ctypes as ct
from ctypes import wintypes as wt
from contextlib import ExitStack
from hashlib import sha256
import json
import msvcrt
import os
from pathlib import Path
import subprocess
import sys
import types


HERE=Path(__file__).resolve().parent
BASE=HERE.parent
V592=BASE/'G2_V592_V590_MANAGEMENT_ADMISSION_BINDER_V1'
V624=BASE/'G2_V624_NATIVE_BOOTSTRAP_BY_REFERENCE_V1'
V625=BASE/'G2_V625_NATIVE_COMPACT_BOOTSTRAP_ENTRY_V1'
V626=BASE/'G2_V626_NATIVE_BOOTSTRAP_EARLY_SOURCE_AUDIT_V1'
V627=BASE/'G2_V627_NATIVE_BOOTSTRAP_DLL_NAME_JOIN_V1'
V628=BASE/'G2_V628_NATIVE_BOOTSTRAP_BACKING_JOIN_V1'
SDK=Path(r'D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py')
TOY=b"import json\nprint('BOOTSTRAP_FOOTPRINT='+json.dumps(BOOTSTRAP_FOOTPRINT,ensure_ascii=True,separators=(',',':')))\n"


def require(value,label):
    if not value:
        raise ValueError(label)


def ref(path,raw):
    return {'path':str(path),'bytes':len(raw),'sha256':sha256(raw).hexdigest()}


def pinned(path,digest):
    raw=path.read_bytes()
    require(sha256(raw).hexdigest()==digest,f'V629_INPUT_CHANGED:{path.name}')
    return raw


def put(path,raw):
    with path.open('xb') as f:
        require(f.write(raw)==len(raw),'V629_SHORT_RECORD')
    return ref(path,raw)


def wire(data):
    return (json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode('utf-8')


def sdk_module():
    raw=pinned(SDK,'1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d')
    sdk=types.ModuleType('_v629_source_window_sdk')
    sdk.__file__=str(SDK)
    sys.modules[sdk.__name__]=sdk
    exec(compile(raw,str(SDK),'exec'),sdk.__dict__)
    limits=sdk.default_limits()
    limits['R2'].update(work_calls=10000,tail_calls=4096,work_read_bytes=64*1024*1024,tail_read_bytes=8*1024*1024)
    limits['R3']['handles']=512
    return sdk,sdk.Win32(sdk.new_budget(limits))


def guards(api):
    manager=V592/'management_host.bound.v1.py'
    raw=pinned(manager,'53cdd7052ab0f63b15496f82eec1da1acc6e47a05429054c49c23308bd8812a8')
    parsed=ast.parse(raw)
    wanted={'require','pin_source','recheck','codec_authority','require_codec_descriptor',
            'pin_runtime_sources','recheck_runtime_sources'}
    constants={'DIRECTORY','PYTHON','SD_OWNERS'}
    body=[]
    for node in parsed.body:
        if isinstance(node,ast.FunctionDef) and node.name in wanted:
            body.append(node)
        elif isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id in constants for t in node.targets):
            body.append(node)
    require(len(body)==len(wanted)+len(constants),'V629_ONLY_EXISTING_CUSTODY_DEFINITIONS')
    env={'api':api,'Path':Path,'BASE':BASE,'os':os,'sha256':sha256}
    exec(compile(ast.Module(body=body,type_ignores=[]),'<v629-v592-custody-definitions>','exec'),env)
    helper=BASE/'G2_V542_NATIVE_FOUR_OBJECT_PUBLICATION_V1'/'prepare_protected.py'
    src=pinned(helper,'bb1d944a4eef297f3c5b3410d5457cd712da7ebc5cbc04a7ba4154d8d75166df')
    auth=types.ModuleType('_v629_ordinary_identity')
    auth.__file__=str(helper)
    exec(compile(src,str(helper),'exec'),auth.__dict__)
    return env,auth.ordinary_actor,ref(manager,raw)


def loaded_controls():
    path=V628/'stage_and_probe.py'
    raw=pinned(path,'c4f9431cf50ff4819ce0fdfd6d149615ea4761b20642f717415a3c3f89672a0c')
    names={'helpers','require','pinned','ref'}
    tree=ast.parse(raw)
    picked=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names]
    require(len(picked)==len(names),'V629_PINNED_CHILD_PROBE_DEFINITIONS')
    env={'ast':ast,'ct':ct,'wt':wt,'json':json,'sha256':sha256,'Path':Path,'subprocess':subprocess,
         'sys':sys,'os':os,'msvcrt':msvcrt,'TOY':TOY,'HERE':HERE,'V624':V624,'V625':V625,'V626':V626,'V627':V627}
    exec(compile(ast.Module(body=picked,type_ignores=[]),'<v629-v628-original-handle-probe>','exec'),env)
    return env['helpers']()


def main():
    intent=HERE/'ordinary_window.intent.json'
    require(not intent.exists(),'V629_ORDINARY_WINDOW_ALREADY_USED')
    plan_path=V592/'inputs.bound.v1.json'
    plan_raw=pinned(plan_path,'f4467419dadcb44451f2440f62ec1822d3b3ce3d9c6a1e43685eda1c8a4f784f')
    plan=json.loads(plan_raw)
    require(not plan['dispatch_enabled'] and plan['candidate_attempt_remaining']==0 and
            all(value is None for value in plan['formal_approved_resources'].values()),'V629_NO_FORMAL_ENABLEMENT')
    loader_path=V628/'bootstrap_loader_v628.py.txt'
    loader=pinned(loader_path,'3da4bd0d9e74010671989c3fd93c046f3668d6bd7d65438a477943c63fe58002')
    sdk,api=sdk_module()
    custody,ordinary_actor,manager=guards(api)
    child,recipe=loaded_controls()
    input_driver=HERE/'inert_observer_driver.py.txt'
    put(input_driver,TOY)
    slot=put(intent,wire({'maximum_ordinary_children':1,'formal_subjects':0,'no_retry':True}))
    with ordinary_actor(sdk,api) as (actor,ordinary),ExitStack() as leases:
        sources,parents,authority=custody['pin_runtime_sources'](leases,ordinary,plan)
        guarded={str(row['path']).casefold():ident for row,(handle,ident) in zip(plan['runtime_sources'],sources,strict=True)}
        require(len(guarded)==167 and len(authority)==8 and all(not handle.closed for handle,_ in sources),
                'V629_ALL_ORIGINAL_SOURCES_HELD')
        with plan_path.open('rb',buffering=0) as source,input_driver.open('rb',buffering=0) as driver:
            prepared=recipe['recipe'](source,driver,plan_raw,child['file_id'],child['prefix'])
            birth_window={'start_qpc_ns':sdk.moment_ns(),'live_handles':api.budget.live_handles,
                          'source_handles':len(sources),'parent_handles':len(parents)}
            guards_before=api.budget.snapshot()
            terminal=child['launch'](loader,prepared,source,driver,'continuous_guard_inert_child',0,b'BOOTSTRAP_FOOTPRINT=')
            exit_qpc=sdk.moment_ns()
        raw=Path(terminal['stdout']['path']).read_bytes()
        footprint=json.loads(raw.split(b'=',1)[1])
        require(exit_qpc>birth_window['start_qpc_ns'] and terminal['same_original'] and terminal['exit']==0 and
                terminal['stdout_EOF'] and terminal['stderr_EOF'],'V629_ORIGINAL_EXIT_IN_CONTINUOUS_WINDOW')
        require(all(not handle.closed for handle,_ in sources),'V629_SOURCE_HANDLE_RELEASED_TOO_EARLY')
        rows=footprint['physical_backing_bindings']['objects']
        for row in rows:
            expected=guarded.get(row['path'].casefold())
            require(expected is not None and all(expected[key]==row[key] for key in ('identity','bytes')) and
                    row['same_ntstatus']==0 and row['file_and_section_closed'],'V629_LIVE_IMAGE_AND_HELD_SOURCE_ID')
        require(len(rows)==27 and all(path.casefold() in guarded for path in footprint['code_opens']),
                'V629_SAME_WINDOW_SOURCE_OPEN_SET')
        custody['recheck_runtime_sources'](sources,parents,authority,ordinary)
        pre_release=api.budget.snapshot()
    after=api.budget.snapshot()
    require(after['live_handles']==0 and not api.budget.retained,'V629_END_ALL_OWNED_HANDLES')
    report={'schema':'g2-v629-native-bootstrap-same-window-custody/1',
            'state':'ONE_ORDINARY_BOOTSTRAP_CROSSED_REAL_167_SOURCE_GUARDS',
            'intent':slot,'catalogue':ref(plan_path,plan_raw),'loader':ref(loader_path,loader),'manager_definitions':manager,
            'ordinary_parent':actor,'held_before_create':birth_window,'child_terminal':terminal,
            'known_exit_observed_qpc_ns':exit_qpc,'scope_pass':{'named_images':len(rows),'code_open_events':len(footprint['code_opens']),
                                                              'authority_checks':len(authority),'same_inherited_runtime':True},
            'ordinary_parent_before_create':guards_before,'ordinary_parent_before_release':pre_release,
            'ordinary_parent_after_close':after,'ordinary_child_backing_queries':footprint['physical_backing_bindings'],
            'formal_runtime_authority_proved':False,'formal_native_starts':0,'formal_native_remaining':1,
            'protected_writes':0,'formal_source_credit':0}
    put(HERE/'window.actual.json',wire(report))
    print(json.dumps({'state':report['state'],'source_guards':len(sources),'named_images':len(rows),
                      'ordinary_after_close':after}))


if __name__=='__main__':
    main()
