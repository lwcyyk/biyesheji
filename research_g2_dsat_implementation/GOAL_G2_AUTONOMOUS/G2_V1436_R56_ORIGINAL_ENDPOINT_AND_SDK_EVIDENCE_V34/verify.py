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

m29=checked(d(1429)/'classified.json','0c94375bb9cb464240ea81dfac14ca298a2f396734b134402d8fff0fe7ba16ee')
r29=doc(m29)
assert r29['actual']==m28 and r29['previous']==audit27
seed=doc(current['seed'])
reader_term=doc(seed['prior_slot_proof'])
rootpath=staged/'root_provider.py'

m30=checked(d(1430)/'actual/outside.actual.json','242cc99c6192120948c4e431a010d8f87c15371afa3ba49c16883bfd0c0664ff')
out=doc(m30)
term=doc(out['terminal'])
intro=doc(out['intent'])
when=doc(term['birth'])
handshake=doc(out['joint'])
offer2,sites=map(json.loads,read(term['stdout']).splitlines())
config=doc(sites['request']['cfg'])
parts=sites['entries']
priorTree=acc('r56_V1310')
priorSite=acc('r56_V1336')

m31=checked(d(1431)/'reconciliation.json','42172a4fff8a41429869fbdec88983fb5c75d836bf1c1e37368197d1642edadc')
r31=doc(m31)
assert r31['source']==m30 and r31['anchor']==ledger and r31['incremental_requests']==374298
core=config['core']

m32=checked(d(1432)/'profile.json','8607a0aa28016db3a05784026d8ea3447ca0dffb5931f3cc6a26decc62d11e6d')
r32=doc(m32)
m33=checked(d(1433)/'actual/outside.actual.json','2e42073dcd25662ee47e2046130f35a7e27553f607b221455acb4b5b6bfc9126')
r33=doc(m33)
frozen=doc(r33['intent'])
bundle=doc(r33['config'])
active=doc(r33['common'])
pins=doc(r33['held_records'])
channel={k:doc(t)for k,t in r33['terminals'].items()}
answers={k:json.loads(read(t['stdout']).splitlines()[1]) for k,t in channel.items()}

m34=checked(d(1434)/'independent.json','26e09d3ef0b2b19e2f9541ce692be712c0a952f3ba0c765356b505d8ab2d414f')
r34=doc(m34)
assert r34['source']==m33 and r34['setup']==m32
q99=doc(v1399['independent'])
fix=doc(q99['component'])
prior_negative=doc(q99['errors'])
testsrc=read(prior_negative['checker']).decode()
fixedsource=read(fix['source']).decode()
sdk_source=read(r32['reader']).decode()
ab=doc(q99['actual'])['config']
control=read(ab)
ab_data=json.loads(control)
import types
def sandbox(src):
 m=types.ModuleType('_ordinary_comparison')
 exec(compile(src,'<candidate-data>','exec'),m.__dict__)
 return m

m35=checked(d(1435)/'combined.json','8170a3f9c5b8ab2f8f5446c3800d7265a757f5299d88fffdda1923643df5757d')
r35=doc(m35)
assert r35['prior']==m34 and r35['AB']==prior_negative['cases'] and r35['SDK']==r32['refusals']

import re
previous=a['thesis_V1424_native_P14_and_manager']['paper']
paper=checked(HERE/'G2_R56_ORIGINAL_EOF_AND_SDK_V34.md','f75d2324639b6485ce77a10ebae5b7e68ffce2cff23f5b20c71a843908eda3a9')
text=read(paper).decode()
refs=dict(V1426=r27['source'],V1427=audit27,V1428=m28,V1429=m29,V1430=m30,V1431=m31,V1432=m32,V1433=m33,V1434=m34,V1435=m35)
checks=dict(endpoint=r27['reader'],post_eof=r27['program'],outside=r27['caller'],descriptors=r29['reader'],
    post_descriptor=r29['verifier'],holder=r29['holder'],four=doc(out['intent'])['reader'],original=doc(out['intent'])['caller'],
    positions=r31['verifier'],prepare=r32['creator'],stream=r32['stream'],sdk=r32['reader'],three=frozen['reader'],
    joint=frozen['owner'],post_group=r34['program'],stage=r35['program'],candidate=r35['source'],patch=r35['diff'],
    original_program=buildref,catalogue=profile_ref,combined_scope=r35['scope'])
for item in (previous,*refs.values(),*checks.values()):read(item)
paths=re.findall(r'\]\((\.\./[^)]+)\)',text)
assert len(paths)==11
for url,target in zip(paths,[previous,*refs.values()],strict=True):
    assert (HERE/url).resolve()==Path(target['path']) and (HERE/url).read_bytes()==read(target)
inventories=0
for row in (r27,r29,r31,r34):
    assert not row['ordinary_remaining'] and not row['automatic_retries'] and not row['formal_credit']
    for item in row['inventory']:
        read(item);inventories+=1
assert inventories==61
assert len(r35['interfaces'])==5 and r35['extra_bytes']==860 and r35['sensitivity_delta']==48504
assert r35['existing_AB_mismatch_in_C_module']=='GROUP_NAMES'
assert all(not x['formal_dispatch_allowed'] and not x['formal_native_starts']for x in (r27,r29,r31,r32,r33,r34,r35))
for label,k in [('初始原件核对','initial'),('末端及 EOF','endpoints'),('同句柄归零、正文、EOF 及末端身份','sequential'),('末次身份','last'),('关闭','close')]:
    x=r27['phase_costs'][k];assert f"| {label} | {x['calls']:,} | {x['read']:,} |" in text
for k in ('held_endpoint','fixed','other','all'):
    row=r29['costs'][k]
    assert ' | '+' | '.join(f'{row[key]:,}'for key in ('count','both','unmet','full_request','exact_request'))+' |'in text
for name,x in r35['pricing'].items():
    ordered=[r31['scenarios'][name]['with_two_SDK_reads'],x['previous'],x['if_together'],x['margin']]
    assert ' | '+' | '.join(f'{n:,}'.replace('-',chr(8722))for n in ordered)+' |' in text
for n in (r27['same_pin_EOF'],r29['staged_bytes'],r31['incremental_requests'],r31['descriptor_positions']['joint']['conditional_delta'],
    r34['charges']['new_three_including_channel_metadata'],r34['charges']['difference_if_replacing_only_three_reads'],
    r35['pricing']['hypothetical_grouped_endpoint']['if_three_direct_retained'],
    r35['pricing']['hypothetical_grouped_endpoint']['if_three_direct_retained']-33554432):
    assert f'{n:,}' in text,n
record=dict(schema='g2-v1436-r56-pin-and-read-site/1',anchor=ledger,refs=refs,checkers=checks,previous=previous,
    paper=paper,verifier=make(Path(__file__)),links=len(paths),inventory_verified=inventories,
    scope='Actual same-pin EOF and full verification, two necessary metadata checks and four observed read sites. SDK data and A/B combination only validated in memory. No formal approval.',
    formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,goal_complete=False)
create(HERE/'evidence_index.json',encode(record))
print(make(HERE/'evidence_index.json'),len(paths),len(checks),inventories)
