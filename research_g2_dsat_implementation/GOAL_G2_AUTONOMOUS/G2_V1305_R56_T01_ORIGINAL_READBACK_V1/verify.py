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
ledger=checked(ROOT/"G2_V1300_PARTIAL_LEDGER_V1.json","6c0ba374fe1174a261ff2ae045ca181817f3a0ebaa5dbb19421538c329623235")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1300'
assert prior['acceptance']['sha256']=='b68a4bf63b3dd2684b1b33f9687ac6727750c951f9cdf308293dd0334551457d'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
if not __debug__:raise RuntimeError('assertions required')
scope=checked(ROOT/'G2_V1301_R56_T01_EXTENSION_READ_ATTRIBUTION_V1'/'SCOPE.md','aa354e3bc8a4873297134876c1d3d8664b521fee144b19b219412a3d32ee713f')
guard=a['r56_V1276_to_V1280_terminal_mapping_and_W']
evidence=guard['independent']
assert evidence['sha256']=='1788b9c6a81da231971b70c9a6e1aa00a0e8a5f8c1feac772ccc1dab09c3ccaa'
v=doc(evidence)
orig=doc(guard['actual'])
intent=doc(orig['intent'])
cfg=doc(orig['ready'])
assert v['owner']==guard['actual'] and v['build']==guard['candidate']==intent['build']
stage=doc(v['build'])
assert not stage['formal_loader_enabled'] and stage['formal_R56_starts']==v['formal_R56_starts']==0
files={Path(x['path']).name:x for x in stage['files']}
assert len(files)==22 and len(v['artifacts'])==77 and len(v['documents'])==37
for x in [*files.values(),*v['artifacts'],*v['documents'],intent['owner'],intent['component']]:read(x)
def const(src,key):
    return ast.literal_eval(next(n.value for n in ast.parse(src).body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None)==key))
def func(src,key):
    return next(n for n in ast.parse(src).body if getattr(n,'name',None)==key)
target='targeted_validator.py'
loader='direct_loader.py'
old=read(files[target]).decode()
assert not const(read(files[loader]),'_QUALIFIED_LOADER_READY')
assert files[target]['sha256']=='5c6feb2dbd424dfdfd81d7e7623a9dfdbe52001326524eea588a4267d6263e4f'
t01=const(old,'T01_FIXED_SOURCES')
check_name='verify_t01_extension_images'
def seal(name,obj):
    output=HERE/name
    raw=encode(obj)
    if output.exists():assert output.read_bytes()==raw
    else:create(output,raw)
    print(json.dumps(ref(output,raw)))

facts_ref=checked(ROOT/'G2_V1301_R56_T01_EXTENSION_READ_ATTRIBUTION_V1'/'same_w.json','b2db163550a71ee00c1bb65b3fcc2db4252c46f95a47bb6d62cb7cfc8a3369d3')
facts=doc(facts_ref)
assert facts['anchor']==ledger and facts['scope']==scope and facts['original']==evidence
assert facts['missing_request']==43204 and facts['gap_to_recorded_increment']==0
assert facts['components']==dict(driver=61799,four_sources=87391,artifact_readbacks=57304)
assert facts['corrected_comparison']['gap_plus_110']==63202
read(facts['verifier'])
def once(src,find,replace):
    assert src.count(find)==1,find
    return src.replace(find,replace)

work_ref=checked(ROOT/'G2_V1302_R56_T01_EXTENSION_METER_WORKTREE_V1'/'candidate.json','3760ea422395c10cff08ce9baffcc17da0c420938cd24e197ea734ced9a2b96e')
work=doc(work_ref)
assert work['anchor']==ledger and work['scope']==scope and work['issue']==facts_ref
assert not work['formal_loader_enabled'] and not work['protected_publication_done']
read(work['builder']);read(work['patch'])
current={Path(r['path']).name:r for r in work['files']}
assert len(current)==22 and set(current)==set(files)
for name,r in current.items():
    assert r['parent_sha256']==files[name]['sha256']
    read(r)
new=read(current[target]).decode()
assert const(new,'T01_FIXED_SOURCES')==t01
assert not const(read(current[loader]),'_QUALIFIED_LOADER_READY')
assert const(read(current['trusted_h.py']),'VALIDATOR_SHA')==digest(new.encode())
for leaf,n,h in const(read(current[loader]),'_SPECS').values():assert len(read(current[leaf]))==n and current[leaf]['sha256']==h

