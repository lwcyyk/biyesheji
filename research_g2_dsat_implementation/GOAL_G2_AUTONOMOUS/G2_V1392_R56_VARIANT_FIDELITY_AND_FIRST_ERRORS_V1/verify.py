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
ledger=checked(ROOT/"G2_V1385_PARTIAL_LEDGER_V1.json","28f11ffda2d478d3b7666379f623cf28aac5fc417c31be1ad66c6973b3ffcf03")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1385'
assert prior['acceptance']['sha256']=='2b086e42d59fea9c5083cf86068cac05fc65601e85709bdba6ab698c00588cce'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
def acc(key):
    x,=[t for k,t in a.items() if key in k]
    return x
def d(n):
    p,=[p for p in ROOT.glob('G2_V'+str(n)+'_*') if p.is_dir()]
    return p
def at(v,name):return (d(v)/name).read_text('utf8')
def make(p):return ref(p,p.read_bytes())
def show(s,i,j):print('\n'.join(f'{n} {t[:190]}' for n,t in enumerate(s.splitlines(),1)if i<=n<=j))
def match(s,terms,lim=13):return [(i,t.strip()[:140])for i,t in enumerate(s.splitlines(),1) if any(k in t for k in terms)][:lim]
def functions(s):return [(x.lineno,x.name)for x in ast.walk(ast.parse(s)) if isinstance(x,(ast.FunctionDef,ast.ClassDef))]

j=acc("r56_V1336")
cat=doc(j['catalogue'])
candidate=doc(j['candidate'])
files={Path(r['path']).name:r for r in candidate['files']}
def code(name):return read(files[name+'.py']).decode()
Ldr,WH,W,Rp=[code(n) for n in ['direct_loader','trusted_h','targeted_validator','root_provider']]
pr=acc("r56_V1310")
win=doc(pr['inputs'])

corrected=acc("r56_V1355")
book=doc(corrected["catalogue"])
prior_group=acc("r56_V1357")
records=doc(prior_group["ordinary"])
roster=doc(doc(corrected["actual"])["originals"])[:111]
assert len(roster)==111 and sum(t['bytes']+1 for t in roster)==24732458

pair=acc('r56_V1371')
verify=acc('r56_V1373')
tree=acc('r56_V1376')
driver=acc('r56_V1378')
sdk=acc('r56_V1382')
receipts=[doc(ref)for ref in (pair['independent'],verify['independent'],tree['independent'],driver['lookup'],driver['independent'],sdk['independent'])]
p72,p75,p77,p79,p81,p83=receipts
catalogue=doc(driver['catalogue'])
primary=p79['current_physical']
assert len(primary)==114 and not catalogue['approved'] and not catalogue['execution_authorized']

import sys,types,ctypes,time,subprocess,traceback,zlib,struct
from ctypes import wintypes
from contextlib import ExitStack
def compact(data):return json.dumps(data,ensure_ascii=True,sort_keys=True,separators=(',',':')).encode('ascii')
def method(src,k):return next(t for t in ast.parse(src).body if getattr(t,'name',None)==k)
def raw_reference(item):return {k:item[k]for k in ('path','bytes','identity','sha256')}
def unique_load(x,name):
    candidate=types.ModuleType(name)
    candidate.__file__=x['path']
    exec(compile(read(x),candidate.__file__,'exec',dont_inherit=True),candidate.__dict__)
    return candidate
assert __debug__ and not ctypes.windll.shell32.IsUserAnAdmin()
helper=win['helper']
assert helper['sha256']=='a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c'
assert win['owner']['sha256']=='e0feed5c58d7abce2d7689d5e2c5c604282f83e2dd8b17eb4ee2e2bf750f4beb'
mod=unique_load(helper,'_held')
exec(compile(ast.Module([method(read(win['owner']),k) for k in ('Handles','stamp','guard','recheck')],type_ignores=[]),'<fixed-custody>','exec'),globals())
api=ctypes.WinDLL('kernel32.dll',use_last_error=True)
api.GetProcessTimes.argtypes=[wintypes.HANDLE]+[ctypes.POINTER(ctypes.c_ulonglong)]*4
api.GetProcessTimes.restype=wintypes.BOOL
api.GetProcessId.argtypes=[wintypes.HANDLE];api.GetProcessId.restype=wintypes.DWORD
clock=time.perf_counter_ns
previous_assembly=doc(p72['inputs'])
groups=previous_assembly['group_inputs']
assert p72['checker']['sha256']=='f5d658498cb21c4492d70c895f37b9a3be26a1558115a7614ed2976458a2ff14'
codec=unique_load(p72['checker'],'_verification_only')
index={t['path']:t for t in primary}
for k,v in groups.items():
    codec.validate(k,v)
    assert all(index[row['path']]['links']==1 and raw_reference(index[row['path']])==row for row in v)
    assert digest(compact(v))==codec.PROFILES[k][4]
