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
ledger=checked(ROOT/"G2_V1335_PARTIAL_LEDGER_V1.json","b35fc557793355592644ef2f2b1a2831ecf3c00a06b768df121ce98411c5c964")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1335'
assert prior['acceptance']['sha256']=='9b38d4ff26a036e487cbe2439b17c46963da4625ce128d0f67c8ab1aab19b0eb'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError('assertions required')
import ast,hashlib,stat
from collections import Counter
from types import SimpleNamespace as NS
scope=checked(ROOT/'G2_V1336_R56_PATH_METADATA_COUNTEREXAMPLE_V1'/'SCOPE.md','bbd508ae1abcd41c1e7d61ebff2b34c322c65538e17b80bcd4a05de8288fb61d')
inventory=a['r56_V1328_V1329_current_origin_inventory']
case=doc(inventory['independent'])
assert inventory['independent']['sha256']=='c6052bf8118c33145ed2c31583a33852826900864e8d903bf4b1a352aca546a2'
for t in case['inventory']:read(t)
read(case['verifier'])
assert case['selected_conditional_calls']==11042 and case['selected_conditional_gap']==1042
profile=doc(inventory['proposed'])
assert not profile['approved'] and not profile['formal_dispatch_allowed'] and profile['local']['L']==profile['local']['W']
assert profile['base']==a['r56_V1310_to_V1312_ordinary_nested_job_and_same_W']['inputs']
window=doc(profile['base']);driver=window['public']['Driver']
old=doc(profile['build']);objects={Path(x['path']).name:x for x in old['files']}
assert len(objects)==22 and not old['protected_publication_done'] and not old['formal_loader_enabled']
for x in objects.values():read(x)
H='trusted_h.py';V='targeted_validator.py';L='direct_loader.py';R='root_provider.py'
def take(src,k):
    return next(n for n in ast.parse(src).body if getattr(n,'name',None)==k)
def literal(src,k):
    return ast.literal_eval(next(n.value for n in ast.parse(src).body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None)==k))
assert not literal(read(objects[L]),'_QUALIFIED_LOADER_READY')
assert literal(read(objects[H]),'DRIVER_SHA')==literal(read(objects[V]),'DRIVER_SHA')==driver['sha256']
assert len(Path(driver['path']).parts)==5 and driver['bytes']==59734

base_ref=checked(ROOT/'G2_V1336_R56_PATH_METADATA_COUNTEREXAMPLE_V1'/'counterexample.json','f03391503b4571bff3c6cb9e46d3dc3d7c62f156effc4ea6830b4a2b0831639b')
baseline=doc(base_ref)
assert baseline['anchor']==ledger and baseline['scope']==scope and baseline['driver']==driver
assert baseline['current_profile']==inventory['independent'] and baseline['state']=='EXISTENCE_AND_UNFOLLOWED_METADATA_PAIRS_REPRODUCED'
for sample in baseline['measurements'].values():
    assert len(sample['calls'])==15 and sample['reads']==59735
    assert [r['site'] for r in sample['calls'][:10]]==['exists','lstat']*5
read(baseline['verifier'])
def seal(name,obj):
    output=HERE/name
    raw=encode(obj)
    if output.exists():assert output.read_bytes()==raw
    else:create(output,raw)
    print(json.dumps(ref(output,raw)))

import re
release=a['V1330_V1331_actual_combined_publications']
bound=a['V1332_V1334_current_routes_and_R47_inputs']
joined=doc(release['independent'])
verified=doc(bound['independent'])
study_ref=checked(ROOT/'G2_V1339_R56_SINGLE_LSTAT_INDEPENDENT_REVIEW_V1'/'independent.json','bad5a1e09c13cc368dcafa64e49b1705aa4497db35937d899c021e14022476b5')
study=doc(study_ref)
candidate=doc(study['build'])
assert study['anchor']==candidate['anchor']==ledger and study['baseline']==base_ref
for z in (study,candidate,baseline):
    assert not z['formal_dispatch_allowed'] and z['formal_native_starts']==0 and z['formal_native_remaining']==1
assert not candidate['protected_publication_done'] and not candidate['formal_loader_enabled']
assert case['actual']==inventory['actual'] and verified['binding']==bound['binding'] and verified['release']==release['independent']
for z in (*joined['ordinary_inventory'],*verified['inventory'],*case['inventory'],*study['inventory'],*candidate['files']):read(z)
for key,out in joined['publications'].items():
    for f in out['evidence'].values():read(f)
    assert out['reader_terminal']['exit']==out['publisher_exit']['native_exit']==0
