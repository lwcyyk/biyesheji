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
ledger=checked(ROOT/"G2_V1420_PARTIAL_LEDGER_V1.json","918ea82ca61d1e296a5adab61458eae06054b4779ea7eb53c0f3d17e53986655")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1420'
assert prior['acceptance']['sha256']=='e5687ae688384f7991a9a1e02635a2a2b63e4e0f768b1d805dd0aa1e8909086d'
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
order=acc('native_V1342')
content=acc('native_V1347')
fields=acc('native_V1351')
requests=acc('native_V1362')
pairs=acc('native_V1363')

z=doc(order['installed_floor'])
decision=doc(z['decision'])
request=doc(z['request'])
plan=doc(z['policy'])
comparison=doc(z['comparison'])

vx=doc(doc(doc(comparison['reference'])['reference'])['baseline'])
build=doc(a['native_issuer_trace_guard_successor']['native_same_build'])
srcs=vx['sources'] if type(vx['sources'])is list else list(vx['sources'].values())
keeperref,=[y for y in srcs if y['path'].endswith('.h')]
kh=read(keeperref).decode()

snap={str(Path(it['candidate']['path']).relative_to(d(971)/'CANDIDATE')).replace(chr(92),'/'):it['candidate']for it in build['staged_sources']}
def native(k):return read(snap[k]).decode()
slots=doc(srcs[4])['conditional_current_build_account']['existing_native_fixed_slots']

p=read(z['installed']['P']).decode()
block=acc('native_V1367')
sync=doc(block['independent'])

reference=doc(block['input_data'])
assert sync['fixture']==block['input_data'] and reference['reader']==z['installed']['P']
run6=doc(requests['source'])
normal=doc(pairs['normal'])
causal=doc(pairs['causal'])
assert pairs['base']==causal['without_extra_positive_reads'] and pairs['ordered_upper']==causal['causal_upper']
assert normal['P14']==causal['P14']==z['installed']['P']
assert run6['manager']==z['installed']['Manager'] and run6['binder']==z['installed']['Binder']
assert run6['selected']['installed_manager_with_ack']==z['manager']['mandatory']+1==1089537
assert run6['selected']['ceiling']==order['contract']['global_limit']==2097152
assert decision['CC01_USER_DECISION']=='APPROVE' and decision['original_lossless_obligations_preserved']
def extract(vector):
    whole=read(vector['data'])
    result={}
    pos=0
    for k,d in vector['slots'].items():
        assert pos==d['offset']
        result[k]=whole[pos:pos+d['bytes']]
        pos+=d['bytes']
        assert digest(result[k])==d['sha256']
    assert pos==len(whole)
    return result