assert set(groups)=={'A','B'} and sum(len(v)for v in groups.values())==79
prices={k:p72['streams'][k]['stream']['bytes'] for k in groups}
weights={k:1+len([role for role,g in previous_assembly['members'].items()if k in g])for k in groups}
assert weights=={'A':5,'B':4} and prices=={'A':429436,'B':45213}
cap=33554432
assert p83['terms']['conditional_total']-cap==71828
assert p83['terms']['plus_earlier_fallback_gap']==240788

ref90=checked(ROOT/'G2_V1390_R56_SAME_W_PROVIDERS_AND_ORIGINALS_V1'/'independent.json','a342931a0a1ac3120a5093e7c88bcdf4168410b0334133874c4f4073723f603e')
latest=doc(ref90)
assert latest['anchor']==ledger and latest['state']=='ORDINARY_INTEGRATED_SAME_W_20_AND_TERMINAL_CUSTODY_VERIFIED'
assert latest['ordinary_remaining']==0 and not latest['formal_R56_starts'] and not latest['approved']
current_source=doc(latest['source'])
subject=latest['witness'];base=Path(subject['path']).parent
archive={Path(t['path']):t for t in latest['inventory']if Path(t['path']).parent.parent==base}
assert len(archive)==76 and sum(t['bytes'] for t in archive.values())==57243
scope91=checked(ROOT/'G2_V1391_R56_CURRENT_ROOT_OUTPUT_ORACLE_V1'/'SCOPE.md','c7444e6153ff1f592c995ca2a68f907c387bf892441d52d5b144e05edf592ee0')
assert p83['component']['sha256']=='6a45f495955952b44aa68a227b66ee0a9bd18cb1f95b9035041558b8fe07d970'
assert p83['caller']['sha256']=='258ba2b44a14e273919bea89b2f2ac7dca7670836cadd0b528f1bdf19402943a'
abi=files['g2_platform_abi.cp312-win_amd64.pyd']
sources={k:files[k+'.py']for k in ('r56_descriptor','file_facade','process_facade','direct_sdk')}
captured_root=files['root_provider.py']
root_function=method(Rp,'independent_artifacts')
end_nodes=[x for x in root_function.body if 757<=x.lineno<=808]
assert end_nodes[0].lineno==757 and end_nodes[-1].end_lineno==808
assert len(end_nodes)==6
assert all(isinstance(x,(ast.For,ast.Expr,ast.Assign))for x in end_nodes)
assert method(Rp,'need').lineno==37
expected=[t['case'] for t in latest['oracle_rows']]
assert len(expected)==20 and expected==[q['variant_id']for q in map(json.loads,read(subject).splitlines())]

stage=ROOT/'G2_V1391_R56_CURRENT_ROOT_OUTPUT_ORACLE_V1'
actual91=checked(stage/'actual'/'outside.actual.json','081a3f8a4e93baecc6d2ebfd295f29619e9c152edba9cc4ea938335eea05dd72')
readback=doc(actual91)
incoming=doc(readback['intent'])
record=doc(readback['terminal'])
birth=doc(record['birth'])
raw=doc(record['stdout'])
config=doc(birth['request']['cfg'])

