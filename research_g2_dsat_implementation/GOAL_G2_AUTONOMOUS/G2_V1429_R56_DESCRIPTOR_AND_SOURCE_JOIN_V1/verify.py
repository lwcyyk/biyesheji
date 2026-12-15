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
ledger=checked(ROOT/"G2_V1425_PARTIAL_LEDGER_V1.json","579f7bd639f31ef5a26dc1bf467ac34073648d61a9e109484f5b144c2f09a950")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1425'
assert prior['acceptance']['sha256']=='45562d5d119bc21bdcf63cacc82c27b539a3a0b9ea222f8b8db908c5790236d0'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
def make(p):return ref(p,p.read_bytes())
def d(n):
    p,=[p for p in ROOT.glob(f'G2_V{n}_*')if p.is_dir()];return p
def at(n,name):return (d(n)/name).read_text('utf8')
def pick(t,k):return next(n for n in t.body if getattr(n,'name',None)==k)
def show(s,i,j):print('\n'.join(f'{n} {t[:180]}' for n,t in enumerate(s.splitlines(),1)if i<=n<=j))
def match(s,*terms):return [(n,t[:160]) for n,t in enumerate(s.splitlines(),1)if any(k in t for k in terms)]

def acc(match):
    v,=[v for k,v in a.items() if match in k]
    return v

v1399=acc('r56_V1398')
v1401=acc('r56_V1400')
v1393=acc('r56_V1393')

state=doc(v1401['independent'])
sources=state['source_programs']
tree89=acc('r56_V1389')
trial=doc(tree89['actual'])
observed=doc(tree89['independent'])
current=doc(v1393['account'])
cfg=json.loads(at(1400,'actual/config.json'))
sdk=read(sources['direct_sdk']).decode()
facade=read(sources['file_facade']).decode()
header=read(cfg['source_batch']).decode()

from collections import Counter
audit27=checked(d(1427)/'independent.json','499d6d1cf26580fed92d2c81d686c27a88bb778ee2023add7436845a3cad83bc')
r27=doc(audit27)
m28=checked(d(1428)/'actual/outside.actual.json','56c1ce2e5118ef7cd8b4f31c6d247a5e2fc65308d1a07ec5ff6d6ab07755b347')
o=doc(m28)
t=doc(o['terminal'])
intent=doc(o['intent'])
birth=doc(t['birth'])
joint=doc(o['joint'])
offer,obs=map(json.loads,read(t['stdout']).splitlines())
data=doc(obs['request']['cfg'])
held=doc(o['originals'])
pts=list(zip(data['selected'],obs['compared'],strict=True))
staged=d(1337)/'STAGED'

buildref=acc('r56_V1336')['candidate']
build=doc(buildref)
profile_ref=acc("r56_V1378")['catalogue']
prof=doc(profile_ref)
target=Path(build['files'][0]['future_path']).parent

assert o['state']=='OBSERVED_FULL_OWNER_CONTROL_DESCRIPTOR_PAIRS_ONLY' and not o['formal_credit']
assert o['anchor']==intent['anchor']==ledger and intent['prior']==audit27
assert intent['caller']['sha256']=='5222fa08c941fb39ad93e51c66e2ee19a935bc3f83dd8fe0ef97c06cb3dd25e6'
assert intent['reader']['sha256']=='10fb0505201abbc0bf043b5946f7a65103e3aa7438d4761254404f0faabbfca1'
assert intent['scope']['sha256']=='f54862a4750c0333bc79a5725fb25295f17e68b85d3bfbceb0019cbbd4c81bb7'
assert intent['ordinary_quota']==1 and not o['ordinary_remaining'] and not o['automatic_retries']
assert all(not o[x]for x in ('role_starts','formal_dispatch_allowed','protected_writes','formal_R56_starts','formal_native_starts'))
assert t['closed'] and t['exit']==0 and not t['late'] and t['eof']=={'stdout':True,'stderr':True} and not read(t['stderr'])
assert birth['intent']==o['intent'] and birth['original']==joint['observation']=={**t['original'],'exited':'0'}
assert 0<int(t['original']['created'])<int(t['original']['exited'])
assert birth['request']==obs['request'] and joint['answer']==obs['confirm'] and joint['ready']==offer
assert intent['holder']['pid']==offer['parent']==obs['request']['parent']==obs['confirm']['parent']
assert offer['pid']==t['original']['pid']==obs['request']['pid']==obs['confirm']['pid']
assert intent['begin']<o['ready']<birth['at']<obs['start']<=offer['at']<obs['confirm']['at']<obs['end']<=t['at']<o['last_identity']<o['end']<intent['end']
assert intent['end']-intent['begin']==90000000000 and obs['request']['end']==intent['end']
assert data['data_only'] and not data['approved'] and data['tools']==cfg['tools'] and data['abi']==cfg['abi']
assert held[:114]==doc(r27['held_set'])[:114]
assert [x['identity'] for x in held[:114] if x['links']==1]==[x[0]['identity']for x in pts]
assert len(set(x['identity']for x in held))==len(held)==o['held']==o['closed']==121
for x in held:
    path=Path(x['path'])
    assert path.resolve()==path and path.stat().st_nlink==x['links'] and path.stat().st_mtime_ns==x['mtime']
    raw=path.read_bytes()
    assert len(raw)==x['bytes'] and digest(raw)==x['sha256']
