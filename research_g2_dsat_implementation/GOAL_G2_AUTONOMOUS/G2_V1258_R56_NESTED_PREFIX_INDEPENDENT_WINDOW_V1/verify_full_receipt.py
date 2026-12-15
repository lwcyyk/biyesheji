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

import ast,types
from contextlib import ExitStack
closed=scope['original_close_returns']
assert len(cfg['records'])==scope['all_held_at_last_recheck']==closed==116
assert len({r['identity'] for r in cfg['records']})==len({Path(r['path']) for r in cfg['records']})==116
for row,expected in zip(cfg['records'],[*records,intent['script'],intent['owner'],intent['scope'],intent['helper'],staged,lock],strict=True):
    assert all(row[k]==expected[k] for k in ('path','identity','links','bytes','sha256') if k in expected)
    assert row['body_and_EOF_requested']==row['bytes']+1 and row['reads']==(row['bytes']+65535)//65536+1
assert intent['begin']<cfg['held_at']<=scope['terminal_recheck_at']<=scope['after_close']<cfg['end']==intent['end']
assert cfg['end']-intent['begin']==35_000_000_000
tree=ast.parse(read(files['direct_loader.py']))
gate,=[node.value for node in tree.body if isinstance(node,ast.Assign) and getattr(node.targets[0],'id',None)=='_QUALIFIED_LOADER_READY']
assert ast.literal_eval(gate) is False
spec,=[ast.literal_eval(node.value) for node in tree.body if isinstance(node,ast.Assign) and getattr(node.targets[0],'id',None)=='_SPECS']
assert len(spec)==21
for k,(leaf,size,sha) in spec.items():
    assert files[leaf]['bytes']==size and files[leaf]['sha256']==sha
directory=Path(owner['path']).parent
refs=[owner,scope['intent'],scope['ready']]
outer_pid=intent['fixture_pid']
parent_start=cfg['held_at'];parent_end=scope['terminal_recheck_at']
terminal=scope['root']
terminals={};seen=set()
last_birth=None
ker=Path(r'C:\Windows\System32\kernel.appcore.dll')
assert ker not in inputs
t01_ext={Path(x['path']) for x in t01 if x['path'].endswith('.pyd')}
assert len(t01_ext)==2
for key in ('ROOT','H','L','W'):
    report=doc(terminal)
    assert Path(terminal['path'])==directory/(key+'.terminal.json')
    start=doc(report['birth'])
    begin=start['stamp'];last=report['terminal']
    assert start['owner']==outer_pid and start['ready']==scope['ready'] and not report['late']
    assert report['exit']==0 and report['original_closed'] and report['stdout_read_to_end'] and report['stderr_read_to_end']
    assert read(report['stderr'])==b''
    stdout=doc(report['stdout'])
    row=doc(stdout['result'])
    local=doc(row['issued'])
    refs.extend((terminal,report['birth'],report['stdout'],report['stderr'],stdout['result'],row['issued']))
    assert local['ready']==scope['ready'] and local['role']==row['role']==stdout['role']==key
    assert local['host']==row['pid']==stdout['pid']==begin['pid']==last['pid'] and row['parent']==local['parent']==outer_pid
    assert begin['created']==last['created'] and int(begin['exited'])==0
    assert int(last['created'])<int(last['exited']) and row['pid'] not in seen
    if last_birth:
        assert int(last_birth['created'])<=int(last['created'])<int(last['exited'])<=int(last_birth['exited'])
    last_birth=last
    seen.add(row['pid'])
    assert parent_start<=start['observed']<report['observed']<=parent_end
    assert parent_start<=local['start']<=row['initial_time']<row['last_time']<=report['observed']
    assert row['state']==stdout['state']=='RECORDED_PREFIX_ONLY'
    assert row['formal_R56_starts']==row['formal_roles']==row['driver_calls']==row['automatic_retries']==0
    assert not row['already_loaded_T01'] and Path(row['target']).name==spec[bundle['role_source_keys'][key]][0]
    assert row['loader_charge']['io']==row['loader_charge']['win32']==95
    assert row['loader_charge']['read_bytes']+cfg['loader']['bytes']+1==bundle['candidate_loader_requests'][key]
    paths0=set(map(Path,row['initial']));paths1=set(map(Path,row['last']))
    assert len(row['initial'])==len(paths0)==17 and paths0==shared
    expected_late=t01_ext if key=='W' else {ker}
    assert len(row['last'])==len(paths1) and paths1==paths0|expected_late
    p17=row['fixed_17'];p18=row['fixed_18']
    assert p17['state']=='CONFIRMED_LOCAL_BACKING' and p17['counters']==dict(acquisitions=17,releases=17,live=0)
    x=p17['proof']
    assert x['explicit_full_body_read_requests']==0 and x['all_leases_closed'] and x['local_mapped_source_handle_peak']==2
    assert x['named_native_calls']==206 and x['named_native_metadata_requests']==41500
    assert len(x['matched'])==17 and {Path(r['path']) for r in x['matched']}==shared
    for match in x['matched']:
        assert match['status']==0 and match['lease_closed'] and inputs[Path(match['path'])]['identity']==match['identity']
    assert p18==dict(state='REFUSED',issue='R56_SERIAL_LIVE_SET_INCOMPLETE',counters=dict(acquisitions=0,releases=0,live=0))
    terminals[key]=dict(original=last,exit=report['exit'],receipt=terminal,local=stdout['result'],loader=row['loader_charge'],
         prefix_plus_loader=bundle['candidate_loader_requests'][key],initial_count=len(paths0),last_count=len(paths1),
         later_names=sorted(str(p) for p in paths1-paths0),initial_matches=17,refused=p18['issue'],
         metadata_17=x['named_native_metadata_requests'],native_17=x['named_native_calls'])
    if key!='W':
        outer_pid=row['pid'];terminal=row['child'];parent_start=row['initial_time'];parent_end=row['last_time']
    else:assert 'child' not in row
