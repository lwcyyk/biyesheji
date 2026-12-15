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
ledger=checked(ROOT/"G2_V1323_PARTIAL_LEDGER_V1.json","1f8c0421f78f43e572bb1cf8d3690f0b6112121c1f40eb29ed72b5c67ebfec1b")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1323'
assert prior['acceptance']['sha256']=='5f6a0a15d2e33264ea9bb18eabe2ac06ad698dcae4f7e28ac4f951d5711f40e3'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError('assertions required')
import ast
import re
import copy
def checked_local(name):
    path=HERE/name
    return ref(path,path.read_bytes())
def keep(name,data):
    p=HERE/name
    if p.exists():assert p.read_bytes()==data,p
    else:create(p,data)
    return ref(p,data)
def once(s,x,y):
    assert s.count(x)==1,(x,s.count(x))
    return s.replace(x,y,1)
scope=checked(HERE/'PREPARATION_SCOPE.md','80fdeaf96358eaa2c96ecda7a45b395191e7036d717290d415a6288d722ad862')
prev=a['native_V1103_terminal_binder_protected_release_preparation']
bundle_ref=prev['package']
assert bundle_ref['sha256']=='c57ac27c55f369d8cc9858beb0e3c1f92d17c649aad1aa1863b5ae346bb8e49c'
bundle=doc(bundle_ref)
previous_artifacts=bundle['preparation_artifacts']
for item in previous_artifacts.values():read(item)
publisher_template=previous_artifacts['publish_frozen.py']
wrapper_template=previous_artifacts['publish_from_existing_console.ps1']
assert publisher_template['sha256']=='11183e6f41d574e20a220b03e76182a94381ff9a7090a055f6f1ad9b763327b6'
assert wrapper_template['sha256']=='d192a1a9408b48760c0603070af41f0c051562478b40b50474220affa90798bb'
host=bundle['host']
assert host=={'pid':14520,'created':'134413599898703617','image':r'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe'}
route_ref=prev['current_route']
route=doc(route_ref)
assert route['state']=='PROTECTED_V1101_ONLY_SWITCHED_IN_UNAPPROVED_SOURCE_ROUTE'
assert route['binder_release']==prev['actual_release'] and not route['formal_dispatch_allowed']
assert route_ref==a['native_V1150_current_console_draft_and_ordinary_source_window']['source_route']
old_set=route['current_eight_role_records']
order=('Observer','PositiveDriver','PositiveManager','LateManagerPlan')
original=('S','ROOT','Entry','issuer',*order)
assert tuple(old_set)==original
for item in old_set.values():read(item)
assert len(set(x['identity'] for x in old_set.values()))==8
prior_binder=prev['actual_release']['independent_readback']
observed=doc(prior_binder)
assert observed['state']=='PASS_INDEPENDENT_READBACK_NATIVE_V1101_TERMINAL_BINDER_ONLY'
assert observed['predecessor_originals']=={k:old_set[k]['identity'] for k in original[:7]}
assert all(old_set['LateManagerPlan'][k]==v for k,v in observed['objects'][0].items())
review=a['thesis_V1322_native_six_lanes']['index']
assert review['sha256']=='ca43e309f2ca4cdbef81387d729e09f976fbc03d87fe463830f948f6be7125e9'
proof=doc(review)
support={k:proof['refs'][k] for k in ('V1316','V1317','V1318','V1319','V1320','V1321')}
conflict,revision,lane_test,independent,tail_model,prices=[doc(x) for x in support.values()]
assert all(not row['formal_dispatch_allowed'] and row['formal_native_starts']==row['protected_writes']==row['role_starts']==0
    and row['formal_native_remaining']==1 for row in (conflict,revision,lane_test,independent,tail_model,prices))