assert joined['total_body_bytes']==374327 and joined['ordered_steps']==24
assert verified['coverage']['distinct']==327 and verified['coverage']['overlapping_rows']==28
assert verified['full_hash_eof']==170 and verified['partial_pe_reads']==1 and verified['system_file_identity_count']==22
assert verified['checks']['files']==154 and verified['checks']['bytes']==47727750
assert verified['fixed_sites']['attempts']+verified['control_sites']['attempts']==verified['measured']['attempts']==4742
assert verified['native_refusal']=='LATE_PLAN_EXISTING_DISPATCH_SCOPE' and verified['R47_refusal']=='RESOURCE_LIMIT_NOT_APPROVED'
assert study['measured']['saved']==3181 and study['measured']['read_requests_each']==8057371
assert study['total_predicate_cases']==152 and study['expected_refusals']==148 and study['expected_permitted_missing']==4
assert study['conditional_compare']['prior']==case['selected_conditional_calls']==11042
assert study['conditional_compare']['new']==8205 and study['conditional_compare']['partial_room']==1795
previous=a['thesis_V1322_native_six_lanes']['paper']
paper=checked(HERE/'G2_RELEASE_AND_ORIGINS_V24.md','1f52ceacad8c74657ab3b2ca733fc37fad0e3df2fafef3caeb1bfbd6871dae57')
body=read(paper).decode()
refs=dict(V1328=inventory['actual'],V1329=inventory['independent'],V1330=release['reader_receipt'],V1331=release['independent'],
    V1332=bound['binding'],V1333=bound['reader'],V1334=bound['independent'],V1336=scope,V1337=study['build'],
    V1338=study['ordinal'],V1339=study_ref,route=bound['native_route'],
    release_Native=joined['publications']['V1324']['evidence']['readback'],release_R47=joined['publications']['V1274']['evidence']['readback'])
links=[(HERE/t).resolve()for t in re.findall(r'\]\(([^)]+)\)',body)]
assert len(links)==len(set(links))==15 and set(links)=={Path(x['path'])for x in (previous,*refs.values())}
checks=dict(V1328=doc(doc(inventory['actual'])['intent'])['owner'],V1329=case['verifier'],
    V1330=doc(doc(release['reader_receipt'])['intent'])['source'],V1331=joined['verifier'],
    V1332=doc(doc(bound['binding'])['intent'])['program'],V1333=doc(doc(bound['reader'])['intent'])['source'],
    V1334=verified['verifier'],V1336=baseline['verifier'],V1337=candidate['builder'],
    V1338=doc(doc(study['ordinal'])['intent'])['owner'],V1339=study['verifier'])
for x in (previous,*refs.values(),*checks.values()):read(x)
for key,p in joined['publications'].items():
    assert f"| {p['origin']['pid']} | {p['reader_original']['pid']} | {len(p['objects'])} | {p['body_bytes']:,} | {p['journal_entries']} |" in body
for name,counts in study['by_role'].items():
    assert f"| {name} | {counts['old']['calls']:,} | {counts['current']['calls']:,} | {counts['saved']:,} |" in body
for s in ('fixed_sites','control_sites','measured'):
    t=verified[s]
    assert f"| {t['files_opened']} | {t['attempts']:,} | {t['read_requested']:,} | {t['read_returned']:,} |" in body
for n in (verified['coverage']['distinct_body_and_eof_requests'],verified['coverage']['summed_request_reference'],
    verified['coverage']['repeated_body_reference'],study['measured']['read_requests_each'],study['conditional_compare']['new']):
    assert format(n,',') in body
seal('evidence_index.json',dict(schema='g2-v1340-verified-release-and-module-origins/1',anchor=ledger,
    paper=paper,previous=previous,refs=refs,checkers=checks,links=len(links),
    verifier=ref(Path(__file__),Path(__file__).read_bytes()),scope='Deterministic citation, source and count checks. No coverage beyond the specified ordinary tests and two protected releases.',
    formal_native_starts=0,formal_native_remaining=1,formal_R56='NOT_RUN',formal_28_54='NOT_RUN',formal_dispatch_allowed=False,goal_complete=False))
