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
ledger=checked(ROOT/"G2_V1272_PARTIAL_LEDGER_V1.json","0c47353fe47b07429cee3fa4c8a874150227b1b4ed9e3709363f82839b875671")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1272'
assert prior['acceptance']['sha256']=='28ebbbf1f9f834fdc52d99c5386a58025e389ea112d38be67ccad2f2ea9f52ef'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError('assertions required')
r=a['r47_V1265_to_V1268_output_preflight_and_custody']
s=a['r47_V1269_V1270_input_window_and_pending_controls']
stage=doc(r['candidate'])
prior_check=doc(r['audit'])
assert prior_check['inspected_files']==50 and prior_check['totals']['both_exact']['accepted']==933888
for info in prior_check['verified_files']:read(info)
pair=stage['pairs']
supervisor=pair['supervisor']['local'];driver=pair['driver']['local']
assert not stage['protected_publication'] and stage['formal_native_starts']==stage['formal_R47_starts']==0
assert driver['sha256'] in read(supervisor).decode()
for k,v in pair.items():read(v['local']);read(v['predecessor'])
packet,catalogue,policy=[doc(row) for row in s['drafts']]
assert all(t['approved']==t['execution_authorized']==False for t in [packet,catalogue,policy])
assert packet['approval_response_path'] is None and policy['approval_record'] is None and policy['resource_bound_certificate'] is None
assert all(v is None for v in packet['limits'].values()) and all(r['approved_maximum'] is None for r in policy['resources'])
assert policy['driver_path']==pair['driver']['proposed_path'] and policy['supervisor_sha256']==supervisor['sha256']
assert packet['input_pins'][policy['driver_path']]==driver['sha256']
assert policy['driver_execution_lock']==s['drafts'][0] and policy['runtime_origin_lock']==s['drafts'][1]
assert len(catalogue['files'])==154 and all(v['identity'] is None and v['links'] is None for v in catalogue['files'][-2:])
assert [(v['path'],v['sha256']) for v in catalogue['files'][-2:]]==[(pair[k]['proposed_path'],pair[k]['local']['sha256']) for k in ('driver','supervisor')]
prior_release=a['r47_V998_R997_failure_frame_next_publication']
old=doc(prior_release['readback'])
package=doc(prior_release['protected_publication'])
assert old['state']=='PASS_INDEPENDENT_READBACK_R47_R997_SUPERVISOR_ONLY' and old['independent_exit']['native_exit']==0
assert old['objects'][0]['sha256']==pair['supervisor']['predecessor']['sha256']
assert package['host']==a['native_V1150_current_console_draft_and_ordinary_source_window']['current_console_reference']
for k in ('publisher','wrapper','inputs'):read(package[k])
refusal=checked(ROOT/'G2_V1273_R47_PAIR_REAL_RESOURCE_REFUSAL_V1'/'draft_refusal.json','0a69de61725a95e10769a14dd847dc996979957d8b2c4b083637b5dc4abc1d5a')
gate=doc(refusal)
assert gate['anchor']==ledger and gate['source']==supervisor and gate['driver']==driver
assert gate['refusal']=='RESOURCE_LIMIT_NOT_APPROVED' and gate['physical_supervisor_original_bound']==gate['physical_driver_original_bound']==False
assert gate['formal_R47_starts']==gate['formal_native_starts']==gate['protected_writes']==0
assert gate['draft']==s['drafts'][2] and gate['preopen_control']==r['audit']

code=Path(r'D:\G2-CC02-FormalHostCode-V1')
leaves={('R47Driver' if name=='driver' else 'R47Supervisor'):Path(pair[name]['proposed_path']).relative_to(code).as_posix()
         for name in ('driver','supervisor')}
entries=[dict(role=role,frozen_source=row,protected_target=str(code/leaf),desired_disposition='CREATE_NEW_ONLY')
    for (role,leaf),row in zip(leaves.items(),(driver,supervisor),strict=True)]
assert all(Path(x['protected_target']).parent==code/'G2_R47_PY312_SOURCE_ONLY_V1'/'r47_code' for x in entries)
exit_path=code/'g2_r47_publication_v1274.exit.json'
frozen_inputs=checked(HERE/'inputs.json','6788cfa3297b55783507b345e407f0c78bf9802992620f8341ce4ebdfc85efa9')
publisher=checked(HERE/'publish_frozen.py','fe526f07cd5ff978eb15c7fc16da849d11f117a5397fcc378f23508a5880f13c')
preflight=checked(HERE/'ordinary_preflight.actual.json','488485d57886b8e7a39c291b52d125affe8b3448f994879fa492c994b3f4f01d')
frozen=doc(frozen_inputs)
assert frozen['entries']==entries and frozen['body_bytes']==178230 and frozen['create_new_per_leaf']==1
facts=doc(preflight)
assert facts['state']=='PASS_ORDINARY_PREPUBLICATION_SOURCE_ONLY' and facts['formal_native_starts']==facts['protected_writes']==facts['role_starts']==0
assert facts['meter_snapshot_before_final_record']['live_handles']==0
assert len(facts['source_objects'])==2 and len({i['identity'] for i in facts['source_objects']})==2
last_inputs=doc(s['originals'])['records'][-2:]
for record,item,held in zip(facts['source_objects'],entries,last_inputs,strict=True):
    assert record['role']==item['role'] and record['identity']==held['identity']
    assert all(record[k]==item['frozen_source'][k]==held[k] for k in ('bytes','sha256'))
