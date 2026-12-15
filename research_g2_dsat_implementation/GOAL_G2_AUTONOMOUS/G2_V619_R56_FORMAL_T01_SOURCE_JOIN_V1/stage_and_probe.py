"""Bind the V619 R56 source tree and observe the component without role main."""

import ast
import ctypes
from ctypes import wintypes
from hashlib import sha256
import json
from pathlib import Path
import subprocess


HERE=Path(__file__).resolve().parent
BASE=HERE.parent
V457=BASE/'G2_V457_REGRESSION_PROTECTED_PREPARATION_V1'
V613=BASE/'G2_V613_R56_SAME_W_CONSUMED_SOURCE_COMPONENT_V1'
OLD_LEAF='G2_R56_DIRECT_SOURCE_V26'
NEW_LEAF='G2_R56_DIRECT_SOURCE_V619'


def check(value,label):
    if not value:
        raise ValueError(label)


def reference(path,raw):
    return {'path':str(path),'bytes':len(raw),'sha256':sha256(raw).hexdigest()}


def pinned(row):
    path=Path(row['path'])
    raw=path.read_bytes()
    check(reference(path,raw)==row,f'V619_SOURCE_CHANGED:{path.name}')
    return raw


def fixed(path,digest):
    raw=path.read_bytes()
    check(sha256(raw).hexdigest()==digest,f'V619_BOUND_CONTROL_CHANGED:{path.name}')
    return raw


def create(path,body):
    with path.open('xb') as stream:
        check(stream.write(body)==len(body),'V619_STAGE_WRITE')
    return reference(path,body)


def wire(value):
    return (json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode('utf-8')


def once(text,old,new):
    check(text.count(old)==1,f'V619_SOURCE_SITE:{old[:64]}')
    return text.replace(old,new,1)


def validator(raw,reader):
    text=raw.decode('utf-8').replace(OLD_LEAF,NEW_LEAF)
    newline='\r\n' if '\r\n' in text else '\n'
    anchor='def observe_t01_loaded_paths():'
    text=once(text,anchor,reader.decode('utf-8').rstrip().replace('\n',newline)+newline*3+anchor)
    old=('                result, witness, references = function(policy, budget, suffix)\n'
         '                verify_loaded_origins(policy["_runtime"])\n'
         '                if test_id == "R52-MF-T01" and suffix == "BASE":\n')
    wanted=('                source_finder = None\n'
            '                if test_id=="R52-MF-T01" and suffix=="BASE":\n'
            '                    source_finder,source_receipts=make_t01_source_finder(native)\n'
            '                    sys.meta_path.insert(0,source_finder)\n'
            '                try:\n'
            '                    result, witness, references = function(policy, budget, suffix)\n'
            '                finally:\n'
            '                    if source_finder is not None:sys.meta_path.remove(source_finder)\n'
            '                verify_loaded_origins(policy["_runtime"])\n'
            '                if source_finder is not None:\n'
            '                    require(set(source_receipts)==set(T01_PYTHON_MODULES),"T01_SOURCE_EXECUTION_INCOMPLETE")\n'
            '                    witness["T01_python_consumed"]=source_receipts\n')
    return once(text,old.replace('\n',newline),wanted.replace('\n',newline)).encode('utf-8')


def callable_ast(raw,name):
    return next(n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef) and n.name==name)


def stage_sources(old,path,reader):
    values={row['relative']:pinned(row['source_ref']) for row in old['files']}
    target_old=values['targeted_validator.py']
    target=validator(target_old,reader)
    for name in ('verify_t01_runtime_catalogue','verify_t01_extension_images','exercise','main'):
        check(ast.dump(callable_ast(target_old,name))==ast.dump(callable_ast(target,name)),
              'V619_UNEXPECTED_ACCEPTANCE_FUNCTION_DELTA:'+name)
    values['targeted_validator.py']=target
    old_target=sha256(target_old).hexdigest()
    for name in ('root_provider.py','trusted_h.py'):
        text=values[name].decode('utf-8').replace(OLD_LEAF,NEW_LEAF)
        if name=='trusted_h.py':
            text=once(text,old_target,sha256(target).hexdigest())
        values[name]=text.encode('utf-8')
    base=values['direct_loader.py'].decode('utf-8').replace(OLD_LEAF,NEW_LEAF)
    old_specs=next(line for line in base.splitlines() if line.startswith('_SPECS = '))
    specs=ast.literal_eval(old_specs.split('=',1)[1].strip())
    check({leaf for leaf,_,_ in specs.values()}==set(values)-{'direct_loader.py'},'V619_LOADER_SOURCE_SET')
    for key,(leaf,_,_) in tuple(specs.items()):
        current=values[leaf]
        specs[key]=(leaf,len(current),sha256(current).hexdigest())
    base=once(base,old_specs,'_SPECS = '+repr(specs))
    check(base.count('_QUALIFIED_LOADER_READY = False')==1 and 'if not _QUALIFIED_LOADER_READY:' in base,
          'V619_LOADER_GATE_MOVED')
    values['direct_loader.py']=base.encode('utf-8')
    path.mkdir()
    references=[]
    for name,raw in values.items():
        if name.endswith('.py'):
            compile(raw,str(path/name),'exec')
        references.append(create(path/name,raw))
    return references


