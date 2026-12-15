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
ledger=checked(ROOT/"G2_V1361_PARTIAL_LEDGER_V1.json","7e307271f5a480f9d87e78d13a773e8a6bed699b2bac2f37950583d05d95679b")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1361'
assert prior['acceptance']['sha256']=='ffdb53bf8b4365c02fd73da677d0837ecbba26bf14bf5229bc71e684bcab43a1'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast,sys
def take(p):return ref(p,p.read_bytes())
def locate(source,key):
    return next(n for n in ast.parse(source).body if getattr(n,'name',None)==key)
scope=checked(HERE/'SCOPE.md','685ffc09faddfb3337d49a94d4283b9fde548b96d8b25d93820b43b92d848686')
script=checked(HERE/'probe.py','c48ce4dc699276a1fc60e432eafa1ad1b827afc97b3518439353b2e2ac01b571')
compile(read(script),'probe.py','exec')
control=checked(ROOT/'G2_V1366_NATIVE_PIPE_ORIGINALS_AND_ALLOCATION_READBACK_V1'/'independent.json','8c4e020fda9d8fad6ecfeddc1daf30e586c4d4bdf56faf4c256b0446b84f6706')
audit=doc(control)
causal=audit['causal']
state=doc(causal)
old=doc(state['source'])
stage=doc(a['native_V1283_to_V1285_simultaneous_P14_source_views']['inputs'])
py=stage['program_inputs'][0]
assert py==doc(stage['updated'][2])['python'] and audit['anchor']==ledger
assert audit['ordinary_remaining']==0 and state['P14']==old['P14']==stage['P14']
for item in stage['program_inputs']:read(item)
old_slots=a['native_joint_bh_owner_reservation']['actual']
keeper=doc(old_slots)['conditional_current_build_account']['existing_native_fixed_slots']['outer_stderr.raw']
assert keeper==409600

source=read(old['verifier']).decode()
env=dict(__file__=__file__,__name__='offline_data')
bootstrap=source[:source.index('frames,received,unpacked=encode_messages()')]+source[source.index('witness='):source.index('artifacts,empty,sigs=archive(')]
exec(compile(bootstrap,'<pinned formats>','exec'),env)
streams=[]
class Retain(env['Sink']):
    def __init__(self):
        super().__init__()
        streams.append(self)
env['Sink']=Retain
ordered=['SOURCE_AND_PLATFORM_LOCK.json','NATIVE_CALL_WITNESS.jsonl','stdout.raw','stderr.raw','PROCESS_AND_JOB_IDENTITIES.json',
    'OWNERSHIP_LEDGER.json','EXIT_AND_CLEANUP.json','PROBE_RECEIPT.json']
assert set(ordered)==set(env['names'])
canonical=env['canonical']
def build(tag,fees):
    counts=iter(fees['prefix'])
    def prefix(r):return [env['record'](r,999)for n in range(next(counts))]
    env['prefix']=prefix
    frames,received,unpacked=env['encode_messages']()
    sent=[block for who,block in frames.values()if who=='P']
    streams.clear()
    env.update(sent=sent,received=received,unpacked=unpacked)
    sizes,_,digests=env['archive'](128000)
    assert digests==fees['file_hashes'] and sizes==fees['files']
    raw={name:f.raw()for name,f in zip(env['names'],streams,strict=True)}
    recorded=tag=='captured'
    if recorded:
        for lane,to_check in (('P_to_H',b''.join(sent)),('H_to_P',b''.join(received)),('H_error',b'')):
            assert read(audit['lanes'][lane]['original'])==to_check
    items=[]
    def send(pkt):items.append(dict(operation='WriteFile',handle=100,requested=len(pkt),returned=len(pkt),
        original_payload_hex=pkt.hex(),last_error=0))
    def get(chunk):items.append(dict(operation='ReadFile',handle=104,requested=len(chunk),returned=len(chunk),
        last_error=0,payload_hex=chunk.hex()))
    for group,pkt in zip(sent,received,strict=True):
        send(group);get(pkt[:4]);get(pkt[4:])
    for h,n in ((104,4),(108,4096)):
        items.append(dict(operation='ReadFile',handle=h,requested=n,returned='UNKNOWN',last_error=109,payload_hex='UNKNOWN'))
    assert len(items)==14
    if recorded:
        actual=doc(doc(audit['source'])['inner'])
        read_rows=doc(actual['receipts']['H_to_P'])['reads']+doc(actual['receipts']['H_error'])['reads']
        for x,y in zip([t for t in items if t['operation']=='ReadFile'],read_rows,strict=True):
            assert x['requested']==y['requested'] and x['last_error']==y['error']
            if y['error']==0:assert digest(bytes.fromhex(x['payload_hex']))==y['sha256'] and x['returned']==y['returned']
    key='OWNERSHIP_LEDGER.json'
    owner=json.loads(raw[key])
    owner['explicit_IO_P']=items
    raw[key]=canonical(owner)
    receipt=json.loads(raw['PROBE_RECEIPT.json'])
    receipt['protocols_before_receipt'][key].update(requested=len(raw[key]),returned=len(raw[key]))
    raw['PROBE_RECEIPT.json']=canonical(receipt)
    raw['io_vectors']=canonical(items)
    chunks=bytearray()
    slots={}
    for name in [*ordered,'io_vectors']:
        data=raw[name]
        slots[name]=dict(bytes=len(data),sha256=digest(data),offset=len(chunks))
        chunks.extend(data)
    assert len(chunks)<2097152
    actual=sum(len(raw[k])for k in ordered)
    lower=4*len(raw['stdout.raw'])+2*sum(len(x)for x in sent)
    return bytes(chunks),dict(slots=slots,source_prefix=fees['prefix'],physical_inputs=recorded,
        modeled_file_requests=actual,upward=len(raw['stdout.raw']),downward=sum(map(len,sent)),diagnostic_content_floor=lower,
        data=ref(HERE/(tag+'.shape.bin'),chunks))
packet={}
for mode,key in [('captured','without_extra_positive_reads'),('corner','causal_upper')]:
    packet[mode]=build(mode,state[key])
request=dict(schema='g2-v1367-physical-input-and-typed-error-serialization/1',fixture_only=True,approved=False,
    anchor=ledger,control=control,scope=scope,script=script,preparation=take(Path(__file__)),reader=stage['P14'],
    python=py['path'],fixed_inputs=stage['program_inputs'],vectors={k:v[1]for k,v in packet.items()},order=ordered,
    outer_comparison=keeper,prior_slots=old_slots,ordinary_quota_each=1,automatic_retries=0,formal_native_starts=0,role_starts=0)
for name,(raw,vec) in packet.items():
    create(Path(vec['data']['path']),raw)
    print(name,len(raw),vec['upward'],vec['diagnostic_content_floor'],vec['modeled_file_requests'])
dest=HERE/'vectors.json'
create(dest,encode(request))
print(take(dest))