wrapper=checked(HERE/'publish_from_existing_console.ps1','24413434e80b4a7720fda552f3f66d38db95849c63a5e172f2a8c645ef99c0ee')
assert wrapper['bytes']==16534 and read(wrapper).startswith(b'\xef\xbb\xbf')

def save(name,data):
    p=HERE/name
    if p.exists():assert p.read_bytes()==data
    else:create(p,data)
    return ref(p,data)
parses=[{"state":"V1274_PARSED_ONLY","edition":"Core","version":"7.6.9","bound_pid":14520,"bound_created":"134413599898703617","wrapper_sha256":"24413434e80b4a7720fda552f3f66d38db95849c63a5e172f2a8c645ef99c0ee","wrapper_bytes":16534,"errors":0,"execution_policy":"RemoteSigned","role_starts":0,"publication_starts":0},{"state":"V1274_PARSED_ONLY","edition":"Desktop","version":"5.1.26100.10248","bound_pid":14520,"bound_created":"134413599898703617","wrapper_sha256":"24413434e80b4a7720fda552f3f66d38db95849c63a5e172f2a8c645ef99c0ee","wrapper_bytes":16534,"errors":0,"execution_policy":"RemoteSigned","role_starts":0,"publication_starts":0}]
for test in parses:
    assert test['state']=='V1274_PARSED_ONLY' and test['errors']==test['publication_starts']==test['role_starts']==0
    assert test['wrapper_sha256']==wrapper['sha256'] and test['wrapper_bytes']==wrapper['bytes']
    assert test['bound_pid']==package['host']['pid'] and test['bound_created']==package['host']['created']
assert {item['edition'] for item in parses}=={'Desktop','Core'}
text=read(wrapper).decode('utf-8-sig')
assert all(t in text for t in ('-ne 14520','134413599898703617',str(HERE),str(exit_path),publisher['sha256'],
    str(publisher['bytes']+1),frozen_inputs['sha256'],preflight['sha256'],refusal['sha256'],
    '$value.objects.Count -ne 2','$value.intents -ne 2','$value.returned_creates -ne 2','V1274_PUBLICATION_TERMINAL_EVIDENCE_READY'))
assert text.count('$p.Start()')==1 and 'PASS_PUBLICATION_R47_R1266_PAIR_ONLY' in text
assert not exit_path.exists() and not any(Path(e['protected_target']).exists() for e in entries)
assert not any((HERE/p).exists() for p in ('publisher.outer.intent.json','publication.journal.jsonl','publication.actual.json','independent_readback.actual.json'))
desktop=save('framework_parser.actual.json',encode(parses))
cmd="$f='D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_V1274_R47_R1266_PROTECTED_PAIR_PUBLICATION_V1\\publish_from_existing_console.ps1'; $h='24413434e80b4a7720fda552f3f66d38db95849c63a5e172f2a8c645ef99c0ee'; $s=[IO.File]::OpenRead($f); try { if($s.Length -ne 16534 -or (Get-FileHash -InputStream $s -Algorithm SHA256).Hash -ine $h){throw 'V1274_SOURCE_CHANGED'}; & $f -ExpectedWrapperSha256 $h } finally { $s.Dispose() }"
assert wrapper['sha256'] in cmd and wrapper['path'] in cmd
op=save('SITE_COMMAND.md',('''# V1274 一次保护发布

限原管理员 Windows PowerShell 窗口 PID 14520，创建时刻 134413599898703617。仅创建配对源码和独立退出回证，不启动任何正式回归。保留原文件和失败现场，出现任何错误均停止。

```powershell
'''+cmd+'''
```

一次成功标记为 V1274_PUBLICATION_TERMINAL_EVIDENCE_READY。发布后须由普通入口独立回读。首次失败或状态不明时不得重发。
''').encode())
plan=dict(schema='g2-v1274-r47-publication-of-two-candidate-sources/1',anchor=ledger,state='AWAITING_BOUND_ADMIN_CONSOLE',
 host=package['host'],predecessor=prior_release['readback'],previous_package=prior_release['protected_publication'],support=refusal,
 preparation=frozen['scope'],inputs=frozen_inputs,publisher=publisher,wrapper=wrapper,ordinary_preflight=preflight,
 framework_parser=desktop,site_command=op,protected_targets=[e['protected_target'] for e in entries],protected_exit=str(exit_path),
 maximum_publication_attempts=1,maximum_code_creations=2,maximum_independent_exit_creations=1,
 ordinary_preflight_attempts_remaining=0,automatic_retries=0,publication_starts=0,publication_attempts_remaining=1,
 independent_readback_remaining=1,formal_native_starts=0,formal_native_remaining=1,formal_R47_starts=0,formal_dispatch_allowed=False,
 expected_site_success_marker='V1274_PUBLICATION_TERMINAL_EVIDENCE_READY')
saved=save('package.frozen.json',encode(plan))
print(json.dumps([saved,op,desktop]))