assert conflict['published_and_isolations'][0]['issue']=='TERMINAL_EVIDENCE_CHECKPOINT_JOIN'
assert revision['case']==support['V1316'] and revision['prior_route']==route_ref and not revision['protected_published']
assert revision['corrected_data_control']['verified_lanes']==6 and revision['corrected_data_control']['external_edits']==0
assert independent['origin']==support['V1318'] and independent['stage']==tail_model['stage']==support['V1317']
assert len(independent['negative'])==54 and len(independent['reserved_refusals'])==7
assert prices['authority_tail']==support['V1320'] and prices['joint']['capacity_bytes']==3369067
assert lane_test['all_closed'] and lane_test['ordinary_remaining']==0 and len(lane_test['raw_eof_ns'])==9
assert tail_model['cases']['call_short']['seal_state']=='UNKNOWN_NO_RETRY'
assert doc(revision['draft'])['dispatch_enabled'] is False
for rec in independent['inventory']:read(rec)
current=revision['components']
assert tuple(current)==order and current==a['native_V1316_V1317_seal_producer_rebinding']['components']
dest=Path(r'D:\G2-CC02-FormalHostCode-V1')
leaves=dict(Observer='g2_native_live_observer_v1317.py',PositiveDriver='observer_driver.positive_v1317.py',
    PositiveManager='management_host.positive_candidate_v1317.py',LateManagerPlan='late_bound_manager_plan_v1296.py')
targets=[dest/name for name in leaves.values()]
exit_ref=dest/'g2_native_publication_v1324.exit.json'
assert len(set([*targets,exit_ref]))==5 and not set(targets)&{Path(x['path']) for x in old_set.values()}
def source_record(spec):
    p=Path(spec['path'])
    assert not (p.lstat().st_file_attributes&0x400)
    with p.open('rb',buffering=0) as f:
        first=os.fstat(f.fileno())
        assert first.st_nlink==1 and first.st_size==spec['bytes'] and p.resolve()==p
        identity=f"{first.st_dev:016x}"+first.st_ino.to_bytes(16,'little').hex()
        raw=f.read(spec['bytes']+1)
        assert digest(raw)==spec['sha256'] and not f.read(1) and len(raw)==spec['bytes']
        after=os.fstat(f.fileno())
        assert all(getattr(first,k)==getattr(after,k) for k in ('st_dev','st_ino','st_mtime_ns','st_size','st_nlink'))
    compile(raw,str(p),'exec',dont_inherit=True)
    return {**spec,'identity':identity}
entries=[]
for k,p in zip(order,targets,strict=True):
    row=current[k]
    assert row['last_published']==old_set[k] and row['future_identity'] is None and Path(row['future_path'])==p
    src=source_record(row['local'])
    assert Path(src['path']).parent.parent==ROOT and Path(src['path']).name==p.name
    entries.append(dict(role=k,frozen_source=src,protected_target=str(p),desired_disposition='CREATE_NEW_ONLY'))
assert len({x['frozen_source']['identity'] for x in entries}|{x['identity'] for x in old_set.values()})==12
total=sum(x['frozen_source']['bytes'] for x in entries)
assert total==196097
driver=read(current['PositiveDriver']['local'])
manager=read(current['PositiveManager']['local'])
assert current['Observer']['local']['sha256'].encode() in driver and current['Observer']['local']['sha256'].encode() in manager
assert current['PositiveDriver']['local']['sha256'].encode() in manager
def validate_absence():
    for p in (*targets,exit_ref,*[HERE/name for name in ('publisher.outer.intent.json','publication.journal.jsonl','publication.actual.json','publisher.stdout.raw','publisher.stderr.raw','independent_readback.actual.json')]):
        try:p.lstat()
        except FileNotFoundError:pass
        else:raise RuntimeError('CURRENT_SLOT_PRESENT:'+str(p))

validate_absence()
assert not (HERE/'ordinary_preflight.actual.json').exists()
record=dict(schema='g2-v1324-native-checkpoint-four-source-publication/1',anchor=ledger,scope=scope,
    formal_native_starts=0,formal_native_remaining=1,formal_R56_starts=0,formal_R47_starts=0,
    formal_dispatch_allowed=False,automatic_retries=0,create_new_per_leaf=1,body_bytes=total,
    component_acceptance=support,entries=entries)
