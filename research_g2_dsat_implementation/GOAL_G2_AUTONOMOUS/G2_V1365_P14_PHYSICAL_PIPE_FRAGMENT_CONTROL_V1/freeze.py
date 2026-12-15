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
scope=checked(HERE/'SCOPE.md','943f66a0b264239a06203c5059403bf4c770dba0a2d588fa2f96c908743b974e')
script=checked(HERE/'reader.py','52d61b57a60eb682ef6569668f34b2289bc14f63dc6b4e8bef462a22b486bb80')
compile(read(script),'reader.py','exec')
causal=checked(ROOT/'G2_V1364_P14_CAUSAL_PREFIX_WIDTH_AND_FRAGMENT_BOUNDS_V1'/'causal.json','9e6c1c45e1d60e2eb41e2f40ee78d2d2aedd47cf58efe0913486728522e48621')
state=doc(causal)
old=doc(state['source'])
stage=doc(a['native_V1283_to_V1285_simultaneous_P14_source_views']['inputs'])
assert stage['P14']==state['P14']==old['P14'] and state['anchor']==ledger
py=stage['program_inputs'][0]
assert py==doc(stage['updated'][2])['python']
for f in stage['program_inputs']:read(f)
def locate(source,key):
    return next(n for n in ast.parse(source).body if getattr(n,'name',None)==key)

target=state['without_extra_positive_reads']
source=read(old['verifier']).decode()
env=dict(__file__=__file__,__name__='ordinary_format')
exec(compile(source[:source.index('frames,received,unpacked=encode_messages()')],'<V1363 frozen formats>','exec'),env)
counts=iter(target['prefix'])
def prefix(r):
    n=next(counts)
    return [env['record'](r,999) for _ in range(n)]
env['prefix']=prefix
packets,_,_=env['encode_messages']()
assert len(packets)==14 and target['messages']=={n:len(v)for n,(k,v)in packets.items()}
assert next(counts,None) is None
cases=[['P_to_H','whole',['P_BOOT','P_RESUME_L','P_RESUME_W','P_ARM']],
       ['H_to_L','whole',['H_BOOT_L','H_FORWARD_W']],['L_to_W','whole',['L_BOOT_W']],
       ['W_to_L','whole',['W_READY']],['L_to_H','whole',['L_CHILD','L_RELAY_W']],
       ['H_to_P','whole',['H_CHILD','H_RELAY_L','H_RELAY_W','H_BARRIER']],
       ['W_error','empty',[]],['L_error','empty',[]],['H_error','empty',[]],
       ['W_boot_split','split',['L_BOOT_W']],['W_boot_cut','cut',['L_BOOT_W']]]
assert sorted(q for _,mode,items in cases[:6] for q in items)==sorted(packets)
stream=bytearray()
meta={}
for k,(owner,chunk) in packets.items():
    meta[k]=dict(sender=owner,offset=len(stream),bytes=len(chunk),sha256=digest(chunk))
    stream.extend(chunk)
assert len(stream)==sum(target['writes'].values()) and all(len(chunk)<=65540 for _,chunk in packets.values())
assert bytes(stream).count(b'formal_approved_resources')==0
body=HERE/'synthetic_frames.bin'
plan=HERE/'pipe_inputs.json'
request=dict(schema='g2-v1365-data-only-pipe/1',fixture_only=True,causal=causal,anchor=ledger,
    fixture=ref(body,stream),reader=old['P14'],frames=meta,cases=cases,python=py['path'],fixed_inputs=stage['program_inputs'],
    script=script,scope=scope,preparation=take(Path(__file__)),formal_native_starts=0,role_starts=0,ordinary_processes=1,
    approved=False,automatic_retries=0)
create(body,bytes(stream))
create(plan,encode(request))
print(take(plan),take(body),len(meta),len(cases))
