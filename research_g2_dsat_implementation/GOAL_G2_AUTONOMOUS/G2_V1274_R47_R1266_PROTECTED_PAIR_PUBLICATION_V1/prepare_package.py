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

import ast
assert not any(Path(x['protected_target']).exists() for x in entries) and not exit_path.exists()
assert not any((HERE/name).exists() for name in ('publication.journal.jsonl','publication.actual.json','publisher.outer.intent.json','ordinary_preflight.actual.json','independent_readback.actual.json'))
def save(name,data):
    dest=HERE/name
    if dest.exists():assert dest.read_bytes()==data
    else:create(dest,data)
    return ref(dest,data)
preparation=ref(HERE/'PREPARATION_SCOPE.md',(HERE/'PREPARATION_SCOPE.md').read_bytes())
plan=dict(schema='g2-v1274-r47-r1266-pair-publication/1',entries=entries,body_bytes=sum(x['frozen_source']['bytes'] for x in entries),
     formal_native_starts=0,formal_R47_starts=0,automatic_retries=0,create_new_per_leaf=1,scope=preparation,
     decision_absent=refusal,predecessor=prior_release['readback'],evidence=r['audit'],staging=r['candidate'],
     current_inputs=s['originals'],draft=s['provisional'])
assert plan['body_bytes']==178230
inputs=save('inputs.json',encode(plan))
code0=read(package['publisher']).decode()
assert package['publisher']['sha256']=='0255a27d46aa85d430bc1cc25fa7a710a8d10731cf4a1f5a1c6dc9aaa200e635'
pub=code0.replace('V998_','V1274_').replace('v998-','v1274-').replace('g2_r47_publication_v998.exit.json',exit_path.name)
pub=pub.replace('R47_R997_SUPERVISOR_ONLY','R47_R1266_PAIR_ONLY').replace('r47-detached-supervisor-publication','r47-r1266-pair-publication')
pub=pub.replace('r47-detached-supervisor-independent-readback','r47-r1266-pair-independent-readback')
pub=pub.replace('Publish the frozen R812 sources and selected historical input copies for exact independent readback.',
    'Publish only the fixed R1266 Driver and supervisor as new files for independent readback.')
old_leaf,=[l for l in pub.splitlines() if l.startswith('LEAVES=')]
pub=pub.replace(old_leaf,'LEAVES='+repr(leaves))
pub=pub.replace(package['inputs']['sha256'],inputs['sha256']).replace('INPUT_SIZE=743','INPUT_SIZE='+str(inputs['bytes']))
where=pub.index('\n\ndef emit(api,value):')
tail="""
    selected=json.loads(owned_read(api,HERE/'inputs.json',INPUT_SIZE))
    need(sha256(owned_read(api,HERE/'inputs.json',INPUT_SIZE)).hexdigest()==INPUT_SHA,'V1274_FROZEN_SCOPE')
    release=from_reference(selected['predecessor'])
    stop=from_reference(selected['decision_absent'])
    check=from_reference(selected['evidence'])
    source_pair=from_reference(selected['staging'])
    draft=from_reference(selected['draft'])
    current_inputs=from_reference(selected['current_inputs'])
    need(release['state']=='PASS_INDEPENDENT_READBACK_R47_R997_SUPERVISOR_ONLY'
         and release['independent_exit']['native_exit']==0 and release['independent_exit']['original_close_returned']
         and release['independent_exit']['stdout_eof'] and release['independent_exit']['stderr_eof']
         and release['objects'][0]['sha256']==source_pair['pairs']['supervisor']['predecessor']['sha256'],'V1274_ORIGINAL_RELEASE')
    need(stop['state']=='UNSIGNED_R1266_STOPPED_AT_EXISTING_RESOURCE_GATE' and stop['refusal']=='RESOURCE_LIMIT_NOT_APPROVED'
         and stop['physical_driver_original_bound'] is False and stop['physical_supervisor_original_bound'] is False
         and stop['formal_R47_starts']==stop['formal_native_starts']==stop['protected_writes']==0
         and source_pair['protected_publication'] is False and check['inspected_files']==50
         and check['totals']['both_exact']['close_returns']==16 and check['totals']['both_exact']['accepted']==933888
         and check['grid']['all_returned']==4 and all(v['now_unclosed']==0 for v in check['old_and_new'].values())
         and current_inputs['state']=='CURRENT_ORIGINALS_AND_WORKSPACE_PAIR_HELD' and len(current_inputs['records'])==160
         and draft['state']=='DRAFT_LINKS_AND_SIZING_ONLY' and draft['formal_dispatch_allowed'] is False,'V1274_PAIR_CONTROLS')
    for name,row in zip(('driver','supervisor'),selected['entries'],strict=True):
        pair=source_pair['pairs'][name]
        need(pair['local']==row['frozen_source'] and pair['proposed_path']==row['protected_target'] and
             pair['future_identity'] is None and stop['source' if name=='supervisor' else 'driver']==pair['local'],'V1274_PAIR_SOURCE')
"""
tail=tail.replace("    selected=json.loads(owned_read(api,HERE/'inputs.json',INPUT_SIZE))\n    need(sha256(owned_read(api,HERE/'inputs.json',INPUT_SIZE)).hexdigest()==INPUT_SHA,'V1274_FROZEN_SCOPE')",
    "    fixed=owned_read(api,HERE/'inputs.json',INPUT_SIZE)\n    need(len(fixed)==INPUT_SIZE and sha256(fixed).hexdigest()==INPUT_SHA,'V1274_FROZEN_SCOPE')\n    selected=json.loads(fixed)")
pub=pub[:where]+tail+pub[where:]
assert pub.count("PASS_PUBLICATION_R47_R1266_PAIR_ONLY")==3 and len(pub.encode())<=32768
assert pub.count("selected=json.loads(fixed)")==1 and pub.count('V1274_PAIR_CONTROLS')==1
compile(pub,'<fixed-publisher>','exec')
def fns(code):
    tree=ast.parse(code.replace('V998_','V1274_').replace('v998-','v1274-').replace('R47_R997_SUPERVISOR_ONLY','R47_R1266_PAIR_ONLY').replace('r47-detached-supervisor-publication','r47-r1266-pair-publication').replace('r47-detached-supervisor-independent-readback','r47-r1266-pair-independent-readback'))
    return {x.name:ast.dump(x) for x in tree.body if isinstance(x,ast.FunctionDef)}
assert [n for n,v in fns(code0).items() if fns(pub)[n]!=v]==['require_predecessor_bound']
saved=save('publish_frozen.py',pub.encode())
print(json.dumps([inputs,saved,preparation]))
