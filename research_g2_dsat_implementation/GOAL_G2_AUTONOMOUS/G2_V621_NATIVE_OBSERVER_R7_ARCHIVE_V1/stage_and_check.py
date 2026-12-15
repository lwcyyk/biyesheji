"""Stage and compare the exact V610 archive writer at its R7 boundary."""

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
V610=BASE/'G2_V610_R8_POST_COMMIT_WINDOW_V1'/'build_chain.actual.json'
SDK=Path(r'D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py')


def check(ok,issue):
    if not ok:
        raise ValueError(issue)


def pinned(path,digest):
    raw=path.read_bytes()
    check(sha256(raw).hexdigest()==digest,f'V621_INPUT_CHANGED:{path.name}')
    return raw


def ref(path,raw):
    return {'path':str(path),'bytes':len(raw),'sha256':sha256(raw).hexdigest()}


def create(path,raw):
    with path.open('xb') as f:
        check(f.write(raw)==len(raw),'V621_STAGE_SHORT_WRITE')
    return ref(path,raw)


def stage(original,helper):
    text=original.decode('utf-8')
    newline='\r\n' if '\r\n' in text else '\n'
    def replace(old,new):
        old=old.replace('\n',newline)
        check(text.count(old)==1,f'V621_EDIT:{old[:65]}')
        return text.replace(old,new.replace('\n',newline),1)
    class_text='class LiveIssuerObservation:'
    text=replace(class_text,helper.decode('utf-8').rstrip()+'\n\n\n'+class_text)
    text=replace('        self.python_file_calls=0','        self.python_file_calls=0\n'
                 '        self.raw_archive_reservation=R7ArchiveReservation(api.budget.limits["R7"]["retained_bytes"])')
    text=replace('    def archive_raw(self,path,body):','    def archive_raw(self,path,body):\n'
                 '        self.raw_archive_reservation.charge(len(body))')
    text=replace("        result['archive_python_file_calls_actual']=self.python_file_calls",
                 "        result['archive_python_file_calls_actual']=self.python_file_calls\n"
                 "        result['issuer_raw_archive_R7_reserved_bytes']=self.raw_archive_reservation.reserved")
    return text.encode('utf-8')


def writer(raw):
    tree=ast.parse(raw)
    session=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='LiveIssuerObservation')
    funcs=[n for n in tree.body if (isinstance(n,ast.FunctionDef) and n.name=='require') or
           (isinstance(n,ast.ClassDef) and n.name=='R7ArchiveReservation')]
    funcs.append(next(n for n in session.body if isinstance(n,ast.FunctionDef) and n.name=='archive_raw'))
    env={'os':os,'sha256':sha256,'threading':threading}
    exec(compile(ast.Module(body=funcs,type_ignores=[]),'<validated-observer-archive-functions>','exec'),env)
    return env


def load_sdk():
    raw=pinned(SDK,'1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d')
    module=types.ModuleType('_v621_budget_fixture')
    module.__file__=str(SDK)
    sys.modules[module.__name__]=module
    exec(compile(raw,str(SDK),'exec'),module.__dict__)
    return module,ref(SDK,raw)


def observer(sdk,maximum,reservation_class=None):
    limits=sdk.default_limits()
    limits['R6']['write_bytes']=20
    limits['R7']['retained_bytes']=maximum
    value=types.SimpleNamespace(api=types.SimpleNamespace(budget=sdk.new_budget(limits)),python_file_calls=0)
    if reservation_class is not None:
        value.raw_archive_reservation=reservation_class(maximum)
    return value


class ShortFile:
    def __init__(self,path):
        self.path=path

    def open(self,*args,**kwargs):
        stream=self.path.open(*args,**kwargs)
        return types.SimpleNamespace(write=lambda body:stream.write(body[:-1]),
                                     fileno=stream.fileno,close=stream.close)

    def __str__(self):
        return str(self.path)


