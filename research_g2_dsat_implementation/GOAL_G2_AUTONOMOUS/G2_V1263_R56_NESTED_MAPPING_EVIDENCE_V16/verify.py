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
ledger=checked(ROOT/"G2_V1256_PARTIAL_LEDGER_V1.json","1f51b79886d6758b9367716d48374fa0ab361346ad5803139b94b32df7130832")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1256'
assert prior['acceptance']['sha256']=='8a4f2d54cc91e874c1d7dce3d073e3e05ed715ca86a5c02682d4c1ffd346eed7'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError('assertions required')
staged=a['r56_V1221_to_V1223_image_profile_and_staged_set']['prepared_only']
bundle=doc(staged)
assert staged['sha256']=='7da02379d1e41eab7e2fbb614ebe94075f4ae7d501b63385d5dbde6b6dcb18d6'
assert not bundle['formal_loader_enabled'] and not bundle['protected_publication_done']
catalogue=doc(bundle['V942'])
lock=a['r56_V1229_to_V1232_grouped_comparison']['groups']
manifest=doc(lock)
assert lock['sha256']=='de5d96e673de42f3b984bea5abaf978f295c92d430814d0151da08005c28dda3' and manifest['staged']==staged
records=manifest['sources']
inputs={Path(r['path']):r for r in records}
assert len(inputs)==len({r['identity'] for r in records})==110
files={Path(x['path']).name:x for x in bundle['files']}
assert len(files)==22
for key,row in files.items():
    assert all(inputs[Path(row['path'])][k]==row[k] for k in ('bytes','sha256'))
abi=Path(files['g2_platform_abi.cp312-win_amd64.pyd']['path'])
shared={abi if 'g2_platform_abi.' in name else Path(name) for name in catalogue['proposed_shared_image_rows']}
extra=Path(catalogue['exact_apphelp_source']['path'])
assert len(shared)==17 and extra not in shared and inputs[extra]['links']==2 and extra.name.lower()=='apphelp.dll'
def select(paths):return [{k:inputs[path][k] for k in ('path','bytes','identity','sha256')} for path in sorted(paths)]
sets={'fixed_17':select(shared),'fixed_18':select(shared|{extra})}
t01=select({Path(o['path']) for o in catalogue['current_T01_originals']})
assert len(t01)==6 and all(inputs[Path(r['path'])]['links']==1 for r in t01)
python=Path(r'D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V2\python.exe')
assert inputs[python]['sha256']=='50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869'
project=ROOT.parent.parent/'auth-lifecycle'
assert project==Path(r'D:\毕业设计\auth-lifecycle') and project.is_dir()
owner=checked(ROOT/'G2_V1257_R56_STAGED_NESTED_PREFIX_AND_T01_V1'/'actual'/'outside.actual.json',
 'aa296b3e9e979e045e2b4e229865469c259d453f57c30c93adcef18139c8665d')
scope=doc(owner)
intent=doc(scope['intent']);cfg=doc(scope['ready'])
assert scope['state']=='NESTED_PREFIX_OBSERVATIONS_RECORDED' and intent['anchor']==ledger
assert scope['remaining']==scope['automatic_retries']==scope['formal_R56_starts']==scope['formal_native_starts']==scope['driver_invocations']==0
assert not scope['formal_dispatch_allowed'] and scope['formal_native_remaining']==1
assert intent['inputs']==lock and intent['build']==staged and intent['quota_per_prefix']==1
for k in ('owner','helper','scope','script'):read(intent[k])
assert cfg['intent']==scope['intent'] and cfg['loader']==files['direct_loader.py'] and cfg['script']==intent['script']
assert cfg['cwd']==str(project) and cfg['abi']==str(abi) and cfg['python']==str(python)
assert cfg['fixed_17']==sets['fixed_17'] and cfg['fixed_18']==sets['fixed_18'] and cfg['t01']==t01
assert cfg['formal_role_starts']==0 and cfg['mode']=='ordinary_component_only'
prior_proof=checked(ROOT/'G2_V1258_R56_NESTED_PREFIX_INDEPENDENT_WINDOW_V1'/'nested.actual.json','a4e5eacbb68af23860add3bf4b2729504cfb6535fa6d16dd14a3905966f2012c')
observed=doc(prior_proof)
assert observed['anchor']==ledger and observed['owner']==owner and observed['ordinary_remaining']==0
for item in observed['inventory']:read(item)
assert not observed['terminal_backing_confirmed_in_these_parents']
assert observed['initial_identity_matches']==68
kernel=Path(r'C:\Windows\System32\kernel.appcore.dll')
assert kernel==Path(observed['extra_terminal_only_name']) and kernel not in inputs
literal=Path(r'C:\Windows\SYSTEM32\kernel.appcore.dll')
assert literal==kernel
assert all([str(literal)]==observed['terminals'][key]['later_names'] for key in ('ROOT','H','L'))
source58=checked(ROOT/'G2_V1259_R56_LATE_PARENT_IMAGE_INPUT_V1'/'ordinary_input.json','1c74f3afafe1ccb0c8c9220ed2ce87761e45c81627f44c343b180c2febde78d6')
frozen=doc(source58)
assert frozen['anchor']==ledger and frozen['prior']==prior_proof and frozen['source_lock']==lock
assert not frozen['formal_binding'] and frozen['before']==sets['fixed_17']
assert frozen['second_name']==str(literal) and frozen['second_identity']==frozen['late']['identity']
assert frozen['late']['links']==2 and Path(frozen['late']['path'])==kernel
for k in ('scope','reader','control','previous_verifier'):read(frozen[k])
obs60=checked(ROOT/'G2_V1260_R56_PARENT_IMAGE_BOUNDARY_V1'/'actual'/'outside.actual.json','498d92ab5d9ba6efe4795393c566f4604b3f1375d1031c134362fb35ce77be32')
old60=doc(obs60)
assert old60['remaining']==0 and old60['state']=='PARENT_CREATION_BOUNDARIES_RECORDED'
assert doc(old60['intent'])['addendum']==source58 and doc(old60['intent'])['anchor']==ledger
terminal60=doc(old60['H'])
h60=doc(doc(terminal60['stdout'])['result'])
assert [len(x['paths']) for x in h60['samples']]==[17,17,17,17,18] and h60['expanded_at_end']['state']=='CONFIRMED_LOCAL_BACKING'
obs61=checked(ROOT/'G2_V1261_R56_SYNCHRONOUS_DRAIN_AND_THREAD_BOUNDARY_V1'/'actual'/'outside.actual.json','f1ed6adcb7087366233b0b39f4e02a90b11127ccd327461bd339876eba5bb3e5')
assert doc(obs61)['state']=='SYNCHRONOUS_AND_THREAD_BOUNDARIES_RECORDED' and doc(doc(obs61)['intent'])['compare_to']==obs60
boundary=checked(ROOT/'G2_V1262_R56_PARENT_MAPPING_AND_T01_COST_AUDIT_V1'/'boundary.actual.json','1ca2c261fa94c108ab0deea28291a1a4314acee48822eae4db17e1f1c29e632a')
comparison=doc(boundary)
assert comparison['anchor']==ledger and comparison['prior']==prior_proof and comparison['extra_input']==source58
assert comparison['ordinary_remaining']==comparison['approved_image_changes']==0

