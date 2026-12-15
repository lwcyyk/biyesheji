"""Exercise the V619 source reader using the existing R56 Native component."""

import _sha2
import json
from pathlib import Path
import sys
import time
import types


HERE=Path(__file__).resolve().parent
BASE=HERE.parent
PINS=BASE/'G2_V472_R56_V26_PROTECTED_BOOTSTRAP_OBSERVATION_V1'/'scope.json'


def need(value,issue):
    if not value:
        raise ValueError(issue)


def verified(path,width,digest):
    with path.open('rb',buffering=0) as f:
        raw=f.read(width+1)
    need(len(raw)==width and _sha2.sha256(raw).hexdigest()==digest,'V619_PIN:'+path.name)
    return raw


class FixtureBudget:
    def __init__(self):
        self.used={'win32':0}
        self.limits={'win32':512,'handles':16}
        self.deadline=time.monotonic()+10
        self.hard_deadline=self.deadline+5

    def admit(self):
        need(time.monotonic()<self.deadline,'V619_FIXTURE_TIME')

    def take(self,key,amount):
        self.used[key]+=amount
        need(self.used[key]<=self.limits[key],'V619_FIXTURE_CALL_CAP')


def attempt(loaded):
    budget=FixtureBudget()
    native=loaded.Native(budget,{'_capacity':{'successor_native_cleanup_reserve':88}})
    previous=loaded.PRE_IO['read_bytes']
    finder,consumed=loaded.make_t01_source_finder(native)
    sys.meta_path.insert(0,finder)
    try:
        try:
            __import__('shutil')
        except loaded.AdmissionError as err:
            need(str(err)=='T01_SOURCE_WRONG_BYTES' and not consumed and 'shutil' not in sys.modules,
                 'V619_WRONG_SOURCE_REFUSAL')
            return {'state':'REFUSED_BEFORE_CODE','native_calls':budget.used['win32'],
                    'requested':loaded.PRE_IO['read_bytes']-previous,
                    'custody':loaded.worker_native_custody(native)}
    finally:
        sys.meta_path.remove(finder)
    need(set(consumed)==set(loaded.T01_PYTHON_MODULES),'V619_SOURCE_SET')
    source_calls=budget.used['win32']
    source_reads=loaded.PRE_IO['read_bytes']-previous
    images=loaded.verify_t01_extension_images(native)
    return {'state':'ALL_SIX_CURRENT_COMPONENT','consumed':consumed,'extension_images':images,
            'loaded_paths':loaded.observe_t01_loaded_paths(),'source_calls':source_calls,
            'source_read_requested':source_reads,'extension_calls':budget.used['win32']-source_calls,
            'custody':loaded.worker_native_custody(native)}


def main():
    scope=json.loads(verified(PINS,39527,'0382070dacaec6455a757cd11d7d4fbd64820e0ef97826c8c8c54e0f5e2b7a0a'))
    need(Path(sys.executable)==Path(scope['interpreter']['path']),'V619_PINNED_R56_RUNTIME')
    loader=scope['loader']
    path=Path(loader['path'])
    module=types.ModuleType('_v619_v26_ordinary_runtime')
    module.__file__=str(path)
    exec(compile(verified(path,loader['bytes'],loader['sha256']),str(path),'exec'),module.__dict__)
    need(module._QUALIFIED_LOADER_READY is False,'V619_PROTECTED_FORMAL_GATE')
    target,charge=module.prepare('W')
    target.runtime()
    manifest=json.loads((HERE/'staged_package.json').read_bytes())
    helper=manifest['native_t01_component']
    path=Path(helper['path'])
    exec(compile(verified(path,helper['bytes'],helper['sha256']),str(path),'exec'),target.__dict__)
    original=target.T01_FIXED_SOURCES
    target.T01_FIXED_SOURCES={**original,'shutil':{**original['shutil'],'sha256':'0'*64}}
    negative=attempt(target)
    target.T01_FIXED_SOURCES=original
    positive=attempt(target)
    need(negative['state']=='REFUSED_BEFORE_CODE' and positive['state']=='ALL_SIX_CURRENT_COMPONENT' and
         negative['custody']['state']==positive['custody']['state']=='RELEASE_CONFIRMED',
         'V619_PROBE_CUSTODY')
    need(positive['source_calls']==28 and positive['source_read_requested']==87391,'V619_SOURCE_RESOURCE_TOTAL')
    print(json.dumps({'state':'PASS_R56_T01_NATIVE_READER_COMPONENT',
                      'positive':positive,'negative':negative,'loader_charge':charge,
                      'ordinary_R56_interpreter':sys.version.split()[0],'formal_role_starts':0},ensure_ascii=True))


if __name__=='__main__':
    main()
