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
ledger=checked(ROOT/"G2_V1350_PARTIAL_LEDGER_V1.json","20d873d67cfcd5c4c3ad309b3942236b58c3060aca1ec3b7fefd0da7f795f498")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1350'
assert prior['acceptance']['sha256']=='55ed3fb7d96d22b59b93590b5ccc52eb5201c9d155936a46284b31b6bf99141d'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
def acc(term):
    value,=[x for k,x in a.items() if term in k]
    return value
def make(p):return ref(p,p.read_bytes())

j=acc("r56_V1336")
cat=doc(j['catalogue'])
candidate=doc(j['candidate'])
files={Path(r['path']).name:r for r in candidate['files']}
def code(name):return read(files[name+'.py']).decode()
Ldr,WH,W,Rp=[code(n) for n in ['direct_loader','trusted_h','targeted_validator','root_provider']]
pr=acc("r56_V1310")
win=doc(pr['inputs'])

diagnostic=checked(ROOT/'G2_V1354_R56_H_ORIGIN_DIGEST_RECONSTRUCTION_V1'/'independent.json','7a52aef7e0fdaeb098a0581f21ffe5f2c52bc1120deab01b1888dac9cc999691')
failure=doc(diagnostic)
assert failure['state']=='UNKNOWN_NO_RETRY' and not failure['ordinary_remaining']
run=doc(failure['receipt'])
old=doc(run['intent'])
basis=doc(old['inputs'])
assert basis['build']==j['candidate'] and basis['catalogue']==j['catalogue']
new_path=Path(failure['new_module'][1])
cache_path=Path(failure['new_module'][2])
assert new_path==Path(win['python']).parent/'Lib'/'encodings'/'utf_16_le.py' and not cache_path.exists()
assert new_path.is_file() and new_path.stat().st_nlink==1 and not new_path.lstat().st_file_attributes&0x400
extractor=doc(doc(j['actual'])['spec'])['extractor']
assert extractor['sha256']=='919eec8caf1c5a70265ca3c93a5dfcd74daef26df3d4b582cf8aafae0fdab0d0'

batch=checked(ROOT/'G2_V1355_R56_CODEC_INPUT_ONLY_V1'/'actual'/'outside.actual.json','1084b6d84decea59f661a2ed0ed698c6148650fa4cf407cd18b8b75819be04b2')
r=doc(batch)
assert r['state']=='OFFLINE_H_TABLE_AND_CODEC_SELECTED_READERS_ONLY' and r['ordinary_remaining']==0
assert not any(r[k] for k in ['automatic_retries','formal_R56_starts','formal_native_starts','protected_writes','role_starts','formal_dispatch_allowed'])
allfiles=[make(x) for x in sorted(Path(batch['path']).parent.iterdir())]
assert len(allfiles)==8
start=doc(r['intent'])
assert start['anchor']==ledger and start['reader']['sha256']=='a06f5eb62fd2e2d1db22f17974becbd89134d330e937eb9bbd36f6c85e0c4f7a'
for i in ('reader','scope','owner'):
    read(start[i])
    allfiles.append(start[i])
terminal=doc(r['terminal']);born=doc(terminal['birth'])
assert terminal['exit']==0 and terminal['closed'] and not terminal['late'] and terminal['eof']=={'stdout':True,'stderr':True} and not read(terminal['stderr'])
orig=terminal['original']
assert int(orig['exited'])>int(orig['created']) and {**orig,'exited':'0'}==born['original']
assert start['started']<r['ready_ns']<born['at']<terminal['at']<=r['last_check_ns']<r['closed_ns']<start['deadline']
assert born['request']['parent']==start['parent']['pid'] and born['request']['pid']==orig['pid']
conf=doc(born['request']['inputs'])
ans=doc(terminal['stdout'])
assert ans['inputs']==born['request'] and not ans['formal_role_starts'] and ans['codec']==failure['new_module']
assert new_path in map(Path,ans['opened']) and conf['tables']==failure['reconstruction']
codec=r['source']
assert codec==conf['source'] and new_path==Path(codec['path']) and codec['bytes']==1037
read(codec)
originals=doc(r['originals'])
assert r['held']==r['released']==len(originals)==len({x['identity'] for x in originals})==124
assert all(t['body_and_EOF_requested']==t['bytes']+1 for t in originals)
assert all(all(t[k]==v for k,v in q.items()) for t,q in zip(originals[:110],basis['originals'],strict=True))
assert all(originals[110][k]==v for k,v in codec.items())
for t in originals:
    p=Path(t['path']);obs=make(p)
    assert p==Path(obs['path']) and obs['sha256']==t['sha256'] and obs['bytes']==t['bytes']
