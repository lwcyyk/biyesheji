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
ledger=checked(ROOT/"G2_V1282_PARTIAL_LEDGER_V1.json","4c45f433949ae6381474fde3f00a2d69c86265df28dbf95fd0a98320180689a4")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1282'
assert prior['acceptance']['sha256']=='196410064bacfe295d2d46ae910860b2307c5d20964de8e1490b46a9af053cb7'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
if not __debug__:raise RuntimeError("assertions required")
selection=a['native_V1150_current_console_draft_and_ordinary_source_window']
route=doc(selection['source_route'])
units=route['selected_components']
inactive=doc(selection['unapproved_base'])
assert not inactive['dispatch_enabled'] and inactive['formal_approved_resources']==a['formal_approved_resources']
p14,=[item for item in inactive['protected_role_objects'] if item['role']=='P']
assert p14['sha256']=='7668a341d4ac3e6b716e8877342e809217a053cce5542d64848f205926529c63'
program=read(p14).decode('utf8')
def literal(src,key):
    node,=[n for n in ast.parse(src).body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None)==key]
    return ast.literal_eval(node.value)
assert literal(program,'SELF')==p14['path'] and literal(program,'ROLES')==('P','H_s','L_s','W_s')
native=a['native_issuer_trace_guard_successor']['native_same_build']
chain=doc(native)
layout=a['native_V988_current_role_R3_window']['output_layouts']
floors=doc(layout)
for role in ('S','ROOT','Entry','issuer'):
    record=chain['builds'][role]
    assert record['exit']==0 and read(record['binary'])==read(units[role])
    assert read(floors['roles'][role]['original_source'])==read(record['source'])
    prior_role,=[v for v in inactive['protected_role_objects'] if v['role']==role]
    assert all(prior_role[k]==units[role][k] for k in ('identity','bytes','sha256','path'))
super_src=read(chain['builds']['S']['source']).decode('utf8')
assert super_src.count(p14['sha256'])>=2 and 'supervisor_source_sha256' in super_src
baseline=checked(ROOT/'G2_NATIVE_INPUT_V415_PHYSICAL_DRAFT_V1'/'stage_actual.json','582d2bee927f7ea87773e02758f9a4f3053c2c06c9950981ea4f6b1815f9b454')
prior_docs=doc(baseline)['documents']
policy0=doc(prior_docs['policy_template.json'])
runtime0=doc(prior_docs['runtime_certificate.json'])
capacity0=doc(prior_docs['capacity_certificate.json'])
assert not any(x['approved'] for x in (policy0,capacity0,runtime0))
assert policy0['source']['sha256']==runtime0['source_sha256']==capacity0['source_sha256']!=p14['sha256']
assert policy0['supervision']['supervisor_source_sha256']!=units['S']['sha256']
py=policy0['python']
assert py['path']==literal(program,'PYTHON') and py['sha256']==literal(program,'PYTHON_SHA')
assert runtime0['code_archive']['sha256'] in program
def compact(info):
    return {key:info[key] for key in ('path','bytes','sha256')}
def same_bytes(info):
    return read(compact(info))
for row in (py,runtime0['frozen_code_provider'],*runtime0['files']):same_bytes(row)
assert len(runtime0['code_archive']['members'])==64
archive=next(x for x in runtime0['files'] if x['path']==runtime0['code_archive']['path'])
assert all(archive[k]==runtime0['code_archive'][k] for k in ('bytes','sha256','path'))
scope=checked(ROOT/'G2_V1283_NATIVE_CURRENT_P14_WORKSPACE_INPUTS_V1'/'SCOPE.md','9081fec63a7a0f8e4951ea6932be8cc059fee3e30764489f60e29d89f66566db')
inputs=checked(ROOT/'G2_V1283_NATIVE_CURRENT_P14_WORKSPACE_INPUTS_V1'/'current_inputs.json','20ca7d2392aa855e4994590edf36a9c77ee3615175f84990e99a65e49524d1b6')
current=doc(inputs)
assert current['anchor']==ledger and current['scope']==scope and current['P14']==p14
rt,cap,pol=current['updated']
runtime,capacity,policy=map(doc,current['updated'])
assert all(not x['approved'] and x['source_sha256']==p14['sha256'] for x in (runtime,capacity))
assert policy['runtime_certificate']==rt==capacity['runtime_certificate_ref'] and policy['capacity_certificate']==cap
assert policy['source']==compact(p14) and not policy['execution_authorized'] and not policy['approved']
assert policy['supervision']['supervisor_source_sha256']==units['S']['sha256']
assert all(r['approved_limit'] is None and r['approval_status']=='PENDING' for r in policy['resources'])
for item in current['program_inputs']:read(item)
worker=checked(ROOT/'G2_V1284_P14_SIMULTANEOUS_SOURCE_VIEWS_V1'/'measure_objects.py','f7583560a10191a2603aeaea019f1d22b8ddbabf4b5e5eb51542f54e5f866705')
originals={node.name:node for node in ast.parse(program).body if isinstance(node,(ast.FunctionDef,ast.ClassDef))}
definitions={node.name:node for node in ast.parse(read(worker)).body if isinstance(node,(ast.FunctionDef,ast.ClassDef))}
assert all(ast.dump(definitions[k])==ast.dump(originals[k]) for k in ('runtime','_source_view_file_open','_source_view_lines','_source_view_prepare','need','Refusal'))
assert not set(definitions).intersection(('Native','entered_main','admit','controller','main','child_role','Meter'))
helper=doc(a['r56_V1229_to_V1232_grouped_comparison']['groups'])['helper']
assert helper['sha256']=='a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c'
outside=checked(ROOT/'G2_V1284_P14_SIMULTANEOUS_SOURCE_VIEWS_V1'/'actual'/'outside.actual.json','57c9169942e2053b84c870891d93c0df457b92d354ebf11a56c8b50b880b4d2c')
session=doc(outside)
intent=doc(session['intent'])
assert session['state']=='FOUR_SIMULTANEOUS_LOCAL_SOURCE_VIEWS_OBSERVED' and intent['anchor']==session['anchor']==ledger
assert intent['scope']==scope and intent['inputs']==inputs and intent['exercise']==worker and intent['python']==py
assert intent['holder']==helper and intent['owner']['sha256']=='892c0d059041beeadb842535969210de7b5f81eb6f709bb2a3af300c0a637402'
read(intent['owner']);read(helper)
assert session['starts']==intent['control_starts_max']==4 and session['ordinary_remaining']==session['automatic_retries']==0
assert session['role_starts']==session['formal_native_starts']==session['protected_writes']==0
assert not session['formal_dispatch_allowed'] and session['formal_native_remaining']==1