def observe(exe,probe):
    dll=ctypes.WinDLL(r'C:\Windows\System32\kernel32.dll',use_last_error=True)
    query=dll.GetProcessTimes
    query.argtypes=[wintypes.HANDLE]+[ctypes.POINTER(wintypes.FILETIME)]*4
    query.restype=wintypes.BOOL
    pid=dll.GetProcessId
    pid.argtypes=[wintypes.HANDLE]
    pid.restype=wintypes.DWORD
    with subprocess.Popen([str(exe),'-I','-S','-B','-u','-X','utf8',str(probe)],cwd=HERE,
                          stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                          creationflags=subprocess.CREATE_NO_WINDOW) as child:
        stdout,stderr=child.communicate()
        handle=int(child._handle)
        got=pid(handle)
        born,gone,kernel,user=(wintypes.FILETIME() for _ in range(4))
        seen=query(handle,ctypes.byref(born),ctypes.byref(gone),ctypes.byref(kernel),ctypes.byref(user))
        created,exited=(v.dwHighDateTime*(1<<32)+v.dwLowDateTime for v in (born,gone))
        result={'pid':got,'created':str(created),'exited':str(exited),'exit_code':child.returncode,
                'same_original':bool(seen and child.pid==got),'stdout_EOF':True,'stderr_EOF':True}
    result['stdout']=create(HERE/'probe.stdout.raw',stdout)
    result['stderr']=create(HERE/'probe.stderr.raw',stderr)
    create(HERE/'probe.terminal.json',wire(result))
    check(result['same_original'] and 0<created<exited and result['exit_code']==0 and not stderr,'V619_PROBE_TERMINAL')
    return json.loads(stdout),result


def project_witness(actual, old, cap):
    journal=pinned(old['journal'])
    records=[json.loads(raw)['witness'] for raw in journal.splitlines()]
    check(len(records)==20 and records[0]['variant_id']=='R52-MF-T01/BASE','V619_PROJECTED_WITNESS_ROWS')
    first=records[0]
    first['T01_python_consumed']=actual['consumed']
    first['T01_loaded_paths']=actual['loaded_paths']
    first['T01_extension_backing']=actual['extension_images']
    body=(json.dumps({'variants':records,'infrastructure_failure':None},sort_keys=True,separators=(',',':'),
                     ensure_ascii=True,allow_nan=False)+'\n').encode('utf-8')
    check(len(body)<=cap,'V619_SCOPED_WITNESS_PROJECTION_LIMIT')
    return {'sample_length':len(body),'cap':cap,'unused':cap-len(body),'sha256':sha256(body).hexdigest(),
            'scope':'V613 ordinary variant rows rendered with the current ordinary T01 receipt. No observation of a full formal witness.'}


def main():
    need_absent=not (HERE/'probe.intent.json').exists()
    check(need_absent,'V619_COMPONENT_ALREADY_ATTEMPTED')
    plan=V457/'r56_exact_preparation_manifest.json'
    old_raw=fixed(plan,'d1f46b72dabc3c8671cd31a04a46b0711dd2213b7fd4deB70371f0aa91eca491'.lower())
    old=json.loads(old_raw)
    reader_path=HERE/'t01_native_reader.py.txt'
    reader=reader_path.read_bytes()
    staged=HERE/'CANDIDATE'
    leaf=Path(old['target_root']).parent/NEW_LEAF
    check(not leaf.exists(),'V619_HISTORIC_PROTECTION_BOUNDARY')
    new=stage_sources(old,staged,reader)
    actual_path=V613/'same_W.actual.json'
    actual_raw=fixed(actual_path,'79619daa9524e874bf7ba613aee8bc8638f20132a8cf6559102d2966cd1419d0')
    package=HERE/'staged_package.json'
    freeze={'schema':'g2-v619-R56-unpublished-formal-source-candidate/1','prior_catalogue':reference(plan,old_raw),
            'prior_same_W':reference(actual_path,actual_raw),'native_t01_component':reference(reader_path,reader),
            'source_files':new,'future_target_root':str(leaf),'loader_ready':False,
            'roles_enabled':False,'protected_publications':0,'formal_R56':'NOT_RUN'}
    frozen=create(package,wire(freeze))
    scope_path=BASE/'G2_V472_R56_V26_PROTECTED_BOOTSTRAP_OBSERVATION_V1'/'scope.json'
    pins=json.loads(fixed(scope_path,'0382070dacaec6455a757cd11d7d4fbd64820e0ef97826c8c8c54e0f5e2b7a0a'))
    exe=Path(pins['interpreter']['path'])
    pinned({k:pins['interpreter'][k] for k in ('path','sha256','bytes')})
    intent=create(HERE/'probe.intent.json',wire({'launcher':frozen,'component_starts_max':1,'formal_starts':0,'retries':0}))
    raw,terminal=observe(exe,HERE/'probe_native_sources.py')
    positive=raw['positive']
    check(raw['state']=='PASS_R56_T01_NATIVE_READER_COMPONENT' and raw['formal_role_starts']==0 and
          positive['source_calls']==28 and positive['source_read_requested']==87391 and
          len(positive['consumed'])==4 and len(positive['extension_images']['rows'])==2,'V619_CURRENT_NATIVE_OUTPUT')
    caps=next(n for n in ast.parse((staged/'targeted_validator.py').read_bytes()).body
              if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='SUITE_CAPS')
    projected=project_witness(positive,json.loads(actual_raw),ast.literal_eval(caps.value)['CONTROL_FLOW_WITNESS.json'])
    result={'schema':'g2-v619-native-R56-T01-source-join/1','state':'ORDINARY_NATIVE_T01_PASS_FORMAL_SOURCE_STAGED',
            'component_intent':intent,'package':frozen,'ordinary_probe':terminal,
            'observed':raw,'ordinary_witness_projection':projected,
            'formal_role_starts':0,'formal_native_remaining':1,'formal_R56':'NOT_RUN','formal_dispatch_allowed':False}
    create(HERE/'native_reader.actual.json',wire(result))
    print(json.dumps({'state':result['state'],'source_calls':positive['source_calls'],
                      'source_reads':positive['source_read_requested'],'proj':projected['sample_length']}))


if __name__=='__main__':
    main()
