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
ledger=checked(ROOT/"G2_V1415_PARTIAL_LEDGER_V1.json","3afd4d8b72ee18bc9c27963caacd6dc9244ba13853ae8b2abb961b19b6c5614c")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1415'
assert prior['acceptance']['sha256']=='15cde9b3132ecb251e9471e28b39918598b8c8028075a93aa22af288e33faa09'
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
idx=doc(a['thesis_V1414_R47_wait_and_headroom']['index'])
assert idx['links']==13
v=idx['refs']
r7=doc(v['V1407'])
r10=doc(v['V1410'])
r13=doc(v['V1413'])
assert r7['candidate']==idx['checkers']['source']
u=read(r7['candidate']).decode()
tree=ast.parse(u)
drv=read(r7['driver']).decode()
trial=r10['limits_by_call_cap']['8704']

m16=checked(d(1416)/'outside.actual.json','2602da4cb12743de01084185391bde1167443bba94a2a7eadcca087fb764b114')
o=doc(m16)
out=doc(o['receipt'])
cases=[doc(r)for r in out['cases']]

import base64
assert o['anchor']==ledger and o['state']=='ORDINARY_FRAGMENT_BATCH_CLOSED'
assert o['original_close_returned'] and o['pipes_read_to_end'] and not o['late']
assert not o['exit'] and read(o['stderr'])==b'' and doc(o['stdout'])['receipt']==o['receipt']
birth=doc(o['start']);term=o['terminal'];intent=doc(o['intent']);guard=doc(o['guard'])
assert intent['staging']==v['V1407'] and intent['scope']==out['scope']
assert intent['source']['sha256']=='99c0694eb7945617b22dc2d44339e9da2bbc5f8cb7019a09e8b3a1a23f17bf0f'
assert intent['experiment']['sha256']=='a79122e6e959d82086cab9ba2fec6e4e92b762139aa96f17a64fb0230a2e8cf5'
read(intent['source'])
assert term['created']==birth['original']['created'] and term['pid']==birth['original']['pid']==out['ordinary_pid']
assert birth['original']['exited']=='0' and int(term['exited'])>int(term['created'])
assert guard['held_at']<birth['observed']<o['verified_after_terminal']<o['guard_returned']
items=[intent['program'],v['V1407'],r7['candidate'],intent['experiment'],intent['scope'],o['intent'],intent['helper'],r7['statement']]
assert len(guard['records'])==len({p['identity'] for p in guard['records']})==len(items)==8
for x,y in zip(guard['records'],items):
    assert all(y[k]==x[k] for k in ('path','sha256','bytes')) and x['body_and_EOF_requested']==x['bytes']+1
    read(y)
assert not out['formal_starts'] and not o['ordinary_remaining'] and not out['automatic_retries']
assert [x['name']for x in cases]==['bulk','paced','failure_tail']
plan=json.loads(at(1416,'inside.intent.json'))
def wire(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode()
def unpack(case):
    assert case['source']==r7['candidate'] and case['file_closed'] and not case['close_errors'] and not case['pipes_remaining']
    assert case['clock_hz']==10_000_000 and sum(case['calls'].values())==case['steps'][-1]['total']
    lanes=('stdout','stderr')
    raw={k:bytearray() for k in lanes};width={k:[]for k in lanes};last={};chain='0'*64
    body=read(case['witness'])
    buffers=case['producer']['capacities']
    assert all(x['incoming']==16384 and x['flags']==1 for x in buffers)
    assert len(buffers)==2
    assert case['steps'][-1]['eof']==dict(stdout=True,stderr=True)
    assert case['steps'][-1]['committed']==len(body)==case['io']['totals']['write_accepted']
    for ordinal,line in enumerate(body.splitlines(keepends=True),1):
        r=json.loads(line)
        assert wire(r)+b'\n'==line
        assert r['schema']=='r45-supervisor-witness/1' and r['seq']==ordinal and r['previous_sha256']==chain
        tag=r.pop('sha256')
        chain=digest(wire(r))
        assert chain==tag
        lane=lanes[(ordinal-1)%2]
        assert r['stage']=='CHILD_'+lane.upper()
        data=base64.b64decode(r['value']['base64'],validate=True)
        assert 0<len(data)==r['value']['raw_bytes']
        raw[lane]+=data
        width[lane].append(len(data))
        last[lane]=ordinal
    n=sum(map(len,width.values()))
    assert n==case['producer']['writes']==case['calls']['ReadFile']
    assert case['producer']['written']==case['io']['totals']['read_returned']==24576
    assert case['io']['totals']['read_requested']==24576
    for k in ('write','flush','fsync'):
        row=case['io']['callsites']['QPC_SCOPED_COST/witness.'+k]
        assert row['attempts']==row['successes']==n
    for i,lane in enumerate(lanes):
        part=case['prefix'][lane]
        assert raw[lane]==bytes((j if i==0 else 255-j) for j in range(256))*(64 if i==0 else 32)
        assert width[lane]==([1]*230+[len(raw[lane])-230] if case['name']=='paced' else [len(raw[lane])])
        assert part['pending'] is None
        assert part['witness_committed']==dict(bytes=len(raw[lane]),frames=len(width[lane]),sha256=digest(raw[lane]),last_witness_seq=last[lane])
        assert digest(raw[lane])==plan['body_sha256'][i]==part['read_sha256']==part['accepted_sha256']==part['persisted_sha256']
    return dict(name=case['name'],producer_writes=case['producer']['writes'],checks=case['producer']['query'],
          calls=sum(case['calls'].values()),peek=case['calls']['PeekNamedPipe'],fsync=n,frames=n,witness_bytes=len(body),
          lengths=[len(raw[k])for k in lanes],lane_digests=plan['body_sha256'],chain_end=chain,eof=[True,True],
          live_calls=case['steps'][1]['total']-case['steps'][0]['total'],
          settle_calls=case['steps'][3]['total']-case['steps'][2]['total'])
rows=[unpack(x) for x in cases]
assert rows[0]['chain_end']==rows[2]['chain_end']
assert [x['calls']for x in rows]==[43,4183,44]
assert [x['frames']for x in rows]==[2,462,2] and rows[1]['live_calls']==115*36
diff={k:rows[1][k]-rows[0][k] for k in ('frames','calls','witness_bytes','producer_writes')}
assert diff==dict(frames=460,calls=4140,witness_bytes=124400,producer_writes=460)
inventory=[make(p) for p in sorted(d(1416).rglob('*'))if p.is_file()]
assert len(inventory)==17
result=dict(schema='g2-r47-pipe-windows/1',anchor=ledger,actual=m16,program=make(Path(__file__)),source=r7['candidate'],
   terminal=term,exit=0,closed=True,streams_eof=True,inventory=inventory,held=8,rows=rows,difference=diff,
   caps='two scans, 16384 per buffer and chunk. Internal interval calls and fsync only. Producer writes and queries separate.',
   limits=['In-process producer paced before each Peek. The cycles were compressed and no Driver or Job was run.',
     'The failure-tail test used a fixture terminal flag, the original terminal-drain method and real closed writers. No claim of a verified child exit on either pipe.'],
   formal_native_starts=0,formal_native_remaining=1,formal_R47_starts=0,formal_dispatch_allowed=False,ordinary_remaining=0,automatic_retries=0)
create(HERE/'reconstruction.json',encode(result))
print(make(HERE/'reconstruction.json'),diff)
