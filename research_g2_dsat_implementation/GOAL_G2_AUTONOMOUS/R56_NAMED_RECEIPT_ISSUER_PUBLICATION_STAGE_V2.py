"""Prepare an exact single-copy publication plan; performs no protected write or launch."""
import ast,datetime,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
OLD=R/'R56_V20_CUSTODY109_GUARD_PROTECTED_PUBLICATION_V1'
SOURCE=R/'R56_NAMED_RECEIPT_ISSUER_CANDIDATE_V3'
D=R/'R56_NAMED_RECEIPT_ISSUER_PUBLICATION_V2'
TARGET=Path(r'D:\G2-CC02-FormalHostCode-V1\G2_R56_NAMED_RECEIPT_ISSUER_V3')
assert not D.exists() and not TARGET.exists()
locked=json.loads((R/'R56_V20_CUSTODY109_LIVE_LEDGER_V1.json').read_bytes())
for name in ('publish.py','launch_admin.py','plan.json'):
    path=OLD/name;pin=next(i for i in locked['items'] if i['path']==str(path));raw=path.read_bytes()
    assert len(raw)==pin['bytes'] and hashlib.sha256(raw).hexdigest()==pin['sha256']
build=json.loads((SOURCE/'build_actual.json').read_bytes());controls=json.loads((SOURCE/'controls_actual.json').read_bytes())
assert build['state']=='BUILT_NOT_EXECUTED' and controls['state']=='PASS_PURE_CONFORMANCE_AND_OWNERSHIP_CONTROLS'
assert controls['maximum_frame_bytes']==4086 and controls['Windows_dispatches']==controls['candidate_binary_runs']==0
binary=SOURCE/'guard_fixture.exe';raw=binary.read_bytes()
assert len(raw)==build['binary']['bytes']==249904 and hashlib.sha256(raw).hexdigest()==build['binary']['sha256']
oldplan=json.loads((OLD/'plan.json').read_bytes());plan=dict(oldplan)
plan.update(created_at=datetime.datetime.now().astimezone().isoformat(),target_root=str(TARGET),directories=[str(TARGET)],
            source_root=str(SOURCE),payload_bytes=len(raw),source_files=[{'source':str(binary),'target':str(TARGET/'guard_fixture.exe'),
               'relative':'guard_fixture.exe','bytes':len(raw),'sha256':build['binary']['sha256']}])
plan_raw=(json.dumps(plan,sort_keys=True,separators=(',',':'),ensure_ascii=True)+'\n').encode()
plan_sha=hashlib.sha256(plan_raw).hexdigest()
original=(OLD/'publish.py').read_text()
constants={n.targets[0].id:ast.literal_eval(n.value) for n in ast.parse(original).body if isinstance(n,ast.Assign)
           and isinstance(n.targets[0],ast.Name) and isinstance(n.value,ast.Constant)}
publisher=original.replace('G2_R56_NATIVE_GUARD_V20_CUSTODY109_V1',TARGET.name)
assert publisher.count('290541')==2
publisher=publisher.replace('290541',str(len(raw)))
publisher=publisher.replace('PLAN_BYTES = '+str(constants['PLAN_BYTES']),'PLAN_BYTES = '+str(len(plan_raw)))
publisher=publisher.replace(constants['PLAN_SHA'],plan_sha)
old_size=constants['PUBLISHER_BYTES'];size=old_size
for _ in range(10):
    candidate=publisher.replace('PUBLISHER_BYTES = '+str(old_size),'PUBLISHER_BYTES = '+str(size))
    actual=len(candidate.encode())
    if actual==size:break
    size=actual
else:raise RuntimeError('PUBLISHER_SIZE_FIXED_POINT')
publisher=candidate;publisher_sha=hashlib.sha256(publisher.encode()).hexdigest();ast.parse(publisher)
launcher=(OLD/'launch_admin.py').read_text()
old_publisher_sha=hashlib.sha256((OLD/'publish.py').read_bytes()).hexdigest()
launcher=launcher.replace('G2_R56_NATIVE_GUARD_V20_CUSTODY109_V1',TARGET.name)
launcher=launcher.replace(str(old_size+1),'__PUBLISHER_READ__').replace(str(old_size),'__PUBLISHER_SIZE__')
launcher=launcher.replace('__PUBLISHER_READ__',str(size+1)).replace('__PUBLISHER_SIZE__',str(size))
launcher=launcher.replace(old_publisher_sha,publisher_sha).replace(constants['PLAN_SHA'],plan_sha)
launcher=launcher.replace(str(constants['PLAN_BYTES']),str(len(plan_raw)))
ast.parse(launcher)
assert publisher_sha in launcher and plan_sha in launcher and str(size+1) in launcher
D.mkdir();items=[]
for name,data in {'plan.json':plan_raw,'publish.py':publisher.encode(),'launch_admin.py':launcher.encode()}.items():
    with (D/name).open('xb') as f:f.write(data)
    items.append({'path':str(D/name),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
record={'schema':'r56-named-receipt-issuer-publication-stage/1','state':'PREPARED_NOT_EXECUTED','items':items,
 'target':str(TARGET/'guard_fixture.exe'),'payload_bytes':len(raw),'payload_sha256':build['binary']['sha256'],
 'directory_count':1,'file_count':1,'creation_semantics':'existing pinned SDK CREATE_NEW; preserve partial or unknown; no retry',
 'publisher_source_reused':'V394 one-file publication; only exact scope, byte sizes and source SHA rebinding',
 'elevation_entry':'existing standard owner RunAs; no management-provider or Job-boundary change',
 'existing_ACL_changes':0,'protected_writes_actual':0,'candidate_binary_runs':0,'formal_native_starts':0,
 'issuer_actual_identity':None,'issuer_runtime_qualification':'PENDING','whole_R1_R8':'UNKNOWN'}
with (D/'stage_actual.json').open('x') as f:json.dump(record,f,indent=2);f.write('\n')
print(json.dumps({'state':record['state'],'target':record['target'],'bytes':len(raw),'plan_sha256':plan_sha,
 'publisher_sha256':publisher_sha,'protected_writes_actual':0}))