import copy
fn={}
pt=ast.parse(p)
exec(compile(ast.Module([pick(pt,'canonical')],type_ignores=[]),'<canonical>','exec'),dict(json=json),fn)
canonical=fn['canonical']
U64,U32=2**64-1,2**32-1
groups={}
for tag,shape in [('captured',pairs['base']),('corner',pairs['ordered_upper'])]:
    vector=reference['vectors'][tag];x=extract(vector);meas=sync['cases'][tag]
    assert meas['exit']==1 and meas['receipt_protocol']=='UNKNOWN'
    observed=doc(meas['stdout'])
    assert set(x)==set(shape['files'])|{'io_vectors'}
    for k,item in observed['files'].items():
        assert len(x[k])==item['width'] and digest(x[k])==item['digest'] and item['closed']
    ledger_name='OWNERSHIP_LEDGER.json'
    owner=json.loads(x[ledger_name])
    io=owner['explicit_IO_P']
    assert len(io)==14 and canonical(io)==x['io_vectors'] and canonical(owner)==x[ledger_name]
    sent=[q['original_payload_hex']for q in io if q['operation']=='WriteFile']
    reads=[q['payload_hex']for q in io if q['operation']=='ReadFile' and q['returned']!='UNKNOWN']
    assert len(sent)==4 and len(reads)==8
    received=[reads[i]+reads[i+1]for i in range(0,8,2)]
    assert bytes.fromhex(''.join(received))==x['stdout.raw']
    assert sum(len(q)//2 for q in sent)==3559
    rx=[dict(operation='ReadFile',handle=U64,requested=U32,returned=U32,last_error=U32,payload_hex='UNKNOWN')for _ in range(236)]
    for item,b in zip(rx[:4],received,strict=True):item['payload_hex']+=b
    tx=[dict(operation='WriteFile',handle=U64,requested=U32,returned=U32,original_payload_hex=b,last_error=U32) for b in sent]
    old=rx+tx
    check=canonical({**owner,'explicit_IO_P':old})
    assert len(check)==shape['files'][ledger_name] and digest(check)==shape['file_hashes'][ledger_name]
    receipt=json.loads(x['PROBE_RECEIPT.json'])
    restored=copy.deepcopy(receipt)
    restored['protocols_before_receipt'][ledger_name].update(requested=len(check),returned=len(check))
    assert digest(canonical(restored))==shape['file_hashes']['PROBE_RECEIPT.json']
    for k,n in shape['files'].items():
        if k not in (ledger_name,'PROBE_RECEIPT.json'):assert n==len(x[k]) and digest(x[k])==shape['file_hashes'][k]
    more=sum(len(canonical(r)) for r in rx[10:])
    assert len(set(canonical(r)for r in rx[10:]))==1
    assert len(canonical(old))-len(canonical(io))==len(check)-len(x[ledger_name])==34049
    assert len(canonical(io))==sum(len(canonical(row))for row in io)+2
    groups[tag]=dict(seven=meas['selected_seven'],total=meas['files_total'],model_ledger=len(check),data_ledger=len(x[ledger_name]),
        model_io=len(canonical(old)),fixture_io=len(canonical(io)),extra_226_placeholder_rows=more,
        other_delta=34049-more,body_bytes_unchanged=len(x['stdout.raw'])+3559,
        after_receipt_status=meas['receipt_protocol'])

    # Group widths by operation. Payload characters total the same in both rows.
    retained=rx[:10]+tx
    fixture_reads=[r for r in io if r['operation']=='ReadFile']
    fixture_writes=[r for r in io if r['operation']=='WriteFile']
    rdelta=len(canonical(rx[:10]))-len(canonical(fixture_reads))
    wdelta=len(canonical(tx))-len(canonical(fixture_writes))
    def scalar_bytes(rows):
        return sum(len(str(x[k])) for x in rows for k in ('handle','requested','returned','last_error'))
    metadata=scalar_bytes(retained)-scalar_bytes(io)
    # In the control two returned fields are quoted strings, two payloads are UNKNOWN.
    assert rdelta+wdelta==601==metadata-4+8*len('UNKNOWN')
    assert sum(len(canonical(row))for row in rx[10:])==226*148
    assert meas['files_total']==sum(len(x[name]) for name in shape['files'])
    assert meas['selected_seven']==meas['files_total']-len(x['SOURCE_AND_PLATFORM_LOCK.json'])
    groups[tag].update(read_delta=rdelta,write_delta=wdelta,scalar_text_delta=metadata,
       string_delimiters_delta=-4,extra_unknown_chars=56,hash_matches_after_reconstruction=8,
       input=vector['data'],failure_stdout=meas['stdout'],failure_stderr=meas['stderr'])
    read(meas['stderr'])
scope=checked(HERE/'SCOPE.md','9e7982ee5db1263cda993db155e41d074e0fcf8b42d47dcf9e3cd7c4972f86e6')
assert normal['assumed_version_escaped']==128 and not normal['formal_dispatch_allowed']
for q in (normal['verifier'],causal['program'],reference['preparation'],sync['program']):read(q)
r=dict(schema='g2-v1421-owner-data-join/1',anchor=ledger,scope=scope,program=make(Path(__file__)),source=z['installed']['P'],
    normal=pairs['normal'],prior=pairs['causal'],inputs=block['input_data'],readback=block['independent'],groups=groups,
    limits=['The 240-row control contains conservative placeholders, including UNKNOWN concatenated with data. The 14-row version has 8 positive reads, 2 broken-pipe rows and 4 writes. The total difference is not a general cost credit.',
     'The original sync failures are unchanged. Both reconstructed sets are the data shapes of an earlier model. Neither replaces a file or starts roles.'],
    formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,formal_approved_resources=a['formal_approved_resources'],
    new_role_starts=0,protected_writes=0,actual_formal_overrun='UNKNOWN')
create(HERE/'paired.json',encode(r))
print(make(HERE/'paired.json'),rdelta,wdelta,metadata)
