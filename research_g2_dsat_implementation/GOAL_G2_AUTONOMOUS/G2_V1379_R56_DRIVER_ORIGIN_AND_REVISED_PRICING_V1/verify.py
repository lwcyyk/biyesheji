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
ledger=checked(ROOT/"G2_V1370_PARTIAL_LEDGER_V1.json","2dad73affe8c5fa83fc46018ba8806b03422e00580ab462f71407bafa1032e25")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1370'
assert prior['acceptance']['sha256']=='8793ea7bfb4e70d4536b245025ae4105904ec542a1ef0cc1d5fbd0e56decc802'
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

import sys
case78=ROOT/'G2_V1378_R56_CURRENT_DRIVER_IMPORTS_ONLY_V1'
scope=checked(case78/'SCOPE.md','fde384e44ffef91bbce9e6b56b68d944dc1d7f230c8bc8998e7e86cc96e447fe')
script=checked(case78/'probe.py','4774ca6ce0431b202f86a87877f5d8527b57bd4b3f4fcbf070b37e4b42dc8b45')
control=checked(ROOT/'G2_V1377_R56_INTEGRATED_T01_ORIGIN_REFUSAL_AUDIT_V1'/'independent.json','355ba7a1edb39a4a66378cac9ed34cbc5567826f65ca6ff9d31573a7d566d395')
failure=doc(control)
assert failure['anchor']==ledger and failure['ordinary_remaining']==0 and failure['state']=='UNKNOWN_NO_RETRY'
trial=doc(failure['actual'])
first=doc(trial['intent']);setup=doc(first['inputs'])
assert setup['catalogue']==corrected['catalogue']
names=['struct','base64','importlib.machinery']
paths=[Path(t[1])for t in failure['unlisted']]
assert [t[0] for t in failure['unlisted']]==names
base=Path(win['python']).parent/'Lib'
assert paths==[base/'struct.py',base/'base64.py',base/'importlib'/'machinery.py']
assert all(str(p)not in [x['path']for x in roster] for p in paths)
def method(src,key):return next(n for n in ast.parse(src).body if getattr(n,'name',None)==key)
driver=win['public']['Driver'];guard_ref=files['driver_import_guard.py']
assert driver['sha256']=='d578403369d3e65e8b0dec0748975f14cac9815cb4a80c856097fba269fbb238'
statements=[n for n in method(read(driver),'main').body if isinstance(n,(ast.Import,ast.ImportFrom))]
assert [n.lineno for n in statements]==[1038,1039,1040,1041,1042]
tree=ast.Module(statements,type_ignores=[])
frozen_imports=ast.dump(tree,show_empty=True)
assert frozen_imports.endswith('type_ignores=[])') and 'Call('not in frozen_imports
helper=win['helper']
assert helper['sha256']=='a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c'
assert win['owner']['sha256']=='e0feed5c58d7abce2d7689d5e2c5c604282f83e2dd8b17eb4ee2e2bf750f4beb'
instrument=doc(doc(j['actual'])['spec'])['extractor']
assert instrument['sha256']=='919eec8caf1c5a70265ca3c93a5dfcd74daef26df3d4b582cf8aafae0fdab0d0'

folder=case78/'actual'
ref78=checked(folder/'outside.actual.json','8606f2738a4193148887337cee73ea36bdef87d954b72f86cbdc6f9d87d39b49')
current=doc(ref78)
intent=doc(current['intent'])
end=doc(current['terminal'])
birth=doc(end['birth'])
bundle=doc(birth['request']['cfg'])
raw=doc(end['stdout'])

