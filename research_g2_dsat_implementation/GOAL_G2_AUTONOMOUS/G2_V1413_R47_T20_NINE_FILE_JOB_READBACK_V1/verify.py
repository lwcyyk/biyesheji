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
ledger=checked(ROOT/"G2_V1403_PARTIAL_LEDGER_V1.json","a4591969a9b09ac526a9557462bc64fd9f7f7e516939e09a96342f4bd1974225")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1403'
assert prior['acceptance']['sha256']=='e6049477434b77b12c53e9e26a096d422c485563b71ebcd0f95cadd27658307c'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
def make(p):return ref(p,p.read_bytes())
def acc(term):
    x,=[v for k,v in a.items()if term in k];return x
def d(n):
    p,=[p for p in ROOT.glob(f'G2_V{n}_*')if p.is_dir()];return p
def at(n,name):return (d(n)/name).read_text('utf8')
def pick(t,k):return next(n for n in t.body if getattr(n,'name',None)==k)
def show(s,i,j):print('\n'.join(f'{n} {t[:180]}' for n,t in enumerate(s.splitlines(),1)if i<=n<=j))
def match(s,*terms):return [(n,t[:160]) for n,t in enumerate(s.splitlines(),1)if any(k in t for k in terms)]
prior_loop=acc('r47_V1358')
study=doc(prior_loop['current'])
price=doc(prior_loop['independent'])
sref=study['supervisor']
s=read(sref).decode('utf8')
source_tree=ast.parse(s)
driver_ref=study['driver']
drv=read(driver_ref).decode()
lock,roster,policy=map(doc,study['control'])
assert sref['sha256']==policy['supervisor_sha256']==roster['supervisor_sha256']
assert all(v['approved'] is False and v['execution_authorized'] is False for v in (policy,roster,lock))
assert not any(t['approved_maximum'] for t in policy['resources'])
assert study['formal_approved_resources']==a['formal_approved_resources']
assert not study['formal_dispatch_allowed']
numbers=doc(study['review'])['based_on_old_draft_except_these_two_fields']

mref=checked(d(1405)/'candidate.json','081ef9275c4ce59121d084ed3f6e1a169f6e130a04f0be0119438d8eeb35a312')
meta=doc(mref)
assert meta['anchor']==ledger and meta['reference']==sref
sep=read(meta['statement'])
t=read(meta['candidate']).decode()
tree=ast.parse(t)

m6=checked(d(1406)/'branches.json','2657c15d072cfbef76bb01e9e6ed920c61cf8dafac4204c4d65302e6aa872fe9')
r6=doc(m6)
assert r6['inputs']==mref and r6['cases']==32
oldrows={r['case']:r for r in r6['results']}

m7=checked(d(1407)/'boundary.json','7e53989fa760d22af452ef2ef7923049c38f7c2730d7f7da28085fbcccd71d30')
r7=doc(m7)
assert r7['prior']==m6 and r7['original']==sref and len(r7['cases'])==21
updated=r7['candidate']
u=read(updated).decode()

m9=checked(d(1409)/'verified.json','84b572ca03fe5a30737fc6e5ea9cdd819875d99105b9a288ab216c9472a9c19f')
r9=doc(m9)
for item in r9['inventory']:read(item)
assert r9['candidate']==m7 and r9['after_boundary_ticks']==109681

m10=checked(d(1410)/'envelope.json','0acdde3ba6709b150113a3e6cfbe6d99f0846d14c89de34fc1aa2e3106f87fff')
r10=doc(m10)
assert r10['fixture']==m9 and r10['candidate']==m7

m11=checked(d(1411)/'copies.json','100474e3a43e77730acb599e359d48f7d115601747d4c81cc736de0141900017')
r11=doc(m11)
m12=checked(d(1412)/'outside.actual.json','1cd33bf30cc9461332aef55f2d6902c12c03109fcb29b37fb76295f1db5e8648')
r12=doc(m12)
inside=doc(r12['receipt'])

from collections import Counter
assert r11['candidate']==m7 and r11['anchor']==ledger
copy_start=doc(r11['intent'])
read(copy_start['program']);read(copy_start['scope'])
history=doc(a['r47_V1070_V1071_r997_same_clock_original_marker_closure']['raw_evidence']['V1071'])
assert copy_start['starting'] in history['sources']
before,=[json.loads(line)['value']for line in read(copy_start['starting']).splitlines() if json.loads(line)['stage']=='T20_PHASE_READBACK']
assert before==r11['readback']
assert r12['anchor']==ledger and r12['state']=='ORDINARY_T20_JOB_ORIGINALS_CLOSED'
assert r12['original_close_returned'] and r12['pipes_read_to_end'] and not r12['late']
assert not r12['exit'] and read(r12['stderr'])==b'' and doc(r12['stdout'])['receipt']==r12['receipt']
birth=doc(r12['start']);term=r12['terminal'];intent=doc(r12['intent']);guard=doc(r12['guard'])
assert intent['copies']==m11 and intent['staging']==m7 and intent['scope']==r11['scope']
assert intent['source']['sha256']=='82ad0d343bf43ba572e6199e143cefdded0edb03d6838a888f8d2344cd3dc6a3'
read(intent['source'])
assert term['created']==birth['original']['created'] and term['pid']==birth['original']['pid']==inside['ordinary_pid']
assert birth['original']['exited']=='0' and int(term['exited'])>int(term['created'])
assert guard['held_at']<birth['observed']<r12['verified_after_terminal']<r12['guard_returned']
items=[intent['program'],m11,m7,updated,intent['experiment'],intent['scope'],r12['intent'],intent['helper'],r7['statement'],*r11['copies']]
assert len(guard['records'])==len({v['identity'] for v in guard['records']})==len(items)==18
for x,v in zip(guard['records'],items):
    assert all(v[k]==x[k] for k in ('path','sha256','bytes')) and x['body_and_EOF_requested']==x['bytes']+1
    read(v)