for x in [intent['reader'],intent['caller'],intent['scope'],intent['prior'],data['abi'],*data['tools'].values()]:read(x)
assert offer['commitment']==digest(json.dumps(obs['compared'],sort_keys=True,separators=(',',':'),ensure_ascii=True).encode())==obs['confirm']['commitment']
assert not obs['access_checks'] and not obs['token_calls'] and not obs['live']
assert obs['completed']=={'25':808,'26':202,'27':202}
assert len({v['handle'] for _,v in pts})==len(pts)==offer['held']==obs['original_close_count']==obs['peak']==101
q=obs['charges']
assert sum(row[1] for row in q)==obs['direct_calls']==o['direct_calls']==2222
assert sum(row[2] for row in q)==obs['direct_read_bytes']==o['paired']==479816
assert obs['held_at_header']==offer['first_calls']==1010 and obs['checked_end']==2121
assert len(q)==1414 and q[1313:]==[['CloseHandle',1,0]]*101
assert sum(row[2]for row in q[:606])==offer['first_requested']==436096
good=[];unqualified=[]
for i,(file,f) in enumerate(pts):
    assert f['identity']==file['identity'] and 20<=f['width']<=4096 and len(f['descriptor'])==64
    opening=q[6*i:6*i+6];finish=q[606+7*i:606+7*i+7]
    assert opening[0]==['CreateFileW',1,0] and opening[-1]==['descriptor_owner_control_sid_and_release',5,4096]
    assert finish[0]==['control_descriptor_exact',5,f['width']]
    assert opening[1:5]==finish[1:5] and finish[5:]==[['source_end_file_id',1,24],['source_end_file_standard',1,24]]
    assert [x[0]for x in opening[1:5]]==['file_identity','file_standard','file_attributes','file_final_path']
    if f['owner_eligible'] and f['protected']:
        assert Path(file['path']).is_relative_to(Path(r'D:\G2-CC02-FormalHostCode-V1'))
        good.append(file)
    else:
        assert not f['owner_eligible'] and not f['protected'] and Path(file['path']).parent==staged
        unqualified.append(file)
for file in good+unqualified:read(file)
def volumes(xs):
    pairs=[(f,obs)for f,obs in pts if f in xs]
    matched=sum(row['owner_eligible']and row['protected'] for _,row in pairs)
    wide=len(xs)*4096
    tight=sum(row['width']for _,row in pairs)
    assert len(pairs)==len(xs)
    return dict(count=len(xs),both=matched,unmet=len(xs)-matched,full_request=wide,exact_request=tight,
         difference=wide-tight,per_width=dict(Counter(row['width']for _,row in pairs)))
tab=dict(all=volumes(data['selected']),held_endpoint=volumes(cfg['selected']),fixed=volumes([x for x in cfg['A'] if x not in cfg['selected']]),
     other=volumes([x for x in data['selected'] if x not in cfg['A']]),directory_programs=volumes(good),staged=volumes(unqualified))
assert len(good)==79 and len(unqualified)==22 and tab['all']['exact_request']==16472
assert tab['held_endpoint']['both']==50 and tab['fixed']['both']==3 and tab['other']['both']==26
assert tab['all']['full_request']+tab['all']['exact_request']==430168
assert obs['direct_read_bytes']-430168==49648
assert tab['directory_programs']['exact_request']==12688 and tab['directory_programs']['difference']==310896
assert len(set(x['descriptor'] for _,x in pts))==3

assert prof['build']==buildref and not prof['approved'] and not prof['execution_authorized']
assert target.name=='G2_R56_DIRECT_SOURCE_V1337' and not target.exists()
assert not build['formal_loader_enabled'] and not build['protected_publication_done']
pending={Path(p['path']).name:p for p in unqualified}
buildmap={Path(p['path']).name:p for p in build['files']}
assert len(buildmap)==len(pending)==22 and buildmap.keys()==pending.keys()
for leaf,row in buildmap.items():
    assert read(row)==read(pending[leaf])
    assert Path(row['future_path'])==target/leaf
sources_before=set(pending)
def constant(body,k):
    statement,=[n for n in ast.parse(body).body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None)==k]
    return ast.literal_eval(statement.value)
