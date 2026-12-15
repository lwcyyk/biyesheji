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
ledger=checked(ROOT/"G2_V1370_PARTIAL_LEDGER_V1.json","2dad73affe8c5fa83fc46018ba8806b03422e00580ab462f71407bafa1032e25")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1370'
assert prior['acceptance']['sha256']=='8793ea7bfb4e70d4536b245025ae4105904ec542a1ef0cc1d5fbd0e56decc802'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
def acc(key):
    x,=[t for k,t in a.items() if key in k]
    return x
def d(n):
    p,=[p for p in ROOT.glob('G2_V'+str(n)+'_*') if p.is_dir()]
    return p
def at(v,name):return (d(v)/name).read_text('utf8')
def make(p):return ref(p,p.read_bytes())
def show(s,i,j):print('\n'.join(f'{n} {t[:190]}' for n,t in enumerate(s.splitlines(),1)if i<=n<=j))
def match(s,terms,lim=13):return [(i,t.strip()[:140])for i,t in enumerate(s.splitlines(),1) if any(k in t for k in terms)][:lim]
def functions(s):return [(x.lineno,x.name)for x in ast.walk(ast.parse(s)) if isinstance(x,(ast.FunctionDef,ast.ClassDef))]

j=acc("r56_V1336")
cat=doc(j['catalogue'])
candidate=doc(j['candidate'])
files={Path(r['path']).name:r for r in candidate['files']}
def code(name):return read(files[name+'.py']).decode()
Ldr,WH,W,Rp=[code(n) for n in ['direct_loader','trusted_h','targeted_validator','root_provider']]
pr=acc("r56_V1310")
win=doc(pr['inputs'])

corrected=acc("r56_V1355")
book=doc(corrected["catalogue"])
prior_group=acc("r56_V1357")
records=doc(prior_group["ordinary"])
roster=doc(doc(corrected["actual"])["originals"])[:111]
assert len(roster)==111 and sum(t['bytes']+1 for t in roster)==24732458

import sys
window=ROOT/'G2_V1380_R56_FROZEN_PROVIDER_LIVE_WINDOW_V1'
scope=checked(window/'SCOPE.md','590b56f283e085c7b7254abeed7f2c788e01d9956083e410b8d2b34afbf09fc3')
script=checked(window/'probe.py','f9cd33a0a509ab37a4bc1f6c3c6398b88eac1a4f195de804bb433b5adc45ad1b')
current=checked(ROOT/'G2_V1379_R56_DRIVER_ORIGIN_AND_REVISED_PRICING_V1'/'independent.json','c1edcdf317f796a75f5f2e3563b22cea6656cbf646b5095ff22cad9d7344d12d')
revised=doc(current)
rows=revised['current_physical']
assert revised['anchor']==ledger and len(rows)==114 and revised['ordinary_remaining']==0
assert not doc(revised['candidate'])['approved']
previous=doc(revised['previous_failure'])
initial=doc(doc(previous['actual'])['ready'])['initial']
assert len(initial)==17 and revised['image']in initial
assert all(r in doc(revised['candidate'])['local']['W'] for r in initial)
abi=files['g2_platform_abi.cp312-win_amd64.pyd']
verifier=files['serial_image_consumer.py']
assert verifier['sha256']=='e1f143c0961a0ee1f4e63889990e6b51a3a26743508c86730aa5b88bc1108ebf'
assert abi['sha256']=='6958505a12a4ed288a32a346cf2ae9a437c72d8d1a1a69728e55e09e6da62079'
assert next(x for x in initial if x['path']==abi['path'])['sha256']==abi['sha256']
helper=win['helper']
assert helper['sha256']=='a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c'
assert win['owner']['sha256']=='e0feed5c58d7abce2d7689d5e2c5c604282f83e2dd8b17eb4ee2e2bf750f4beb'
def method(src,key):return next(n for n in ast.parse(src).body if getattr(n,'name',None)==key)

folder=window/'actual'
source=checked(folder/'outside.actual.json','df44bac365c7935b523ddbaa013e14b8595515b6e73b237fb87a33d392e32928')
result=doc(source)
ticket=doc(result['intent'])
terminal=doc(result['terminal'])
born=doc(terminal['birth'])
r=doc(terminal['stdout'])
cfg=doc(born['request']['cfg'])

assert result['state']=='ORDINARY_LIVE_PROVIDER_OBSERVATIONS_CAPTURED'
assert ticket['anchor']==ledger and result['anchor']==ledger and ticket['inventory']==current
assert ticket['owner']['sha256']=='d92c49f89b1155a6e8adbc9bffbc4f4290aca7558cf3f24d6a63ecd18f8c0e5a'
assert ticket['probe']==script and ticket['scope']==scope
assert not any(result[k]for k in ('ordinary_remaining','role_starts','protected_writes','formal_dispatch_allowed','formal_native_starts','formal_R56_starts','automatic_retries'))
assert terminal['closed'] and not terminal['late'] and terminal['exit']==0 and all(terminal['eof'].values()) and not read(terminal['stderr'])
assert born['request']==r['request'] and born['origin']==result['intent'] and born['request']['pid']==terminal['original']['pid']
assert born['request']['parent']==ticket['holder']['pid'] and born['original']=={**terminal['original'],'exited':'0'}
assert int(terminal['original']['exited'])>int(terminal['original']['created'])
assert ticket['start']<=result['ready']<born['at']<r['initial']['at']<=r['import_begin']<r['import_end']<=r['terminal']['at']
assert r['terminal']['at']<=terminal['at']<=result['rechecked_at']<=result['end']<ticket['end']
held=doc(result['originals'])
assert result['held']==result['released']==len(held)==len({t['identity']for t in held})==122
for row in held:
    p=Path(row['path']);v=p.read_bytes()
    assert p.resolve()==p and p.stat().st_nlink==row['links']
    assert len(v)==row['bytes'] and digest(v)==row['sha256'] and row['body_and_EOF_requested']==len(v)+1