assert current['state']=='ORDINARY_IMPORT_AND_TABLE_RESULTS_CAPTURED' and current['ordinary_remaining']==0
assert current['anchor']==ledger==intent['anchor'] and intent['component']==script and intent['scope']==scope
assert intent['owner']['sha256']=='0880842d3317040cb254778b826f46151a274cc93ce71ad0337c0b3dcd8ef757'
assert current['held']==current['released']==126 and current['end']<intent['end']
assert end['exit']==0 and end['eof']==dict(stdout=True,stderr=True) and not end['late'] and end['closed'] and not read(end['stderr'])
assert birth['original']=={**end['original'],'exited':'0'} and int(end['original']['exited'])>int(end['original']['created'])
assert current['ready']<birth['at']<end['at']<=current['rechecked_at']<=current['end']
assert birth['request']==raw['message'] and birth['request']['parent']==intent['holder']['pid']
assert raw['guard_hits']==1 and raw['imports']==[ast.unparse(i)for i in statements]
assert current['tests']==raw['tests'] and raw['readers']==current['readers']
assert current['role_starts']==raw['role_starts']==raw['variants']==raw['official_mains']==0
assert bundle['guard']==guard_ref and bundle['driver']==driver and bundle['import_digest']==intent['ast_sha256']==digest(frozen_imports.encode())
assert bundle['study']==failure['study'] and current['new']==bundle['new']
originals=doc(current['held_records'])
assert len(originals)==len({v['identity']for v in originals})==126
def facts(x):return {k:x[k] for k in ('path','identity','bytes','sha256')}
for item in originals:
    path=Path(item['path'])
    assert path.resolve()==path and path.stat().st_nlink==item['links'] and item['body_and_EOF_requested']==item['bytes']+1
    data=path.read_bytes()
    assert len(data)==item['bytes'] and digest(data)==item['sha256']
assert all(facts(x)==facts(y)for x,y in zip(roster,originals[:111],strict=True))
latest=originals[:114]
assert [facts(t)for t in latest[111:]]==current['new']
assert all(t['links']==1 for t in latest[111:])
assert all(x not in {t[0]for t in raw['before']}for x in names)
found={t[0]:t for t in raw['after']}
assert all(found[key]==t for key,t in zip(names,failure['unlisted'],strict=True))
assert 'ctypes'not in found
assert current['facts']==raw['module_facts']
for x in names[:2]:
    m=current['facts'][x]
    assert m['loader'].endswith('.SourceFileLoader') and m['path']==m['provider'] and m['has_location']
    assert m['path']in raw['open_events'] and m['cache'] and not Path(m['cache']).exists()
m=current['facts']['importlib.machinery']
assert m['provider']=='frozen' and m['loader']=='_frozen_importlib.FrozenImporter' and not m['has_location'] and not m['cache']
assert (base/'importlib'/'machinery.py')==Path(m['path'])
assert [t for t in raw['open_events']if t.endswith('machinery.py')],raw['open_events']
assert [t[0] for t in raw['after'] if t[0]in names]==names
runtime_dll,=[facts(v) for v in latest if Path(v['path']).name=='python312.dll']
assert runtime_dll in book['local']['W'] and runtime_dll in book['local']['L']
assert all(raw['tests'][k]['diagnostic_only']['issue']is None for k in ('L','W'))
measurements={}
for role in ('L','W'):
    tests=raw['tests'][role]
    assert [tests[k] for k in ('initial','prior_work','after_T01')]==[{'issue':None,'calls':x}for x in (46,47,53)]
    assert all(tests[k]['issue']=='IMPORTED_ORIGIN_NOT_PINNED' for k in ('struct.py','base64.py','machinery.py','unknown','prior_rejection'))
    assert [tests[k]['calls']for k in ('struct.py','base64.py','machinery.py')]==[47,48,49]
    calls=req=0
    for record,q in zip(raw['readers'][role],current['new'],strict=True):
        assert record['path']==q['path'] and record['charged']==q['bytes']+1
        assert record['calls']==len(record['sites'])==len(Path(q['path']).parts)+5
        assert record['sites']==['lstat']*len(Path(q['path']).parts)+['stat','read.open','read','read.close','stat']
        calls+=record['calls'];req+=record['charged']
    assert calls==31 and req==21775
    measurements[role]=dict(calls=calls,requests=req)
updated={k:{label:[*original,*current['new']] if label in ('L','W')else original for label,original in book[k].items()} for k in ('local','proposed')}
for layout in updated.values():
    assert layout['L']==layout['W'] and [len(layout[k])for k in ('ROOT','H','L','W')]==[92,96,105,105]
    for key,data in layout.items():
        assert len(data)==len(set(z['path'].casefold()for z in data))
        assert len({z['identity']for z in data if z['identity']})==sum(z['identity']is not None for z in data)
        assert sum(z['bytes'] for z in data)<33554432
        if key in ('L','W'):
            assert all(t in data for t in next(ast.literal_eval(t.value)for t in ast.parse(W).body if isinstance(t,ast.Assign)and
                    getattr(t.targets[0],'id',None)=='T01_FIXED_SOURCES').values())