loader=read(buildmap['direct_loader.py']).decode()
host=read(buildmap['trusted_h.py']).decode()
master=read(buildmap['root_provider.py']).decode()
assert Path(constant(loader,'_ROOT'))==target
assert constant(loader,'_QUALIFIED_LOADER_READY') is False and 'raise RuntimeError("QUALIFIED_LOADER_UNAVAILABLE")'in loader
assert 'if not _QUALIFIED_LOADER_READY:' in loader and 'target = _load_code("_r56_target_" + role, _ROLE_SOURCE[role], charge)' in loader
assert 'descriptor["protected"] and not (granted & MUTATION)'in master
assert 'self.api.allowed_mask(handle, descriptor["raw"], self.ordinary)'in master
specs=constant(loader,'_SPECS')
targets=constant(loader,'_ROLE_SOURCE')
assert targets=={'ROOT':'ROOT','H':'H','L':'L','W':'L'}
assert len(specs)==21 and {v[0]for v in specs.values()}==set(pending)-{'direct_loader.py'}
for role,(leaf,length,hsh) in specs.items():
    assert (length,hsh)==(pending[leaf]['bytes'],pending[leaf]['sha256'])
assert specs['H'][0]=='trusted_h.py' and specs['L'][0]=='targeted_validator.py' and specs['ROOT'][0]=='root_provider.py'
assert constant(host,'VALIDATOR_SHA')==specs['L'][2]
assert 'hraw = protection.pin_read_source(reference)'in master and 'host_sha256=sources[HOST]["sha256"]' in master
coverage={}
for role,rows in prof['proposed'].items():
    local=prof['local'][role]
    assert len(local)==len(rows) and len({x['path']for x in rows})==len(rows)
    changed=[]
    for left,right in zip(local,rows,strict=True):
        if Path(right['path']).parent==target:
            leaf=Path(right['path']).name
            assert left==pending[leaf]
            assert right=={**left,'path':str(target/leaf),'identity':None}
            changed.append(leaf)
        else:
            assert left==right and right['identity']
    extra=sorted(sources_before-set(changed))
    assert extra==(['direct_loader.py']if role=='ROOT'else[])+['targeted_validator.py','trusted_h.py']
    coverage[role]=dict(runtime_positions=len(rows),pending_positions=len(changed),separate_names=extra,
        body=specs[targets[role]][0],locations=changed)
assert sum(x['pending_positions']for x in coverage.values())==79
assert len({x for values in coverage.values()for x in values['locations']})==20
# No materialized ID or publication approval is manufactured by a matching path.
inventory=[make(p) for p in sorted(d(1428).rglob('*')) if p.is_file()]
assert len(inventory)==12
proposed=[dict(local=pending[k],future=buildmap[k]['future_path'],future_identity=None)for k in sorted(pending)]
result=dict(schema='g2-v1429-physical-descriptor-provenance/1',state='CLASSIFIED_TWO_METADATA_CONDITIONS_ONLY',
  anchor=ledger,scope=intent['scope'],reader=intent['reader'],holder=intent['caller'],verifier=make(Path(__file__)),inventory=inventory,
  previous=audit27,actual=m28,build=buildref,profile=profile_ref,held=o['held'],closed=o['closed'],terminal=t['original'],
  stdout=t['stdout'],stderr=t['stderr'],eof=t['eof'],exit=t['exit'],original_close=t['closed'],full_matches=len(pts),
  costs=tab,total_requests=obs['direct_read_bytes'],other_metadata=49648,charged_calls=obs['direct_calls'],
  map=coverage,staged_set=proposed,staged_bytes=sum(x['local']['bytes']for x in proposed),
  publication_absent_at_check=True,manifest_specs_match=21,formal_loader_ready=False,
  limits=['Partial necessary file metadata only. No linked token, access decision, actor approval or protected parent proof. The system double-link rows are outside this comparison.',
   'The second read uses observed width. Both full descriptors were obtained and charged. A future single read would require a trustworthy prior size and digest plus complete current authorization and fallback accounting. No such saving has been posted.',
   'Twenty distinct proposed source paths occur in 79 unresolved role positions. H and L/W have separate role body entries. The loader is itself an independent entry. Populating ordinary module rows alone would not qualify those sources.',
   'These paths refer to the disabled candidate. It is unsuitable for formal execution. Re-evaluate any replacement as a new build. No staged identity can stand in for a protected publication.'],
  ordinary_remaining=0,protected_writes=0,formal_dispatch_allowed=False,formal_credit=0,formal_native_starts=0,
  formal_native_remaining=1,formal_R56_starts=0,automatic_retries=0,formal_approved_resources=a['formal_approved_resources'])
create(HERE/'classified.json',encode(result))
print(make(HERE/'classified.json'),result['staged_bytes'],{k:y['pending_positions']for k,y in coverage.items()})