import re
refs={'V1257':owner,'V1258':prior_proof,'V1259':source58,'V1260':obs60,'V1261':obs61,'V1262':boundary}
tests={'V1258':checked(Path(prior_proof['path']).with_name('verify_full_receipt.py'),'8003315c948bf45b5d2626ffd38927d9c5c197e4a10b02657e8010ae8d65046f'),
       'V1259':frozen['control'],'V1262':checked(Path(boundary['path']).with_name('verify.py'),'8d252c4f9e620ef6c1dbd1b34587757ea4d8c64d6e7080387aa6d2df45aae86d')}
read(observed['initial_verifier'])
assert observed['initial_verifier_exit']==frozen['preliminary_exit']==1
for tag in ('V1257','V1260','V1261'):
    outside=doc(refs[tag])
    assert outside['remaining']==outside['formal_R56_starts']==outside['formal_native_starts']==0
    launch=doc(outside['intent'])
    tests[tag]=launch['owner']
    for key in ('scope','script','owner'):read(launch[key])
for x in tests.values():read(x)
for x in comparison['comparisons'].values():
    for row in x['inventory']:read(row)
assert observed['all_closed']==116 and observed['T01_read_requests']==87391 and observed['T01_extension_metadata']==43204
assert observed['extra_refusals']==4 and observed['initial_identity_matches']==68
assert comparison['component_calls_conditional']['if_full_terminal_serial_check_in_same_meter']==526
assert comparison['component_calls_conditional']['if_full_terminal_serial_reservation_in_same_meter']==527
assert comparison['additional_bytes_if_checking_all_at_end']['total_extra_sites']==309577
assert comparison['conditional_gaps_if_added']['replace_all_selected_reads']==[180600,180612]
assert comparison['conditional_gaps_if_added']['keep_H_L_initial_SDK']==[554898,554910]
assert [x['first_seen'] for x in comparison['comparisons'].values()]==['after_termination','single_thread_active']
paper=checked(HERE/'G2_R56_NESTED_MAPPING_EVIDENCE_V16.md','5308c572783976ee7ce50c459aeceed6722b08e735ec657b300fba07275d87f5')
body=read(paper).decode()
links=[(HERE/x).resolve() for x in re.findall(r'\]\(([^)]+)\)',body)]
previous=a['thesis_V1255_shared_clock_and_output']['paper']
read(previous)
expected=[owner,prior_proof,observed['terminals']['W']['local'],source58,boundary,previous,
          *[doc(doc(doc(r)['H'])['stdout'])['result'] for r in (obs60,obs61)]]
assert len(links)==len(set(links))==8 and set(links)=={Path(x['path']) for x in expected}
for x in expected:read(x)
report=dict(schema='g2-v1263-r56-local-role-prefixes/1',anchor=ledger,paper=paper,verifier=ref(Path(__file__),Path(__file__).read_bytes()),
 refs=refs,checkers=tests,previous=previous,links=len(links),formal_native_starts=0,formal_native_remaining=1,
 formal_dispatch_allowed=False,goal_complete=False)
path=HERE/'evidence_index.json'
data=encode(report)
if path.exists():assert path.read_bytes()==data
else:create(path,data)
print(json.dumps([ref(path,data),report['verifier'],len(links)]))
