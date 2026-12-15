"""Exercise only the four-module read-to-exec boundary on the R56 interpreter."""

import _sha2
import json
from pathlib import Path
import sys
import types


HERE=Path(__file__).resolve().parent
BASE=HERE.parent
SCOPE=BASE/'G2_V472_R56_V26_PROTECTED_BOOTSTRAP_OBSERVATION_V1'/'scope.json'


def locked(path,size,sha):
    with path.open('rb',buffering=0) as stream:
        raw=stream.read(size+1)
    if len(raw)!=size or _sha2.sha256(raw).hexdigest()!=sha:
        raise ValueError(f'T01_FIXTURE_PIN:{path.name}')
    return raw


def load(name,path,raw):
    module=types.ModuleType(name)
    module.__file__=str(path)
    sys.modules[name]=module
    exec(compile(raw,str(path),'exec'),module.__dict__)
    return module


def main():
    scope=json.loads(locked(SCOPE,39527,'0382070dacaec6455a757cd11d7d4fbd64820e0ef97826c8c8c54e0f5e2b7a0a'))
    interpreter=Path(scope['interpreter']['path'])
    if Path(sys.executable)!=interpreter or not sys.flags.isolated or not sys.flags.no_site or not sys.dont_write_bytecode:
        raise ValueError('ORDINARY_R56_INTERPRETER')
    loader_ref=scope['loader']
    loader_path=Path(loader_ref['path'])
    loader=load('_r56_v612_existing_bootstrap',loader_path,locked(loader_path,loader_ref['bytes'],loader_ref['sha256']))
    if loader._QUALIFIED_LOADER_READY is not False:
        raise ValueError('R56_FORMAL_GATE_CHANGED')
    target,charge=loader.prepare('W')
    target.runtime()
    backend=target._DIRECT_COMPONENTS['backend']
    component_path=HERE/'t01_source_loader.py'
    component=load('_v612_t01_source_component',component_path,component_path.read_bytes())
    rows=component.select_t01_rows(scope['sources'])
    tracked=[]
    def audit(event,args):
        if event=='open' and args and isinstance(args[0],str):
            path=Path(args[0])
            if path.name.casefold() in {n+'.py' for n in rows} or (
                    path.suffix=='.pyc' and path.name.split('.',1)[0] in rows):
                tracked.append(str(path))
    sys.addaudithook(audit)

    def invoke(_label, operation, *args, **kwargs):
        return operation(*args, **kwargs)

    altered={**rows,'shutil':{**rows['shutil'],'sha256':'0'*64}}
    bad=component.T01SourceFinder(altered,backend,invoke)
    sys.meta_path.insert(0,bad)
    try:
        try:
            __import__('shutil')
        except ImportError as error:
            if str(error)!='T01_SOURCE_WRONG_BYTES' or 'shutil' in sys.modules or bad.completed:
                raise
            rejection=str(error)
        else:
            raise ValueError('BAD_T01_EXECUTED')
    finally:
        sys.meta_path.remove(bad)
    bad_opens=tracked[:]
    tracked.clear()

    positive=component.T01SourceFinder(rows,backend,invoke)
    sys.meta_path.insert(0,positive)
    try:
        module=__import__('shutil')
        if not callable(module.copyfile) or set(positive.completed)!=set(rows):
            raise ValueError('T01_MODULE_EXECUTION_COVERAGE')
    finally:
        sys.meta_path.remove(positive)
    if len(tracked)!=4 or {str(Path(p)).casefold() for p in tracked}!={rows[name]['path'].casefold() for name in rows}:
        raise ValueError('T01_ACTUAL_SOURCE_OPEN_SET')
    result={'schema':'g2-v612-r56-four-ordinary-compilations/1','state':'PASS_ACTUAL_T01_SOURCE_INPUT_COMPONENT',
            'interpreter':str(interpreter),'python':sys.version.split()[0],
            'ordinary_bootstrap_meter':charge,'successful_imports':positive.completed,
            'positive_actual_source_opens':tracked,'positive_selected_calls':positive.calls,
            'positive_read_requested':positive.requested,
            'negative':{'issue':rejection,'executed':0,'actual_source_opens':bad_opens,
                        'selected_calls':bad.calls,'read_requested':bad.requested},
            'synthetic_driver_variants_executed':0,'formal_R56_starts':0}
    print(json.dumps(result,ensure_ascii=True,separators=(',',':')),flush=True)


if __name__=='__main__':
    main()