for i,o in zip(held[:114],rows,strict=True):
    assert all(i[k]==o[k]for k in ('path','identity','sha256','bytes','links'))
assert cfg['initial']==initial and cfg['verifier']==verifier and cfg['abi']==abi and cfg['inputs']==revised['identity_rows']
assert cfg['dll']==revised['image'] and not cfg['approved'] and cfg['only_self']
assert r['same_provider'] and not r['prior'] and not r['role_starts']
provider=cfg['dll'];desired={t['path']:t['identity']for t in initial}
for phase in ('initial','terminal'):
    step=r[phase]['checked']
    assert r[phase]['provider']==provider['path']
    assert step['acquired_leases']==len(step['matched'])==17 and step['all_leases_closed'] and step['local_mapped_source_handle_peak']==2
    assert {t['path']:t['identity']for t in step['matched']}==desired
    assert all(t['status']==0 and t['lease_closed'] for t in step['matched'])
    assert step['explicit_full_body_read_requests']==0 and step['named_native_calls']==206 and step['named_native_metadata_requests']==41500
assert result['providers']==r['modules'] and set(r['modules'])=={'base64','struct','importlib.machinery'}
paths={t['path']:t for t in cfg['inputs']}
summaries={}
for k,item in r['modules'].items():
    old=revised['provider_metadata'][k]
    assert item['path']==old['path'] and item['origin']==old['provider'] and item['loader']==old['loader']
    assert item['path']in paths and item['code_equal'] and item['matching_events']==1
    assert r['executed'].count(item['exec_name'])==1 and r['loaded'].count(k)==1
    sig=item['observed_marshal_v2']
    assert len(sig)==64 and int(sig,16)>0
    if k=='importlib.machinery':
        assert item['frozen'] and item['origin']=='frozen' and item['exec_name']=='<frozen importlib.machinery>'
        assert item['explicit_file_opens']==0 and item['path']not in r['opened']
        assert sig==item['loader_marshal_v2']==item['frozen_marshal_v2']
    else:
        assert not item['frozen'] and item['origin']==item['exec_name']==item['path']
        assert item['explicit_file_opens']==r['opened'].count(item['path'])==1
        assert item['verified_source']==paths[item['path']] and sig==item['current_source_marshal_v2']
    summaries[k]=dict(provider=item['origin'],loader=item['loader'],record=paths[item['path']],code_digest=sig,opens=item['explicit_file_opens'])
assert len(r['executed'])==3
assert len(r['opened'])==4 and sum(p.endswith('.pyc')for p in r['opened'])==2
assert all(x['path']in {t['path']for t in doc(revised['candidate'])['local']['W']}for x in paths.values())
assert r['initial']['checked']['matched']==r['terminal']['checked']['matched']
inventory=[make(q)for q in sorted(folder.iterdir())]
assert len(inventory)==8
report=dict(schema='g2-v1381-cp312-module-provider/1',state='ORDINARY_PROVIDER_AND_LIVE_ORIGINALS_JOINED',anchor=ledger,
    actual=source,verifier=make(Path(__file__)),caller=ticket['owner'],component=script,scope=scope,
    previous=current,catalogue=revised['candidate'],inventory=inventory,held_originals=result['originals'],held=result['held'],released=result['released'],
    terminal=result['terminal'],original=terminal['original'],exit=terminal['exit'],eof=terminal['eof'],
    import_ns=r['import_end']-r['import_begin'],dll=provider,metadata=summaries,observed_events=r['executed'],
    phases={k:r[k]['checked']['matched'] for k in ('initial','terminal')},
    named_activity={'mapping_calls':206*2,'metadata':41500*2,'separate_provider_calls':4,
       'separate_provider_path_request':4096,'serial_sources_opened':34,'peak_borrowed_handles':2},
    limits=['Only this ordinary interpreter and only the three library imports. No historical authorization or retroactive custody. The Python open audit covers the import interval only and is not an operating-system read trace.',
       'A code object matched the interpreter frozen interface and the loader under the recorded CPython build. Mapped backing was checked at two discrete instants, not across an authorized W lifetime.',
       'The identity observations, delivery file and provider calls are separately scoped. They do not supply the full R2, R5, R8 or all test paths.'],
    formal_approved_resources=a['formal_approved_resources'],formal_native_starts=0,formal_native_remaining=1,formal_R56_starts=0,
    ordinary_remaining=0,automatic_retries=0,role_starts=0,protected_writes=0,formal_dispatch_allowed=False,actual_formal_overrun='UNKNOWN')
out=HERE/'independent.json'
create(out,encode(report))
print(make(out),report['import_ns'],len(desired))