inputs=encode(record)
source=read(publisher_template).decode()
prior_input=previous_artifacts['inputs.json']
source=once(source,source.splitlines()[0],'"""Copy only four frozen data-processing sources, retaining the eight exact predecessors."""')
source=once(source,prior_input['sha256'],digest(inputs))
source=once(source,'INPUT_SIZE='+str(prior_input['bytes']),'INPUT_SIZE='+str(len(inputs)))
source=source.replace('native-terminal-binder-one-file','native-checkpoint-four-source')
source=source.replace('native-manager-ordinary-preflight','native-checkpoint-ordinary-preflight')
source=source.replace('NATIVE_V1101_TERMINAL_BINDER_ONLY','NATIVE_V1317_CHECKPOINT_FOUR_SOURCES_ONLY')
source=source.replace('V1103_','V1324_').replace('g2-v1103-','g2-v1324-').replace('g2_native_publication_v1103.exit.json',exit_ref.name)
source=once(source,"LEAVES = {'LateManagerPlan': 'late_bound_manager_plan_v1101.py'}",'LEAVES = '+repr(leaves))
source=once(source,'BOOTSTRAP_RETAINED = []','CURRENT_ROUTE = '+repr(route_ref)+'\nPREVIOUS_BINDER = '+repr(prior_binder)+'\nBOOTSTRAP_RETAINED = []')
source=once(source,'    return values\n','''    need(len(values)==4 and record['body_bytes']==196097 and
         record['formal_dispatch_allowed'] is False and record['formal_native_remaining']==1 and
         record['formal_R56_starts']==record['formal_R47_starts']==0 and
         len({row['frozen_source']['identity'] for row in values})==4,'V1324_EXCLUSIVE_SET')
    return values

def require_source_ids(entries,sources):
    need(len(sources)==len(LEAVES) and all(
         source[1]['identity']==row['frozen_source']['identity']
         for row,source in zip(entries,sources,strict=True)),'V1324_FROZEN_SOURCE_FILE_ID')
''')
source=once(source,'    held = []\n    for expected in records:',"""    newest=pinned_document(api,CURRENT_ROUTE)
    binder=pinned_document(api,PREVIOUS_BINDER)
    pinned=newest['current_eight_role_records']
    need(newest['state']=='PROTECTED_V1101_ONLY_SWITCHED_IN_UNAPPROVED_SOURCE_ROUTE' and
         newest['formal_dispatch_allowed'] is False and newest['formal_native_starts']==0 and
         newest['formal_native_remaining']==1 and newest['binder_release']['independent_readback']==PREVIOUS_BINDER and
         binder['state']=='PASS_INDEPENDENT_READBACK_NATIVE_V1101_TERMINAL_BINDER_ONLY' and
         binder['formal_native_starts']==0 and binder['independent_exit']['native_exit']==0 and
         set(pinned)==set(PREDECESSOR_ROLES)|{'LateManagerPlan'} and
         binder['predecessor_originals']==ready['current_seven_file_ids'],'V1324_EIGHT_PREDECESSORS_REQUIRED')
    keys=('path','role','identity','bytes','sha256','descriptor_sha256','owner','ordinary_maximum','eof')
    need(all(all(pinned[k][field]==selected[k][field] for field in keys) for k in PREDECESSOR_ROLES)
         and len(binder['objects'])==1 and all(
         pinned['LateManagerPlan'][field]==binder['objects'][0][field] for field in keys),'V1324_EXACT_PREDECESSOR_JOIN')
    records.append(pinned['LateManagerPlan'])
    need(len({r['identity'] for r in records})==8 and
         not {Path(x['path']) for x in records}.intersection(pub.CODE/n for n in LEAVES.values()),
         'V1324_SOURCE_OR_DESTINATION_ALIAS')
    held = []
    for expected in records:""")
gate="            need(len({row[1]['identity'] for row in sources})==len(LEAVES),'V1324_SOURCE_ALIAS')"
assert source.count(gate)==2
source=source.replace(gate,gate+'\n            require_source_ids(entries,sources)')
source=once(source,"        for handle,expected,prior in parents:","""        need(len({r['identity'] for r in result['objects']}|set(result['predecessor_originals'].values())|
                 {r['frozen_source']['identity'] for r in entries})==16,'V1324_FRESH_FILE_IDS')
        for handle,expected,prior in parents:""")
source=once(source,"            for handle,expected,before in parents:","""            need(len({r['identity'] for r in result['objects']}|set(result['predecessor_originals'].values())|
                      {r['frozen_source']['identity'] for r in entries})==16,'V1324_FRESH_FILE_IDS')
            for handle,expected,before in parents:""")