from collections import Counter
from copy import deepcopy
import hashlib
assert readback['anchor']==ledger==incoming['anchor']
assert incoming['inventory']==ref90 and incoming['owner']['sha256']=='2ff3cc72d1644a4c7bfae7f16d961193a005f9aa96579f542db1ace4cee4a5fa'
assert readback['state']=='CURRENT_VARIANT_ORACLE_AND_SDK_CHECKS_ONLY' and incoming['quota']==1
assert not any(readback[k]for k in ('automatic_retries','role_starts','formal_native_starts','formal_R56_starts','ordinary_remaining','formal_dispatch_allowed','protected_writes'))
assert not record['late'] and record['exit']==0 and record['closed'] and record['eof']=={'stdout':True,'stderr':True}
assert not read(record['stderr']) and record['stdout']['bytes']<=262144 and raw['ended']<=record['at']
assert birth['original']=={**record['original'],'exited':'0'} and int(record['original']['exited'])>int(record['original']['created'])
assert birth['request']==raw['request'] and birth['request']['pid']==record['original']['pid'] and birth['request']['parent']==incoming['holder']['pid']
assert incoming['start']<=readback['ready']<=birth['at']<raw['ended']<=record['at']<=readback['rechecked_at']<=readback['end']<incoming['end']
assert config['root']==captured_root and config['abi']==abi and config['tools']==sources
assert config['data_only'] and not config['approved'] and config['journal']==subject and config['order']==expected
assert not raw['live'] and raw['peak']==1 and raw['states']==['OWNED','CLOSED']*96
assert raw['calls']==readback['calls']==len(raw['charges'])==sum(raw['completed'].values())+192
assert raw['total']==readback['requested']==sum(n for _,n in raw['charges'])
held=doc(readback['originals'])
assert len(held)==len({t['identity']for t in held})==readback['held']==readback['released']==198
pinned={Path(t['path']):t for t in held}
for t in held:
    path=Path(t['path']);b=path.read_bytes()
    assert path.resolve()==path and len(b)==t['bytes'] and digest(b)==t['sha256']
    assert path.stat().st_nlink==t['links'] and t['body_and_EOF_requested']==len(b)+1
assert [raw_reference(t)for t in held[:114]]==[raw_reference(t)for t in primary]
for rec in (incoming['scope'],incoming['owner'],incoming['probe'],ref90,helper,win['owner'],subject):
    assert all(rec[k]==pinned[Path(rec['path'])][k] for k in ('path','bytes','sha256'))
assert len(raw['checked'])==len(config['targets'])==len(set(raw['path_sequence']))==76
assert set(archive)=={Path(q)for q in raw['path_sequence']}
assert list(dict.fromkeys(q['variant']for q in raw['checked']))==[x for x in expected if x.split('/')[0][-2:] not in ('10','11','12')]
for t,name in zip(raw['checked'],raw['path_sequence'],strict=True):
    path=Path(name)
    assert base/t['variant'].replace('/','__')/t['name']==path
    current=archive[path]
    assert config['targets'][name]==raw_reference(pinned[path])
    assert t['bytes']==t['object']['bytes']==current['bytes']
    assert not t['object']['directory'] and t['sha256']==current['sha256'] and t['object']['identity']==pinned[path]['identity']
charges=Counter();totals=Counter()
for op,value in raw['charges']:
    charges[op]+=1;totals[op]+=value