off_ref=checked(ROOT/'G2_V1303_R56_T01_METADATA_BOUNDARIES_V1'/'offline.json','e47a8936b679e35283dd2785d1e843aecca19909c9cd0ad7a756dc7094ee1dcb')
off=doc(off_ref)
assert off['candidate']==work_ref and off['anchor']==ledger and len(off['samples'])==511
assert len(off['first_failure_and_room_checks'])==28 and len(off['retained_guards'])==7
read(off['verifier'])
helper=doc(intent['prior_inputs'])['helper']
assert helper['sha256']=='a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c'
assert intent['owner']['sha256']=='e0feed5c58d7abce2d7689d5e2c5c604282f83e2dd8b17eb4ee2e2bf750f4beb'
assert intent['component']['sha256']=='19bba286393305bb61297de17a5a7e4e73b77ee7f501cbbbf0392abf5d83da0d'
assert cfg['files']==files
image=Path(cfg['python'])
assert image==Path(r'D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V2\python.exe')
cwd=ROOT.parent.parent/'auth-lifecycle'
assert cwd.is_dir()
def claims():
    found={}
    for x in cfg['physical'][:110]:
        p=Path(x['path'])
        if p.parent==Path(files[loader]['path']).parent:
            assert files[p.name]['sha256']==x['sha256']
            x=current[p.name]
            p=Path(x['path'])
        assert p not in found
        found[p]=x
    assert len(found)==110 and all(Path(row['path']) in found for row in current.values())
    assert found[image]['sha256']=='50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869'
    return found
scope4=checked(ROOT/'G2_V1304_R56_T01_SINGLE_COMPONENT_OBSERVATION_V1'/'SCOPE.md','09e3fa234c8d745fa031346993b2bf9c15ce1dd439fa95e860cd6a09e46f2512')
script=checked(ROOT/'G2_V1304_R56_T01_SINGLE_COMPONENT_OBSERVATION_V1'/'exercise.py','58b83e38c330ce8b9d931c4f94f3aab93c3126df2315b68a848d5b313d99a8f2')

receipt=checked(ROOT/'G2_V1304_R56_T01_SINGLE_COMPONENT_OBSERVATION_V1'/'observations'/'outside.actual.json','e8fbf1425a93512b46dbe735df78fde67a49db5e6fcd594ef67d0208faf56ead')
result=doc(receipt)
physical=doc(result['intent'])
ready=doc(result['ready'])
birth=doc(result['birth'])
terminal=doc(result['terminal'])
inside=doc(terminal['stdout'])

assert physical['owner']['sha256']=='537f90773587edce8273a94b5145d801fb94ea29535080a07466eaa87d878d3e'
assert physical['script']==script and physical['scope']==scope4 and physical['helper']==helper
assert physical['anchor']==result['anchor']==ledger and physical['build']==work_ref and physical['controls']==off_ref
assert result['state']=='ORDINARY_T01_METADATA_AND_ORIGINAL_CONFIRMED'
assert physical['quota']==1 and physical['automatic_retries']==result['automatic_retries']==0
assert not result['formal_dispatch_allowed'] and result['formal_native_remaining']==1
assert result['formal_native_starts']==result['formal_R56_starts']==result['protected_writes']==result['ordinary_remaining']==0
assert ready['intent']==inside['intent']==birth['request']['intent']==result['intent']
assert birth['ready']==result['ready'] and terminal['birth']==result['birth']
assert birth['request']['holder']==physical['holder'] and inside['child']==birth['request']['child']
assert birth['request']['loader']==current[loader] and birth['request']['source']==inside['method']==current[target]
assert physical['begin']<ready['at']<birth['at']<inside['ended_ns']<terminal['after']<=result['last_identity_ns']<=result['end']<physical['deadline']
assert physical['deadline']-physical['begin']==90000000000
b=birth['original']
end=terminal['original']
assert b['exited']=='0' and int(end['exited'])>int(b['created'])>int(physical['holder']['created'])
assert all(inside['child'][k]==b[k]==end[k] for k in ('pid','created'))
assert terminal['original_close_returned'] and not terminal['late'] and terminal['exit']==0
assert terminal['stdout_ended'] and terminal['stderr_ended'] and read(terminal['stderr'])==b''
assert json.dumps(inside,ensure_ascii=True,sort_keys=True,separators=(',',':')).encode('ascii')==read(terminal['stdout'])
signed=[receipt,result['intent'],result['ready'],result['birth'],result['terminal'],terminal['stdout'],terminal['stderr']]
assert len(signed)==7 and {Path(x['path']) for x in signed}==set(Path(receipt['path']).parent.iterdir())
table=ready['originals']
expected=[*claims().values(),script,scope4,helper,work_ref,off_ref,physical['owner']]
assert len(table)==len(set(x['identity'] for x in table))==result['held']==result['close_returns']==116
for x,y in zip(table,expected,strict=True):
    assert all(x[k]==y[k] for k in ('path','sha256','bytes'))
    assert x['body_and_EOF_requested']==x['bytes']+1 and x['reads']==(x['bytes']+65535)//65536+1
    assert x['links']==y.get('links',1)
    if 'identity' in y:assert x['identity']==y['identity']
    if Path(x['path']).parent in (Path(current[loader]['path']).parent,Path(script['path']).parent) or x in table[110:]:read(x)