assert all('V1103_' not in line or line.startswith('PREVIOUS_BINDER = ') for line in source.splitlines())
assert source.count('V1101_TERMINAL_BINDER_ONLY')==1
assert 'module.HOST_PID=14520' in source and 'module.HOST_BORN=134413599898703617' in source
assert len(source.encode())<=32768 and len(inputs)<16384
bootstrap=dict(calls=3*(4+len(support)),requested=15435+106328+187148+len(inputs)+sum(r['bytes'] for r in support.values())+4+len(support))
assert bootstrap['calls']<=32 and bootstrap['requested']<=524288
tree=ast.parse(source)
def function(text,key):
    return next(i for i in ast.parse(text).body if getattr(i,'name',None)==key)
def unchanged(name):
    old=read(publisher_template).decode().replace('V1103_','V1324_').replace('g2-v1103-','g2-v1324-')
    assert ast.dump(function(source,name))==ast.dump(function(old,name)),name
for k in ('api_for','publisher','owned_read','raw_record','record','retain_if_unknown','pinned_document','external_exit','recheck_predecessors','main'):unchanged(k)
def expressions(x):
    return [n for n in ast.walk(x) if isinstance(n,ast.Call)]
for k in ('ordinary_preflight','publish'):
    fn=function(source,k)
    l={ast.unparse(n.func):n.lineno for n in expressions(fn)}
    assert l['pub.pin_source']<l['require_source_ids']
    if k=='publish':assert l['require_source_ids']<l['JOURNAL.open']<l['pub.change_one']
code=compile(source,'publish_frozen.py','exec',dont_inherit=True)

# No OS or stage activation calls. Test the predecessor join on authenticated documents and the added file-ID gate.
def literal(n):return ast.literal_eval(next(t.value for t in tree.body if isinstance(t,ast.Assign) and getattr(t.targets[0],'id',None)==n))
v1081=doc(literal('V1081_CURRENT_ROUTE'))
v1088=doc(literal('V1088_READY_READBACK'))
keyset=('path','role','identity','bytes','sha256','descriptor_sha256','owner','ordinary_maximum','eof')
for key in original[:7]:
    assert all(v1081['selected_role_originals'][key][f]==old_set[key][f] for f in keyset)
    assert old_set[key]['identity']==v1088['current_seven_file_ids'][key]
assert observed['independent_exit']['native_exit']==0
fns={'LEAVES':leaves}
exec(compile(ast.Module([function(source,'need'),function(source,'require_source_ids')],type_ignores=[]),'<slot-control>','exec'),fns)
facts=[(None,dict(identity=x['frozen_source']['identity'])) for x in entries]
fns['require_source_ids'](entries,facts)
negative=[]
for i in range(4):
    items=copy.deepcopy(facts)
    items[i][1]['identity']=entries[(i+1)%4]['frozen_source']['identity']
    try:fns['require_source_ids'](entries,items)
    except ValueError as err:
        assert str(err)=='V1324_FROZEN_SOURCE_FILE_ID'
        negative.append(dict(role=entries[i]['role'],issue=str(err),target_creations=0,scope='numeric ID isolation only'))
    else:raise AssertionError('substitution')
assert len(negative)==4
checked(ROOT/'G2_V542_NATIVE_FOUR_OBJECT_PUBLICATION_V1'/'prepare_protected.py','bb1d944a4eef297f3c5b3410d5457cd712da7ebc5cbc04a7ba4154d8d75166df')
for k in ('PythonInterpreter','WindowsHostSDK'):read(route['selected_components'][k])
assert route['selected_components']['PythonInterpreter']['sha256']=='467014615a5255aca450ae88100dd2caf887da87657f00e3c2171ec44a685aec'
assert route['selected_components']['WindowsHostSDK']['sha256']=='1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d'

input_ref=keep('inputs.json',inputs)
publisher=keep('publish_frozen.py',source.encode())
frozen=keep('source_controls.json',encode(dict(schema='g2-v1324-four-source-preflight-controls/1',
    anchor=ledger,scope=scope,old_package=bundle_ref,preceding_route=route_ref,comparison=negative,
    program=ref(Path(__file__),Path(__file__).read_bytes()),preparation_bootstrap=bootstrap,publisher=publisher,inputs=input_ref,
    planned_code_bytes=total,predecessor_originals={k:v['identity'] for k,v in old_set.items()},
    formal_dispatch_allowed=False,formal_native_starts=0,formal_native_remaining=1,protected_writes=0)))
print(json.dumps([input_ref,publisher,frozen,bootstrap]))