import io,zipfile
from collections import Counter
directory=Path(outside['path']).parent
held=doc(session['held'])
claims={Path(x['path']):x for x in held['originals']}
assert len(claims)==len(held['originals'])==len({x['identity'] for x in claims.values()})==25
assert held['intent']==session['intent']
for key,item in claims.items():
    assert item['links']==1 and item['body_and_EOF_requested']==item['bytes']+1
    assert item['reads']==(item['bytes']+65535)//65536+1
    read(item)
for row in (*current['program_inputs'],rt,cap,pol,worker,inputs,helper,scope,intent['owner'],*inactive['protected_role_objects'],
        units['PositiveManager'],units['PositiveDriver'],units['LateManagerPlan']):
    assert all(claims[Path(row['path'])][k]==row[k] for k in ('bytes','sha256','identity') if k in row)
ready=doc(session['ready']);confirm=doc(session['intact']);points=doc(session['common'])
slots=intent['slots']
assert slots==['one','two','three','four'] and all(list(x)==slots for x in (ready,confirm,points,session['originals'],session['terminal']))
assert intent['started']<held['at']<session['opened']<session['checked']<=min(session['release_signal'].values())
assert max(session['release_signal'].values())<session['last_identity']<=session['released']<intent['deadline']
assert intent['deadline']-intent['started']==35000000000
raw=read(archive);code=read(p14)
entry_names=runtime['code_archive']['members']
logical=sha256();byte_sum=0;utf8=0;line_count=0
with zipfile.ZipFile(io.BytesIO(raw)) as z:
    assert len(z.namelist())==len(set(entry_names))==64 and set(z.namelist())==set(entry_names)
    for name in entry_names+[None]:
        unit=z.read(name) if name is not None else code
        key=archive['path']+'\\'+name.replace('/','\\') if name is not None else p14['path']
        text=unit.decode('utf-8-sig').replace('\r\n','\n').replace('\r','\n')
        parts=text.splitlines(True)
        if parts and not parts[-1].endswith('\n'):parts[-1]+='\n'
        logical.update(key.encode('utf8')+b'\0')
        for line in parts:
            item=line.encode('utf8');logical.update(item);byte_sum+=len(item)
        logical.update(b'\0')
        utf8+=len(unit);line_count+=len(parts)