def run_controls(sdk,old,current,output):
    output.mkdir()
    original=observer(sdk,10)
    p=output/'original_11_bytes.raw'
    old['archive_raw'](original,p,b'a'*11)
    check(p.read_bytes()==b'a'*11,'V621_BASELINE_ARCHIVE_REPRODUCTION')

    new=current['archive_raw']
    reservation=current['R7ArchiveReservation']
    single=observer(sdk,10,reservation)
    q=output/'rejected_11_bytes.raw'
    try:
        new(single,q,b'a'*11)
    except ValueError as err:
        check(str(err)=='OBSERVER_R7_ARCHIVE_LIMIT' and not q.exists() and
              single.api.budget.created_files==0,'V621_REFUSE_BEFORE_CREATE')
    else:
        raise ValueError('V621_OVERRUN_ACCEPTED')

    shared=observer(sdk,10,reservation)
    a,b=output/'exact_6_bytes.raw',output/'exact_4_bytes.raw'
    new(shared,a,b'abcd12')
    new(shared,b,b'AB00')
    rejected=output/'rejected_one_above.raw'
    try:
        new(shared,rejected,b'x')
    except ValueError as err:
        check(str(err)=='OBSERVER_R7_ARCHIVE_LIMIT' and not rejected.exists() and
              shared.raw_archive_reservation.reserved==10,'V621_CUMULATIVE_REFUSAL')
    else:
        raise ValueError('V621_CUMULATIVE_OVERRUN')

    short=observer(sdk,8,reservation)
    short_file=output/'partial_seven_bytes.raw'
    try:
        new(short,ShortFile(short_file),b'abcd1234')
    except ValueError as err:
        check(str(err)=='OBSERVER_SHORT_ARCHIVE' and short_file.read_bytes()==b'abcd123'
              and short.raw_archive_reservation.reserved==8 and short.api.budget.live_handles==0,
              'V621_NO_REFUND_ON_PARTIAL_RETURN')
    else:
        raise ValueError('V621_SHORT_WRITE_PROMOTED')
    extra=output/'rejected_after_partial.raw'
    try:
        new(short,extra,b'x')
    except ValueError as err:
        check(str(err)=='OBSERVER_R7_ARCHIVE_LIMIT' and not extra.exists(),'V621_PARTIAL_RESERVE_REUSE')
    else:
        raise ValueError('V621_PARTIAL_RESERVE_REUSED')
    for value in (original,single,shared,short):
        check(not value.api.budget.live_handles and not value.api.budget.retained,'V621_UNRELEASED_FIXTURE_HANDLES')
    return {'initial_rule_above_R7':{'payload':ref(p,p.read_bytes()),'R7':10,'R6':20},
            'single_above_R7_refused_before_create':True,
            'cumulative_exact_then_plus_one':{'retained':a.stat().st_size+b.stat().st_size,
                                              'reserved':shared.raw_archive_reservation.reserved,'plus_one_refused':True},
            'partial_preserved_and_reserve_not_reused':{'retained':short_file.stat().st_size,
                                                        'reserved':short.raw_archive_reservation.reserved,'next_refused':True}}


def main():
    build_raw=pinned(V610,'871709904c8a7c3aec1b3bd195bcf0d800523e82c4637c0d7e93cc2803bbe113')
    build=json.loads(build_raw)
    origin=build['observer']
    old=pinned(Path(origin['path']),origin['sha256'])
    helper=HERE/'archive_reservation.py.txt'
    helper_raw=helper.read_bytes()
    new=stage(old,helper_raw)
    output=HERE/'g2_native_live_observer_v621.py'
    compile(new,str(output),'exec')
    sdk,sdk_ref=load_sdk()
    tests=run_controls(sdk,writer(old),writer(new),HERE/'fixtures')
    result={'schema':'g2-v621-native-observer-R7-archive/1','state':'ORDINARY_ARCHIVE_R7_DEFECT_AND_CANDIDATE_BOUND_VERIFIED',
            'V610_build':ref(V610,build_raw),'SDK':sdk_ref,'previous_observer':origin,
            'candidate':create(output,new),'reservation_source':ref(helper,helper_raw),'tests':tests,
            'scope':'Original raw archive streams only. Checkpoints, other owners and aggregate B-H remain outside this proof.',
            'V617_package_unchanged':True,'protected_writes':0,'role_starts':0,
            'formal_R7_approved':None,'formal_native_starts':0,'formal_native_remaining':1}
    create(HERE/'observer_archive.actual.json',(json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode())
    print(json.dumps({'state':result['state'],'protected_writes':0,'role_starts':0,
                      'actual_scope':'ordinary archive writes'}))


if __name__=='__main__':
    main()