assert charges['directory_enum_batch']==45 and totals['directory_enum_batch']==46080
assert charges['file_identity']==charges['file_attributes']==charges['file_standard']==charges['file_final_path']==192
assert charges['CreateFileW']==charges['CloseHandle']==96 and charges['ReadFile']==150 and totals['ReadFile']==57319
assert sum(archive[p]['bytes']for p in archive)==57243
assert raw['total']==175783 and raw['calls']==1155
dirs={base/x.replace('/','__')for x in expected}
def fee(path):return 2*(len(str(path).encode('utf-16-le'))//2+5)
assert totals['file_final_path']==2*sum(fee(p)for p in set(archive)|dirs)
plans={}
for n in ast.parse(WH).body:
    if isinstance(n,ast.Assign)and getattr(n.targets[0],'id','')in ('BASE','INNER_OUTPUT'):
        assert all(isinstance(x,(ast.Assign,ast.Name,ast.BinOp,ast.Constant,ast.Add,ast.Store,ast.Load))for x in ast.walk(n))
        exec(compile(ast.Module([n],type_ignores=[]),'<path>','exec'),{'__builtins__':{}},plans)
future=Path(plans['INNER_OUTPUT'])
proposed=raw['total']-totals['file_final_path']+2*sum(fee(future/p.relative_to(base))for p in set(archive)|dirs)
assert proposed==p83['measurements']['V1311']['as_proposed']==161575
# Check the same source predicates on copies. Only negative data is varied.
from types import SimpleNamespace as NS
from contextlib import nullcontext
def mock_scope():
    case=ast.parse('def replay(base,protection,witness,results):\n    return files').body[0]
    case.body=end_nodes+case.body
    env=dict(json=json,hashlib=hashlib)
    exec(compile(ast.fix_missing_locations(ast.Module([method(Rp,'need'),case],type_ignores=[])),'<read-only body predicates>','exec'),env)
    return env['replay']
buffers={p:read(item)for p,item in archive.items()}
class View:
    def __init__(self,fault):
        self.fault=fault;self.files=self;self.names=[]
    def open(self,p,*args,**kw):
        assert p in dirs
        return nullcontext(NS(value=p))
    def identity(self,h,p,directory=False):
        assert directory and h.value==p
        return str(p)
    def enumerate_directory(self,p,max_calls):
        assert max_calls==4
        return [t.name for t in archive if t.parent==p]
    def file_bytes(self,p,maximum):
        self.names.append(str(p))
        value=buffers[p];assert len(value)<=maximum
        if self.fault=='short' and p==base/'R52-MF-T01__BASE'/'STATE_WITNESS.json':value=value[:-1]
        if self.fault=='nonempty' and p==base/'R52-MF-T06__BASE'/'RESULTS.json':value=b'x'
        return {'bytes':len(value),'identity':pinned[p]['identity'],'directory':False},value
lines=[json.loads(t)for t in read(subject).splitlines()]
traces={'variants':[t['witness']for t in lines]}
results={'variants':[t['result']for t in lines]}
checks=mock_scope()
clean=View(None)
assert checks(base,NS(api=clean),traces,results)==raw['checked'] and clean.names==raw['path_sequence']
denials={}
for event,failure in [('short','ROOT_ARTIFACT_LENGTH'),('nonempty','ROOT_ARTIFACT_LENGTH'),('sequence','ROOT_EVENT_SEQUENCE'),('callback','ROOT_CALLBACK_COUNT')]:
    api2=View(event)
    test=deepcopy(traces)
    items=test['variants'][0]['events']
    if event=='sequence':items[0]['seq']=2
    if event=='callback':next(x for x in items if x['event']=='SYNTHETIC_CALLBACK')['event']='CONTROL_EVENT'
    try:checks(base,NS(api=api2),test,results)
    except RuntimeError as exc:
        assert str(exc)==failure
        denials[event]=dict(reason=str(exc),files_visited=len(api2.names))
    else:raise AssertionError(event)
print(totals,denials)

traces=lines
inner=future
path_width=fee
variants=expected
from copy import deepcopy
def value(key):
    return ast.literal_eval(next(n.value for n in ast.parse(W).body if isinstance(n,ast.Assign)and getattr(n.targets[0],'id',None)==key))
def frame(stage):
    row,=[n for n in ast.walk(method(W,'run_worker')) if isinstance(n,ast.Call) and ast.unparse(n.func)=='store.emit'
          and isinstance(n.args[0],ast.Constant) and n.args[0].value==stage]
    return row.args[1]
formatter=dict(json=json)
exec(compile(ast.Module([method(W,'canonical')],type_ignores=[]),'<V1337 format>','exec'),formatter)
canon=formatter['canonical']
assert all(canon(x)==b for x,b in zip(traces,read(subject).splitlines(keepends=True),strict=True))
witnesses=[deepcopy(v['witness'])for v in traces]
episode=witnesses[0].pop('V760_t01')
assert set(episode)=={'consumed','loaded','extension_images'}
assert all('V760_t01'not in w for w in witnesses)
assert all(sum(1 for t in witnesses if t['variant_id']==k)==1 for k in variants)
assert sum(len(x['events'])for x in witnesses)==1121
pieces=[t for t in ast.walk(method(W,'run_worker')) if isinstance(t,ast.Assign)and ast.unparse(t.targets[0]).startswith("witness['T01_")]
assert {ast.unparse(t.targets[0]) for t in pieces}=={"witness['T01_python_consumed']","witness['T01_loaded_paths']","witness['T01_extension_backing']"}
witnesses[0].update(T01_python_consumed=episode['consumed'],T01_loaded_paths=episode['loaded'],
                    T01_extension_backing=episode['extension_images'])
labels=['CONTROL_FLOW_WITNESS.json','LOCAL_RESULTS.json']
base_expr=next(x.value for x in method(W,'run_worker').body if isinstance(x,ast.Assign)and ast.unparse(x.targets[0])=='results')
assert all(ast.unparse(x.func)=='variant_ids'for x in ast.walk(base_expr)if isinstance(x,ast.Call))
objects=eval(compile(ast.Expression(base_expr),'<initial state>','eval'),{'__builtins__':{},'variant_ids':lambda:variants})
assert 'current.update(result)' in W and 'self.budget.current_row["driver_main_entry_observed"] = True' in W
for obj,item in zip(objects,traces,strict=True):
    assert obj['variant_id']==item['variant_id'] and item['result']['status']=='PASS'
    obj.update(executed=True,driver_main_entry_observed=True)
    obj.update(item['result'])
context=dict(witnesses=witnesses,infrastructure=None,results=objects,passed=True,
             SELECTOR=value('SELECTOR'),DRIVER_SHA=value('DRIVER_SHA'),variant_ids=lambda:variants)
widths={}
for name in labels:
    expr=frame(name)
    assert all(ast.unparse(x.func)=='variant_ids'for x in ast.walk(expr)if isinstance(x,ast.Call))
    payload=canon(eval(compile(ast.Expression(expr),'<current output expression>','eval'),{'__builtins__':{}},context))
    assert len(payload)<=value('SUITE_CAPS')[name]
    width=len(payload)
    widths[name]=dict(body=width,serialized_sha256=digest(payload),bytes_and_eof=width+1,
        ordinary_identity=2*(56+path_width(inner/name)),total=width+1+2*(56+path_width(inner/name)),
        calls=11+(width+65535)//65536,cap=value('SUITE_CAPS')[name])

assert all(widths[k]['total']==p83['summaries'][k]['total']for k in labels)
assert widths[labels[1]]['serialized_sha256']==p83['summaries'][labels[1]]['serialized_sha256']
inventory=[make(p)for p in sorted((stage/'actual').iterdir())]
assert len(inventory)==8
result=dict(schema='g2-v1392-same-w-raw-variant-validation/1',state='LIVE_SDK_AND_ROOT_ARTIFACT_SUBSET_VERIFIED',
    anchor=ledger,caller=incoming['owner'],component=incoming['probe'],setup=make(stage/'prepare.py'),scope=scope91,
    source=actual91,verifier=make(Path(__file__)),subject=ref90,provider=captured_root,previous=sdk['independent'],
    inventory=inventory,held=readback['held'],released=readback['released'],held_records=readback['originals'],
    original=record['original'],exit=record['exit'],eof=record['eof'],raw=record['stdout'],existing=subject,
    variants=20,files=76,events=1121,negative_controls=denials,requests=raw['total'],calls=raw['calls'],
    components=totals,ops=charges,proposed=proposed,summary_estimates=widths,
    limits=['Original ROOT source statements 757 through 808 with actual SDK and physical artifacts, using the ordinary W record and its results. Separate ordinary process. No formal ROOT launch.',
        'The six surrounding H/L receipt requirements, transfers and real custody through the end of a formal run were not exercised.',
        'The two final JSON widths use the new W trace as a conditional input. They are estimates, not stored production receipts. Four negative controls use copies in memory.'],
    formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,role_starts=0,formal_R56_starts=0,
    ordinary_remaining=0,protected_writes=0,automatic_retries=0,actual_formal_overrun='UNKNOWN')
dest=HERE/'independent.json'
create(dest,encode(result))
print(make(dest),widths)