assert (utf8,byte_sum,line_count)==(1698524,1696705,46283)
inventory=[outside,session['intent'],session['held'],session['ready'],session['intact'],session['common']]
peers=set();retained=[];raw_total=0;times=[]
outcomes={}
for key in slots:
    opening=doc(session['originals'][key])
    terminal=doc(session['terminal'][key])
    inventory.extend([session['originals'][key],session['terminal'][key],terminal['stdout'],terminal['stderr']])
    assert terminal['birth']==session['originals'][key] and opening['held']==session['held']
    before=opening['identity'];after=terminal['original']
    assert (before['pid'],before['created']) not in peers and int(before['created'])>0
    assert all(before[n]==after[n] for n in ('pid','created')) and before['exited']=='0' and int(after['exited'])>int(before['created'])
    peers.add((before['pid'],before['created']))
    assert terminal['streams_read_to_end'] and terminal['closed'] and not terminal['late'] and terminal['exit']==0
    assert read(terminal['stderr'])==b''
    content=read(terminal['stdout'])
    assert len(content)<=8192 and content.count(b'\n')==4
    records=[json.loads(line) for line in content.splitlines()]
    assert [r['kind'] for r in records]==['boot','ready','intact','closed_window']
    assert all(r['slot']==key and r['pid']==before['pid'] for r in records)
    boot,r0,r1,release=records
    assert boot['observation']['version'].startswith('3.12.') and boot['observation']['view']=='NOT_PREPARED'
    assert r0==ready[key] and r1==confirm[key] and release['observation']==dict(same_objects=True,original_main_calls=0,role_calls=0)
    assert r0['observation']==r1['observation']
    obs=r0['observation']
    assert obs['raw_id']!=obs['lines_id'] and obs['entries']==65
    assert obs['raw_payload']==len(code)+len(raw)==510841 and obs['sha256']==logical.hexdigest()
    assert (obs['utf8_before_normalization'],obs['normalized_bytes'],obs['lines'])==(utf8,byte_sum,line_count)
    graph=obs['graph']
    assert set(graph['by_type'])=={'str','tuple','bytes','dict'} and graph['count']==39443
    assert graph['raw_objects']+graph['incremental_line_objects']==sum(graph['by_type'].values())==graph['total']==4197170
    assert session['pre'][key]['end']<=min(session['build_signal'].values())
    assert held['at']<opening['time']<=session['pre'][key]['begin'] and boot['time_ns']<=session['pre'][key]['begin']
    assert r0['time_ns']<=session['opened']<=points[key]['begin']<=points[key]['end']<=min(session['check_signal'].values())
    assert r1['time_ns']>=points[key]['end'] and r1['time_ns']<=session['post'][key]['begin']<=session['post'][key]['end']<=session['checked']
    assert session['checked']<=release['time_ns']<terminal['at']<=session['last_identity']
    for snap in (session['pre'][key],points[key],session['post'][key]):
        assert snap['stamp']==before and 0<snap['working_set']<=snap['peak_ws'] and snap['private']>0
    raw_total+=obs['raw_payload']
    retained.append(graph['total'])
    times.append((r0['time_ns'],r1['time_ns']))
    outcomes[key]=dict(terminal=after,exit=terminal['exit'],ready=r0['time_ns'],intact=r1['time_ns'],raw=obs['raw_payload'],
        graph=graph,version=boot['observation']['version'],common=points[key])
assert max(t[0] for t in times)<min(t[1] for t in times)
assert max(int(o['terminal']['created']) for o in outcomes.values())<min(int(o['terminal']['exited']) for o in outcomes.values())
assert len(inventory)==22 and set(Path(r['path']) for r in inventory)==set(directory.iterdir())
for item in inventory:read(item)
totals={k:sum(u[k] for u in points.values()) for k in ('working_set','private')}
depth=sum(retained)
assert depth==16788680 and raw_total==2043364
assert totals==dict(working_set=108503040,private=84779008)
summary=dict(schema='g2-v1285-p14-simultaneous-source-window/1',state='FOUR_ORDINARY_HELPERS_SAME_SOURCE_VIEW_INTERVAL',
   anchor=ledger,receipt=outside,inputs=inputs,artifacts=inventory,processes=outcomes,bound_originals=len(claims),
   measurement_ns=dict(held=held['at'],all_ready=session['opened'],all_rechecked=session['checked'],
       observed_interval=session['checked']-session['opened'],minimum_live_intersection=min(t[1] for t in times)-max(t[0] for t in times),
       sample_span=max(s['end'] for s in points.values())-min(s['begin'] for s in points.values()),closed=session['released']),
   independent=dict(line_hash=logical.hexdigest(),pre_normalization_bytes=utf8,normalized_bytes=byte_sum,lines=line_count,entries=65),
   raw_body_bytes_per_copy=len(code)+len(raw),common_raw_bytes=raw_total,retained_graph_per_copy=retained[0],
   simultaneous_graph_bytes=depth,three_additional_graphs=depth-retained[0],component_samples=totals,
   limits=['Number of helper interpreters was four. None invoked a qualifying role, the original probe main, a Job or an approval.',
     'The graph is the union of the two retained dictionary roots, de-duplicated by object identity within each interpreter. It excludes the temporary wrapper tuple, source parser, stack, heap slack and other objects.',
     'WS and private bytes were read sequentially inside a common retained interval. They do not prove simultaneous peaks. Summing process working sets may count shared pages repeatedly.',
     'The source-content hash was independently reconstructed from the pinned original and the ZIP. Current controls are unsigned, scoped to local paths and not a launch manifest.'],
   formal_dispatch_allowed=False,formal_native_starts=0,formal_native_remaining=1,formal_R56='NOT_RUN',formal_28_54='NOT_RUN',
   approval=None,protected_writes=0,automatic_retries=0,ordinary_remaining=0,formal_actual_overrun='UNKNOWN')
target=HERE/'coexistence.actual.json'
body=encode(summary)
if target.exists():assert target.read_bytes()==body
else:create(target,body)
print(json.dumps([ref(target,body),ref(Path(__file__),Path(__file__).read_bytes()),summary['measurement_ns'],summary['independent']]))
