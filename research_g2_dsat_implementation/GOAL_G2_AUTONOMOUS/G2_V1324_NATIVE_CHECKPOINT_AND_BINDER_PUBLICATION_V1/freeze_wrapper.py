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

control_ref=checked(HERE/'source_controls.json','9cd5e66fa71feb041da2e1acad39d0068d32a3345640b5431068fb24f4c956ab')
control=doc(control_ref)
assert control['anchor']==ledger and control['scope']==scope and control['old_package']==bundle_ref
assert control['preceding_route']==route_ref and control['planned_code_bytes']==total
read(control['program'])
inputs=control['inputs']
publisher=control['publisher']
assert publisher['sha256']=='a2991302dd8241d297f05b499dad9a8ec42dabbade40ea7eeab5eafb358b48e6' and len(read(publisher))<32768
assert doc(inputs)['entries']==entries and doc(inputs)['component_acceptance']==support
preflight=checked(HERE/'ordinary_preflight.actual.json','cf7c2227a65eb90baeec69bad7fbff2c99508f388da7a37d51590c8df1fe846e')
verified=doc(preflight)
assert verified['state']=='PASS_ORDINARY_PREPUBLICATION_SOURCE_ONLY'
assert verified['bootstrap_io']==control['preparation_bootstrap']==dict(calls=30,requested=391262)
assert verified['role_starts']==verified['formal_native_starts']==verified['protected_writes']==0
assert verified['predecessor_originals']==control['predecessor_originals']=={k:x['identity'] for k,x in old_set.items()}
for row,item in zip(entries,verified['source_objects'],strict=True):
    assert item['role']==row['role'] and not item['directory']
    assert all(item[k]==row['frozen_source'][k] for k in ('identity','sha256','bytes'))
snap=verified['meter_snapshot_before_final_record']
assert snap['live_handles']==snap['process_starts']==0 and snap['calls']==344 and snap['tail_calls']==4
assert snap['peak_handles']==16 and snap['read_requests']==1634646
interop=checked(ROOT/'G2_V738_NATIVE_STARTUP_COMPONENT_PUBLICATION_V1'/'PublicationInterop.dll','baf0f085713010c1fc3879c7394e9eba232652139bcd1f48ed9d311ea46fb735')
assert interop['bytes']==4096

validate_absence()
template_directory=Path(wrapper_template['path']).parent
template=read(wrapper_template).decode()
body=template.replace(str(template_directory),str(HERE))
body=body.replace('V1103','V1324').replace('v1103','v1324')
body=once(body,'PASS_PUBLICATION_NATIVE_V1101_TERMINAL_BINDER_ONLY','PASS_PUBLICATION_NATIVE_V1317_CHECKPOINT_FOUR_SOURCES_ONLY')
body=once(body,'@($cc02Preflight.source_objects).Count -ne 1','@($cc02Preflight.source_objects).Count -ne 4')
body=once(body,'@($cc02Preflight.predecessor_originals.PSObject.Properties).Count -ne 7','@($cc02Preflight.predecessor_originals.PSObject.Properties).Count -ne 8')
body=once(body,'-or $value.publisher_identity.pid','-or $value.objects.Count -ne 4 -or $value.intents -ne 4 -or $value.returned_creates -ne 4 -or $value.formal_native_starts -ne 0 -or $value.role_starts -ne 0 -or $value.automatic_retries -ne 0 -or $value.publisher_identity.pid')
oldpf=previous_artifacts['ordinary_preflight.actual.json']
body=once(body,str(oldpf['bytes'])+" '"+oldpf['sha256']+"'",str(preflight['bytes'])+" '"+preflight['sha256']+"'")
body=once(body,'f.read('+str(publisher_template['bytes']+1)+')','f.read('+str(publisher['bytes']+1)+')')
body=once(body,'len(b)=='+str(publisher_template['bytes']),'len(b)=='+str(publisher['bytes']))
body=body.replace(publisher_template['sha256'],publisher['sha256']).replace(previous_artifacts['inputs.json']['sha256'],inputs['sha256'])
assert str(exit_ref) in body and body.count(publisher['sha256'])==3 and body.count(inputs['sha256'])==2 and body.count(preflight['sha256'])==1
assert body.count('V1324_PUBLICATION_TERMINAL_EVIDENCE_READY')==1 and 'V1101' not in body and '1103' not in body
assert str(interop['path']) in body and interop['sha256'] in body and '14520' in body and host['created'] in body
assert all(z in body for z in ('[IO.FileMode]::CreateNew','V1324_ADMIN_REQUIRED','V1324_HOST_BIRTH','V1324_CHILD_IMAGE_OR_JOB',
    'V1324_OUTER_TIMEOUT_RETAINED','V1324_CHILD_STDOUT_RECEIPT_MISMATCH','V1324_ORIGINAL_CLOSE_UNKNOWN','V1324_UNKNOWN_RETAINED_NO_RETRY'))
line,=[x for x in body.splitlines() if x.startswith('$cc02Loader=')]
bootstrap=line.split("='",1)[1][:-1].replace("''","'")
compile(bootstrap,'<frozen-wrapper>','exec')
assert '--publish' in bootstrap and str(publisher['bytes']) in bootstrap and publisher['sha256'] in bootstrap
assert len(body.encode())<32768
wrapper_file=HERE/'publish_from_existing_console.ps1'
wrapper_ref=ref(wrapper_file,body.encode())
text=read(previous_artifacts['SITE_COMMAND.md']).decode()
command,=[s for s in text.splitlines() if s.startswith('if ($PID')]
command=command.replace(str(template_directory),str(HERE)).replace('V1103','V1324')
command=command.replace(wrapper_template['sha256'],wrapper_ref['sha256']).replace(str(wrapper_template['bytes']),str(wrapper_ref['bytes']))
assert command.count(str(wrapper_ref['bytes']))==3 and command.count(wrapper_ref['sha256'])==1
assert command.count(str(wrapper_file))==1 and host['created'] in command and '14520' in command
assert 'V1103' not in command and 'V1101' not in command
guide="""# V1324 四件 Native 源码保护发布

仅限原管理员 Windows PowerShell 窗口 PID 14520，创建时间 134413599898703617。仅执行一次，保留相同窗口与回证。此步骤只复制四份固定源码和一份独立退出回证，正式运行继续保留。

```powershell
"""+command+"""
```

成功标记为 `V1324_PUBLICATION_TERMINAL_EVIDENCE_READY`。请保留输出。遇到错误、状态不明或窗口重建，请保留原样并停止，禁止重发。若已通过合并入口执行本项，直接复用该次回证。
"""

assert keep(wrapper_file.name,body.encode())==wrapper_ref
guide_ref=keep('SITE_COMMAND.md',guide.encode())
print(json.dumps([wrapper_ref,guide_ref]))
