"""Join ordinary observer outputs under one verified storage meter."""

import ast
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
import threading
import types


HERE=Path(__file__).resolve().parent
BASE=HERE.parent
V621=BASE/'G2_V621_NATIVE_OBSERVER_R7_ARCHIVE_V1'
DRIVER=BASE/'G2_V583_COMMAND_PRECREATE_V1'/'observer_driver.source.v5.py'


def require(condition,issue):
    if not condition:
        raise ValueError(issue)


def ref(path,body):
    return {'path':str(path),'bytes':len(body),'sha256':sha256(body).hexdigest()}


def pinned(path,digest):
    raw=path.read_bytes()
    require(sha256(raw).hexdigest()==digest,f'V622_PIN_CHANGED:{path.name}')
    return raw


def create(path,raw):
    with path.open('xb') as f:
        require(f.write(raw)==len(raw),'V622_SHORT_WRITE')
    return ref(path,raw)


def editor(raw):
    original=raw.decode('utf-8')
    newline='\r\n' if '\r\n' in original else '\n'
    def edit(text,old,new):
        old=old.replace('\n',newline)
        require(text.count(old)==1,f'V622_CANDIDATE_SITE:{old[:65]}')
        return text.replace(old,new.replace('\n',newline),1)
    return original,newline,edit


def observer_source(raw,new_retention):
    text,newline,edit=editor(raw)
    start=text.index('class R7ArchiveReservation:')
    end=text.index('class LiveIssuerObservation:',start)
    text=text[:start]+new_retention.decode('utf-8').rstrip().replace('\n',newline)+newline*3+text[end:]
    text=edit(text,'def __init__(self,sdk,api,recorder,directory,source_records,control_contract_ref):',
              'def __init__(self,sdk,api,recorder,directory,source_records,control_contract_ref,*,reservation):')
    text=edit(text,'        self.raw_archive_reservation=R7ArchiveReservation(api.budget.limits["R7"]["retained_bytes"])',
              '        self.observer_retention=reservation')
    text=edit(text,'        self.raw_archive_reservation.charge(len(body))',
              '        self.observer_retention.charge(path,len(body))')
    text=edit(text,'        reference=self.record(self.api,path,value)',
              '        reference=self.record(self.api,path,value,raw=expected)')
    return edit(text,"        result['issuer_raw_archive_R7_reserved_bytes']=self.raw_archive_reservation.reserved",
                "        result['observer_R7_before_final_checkpoint']=self.observer_retention.snapshot()").encode('utf-8')


def driver_source(raw):
    text,_,edit=editor(raw)
    text=edit(text,"observer=exact_module('_v577_exact_observer',records['Observer'])",
              "observer=exact_module('_v577_exact_observer',records['Observer'])\n"
              "observer_retention=observer.R7ObserverReservation(api.budget.limits['R7']['retained_bytes'])")
    text=edit(text,"def record(api,path,value):\n    raw=(json.dumps(value,ensure_ascii=True,indent=2)+'\\n').encode('ascii')\n"
              "    require(len(raw)<=32768,'DRIVER_RECORD_CAP')",
              "def record(api,path,value,*,raw=None):\n"
              "    require(path.parent==DIRECTORY,'DRIVER_RECORD_PATH')\n"
              "    if raw is None:raw=(json.dumps(value,ensure_ascii=True,indent=2)+'\\n').encode('ascii')\n"
              "    require(type(raw) is bytes and len(raw)<=32768,'DRIVER_RECORD_CAP')\n"
              "    observer_retention.charge(path,len(raw))")
    text=edit(text,"session=CandidateObserver(sdk,api,record,DIRECTORY,CAPSULE['source_records'],CAPSULE['contract_ref'])",
              "session=CandidateObserver(sdk,api,record,DIRECTORY,CAPSULE['source_records'],CAPSULE['contract_ref'],\n"
              "                                  reservation=observer_retention)")
    return edit(text,"    result['final_record_suffix']={",
                "    result['observer_R7_before_final_record']=observer_retention.snapshot()\n"
                "    result['final_record_suffix']={").encode('utf-8')


def functions(observer,driver,home):
    ob_tree=ast.parse(observer)
    driver_tree=ast.parse(driver)
    session=next(n for n in ob_tree.body if isinstance(n,ast.ClassDef) and n.name=='LiveIssuerObservation')
    archive=next(n for n in session.body if isinstance(n,ast.FunctionDef) and n.name=='archive_raw')
    definitions=[n for n in ob_tree.body if (isinstance(n,ast.FunctionDef) and n.name=='require') or
                 (isinstance(n,ast.ClassDef) and n.name=='R7ObserverReservation')]
    record=next(n for n in driver_tree.body if isinstance(n,ast.FunctionDef) and n.name=='record')
    namespace={'os':os,'sha256':sha256,'json':json,'threading':threading,'DIRECTORY':home,'PRIVATE_SDDL':None}
    exec(compile(ast.Module(body=[*definitions,archive,record],type_ignores=[]),'<v622-actual-definitions>','exec'),namespace)
    return namespace


class OrdinaryApi:
    """Use real regular files while keeping the protected Windows API out of the fixture."""
    def __init__(self,budget):
        self.budget=budget

    def open(self,path,*args,**kwargs):
        self.budget.creation('files')
        return path.open('xb',buffering=0)

    def identity(self,handle,path):
        st=os.fstat(handle.fileno())
        return {'bytes':st.st_size,'identity':str(st.st_ino)}

    def write(self,handle,raw):
        self.budget.charge('fixture_real_file_write',write=len(raw))
        require(handle.write(raw)==len(raw),'V622_FIXTURE_FILE_SHORT')

    def flush(self,handle):
        os.fsync(handle.fileno())