assert inside['handles']==inside['pending']==inside['views']==inside['role_main_invocations']==0
assert inside['state']=='ORDINARY_T01_METADATA_CHARGED'
assert set(inside['consumed'])=={'_compression','shutil','bz2','lzma'} and set(inside['loaded'])==set(t01)
for name,entry in t01.items():
    row,=[r for r in table[:110] if r['path']==entry['path']]
    assert all(row[k]==entry[k] for k in ('identity','sha256','bytes'))
    assert Path(inside['loaded'][name])==Path(entry['path'])
    if name in inside['consumed']:
        fact=inside['consumed'][name]
        assert all(fact[k]==row[k] for k in ('path','bytes','identity','sha256'))
        assert fact['source_closed'] and fact['source_read_request']==fact['bytes']+1 and fact['native_metadata_request']==96
    else:
        fact,=[o for o in inside['proof']['rows'] if o['path']==entry['path']]
        assert fact['identity']==row['identity'] and fact['bytes']==row['bytes'] and fact['same_ntstatus']==0
        assert fact['unmap_returned'] and fact['source_closed']
first=inside['first']['read_bytes'];before=inside['before']['read_bytes'];after=inside['after']['read_bytes']
assert first==inside['loader']['read_bytes']==work['candidate_loader_requests']['W']-current[loader]['bytes']-1
assert before-first==sum(o['source_read_request']+o['native_metadata_request'] for o in inside['consumed'].values())
n=inside['proof']['enumerated_modules']
assert 2<=n<=512 and len(inside['proof']['rows'])==2
order=[('K32EnumProcessModulesEx',4100)]+[('K32GetModuleFileNameExW',2048)]*n+[('GetFileInformationByHandleEx',24)]*8
total=0
for (opcode,width),row in zip(order,inside['metadata'],strict=True):
    total+=width
    assert row==[opcode,width,total]
assert total==after-before==inside['proof']['metadata_request_bytes']==off['samples'][n-2][1]
assert n==19 and total==43204 and before-first==87391
assert all(0<=inside['used'][k]<=cap for k,cap in cfg['limits'].items())
assert inside['used']['callbacks']==inside['used']['faults']==inside['used']['trace']==0
assert after<=33554432 and inside['after']['calls']<=10000
primary,extra=(sum(x['body_and_EOF_requested'] for x in group) for group in (table[:110],table[110:]))
assert primary==24731436 and primary-facts['baseline']['selected']['original_110_file_single_intake']==350
assert off['conditional_gap_with_110_if_three_source_substitutions']==64252
delta=dict(startup=first,four_python=before-first,extension_request_bytes=total,final=after,metadata_calls=len(order),
    modules=n,direct_loader_additional=current[loader]['bytes']+1,outer_first_110=primary,outer_controls=extra,
    outer_labels=len(table),outer_closed=result['close_returns'],inner_win32_counter=inside['used']['win32'],
    original_lifetime_100ns=int(end['exited'])-int(end['created']),owner_elapsed_ns=result['end']-physical['begin'])

record=dict(schema='g2-v1305-r56-extension-original/1',anchor=ledger,scope=scope4,origin=receipt,
  state='ORDINARY_REAL_EXTENSION_AND_REQUEST_PREFIX_VERIFIED',inventory=signed,method=inside['method'],build=work_ref,
  attribution=facts_ref,offline=off_ref,measurements=delta,extensions=inside['proof']['rows'],original=end,
  exit=terminal['exit'],stdout=terminal['stdout'],stderr=terminal['stderr'],closed=True,
  verifier=ref(Path(__file__),Path(__file__).read_bytes()),
  limits=['Only one ordinary interpreter reached the candidate method. No W main, grant, formal supervision, or full workload.',
          'Metadata charges reflect explicit API output sizes and are sampled before the call. They are not disk traffic.',
          'The outer body/EOF scope excludes owner initialization, evidence storage, ABI self validation and post-run work.',
          'The 110-item estimate with three size substitutions is conditional on equal other widths. Formal aggregate excess remains unknown.',
          'Stream completion by communicate and handle closure. No independent EOF timestamps.'],
  formal_dispatch_allowed=False,formal_native_starts=0,formal_native_remaining=1,ordinary_remaining=0,
  formal_R56_starts=0,formal_R56_limit=None,actual_formal_overrun='UNKNOWN',automatic_retries=0,protected_writes=0)
seal('independent.json',record)