study=doc(failure['study'])
allow={q['path'] for q in updated['local']['W']}|{first['script']['path'],setup['checker']['path'],files['targeted_validator.py']['path']}
assert not {p for _,p,_ in study['after_T01']if p and Path(p).is_absolute()}-allow
mapped={t['path']for t in updated['local']['W']}|{script['path']}
assert all(not source or not Path(source).is_absolute() or source in mapped for _,source,_ in raw['after'])
charge=doc(setup['holder_qualification'])
prior_price=charge['new_owner_model']
prior_calls=charge['calls']
assert prior_price['selected_total']==33263804 and prior_calls['total']==8747 and prior_calls['W_gap']==104
# 3 more primary file bodies plus both role reads. Frozen importer still has an absolute path guard.
baseline=sum(t['body_and_EOF_requested']for t in latest)
assert baseline==24732458+req
added=3*req
new_total=prior_price['selected_total']+added
new_calls=prior_calls['total']+calls*2+20*2
# Separate query allowance to retain three additional IDs through six observations.
identity=3*6*24
pricing=dict(primary=baseline,additional_primary_and_two_full_readers=added,extra_id_allowance=identity,
    selected_with_id_allowance=new_total+identity,reference=33554432,
    old_selected_after_ledger=prior_price['selected_total'],prior_fallback=prior_price['all_additional_paths_if_fallback'],
    remaining_selected=33554432-new_total-identity,remaining_if_fallback=33554432-new_total-identity-prior_price['all_additional_paths_if_fallback'],
    io_if_same_20_checks=new_calls,io_remaining=10000-new_calls,
    H_native_charged_prefix=failure['observed']['H']['role_uses']['win32'],
    L_native_charged_prefix=failure['observed']['L']['role_uses']['win32'],
    W_native_charged_prefix=failure['observed']['W']['role_uses']['win32'])
assert pricing['remaining_if_fallback']==55911 and pricing['io_if_same_20_checks']==8849
print(pricing)

target=HERE/'catalogue.driver.unapproved.json'
draft=dict(schema='g2-v1379-r56-current-import-closure/1',build=j['candidate'],source=corrected['catalogue'],historical_refusal=control,observed_current=ref78,
    approved=False,execution_authorized=False,formal_dispatch_allowed=False,
    import_scope={'struct':'file','base64':'file','importlib.machinery':'frozen. Path entry separately costed. Actual provider requires live image qualification.'},
    frozen_provider_reference=runtime_dll,**updated)
create(target,encode(draft))
inventory=[make(p)for p in sorted(folder.iterdir())]
assert len(inventory)==8
report=dict(schema='g2-v1379-current-ordinary-lookup/1',anchor=ledger,state='THREE_DRIVER_ORIGINS_ADDED_OFFLINE_ONLY',scope=scope,verifier=make(Path(__file__)),
    candidate=make(target),actual=ref78,previous_failure=control,held_records=current['held_records'],inventory=inventory,
    control=script,owner=intent['owner'],driver=driver,guard=guard_ref,interpreter=raw['interpreter'],imports=raw['imports'],
    image=runtime_dll,provider_metadata=raw['module_facts'],identity_rows=current['new'],cache_and_origin=raw['tests'],
    current_physical=latest,prior_matrix=setup['matrix'],counts={k:len(x)for k,x in updated['local'].items()},
    meter=measurements,pricing=pricing,previous_pricing=setup['holder_qualification'],original=end['original'],
    exit=end['exit'],eof=end['eof'],held=current['held'],released=current['released'],
    scope_limits=['Exact five imports and a data-only application of the original predicate, not a new role or test execution. Loaded paths do not confer past custody.',
        'The frozen module exposes an absolute path, but the path is not proof of its bytecode provider. File opens for machinery.py include the later validator reads. A live mapped interpreter witness is still required.',
        'A current unapproved catalogue only. L inherits the three W additions because the existing certificate is shared. Other branches may load more files. No current G4 authority claim.',
        'Extra position charges are conditional on the V1375 partial substitution. Twenty W checks assumed, each using two extra cached paths. Controls, new catalogue length, full monitoring, failures and setup are not covered.'],
    ordinary_remaining=0,automatic_retries=0,formal_approved_resources=a['formal_approved_resources'],role_starts=0,protected_writes=0,
    formal_native_starts=0,formal_native_remaining=1,formal_R56_starts=0,formal_R47_starts=0,formal_dispatch_allowed=False,
    actual_formal_overrun='UNKNOWN')
result=HERE/'independent.json'
create(result,encode(report))
print(make(result),make(target))
