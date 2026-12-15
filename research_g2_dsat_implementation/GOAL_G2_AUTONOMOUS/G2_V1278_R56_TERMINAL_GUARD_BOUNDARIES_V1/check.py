from hashlib import sha256
import json
import os
from pathlib import Path


def digest(data):
    return sha256(data).hexdigest()


def ref(path, data):
    return {"path": str(path.resolve()), "bytes": len(data), "sha256": digest(data)}


def checked(path, expected):
    data = path.read_bytes()
    assert digest(data) == expected, path
    return ref(path, data)


def read(info):
    path = Path(info["path"])
    body = path.read_bytes()
    assert all(info[k] == v for k, v in ref(path, body).items()), path
    return body


def doc(info):
    return json.loads(read(info))


def encode(obj):
    return (json.dumps(obj, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def create(path, data):
    with path.open("xb") as stream:
        assert stream.write(data) == len(data)
        stream.flush()
        os.fsync(stream.fileno())
    assert path.read_bytes() == data


ROOT=Path(__file__).resolve().parent.parent
HERE=Path(__file__).resolve().parent
ledger=checked(ROOT/"G2_V1275_PARTIAL_LEDGER_V1.json","c697b1c2da22980932d80993866713d6c9325175f65317044e9c3f399a2a8069")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1275'
assert prior['acceptance']['sha256']=='253b1ac9b6e5b6e350eae5ce3b0d603f90d7b4b65d33a6e0e7f0bf57c1721aea'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
base_stage=a['r56_V1221_to_V1223_image_profile_and_staged_set']['prepared_only']
prior_stage=doc(base_stage)
boundary=a['r56_V1259_to_V1262_late_parent_mapping']['independent']
initial=a['r56_V1257_V1258_nested_prefix_origins']['audit']
study=doc(boundary)
assert study['prior']==initial and doc(initial)['build']==base_stage
assert study['comparisons']['synchronous_then_thread']['first_seen']=='single_thread_active'
assert not prior_stage['formal_loader_enabled'] and not prior_stage['protected_publication_done']
prior_files={Path(i['path']).name:i for i in prior_stage['files']}
assert len(prior_files)==22
def const(body,key):
    return ast.literal_eval(next(n.value for n in ast.parse(body).body if isinstance(n,ast.Assign)
          and any(getattr(t,'id',None)==key for t in n.targets)))
def all_functions(raw):
    return {node.name:ast.dump(node) for node in ast.parse(raw).body if isinstance(node,ast.FunctionDef)}
build=checked(ROOT/'G2_V1277_R56_RECEIPT_IMAGE_GUARD_WORKTREE_V1'/'candidate.json','7312adf7a0b240fe031e337eae6ebb123fbc527ed617b98f222e10a8490e2417')
candidate=doc(build)
assert candidate['anchor']==ledger and candidate['first_counterexample']==boundary and candidate['prior']==base_stage
assert candidate['formal_loader_enabled']==candidate['formal_dispatch_allowed']==False
assert candidate['formal_native_starts']==candidate['formal_R56_starts']==candidate['protected_writes']==0
for key in ('scope','builder','patch'):read(candidate[key])
sources={Path(row['path']).name:row for row in candidate['files']}
assert len(sources)==22 and set(sources)==set(prior_files)
for name,row in sources.items():
    assert row['parent_sha256']==prior_files[name]['sha256']
    if name.endswith('.py'):compile(read(row),row['path'],'exec')
    else:read(row)
loader=read(sources['direct_loader.py'])
assert const(loader,'_QUALIFIED_LOADER_READY') is False and all_functions(loader)['main']==all_functions(read(prior_files['direct_loader.py']))['main']
assert all((sources[n]['bytes'],sources[n]['sha256'])==(size,h) for n,size,h in const(loader,'_SPECS').values())

import types,threading,copy
from types import SimpleNamespace as Box
cat=types.ModuleType('_fixed_test_catalogue')
guard=types.ModuleType('_fixed_test_terminal')
for obj,name in [(cat,'shared_runtime_catalogue.py'),(guard,'shared_runtime_startup.py')]:
    ref0=sources[name]
    exec(compile(read(ref0),ref0['path'],'exec',dont_inherit=True),obj.__dict__)
def wire(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
t01=const(read(sources['targeted_validator.py']),'T01_FIXED_SOURCES')
e=[t01[k] for k in ('_bz2','_lzma')]
rows=doc(study['extra_input'])['before']
assert len(rows)==17
# Model observations are pre-committed data only. No process handles or approval files.
def one(test,role):
    changes=0
    lifetime=[]
    observed=[]
    ext=tuple(copy.deepcopy(e)) if role=='W' else ()
    catalogue=copy.deepcopy(rows)+list(copy.deepcopy(ext))
    cert=dict(path=str(HERE/'local-only.json'),bytes=len(wire(catalogue)),sha256=digest(wire(catalogue)))
    cases=dict(holder=dict(pid=101,created='1111'),recipient=dict(pid=202,created='2222'))
    offer=wire(dict(schema='r56-shared-runtime-images/1',attempt='1'*64,role=role,certificate=cert,files=rows,**cases))
    def observe():
        nonlocal changes
        changes+=1
        if test=='lost_before' and changes==4 or test=='lost_after' and changes==5:
            return dict(cases,holder=dict(pid=101,created='1112'))
        return copy.deepcopy(cases)
    def original():
        return dict(explicit_full_body_read_requests=0,matched=[dict(path=x['path'],identity=x['identity'],status=0) for x in rows])
    def verify(items,native,ledger,counter):
        observed.append(len(items))
        if test=='raised':raise ValueError('CONTROL_REFUSED')
        if test=='count':return dict(state='TERMINAL_IMAGES_CONFIRMED',matched=len(items)-1)
        if test=='state':return dict(state='UNKNOWN',matched=len(items))
        return dict(state='TERMINAL_IMAGES_CONFIRMED',matched=len(items))
    instance=cat.SharedRuntimeCatalogue(role=role,expected_attempt='1'*64,offer_bytes=offer,approved_offer_sha256=digest(offer),
       observe_originals=observe,verify_live_images=original,verify_terminal_images=verify,required_extensions=ext)
    if test=='wrong_extension':catalogue[-1]['identity']='0'*48
    if test=='missing_extension':catalogue.pop()
    if test=='wrong_body':catalogue[-1]['sha256']='f'*64
    issue=None
    try:
        instance.read_catalogue(role,cert,catalogue,lambda row:lifetime.append(row['identity']))
        instance.before_success_receipt(None)
    except ValueError as ex:issue=str(ex)
    previous=changes
    try:instance.before_success_receipt(None)
    except ValueError as ex:assert str(ex)=='SHARED_CATALOGUE_SUCCESS_SCOPE' and changes==previous
    else:raise AssertionError('second use')
    return dict(test=test,role=role,first=issue,observation_calls=changes,selected=observed,final=instance.state,
                extra_reads=lifetime,second_refused=True)
predicted={'good':None,'lost_before':'SHARED_CATALOGUE_ORIGINAL_INSTANCE_CHANGED','lost_after':'SHARED_CATALOGUE_ORIGINAL_INSTANCE_CHANGED',
    'count':'SHARED_TERMINAL_BACKING_REQUIRED','state':'SHARED_TERMINAL_BACKING_REQUIRED','raised':'CONTROL_REFUSED',
    'wrong_extension':'SHARED_T01_TERMINAL_BINDING','missing_extension':'SHARED_T01_TERMINAL_BINDING','wrong_body':'SHARED_T01_TERMINAL_BINDING'}
cases=[]
for role in ('ROOT','H','L','W'):
    for test,wanted in predicted.items():
        if test in ('wrong_extension','missing_extension','wrong_body') and role!='W':continue
        row=one(test,role)
        assert row['first']==wanted and row['final']==('ROLE_SUCCESS_CUSTODY_CHECKED' if wanted is None else 'UNKNOWN_NO_RETRY'),row
        if test=='good':assert row['selected']==[19 if role=='W' else 17] and row['observation_calls']==5
        if test=='lost_before' or test in ('wrong_extension','missing_extension','wrong_body'):assert row['selected']==[]
        cases.append(row)
class Accounting:
    def __init__(self,calls,read,io=10000,handles=16):
        self.limits={'io':io,'handles':handles,'win32':calls,'read_bytes':read}
        self.used={'io':0,'win32':296,'read_bytes':0}
    def take(self,k,n):self.used[k]+=n
    def io_admit(self,n):pass
class TerminalOnly:
    def __init__(self):self.reached=0
    def verify_serial_images(self,*args):
        self.reached+=1
        raise ValueError('CONTROL_END_BEFORE_OS')
budget_rows=[]
for calls,width,io,handles,expect in [(512,47948,10000,16,'R56_TERMINAL_NATIVE_RESERVE'),
    (633,47948,10000,16,'R56_TERMINAL_NATIVE_RESERVE'),(634,47947,10000,16,'R56_TERMINAL_BYTE_RESERVE'),
    (634,47948,249,16,'R56_TERMINAL_NATIVE_RESERVE'),(634,47948,10000,1,'R56_TERMINAL_HANDLES'),
    (634,47948,10000,2,'CONTROL_END_BEFORE_OS')]:
    native=Box(budget=Accounting(calls,width,io,handles),ownership_unknown=False,handles=set(),direct_views=set(),pending_api={},
        native_return_slots={},direct_lock=threading.RLock(),cleanup_reserve=88)
    sink=TerminalOnly();counter=dict(calls=0,read_bytes=0)
    try:guard.verify_terminal(None,sink,rows+e,native,None,counter)
    except ValueError as exc:assert str(exc)==expect
    else:raise AssertionError('control')
    assert sink.reached==int(expect=='CONTROL_END_BEFORE_OS')
    assert counter==dict(calls=250*sink.reached,read_bytes=47948*sink.reached)
    budget_rows.append(dict(candidate_win32=calls,read=width,io=io,handles=handles,first=expect,entered=sink.reached,requests=counter))
result=dict(schema='g2-v1278-ordinary-offline-only/1',anchor=ledger,build=build,tests=cases,budget_rows=budget_rows,
    scope='In-memory callbacks and counters only. No process in the model has a live grant. No actual mappings, process authority, or policy decisions.',
    formal_R56_starts=0,formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,protected_writes=0)
target=HERE/'controls.json'
data=encode(result)
if target.exists():assert target.read_bytes()==data
else:create(target,data)
print(json.dumps([ref(target,data),ref(Path(__file__),Path(__file__).read_bytes()),len(cases),len(budget_rows)]))