assert inside['source']==updated and inside['copies']==m11 and not inside['ordinary_remaining']
assert inside['minus_one']=='T20_PARENT_QPC_ALLOWANCE'
assert inside['job_closed'] and inside['file_closed'] and not inside['remaining_handles'] and not inside['close_errors']
assert inside['custody']=={'close_returns':9,'pending':None}
assert inside['job_at_last_query']['active_processes']==inside['job_at_last_query']['total_processes']==0
summary=inside['summary']
assert len(summary['files'])==8 and summary['files'].keys()==before['files'].keys()
assert before['read_requested_bytes']==summary['read_requested_bytes']==72433
assert summary['state_witness_sha256']==before['state_witness_sha256']
copies=set()
for old,new in zip(copy_start['originals'],r11['copies'],strict=True):
    path=Path(new['path'])
    assert len(path.parts)==7 and len(Path(old['path']).parts)==9
    assert read(old)==read(new)
    identity=path.stat().st_ino
    assert identity!=Path(old['path']).stat().st_ino and identity not in copies
    copies.add(identity)
    if path.name=='STATE_WITNESS.json':
        assert str(identity)==summary['state_witness_file_index'] and new['sha256']==summary['state_witness_sha256']
    else:
        cur=summary['files'][path.name]
        assert str(identity)==cur['file_index'] and cur['sha256']==new['sha256']
        assert {**cur,'file_index':before['files'][path.name]['file_index']}==before['files'][path.name]
assert len(copies)==9
assert before['file_io_calls']-summary['file_io_calls']==9*3*(9-7)==54
line,=read(inside['witness']).splitlines()
event=json.loads(line);h=event.pop('sha256')
assert digest(json.dumps(event,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode())==h
assert event['value']==summary and event['stage']=='T20_PHASE_READBACK' and event['seq']==1
sites=inside['io']['callsites']
assert sum(v['attempts']for k,v in sites.items() if '/t20.' in k)==270
for k in ('body','eof','close'):
    v=sites['QPC_SCOPED_COST/t20.file.'+k]
    assert v['successes']==v['attempts']==9
assert sites['QPC_SCOPED_COST/t20.file.eof']['read_returned']==0
assert all(sites['QPC_SCOPED_COST/witness.'+k]['successes']==1 for k in ('write','flush','fsync','close'))
assert inside['io']['totals']['write_accepted']==inside['witness']['bytes']
steps=inside['steps']
assert [r['total'] for r in steps]==[21,21,292,296,300,303,306]
parts={}
for x,y in zip(steps,steps[1:]):
    change=Counter(y['calls'])
    change.subtract(x['calls'])
    assert min(change.values())>=0 and sum(change.values())==y['total']-x['total']
    parts[y['stage']]=dict(+change)
assert parts==dict(admit={},nine=dict(QueryPerformanceCounter=271),append=dict(QueryPerformanceCounter=4),
    pipe_closes=dict(QueryPerformanceCounter=2,CloseHandle=2),job=dict(QueryPerformanceCounter=1,QueryInformationJobObject=2),
    closed=dict(QueryPerformanceCounter=2,CloseHandle=1))
reserved=steps[-2]['total']-steps[0]['total']
assert reserved==282==r7['headroom']['total']
inventory=[make(x) for folder in (d(1411),d(1412))for x in sorted(folder.rglob('*')) if x.is_file()]
data=dict(schema='g2-r47-v1413-t20-same-process/1',anchor=ledger,program=make(Path(__file__)),candidate=m7,
    state='VERIFIED_ACTUAL_T20_NINE_COPIES_AND_EMPTY_JOB',inputs=m11,actual=m12,inventory=inventory,
    terminal=term,exit=0,streams_eof=True,original_closed=True,held_through_exit=len(items),
    inside=inside['summary'],receipt=inside['witness'],original_group_calls=before['file_io_calls'],
    file_calls=summary['file_io_calls'],file_bytes_requested=summary['read_requested_bytes'],file_bytes_returned=r11['bytes'],
    original_closes=inside['custody']['close_returns'],wrapped_by_stage=parts,through_final_job=reserved,
    test_control_only_281=inside['minus_one'],post_job=3,empty_job_members=0,ordinary_remaining=0,
    caveats=['Previously committed model contents only. Nine distinct copies at depth seven. The continuing handle set belongs to the ordinary outer observer. This does not attest new formal test execution.',
      'Final Job was empty and the pipes had no writers. The pre/post-debit comparison excludes staging, wrapper and parent. The minus-one decision uses an isolated counter snapshot.'],
    formal_dispatch_allowed=False,formal_native_starts=0,formal_native_remaining=1,formal_R47_starts=0,automatic_retries=0)
create(HERE/'verified.json',encode(data))
print(make(HERE/'verified.json'),term,len(inventory),parts)
