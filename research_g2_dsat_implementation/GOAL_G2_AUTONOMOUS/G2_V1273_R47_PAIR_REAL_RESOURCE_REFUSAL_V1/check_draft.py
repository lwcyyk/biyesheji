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

import sys,types
python=doc(s['provisional'])
assert not python['formal_dispatch_allowed'] and python['files']==s['drafts']
assert Path(sys.executable)==Path(policy['python_path']) and sys.version_info[:2]==(3,12) and sys.flags.no_site and sys.flags.isolated
assert digest(Path(sys.executable).read_bytes())==policy['python_sha256']
assert policy['time']['hard_seconds']==120 and len(policy['test_ids'])==28 and policy['test_ids']==packet['test_IDs']
assert 'R997' not in Path(supervisor['path']).name
sup=types.ModuleType('_R1266_read_only_validation')
sup.__file__=supervisor['path']
exec(compile(read(supervisor),sup.__file__,'exec',dont_inherit=True),sup.__dict__)
assert Path(sup.DRIVER)==Path(pair['driver']['proposed_path']) and sup.DRIVER_SHA==driver['sha256']
assert Path(sup.SUPERVISOR)==Path(pair['supervisor']['proposed_path'])
assert not Path(policy['output_root']).exists() and not Path(packet['output_root']).exists()
validate=sup.PolicyValidator()
try:validate.validate(s['drafts'][2]['path'])
except sup.AdmissionError as exc:reason=str(exc)
else:raise AssertionError('UNSIGNED_POLICY_ACCEPTED')
assert reason=='RESOURCE_LIMIT_NOT_APPROVED'
assert len(validate.source_reads)==1 and validate.source_reads[0]['close_status']=='RETURNED_SUCCESS'
assert validate.source_reads[0]['sha256']==s['drafts'][2]['sha256']
assert not Path(policy['output_root']).exists() and not Path(packet['output_root']).exists()
result=dict(schema='g2-v1273-positive-budget-required/1',anchor=ledger,state='UNSIGNED_R1266_STOPPED_AT_EXISTING_RESOURCE_GATE',
 source=supervisor,driver=driver,staged_pair=r['candidate'],draft=s['drafts'][2],provisional=s['provisional'],
 preopen_control=r['audit'],predecessor=prior_release['readback'],validator_image=policy['python_path'],
 original_predicate='PolicyValidator.validate',refusal=reason,source_reads=validate.source_reads,counts=validate.io.totals,
 physical_supervisor_original_bound=False,physical_driver_original_bound=False,
 formal_R47_starts=0,formal_native_starts=0,formal_native_remaining=1,role_starts=0,protected_writes=0,
 formal_dispatch_allowed=False,policy_approvals=0,automatic_retries=0,
 scope='Only the original candidate read-only policy validator ran against the unsigned draft. No supervisor main or driver entry and no appointment or launch.')
target=HERE/'draft_refusal.json'
data=encode(result)
if target.exists():assert target.read_bytes()==data
else:create(target,data)
print(json.dumps([ref(target,data),ref(Path(__file__),Path(__file__).read_bytes()),reason,validate.read_bytes]))