assert len(refs)==27 and {Path(x['path']) for x in refs}==set(directory.iterdir())
t=row['imports']
assert t['custody']['state']=='RELEASE_CONFIRMED' and not any(v for k,v in t['custody'].items() if k!='state')
assert set(map(Path,t['observed'].values()))=={Path(z['path']) for z in t01}
assert len(t['python'])==4 and len(t['extensions']['rows'])==2
assert {Path(z['path']) for z in t['extensions']['rows']}==t01_ext
for key,details in t['python'].items():
    old=inputs[Path(details['path'])]
    assert t['observed'][key]==old['path'] and details['source_closed'] and details['source_read_request']==old['bytes']+1
    assert all(details[k]==old[k] for k in ('identity','bytes','sha256')) and details['native_metadata_request']==96
for v in t['extensions']['rows']:
    old=inputs[Path(v['path'])]
    assert old['identity']==v['identity'] and old['bytes']==v['bytes']
    assert v['same_ntstatus']==0 and v['unmap_returned'] and v['source_closed']
assert t['extensions']['enumerated_modules']==19 and t['extensions']['metadata_request_bytes']==4100+19*2048+2*96==43204
delta=sum(q['native_metadata_request']+q['source_read_request'] for q in t['python'].values())
assert t['after']['read_bytes']-t['before']['read_bytes']==delta==87391
tree=ast.parse(read(files['shared_runtime_catalogue.py']))
method,=[node for node in ast.walk(tree) if isinstance(node,ast.FunctionDef) and node.name=='before_success_receipt']
called=[node.func.attr for node in ast.walk(method) if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute)]
assert 'check_originals' in called and 'verify_live_images' not in called
prefix_total=sum(c['prefix_plus_loader'] for c in terminals.values())
assert prefix_total==sum(bundle['candidate_loader_requests'].values())
previous=a['r56_V1221_to_V1223_image_profile_and_staged_set']
old_images=doc(previous['audit'])
assert old_images['wrapper_exit']==2 and old_images['test_exit']==0
assert previous['seventeen']['state']=='REFUSED' and old_images['physical_eighteen']['state']=='CONFIRMED_LOCAL_BACKING'
assert old_images['physical_eighteen']==doc(old_images['local'])['fixed_18']
assert previous['eighteen']==old_images['physical_eighteen']['counters']==dict(acquisitions=18,releases=18,live=0)
failed_reader=checked(HERE/'verify.py','9965df19651cac359cff610992bf6149a4d603000f28d9cfa386b0793868d9bf')
summary=dict(schema='g2-v1258-current-ordinary-initial-and-last/1',anchor=ledger,owner=owner,inputs=lock,build=staged,
   state='INITIAL_17_CONFIRMED_T01_TIED_LATE_PARENT_IMAGE_UNLISTED',inventory=refs,terminals=terminals,
   all_closed=closed,selected_intake=sum(v['body_and_EOF_requested'] for v in cfg['records']),
   held_through=scope['terminal_recheck_at'],published=False,component_elapsed_ns=scope['after_close']-intent['begin'],
   T01=t,T01_read_requests=delta,T01_extension_metadata=t['extensions']['metadata_request_bytes'],
   total_loader_width=prefix_total,initial_identity_matches=17*len(terminals),extra_refusals=4,
   extra_terminal_only_name=str(ker),terminal_module_list_contains_unlisted=True,
   terminal_backing_confirmed_in_these_parents=False,
   initial_verifier=failed_reader,initial_verifier_exit=1,initial_verifier_issue='KeyError: state on abbreviated V1221 counters; no output or process retry. Full historical receipt checked.',old_comparison=previous['audit'],prior_independent_W_exit_preserved=2,
   terminal_catalogue_predicate=dict(line=method.lineno,methods=called,explicit_second_image_census=False),
   scope=['Four nested ordinary process prefixes using a local staged input directory, with the original formal entry disabled, not a signed launch or the full four-role regression.',
    'The 17 initial mappings are physically checked for each child with local read-only handles, not transferred grants. The two independent fixed profile tests never create admission.',
    'ROOT, H and L each had a later kernel.appcore.dll name absent from the original catalogue. Its identity and onset in those processes remain unknown. No claim of a unique cause or universal Windows profile.',
    'The W import check used the original T01 finder, mapped-extension checks and six held sources. The 20-variant workload was not invoked here. A replacement in an old joint budget is unwarranted.',
    'Per-process loader reads include 9452 request bytes for each separately verified loader source. Raw stream end is inferred from communicate and closed endpoints.'],
   role_mains=0,protected_writes=0,automatic_retries=0,ordinary_remaining=0,formal_native_starts=0,
   formal_native_remaining=1,formal_dispatch_allowed=False,formal_R56_starts=0,formal_28_54='NOT_RUN',
   formal_actual_overrun='UNKNOWN',formal_approved_resources=a['formal_approved_resources'])
target=HERE/'nested.actual.json'
body=encode(summary)
if target.exists():assert target.read_bytes()==body
else:create(target,body)
print(json.dumps([ref(target,body),ref(Path(__file__),Path(__file__).read_bytes()),prefix_total,summary['selected_intake'],summary['component_elapsed_ns']]))
