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
def seal(name,obj):
    output=HERE/name
    raw=encode(obj)
    if output.exists():assert output.read_bytes()==raw
    else:create(output,raw)
    print(json.dumps(ref(output,raw)))

import re
if not __debug__:raise RuntimeError('assertions required')
a5=checked(ROOT/'G2_V1305_R56_T01_ORIGINAL_READBACK_V1'/'independent.json','a84bed9897e14effae975e0b6395a3f6415333ca1fa8ea410a7e3977fb46651c')
a7=checked(ROOT/'G2_V1307_NATIVE_OBSERVER_JOINT_READBACK_V1'/'independent.json','fbc1eb6ed23ca0a71fb1299c24169d6daa90dc36c56d7df0c3b249f6904e2e3e')
proof=doc(a5)
caps=doc(a7)
refs=dict(V1301=proof['attribution'],V1302=proof['build'],V1303=proof['offline'],V1304=proof['origin'],
          V1305=a5,V1306=caps['actual'],V1307=a7)
one,two,three,four,five,six,seven=[doc(r) for r in refs.values()]
assert all(x['anchor']==ledger and not x['formal_dispatch_allowed'] and x['formal_native_starts']==0 and
           x['formal_native_remaining']==1 for x in [one,two,three,four,five,six,seven])
for r in (*five['inventory'],*seven['inventory'],*two['files']):read(r)
assert len(five['inventory'])==7 and len(seven['inventory'])==24 and len(two['files'])==22
old=doc(one['original'])
for r in (*old['documents'],*old['artifacts']):read(r)
assert one['original']==a['r56_V1276_to_V1280_terminal_mapping_and_W']['independent']
assert one['role_inputs']['W']['origin']['pid']==40472 and str(one['role_inputs']['W']['origin']['created'])=='134415467337445764'
assert len(one['W_readbacks'])==20 and sum(len(r['reads']) for r in one['W_readbacks'])==76
assert sum(one['components'].values())==206494 and one['components']=={'driver':61799,'four_sources':87391,'artifact_readbacks':57304}
assert one['baseline']['gap_if_adding_first_110_held']==19998 and one['missing_request']==43204
assert one['corrected_comparison']['gap_plus_110']==63202 and one['corrected_comparison']['selected_gap']==1094680
assert two['changes']['targeted_validator.py']==350 and not two['formal_loader_enabled']
assert three['conditional_gap_with_110_if_three_source_substitutions']==63202+350*3==64252
assert len(three['samples'])==511 and len(three['first_failure_and_room_checks'])==28 and len(three['retained_guards'])==7
assert five['original']['pid']==38100 and five['exit']==0 and five['stdout']['bytes']==4611 and not five['stderr']['bytes']
m=five['measurements']
assert [m['startup'],m['startup']+m['four_python'],m['final']]==[246014,333405,376609]
assert m['extension_request_bytes']==43204 and m['metadata_calls']==28 and m['outer_closed']==116
assert seven['controls']['full']['retained']==262144 and seven['controls']['partial']['retained']==253955
assert all(x['requested']==262144 and x['chunks']==32 for x in seven['controls'].values())
assert seven['conditional_joint']['total_reservation_bytes']==3369066 and seven['conditional_gap']==1927274
assert seven['R6_file_and_pipe_guards']==299005
t=seven['sdk_tests']
assert t[-1]['owner']==315389 and not t[-1]['first_refusal'] and t[-2]['first_refusal']['reason']=='CC02_WRITE_LIMIT'
previous=a['thesis_V1299_native_terminal_wait']['paper']
paper=checked(HERE/'G2_REQUEST_ACCOUNTING_V21.md','648612822a592f8deb7e5ce2320a7521dd906aee6cba8a5afc8c0d2a265cf18c')
body=read(paper).decode()
links=[(HERE/x).resolve() for x in re.findall(r'\]\(([^)]+)\)',body)]
assert len(links)==len(set(links))==10 and set(links)=={Path(x['path']) for x in (previous,one['scope'],seven['scope'],*refs.values())}
for n in (61799,87391,57304,206494,43204,64252,1094680,262144,253955,8189,123875,58339,3369066,1927274,315389,315388):
    assert format(n,',') in body
c4=doc(four['intent'])
c6=doc(six['intent'])
checks=dict(V1301=one['verifier'],V1302=two['builder'],V1303=three['verifier'],V1304=c4['owner'],
    V1304_component=c4['script'],V1305=five['verifier'],V1306=c6['script'],V1307=seven['verifier'])
for x in (previous,one['scope'],five['scope'],seven['scope'],*checks.values()):read(x)
record=dict(schema='g2-v1308-local-request-evidence/1',anchor=ledger,paper=paper,verifier=ref(Path(__file__),Path(__file__).read_bytes()),
    previous=previous,refs=refs,links=len(links),checkers=checks,scopes=[one['scope'],five['scope'],seven['scope']],
    scope='Deterministic cross-check only, no independent semantic review of V21',goal_complete=False,
    formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False)
seal('evidence_index.json',record)