assert {q['identity'] for q in originals[:111]}=={t['identity']for t in basis['originals']}|{codec['identity']}
assert all(str(new_path)!=z['path']for v in cat['local'].values()for z in v)
for role in 'HLW':
    probes=ans['checks'][role]
    denial='RUNTIME_ORIGIN_UNKNOWN' if role=='H' else 'IMPORTED_ORIGIN_NOT_PINNED'
    assert all(probes[k]['reason']==denial for k in ('current','wrong_path','unlisted'))
    assert all(probes[k]==dict(reason=None,cache_calls=n) for k,n in [('initial',46),('amended_initial',46),('amended',47)])
    assert ans['reader'][role]==dict(requests=1038,calls=11,sites=['lstat']*6+['stat','read.open','read','read.close','stat'])
assert ans['reader']==r['measured']
new={k:{role:[*records,codec]for role,records in cat[k].items()}for k in ('local','proposed')}
counts={k:len(v) for k,v in new['local'].items()}
assert counts==dict(ROOT=92,H=96,L=102,W=102)
for group in new.values():
    for key,rows in group.items():
        assert len(rows)==len({x['path'].casefold() for x in rows})==counts[key]
        assert sum(x['bytes']for x in rows)<=33554432
        if key in ('L','W'):assert all(x in rows for x in next(ast.literal_eval(n.value) for n in ast.parse(W).body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id','')=='T01_FIXED_SOURCES').values())
assert set(new['proposed'])==set(new['local'])

# Repeat only the arithmetic of the pinned ROOT slot gate with one additional local file.
import threading
from types import SimpleNamespace as NS
def method(src,key):
    return next(n for n in ast.parse(src).body if getattr(n,'name',None)==key)
v13=acc('r56_V1313')
study=doc(v13['proof'])
verifier=read(v13['checker'])
assert v13['checker']['sha256']=='5b9c43f18144d20ba27763841b4e52e57ee47320decc33cf6352d77640f699e5'
prior_files={Path(t['path']).name:t for t in doc(pr['source'])['files']}
assert read(prior_files['root_provider.py']).decode().replace('G2_R56_DIRECT_SOURCE_V1302','G2_R56_DIRECT_SOURCE_V1337')==Rp
for k in ('file_facade.py','direct_sdk.py','shared_runtime_catalogue.py'):
    assert files[k]['sha256']==prior_files[k]['sha256']
env=dict(threading=threading)
exec(compile(ast.Module([method(Rp,k) for k in ('need','Bridge','joint_named_read_snapshot')],type_ignores=[]),'<slot counters>','exec'),env)
exec(compile(ast.Module([method(verifier,k) for k in ('replay','price','sums')],type_ignores=[]),'<arithmetic>','exec'),globals())
def projected(path):
    p=Path(path)
    return Path(files[p.name]['future_path']) if p.parent==Path(files['root_provider.py']['path']).parent else p
catalog={projected(t['path']):t for t in originals[:111]}
assert len(catalog)==111
paths={'SELF':projected(files['root_provider.py']['path'])}
paths['ROOT']=paths['SELF'].parent
assert len(paths['ROOT'].parents)==2 and str(paths['ROOT']) in Rp
root_items=[projected(t['path']) for t in new['local']['ROOT'] if t not in basis['initial']]
assert len(root_items)==75 and root_items.count(paths['SELF'])==1 and root_items[-1]==new_path
assert set(root_items)==set(Path(t['projected_path'].replace('_V1302','_V1337'))for t in study['profile'])|{new_path}
assert all(catalog[p]['links']==1 for p in root_items)
controls={}
for carrier,n in ((False,104),(True,105)):
    cases=[replay(x,carrier) for x in range(1,n+2)]
    assert all(z['status']=='REFUSED' for z in cases[:n-1]) and all(z['status']=='PREFIX_SLOT_CHECK_ONLY' for z in cases[n-1:])
    assert cases[-3]['last_step']=='pre_consumption_check' and replay(n,carrier,9)['status']=='REFUSED'
    label='carrier' if carrier else 'fixed_argument'
    assert study['conditions'][label]['minimum']==n-1
    controls[label]=dict(old=n-1,minimum=n,exact=cases[n-1],one_short=cases[n-2],tested=len(cases))
fixed=[price(Path(z['projected_path'].replace('_V1302','_V1337')),z['kind']) for z in study['sources']]
runtime=[price(p,'same_original' if p==paths['SELF'] else 'hash_and_pin') for p in root_items]
runtime_cost=sums(runtime);fixed_cost=sums(fixed)
model=study['read_model']
assert sums(runtime[:-1])==model['root_profile']
assert fixed_cost['selected_requests']==model['manifest_inputs']['selected_requests']-16
assert runtime[-1]['body_and_eof']==codec['bytes']+1
# Replace the three old partial reads by the V1338 selected sites. Every artifact read already in old W stays counted once.
pricing=doc(doc(doc(j['actual'])['terminal'])['stdout'])
cases={z['role']:z for z in pricing['cases'] if z['edition']=='new'}
history=doc(pr['actual'])
before={role:doc(history['reports'][role+'.actual.json']) for role in ('ROOT','H','L','W')}
after={}
for role,q in cases.items():
    red=before[role]
    assert sum(x['requested'] for x in q['items'])==q['total']['read_bytes']
    nonshared=sum(x['requested'] for x in q['items'] if x['phase']=='nonshared')
    assert nonshared==sum(z['bytes']+1 for z in cat['local'][role] if z not in basis['initial'])
    artifacts=sum(x['requested'] for x in q['items'] if x['phase']=='artifact')
    assert artifacts==(57319 if role=='W' else 0)
    leaves=red['counter_after']['read_bytes']-red['initial']['nonshared_requests']-artifacts
    loader_delta=files['trusted_h.py' if role=='H' else 'targeted_validator.py']['bytes']-prior_files['trusted_h.py' if role=='H' else 'targeted_validator.py']['bytes']
    assert loader_delta==-8
    subtotal=leaves+loader_delta+q['total']['read_bytes']+1038
    after[role]=dict(residual=leaves,loader_delta=loader_delta,source_and_output=q['total']['read_bytes'],
        already_in_source_and_output=artifacts,codec=1038,selected=subtotal)
root=before['ROOT']['counter_after']['read_bytes']-before['ROOT']['initial']['nonshared_requests']
root+=fixed_cost['selected_requests']+runtime_cost['selected_requests']+model['SDK_initial_read']
snap=env['joint_named_read_snapshot'](root,{k:q['selected'] for k,q in after.items()})
held_sum=sum(x['body_and_EOF_requested'] for x in originals[:111])
revised=held_sum+snap['named_charge_total']
assert held_sum==24731436-16+1038 and snap['state']=='PARTIAL_WITH_EXTERNAL_UNKNOWN'
assert snap['named_charge_total']==root+sum(q['selected'] for q in after.values())
read_scenario=dict(ROOT=root,root_profile=runtime_cost,manifest=fixed_cost,extra_root_source=runtime[-1],
    role_substitution=after,partial=snap,external_current_once=held_sum,if_joint=revised,reference=33554432,
    gap_if_joint=revised-33554432,extra_if_all_fallback=fixed_cost['additional_if_each_name_falls_back']+runtime_cost['additional_if_each_name_falls_back'])
assert 'if shared is None:' in WH and WH.count('module_origins(')==4 and W.count('verify_loaded_origins(')==5
passes=dict(H=2,L=2,W=22)
io={role:j['by_role'][role]['projected_after']+q['calls']+passes[role] for role,q in ans['reader'].items()}
new_cost=sum(io.values())
assert new_cost==8205+33+26==8264
calls=dict(prior_partial=8205,current_partial=new_cost,roles=io,extra_basic_reads=33,codec_cache_queries_at_prior_frequency=26,
    revised_cache=1276+26,remaining_before_unpriced=10000-new_cost,formal_reference=10000)

assert len(set(x['path'] for x in originals[:111]))==111
draft=HERE/'catalogue.codec.unapproved.json'
create(draft,encode(dict(schema='g2-v1356-r56-current-catalogue-plus-codec/1',source=j['catalogue'],build=j['candidate'],
        historical_refusal=diagnostic,current_observation=batch,approved=False,formal_dispatch_allowed=False,execution_authorized=False,
        **new)))
body={'schema':'g2-v1356-unapproved-profiles-and-observed-codec/1','anchor':ledger,'source':batch,'inventory':allfiles,
    'reference':diagnostic,'program':make(Path(__file__)),'state':'OFFLINE_ORIGIN_CORRECTION_ONLY_QUALIFICATION_OPEN',
    'interpreter':orig,'returned':terminal['exit'],'eof':terminal['eof'],'held':r['held'],'released':r['released'],
    'codec':codec,'new_cache_reference':ans['codec'][2],'current_cache_present':False,'checks':ans['checks'],
    'reader':ans['reader'],'catalogue':make(draft),'counts':counts,'handle_cases':controls,'prior_slot_proof':v13['proof'],
    'prior_pricing':j['independent'],'partial_calls':calls,'partial_read':read_scenario,
    'scope_limits':['Historical module content in V1353 remains UNKNOWN. The added source has current read-only provenance only.',
    'All predicate checks in this isolated Python use the reconstructed H table. No L/W activation or pooled custody claim.',
    'Only the current three file-reader sites and cache predicate replays are measurements. Projection assumes documented earlier role ordering, frequency, directory depths, output widths and module set.',
    'A held primary window of 111 distinct files is counted once. The four-role subset is a separate conditional substitution for prior V1311 reads. No general claim that 32 MiB includes every outer term.',
    'No additional grouped source credit, no authority or role startup, no controlled tree replay, no change to live qualification.'],
    'formal_approved_resources':a['formal_approved_resources'],'formal_native_starts':0,'formal_native_remaining':1,
    'formal_R56_starts':0,'role_starts':0,'automatic_retries':0,'ordinary_remaining':0,'formal_dispatch_allowed':False,
    'actual_formal_overrun':'UNKNOWN'}
out=HERE/'independent.json'
create(out,encode(body))
print(make(out),make(draft),calls,read_scenario['gap_if_joint'])