def sdk_for(row):
    path=Path(row['path'])
    raw=pinned(path,row['sha256'])
    sdk=types.ModuleType('_v622_scope_budget')
    sdk.__file__=str(path)
    sys.modules[sdk.__name__]=sdk
    exec(compile(raw,str(path),'exec'),sdk.__dict__)
    return sdk


def run_controls(env,home,sdk):
    home.mkdir()
    archive,record=env['archive_raw'],env['record']
    ledger=env['R7ObserverReservation']
    body=(json.dumps({'test':'one serialized record'},ensure_ascii=True,indent=2)+'\n').encode('ascii')
    api=OrdinaryApi(sdk.new_budget(sdk.default_limits()))
    reserve=ledger(65536+len(body)+6)
    env['observer_retention']=reserve
    actor=types.SimpleNamespace(api=api,observer_retention=reserve,python_file_calls=0)
    raw=home/'stdout.raw'
    fact=home/'checkpoint.json'
    archive(actor,raw,b'123456')
    confirmed=record(api,fact,{},raw=body)
    require(confirmed['bytes']==len(body) and fact.read_bytes()==body,'V622_SINGLE_SERIALIZED_BYTES')
    before=api.budget.created_files
    plus=home/'extra.raw'
    try:
        archive(actor,plus,b'x')
    except ValueError as err:
        require(str(err)=='OBSERVER_R7_OBSERVER_LIMIT' and not plus.exists() and api.budget.created_files==before,
                'V622_SHARED_OVERRUN_BEFORE_CREATE')
    else:
        raise ValueError('V622_SHARED_OVERRUN_ACCEPTED')
    failures=[]
    for name in ('unknown_retained.json','observer.unknown.json'):
        path=home/name
        record(api,path,{'state':'UNKNOWN'})
        failures.append(path.stat().st_size)
    try:
        record(api,home/'unknown_retained.json',{'state':'UNKNOWN'})
    except ValueError as err:
        require(str(err)=='OBSERVER_R7_FAILURE_RECORD_ONCE_OR_WIDTH','V622_FAILURE_PATH_REDEBIT')
    else:
        raise ValueError('V622_FAILURE_PATH_REUSED')
    one=reserve.snapshot()
    require(one['normal_reserved']==one['normal_limit']==len(body)+6 and
            sum(failures)==sum(one['failure_requested'].values()),'V622_LEDGER_EXACT')

    # A failed file output still owns its requested portion. This adapter
    # accepts a prefix and reports failure, while the real on-disk file stays.
    partial_bytes=b'12345678'
    second=ledger(65536+len(partial_bytes))
    env['observer_retention']=second
    path=home/'partial_record.json'
    class PartialApi(OrdinaryApi):
        def write(self,handle,raw):
            super().write(handle,raw[:-1])
            raise OSError('FIXTURE_PARTIAL')
    partial=PartialApi(sdk.new_budget(sdk.default_limits()))
    try:
        record(partial,path,{},raw=partial_bytes)
    except OSError as err:
        require(str(err)=='FIXTURE_PARTIAL' and path.read_bytes()==partial_bytes[:-1] and
                second.snapshot()['normal_reserved']==len(partial_bytes),'V622_PARTIAL_RESERVE')
    else:
        raise ValueError('V622_PARTIAL_RETURN_PROMOTED')
    return {'combined_retention':one,'file_bytes':{'raw':raw.stat().st_size,'record':fact.stat().st_size,'failures':failures},
            'exact_normal_plus_one_refused_before_create':True,'two_independent_failure_records_written':True,
            'failure_path_reuse_refused':True,'partial_record':{'retained':path.stat().st_size,
                                                             'reserved':second.snapshot()['normal_reserved']}}


def main():
    proof=V621/'observer_archive.actual.json'
    prior=pinned(proof,'e1056e6a15311359c68d7572b2a55a762fa728cbe1f04904da800e3e3f5890a6')
    earlier=json.loads(prior)
    source=Path(earlier['candidate']['path'])
    before=pinned(source,earlier['candidate']['sha256'])
    driver_raw=pinned(DRIVER,'b076b6606859bf22b1ec166874dbb759ed3bbfd5c0ae86915b5ac43ef5959f88')
    ledger=HERE/'observer_retention.py.txt'
    ledger_raw=ledger.read_bytes()
    ob=observer_source(before,ledger_raw)
    dr=driver_source(driver_raw)
    ob_path=HERE/'g2_native_live_observer_v622.py'
    dr_path=HERE/'observer_driver.source.v622.py'
    compile(ob,str(ob_path),'exec')
    compile(dr,str(dr_path),'exec')
    home=HERE/'fixtures'
    tests=run_controls(functions(ob,dr,home),home,sdk_for(earlier['SDK']))
    result={'schema':'g2-v622-shared-observer-R7-records/1','state':'OBSERVER_RAW_AND_RECORDS_SHARED_R7_COMPONENT',
            'V621':ref(proof,prior),'V583_driver':ref(DRIVER,driver_raw),
            'observer':create(ob_path,ob),'driver':create(dr_path,dr),'ledger':ref(ledger,ledger_raw),
            'controls':tests,'allocated_failure_bytes_upper':65536,
            'scope':'One observer preparation or formal role owner only. Manager and native retention require a whole-run join.',
            'formal_R7_approved':None,'formal_BH_complete':False,
            'role_starts':0,'protected_writes':0,'formal_native_starts':0,'formal_native_remaining':1}
    raw=(json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
    create(HERE/'shared_retention.actual.json',raw)
    print(json.dumps({'state':result['state'],'ordinary_controls':tests,'formal_starts':0}))


if __name__=='__main__':
    main()
