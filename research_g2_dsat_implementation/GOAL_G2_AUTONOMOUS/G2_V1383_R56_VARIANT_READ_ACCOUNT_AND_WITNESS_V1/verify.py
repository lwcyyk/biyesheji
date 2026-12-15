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
root82=ROOT/'G2_V1382_R56_ORIGINAL_VARIANT_SDK_READBACK_V1'
scope=checked(root82/'SCOPE.md','df2ec875bd231481d178cee55ef6084859689e91b736806cc3d0558208eaca35')
script=checked(root82/'probe.py','6a45f495955952b44aa68a227b66ee0a9bd18cb1f95b9035041558b8fe07d970')
live_source=checked(ROOT/'G2_V1381_R56_LIVE_INTERPRETER_AND_CODE_JOIN_V1'/'independent.json','d97ae5b85fb348017ba2ea6a537a4289994093e6a6186993c31e7ae8b93a78f4')
credentials=doc(live_source)
current=credentials['previous']
revised=doc(current)
rows=revised['current_physical']
assert len(rows)==114 and revised['previous_failure']['sha256']=='355ba7a1edb39a4a66378cac9ed34cbc5567826f65ca6ff9d31573a7d566d395'
prior_failure=doc(revised['previous_failure'])
assert prior_failure['state']=='UNKNOWN_NO_RETRY' and prior_failure['ordinary_remaining']==0
helper=win['helper']
assert helper['sha256']=='a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c'
assert win['owner']['sha256']=='e0feed5c58d7abce2d7689d5e2c5c604282f83e2dd8b17eb4ee2e2bf750f4beb'
def method(src,key):return next(t for t in ast.parse(src).body if getattr(t,'name',None)==key)
traces=[json.loads(line)for line in read(pr['raw_witness']).splitlines()]
assert len(traces)==20
subject=doc(pr['independent'])
rootpins=Path(pr['raw_witness']['path']).parent
earlypins=Path(prior_failure['W_artifacts'][0]['path']).parent
files1311={Path(v['path']):v for v in subject['inventory']if Path(v['path']).parent.parent==rootpins}
files1376={Path(v['path']):v for v in prior_failure['W_artifacts']}
assert len(files1311)==76 and len(files1376)==8 and sum(x['bytes']for x in files1311.values())==57243
assert len(set(files1311)|set(files1376))==84 and set(files1311).isdisjoint(files1376)
source_names=['r56_descriptor','file_facade','process_facade','direct_sdk']
sources={k:files[k+'.py']for k in source_names}
abi=files['g2_platform_abi.cp312-win_amd64.pyd']
for part in [*sources.values(),abi,files['root_provider.py']]:
    assert any(all(x[k]==part[k]for k in ('path','bytes','sha256')) for x in rows)
    read(part)
calls=method(Rp,'independent_artifacts')
all_names=next(ast.literal_eval(n.value)for n in calls.body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None)=='all_names')
caps=dict(zip(all_names,(4096,2048,4096,12288,4096,1024,1024,8192),strict=True))
assert 'caps = dict(zip(all_names, (4096, 2048, 4096, 12288, 4096, 1024, 1024, 8192)))' in Rp
assert 'entries = protection.api.files.enumerate_directory(directory_handle.value, max_calls=4)' in Rp
assert 'facts, body = protection.api.file_bytes(directory / name, caps[name])' in Rp
variants=[t['variant_id']for t in traces]
assert len(variants)==len(set(variants))==20 and all(t['witness']['observation_complete'] for t in traces)
for x in traces:
    p=rootpins/x['variant_id'].replace('/','__')
    assert p.is_dir() and not p.lstat().st_file_attributes&0x400
    assert {t.name for t in files1311 if t.parent==p}==set(x['witness']['output_charges'])=={q.name for q in p.iterdir()}
assert set(caps)=={t.name for t in files1376}=={q.name for q in earlypins.iterdir()}
assert all(row['bytes']<=caps[p.name] and p.stat().st_nlink==1 for p,row in {**files1311,**files1376}.items())

import collections
outer=checked(root82/'actual'/'outside.actual.json','194bea3696e223e73715a1b5e3589ab39f8218e27a4a12768335b2d40c92e7b9')
result=doc(outer)
ticket=doc(result['intent'])
terminal=doc(result['terminal'])
born=doc(terminal['birth'])
r=doc(terminal['stdout'])
cfg=doc(born['request']['cfg'])

assert result['state']=='ARCHIVED_ARTIFACT_DIRECT_SDK_READS_ONLY'
assert ticket['owner']['sha256']=='258ba2b44a14e273919bea89b2f2ac7dca7670836cadd0b528f1bdf19402943a'
assert result['anchor']==ticket['anchor']==ledger and ticket['provider']==files['direct_sdk.py']
assert not any(result[k] for k in ('role_starts','automatic_retries','ordinary_remaining','protected_writes','formal_native_starts','formal_R56_starts','formal_dispatch_allowed'))
assert ticket['quota']==1 and terminal['closed'] and terminal['exit']==0 and not terminal['late'] and not read(terminal['stderr'])
assert terminal['eof']==dict(stdout=True,stderr=True) and born['origin']==result['intent'] and born['request']==r['request']
assert born['request']['parent']==ticket['holder']['pid'] and born['request']['pid']==terminal['original']['pid']
assert {**terminal['original'],'exited':'0'}==born['original'] and int(terminal['original']['exited'])>int(terminal['original']['created'])
assert ticket['start']<=result['ready']<=born['at']<r['ended']<=terminal['at']<=result['rechecked_at']<result['end']<ticket['end']
assert cfg['data_only'] and not cfg['approved'] and cfg['caps']==caps and cfg['tools']==sources and cfg['abi']==abi
assert not r['terminal'] and r['peak']==1 and r['calls']==result['calls'] and r['total']==result['requested']
assert len(r['observed'])==len(cfg['directories'])==21
assert r['states']==['OWNED','CLOSED']*105 and sum(r['completed'].values())+len(r['states'])==r['calls']
guards=doc(result['originals'])
assert len(guards)==len({x['identity']for x in guards})==result['held']==result['released']==207
held={item['path']:item for item in guards}
for z in guards:
    p=Path(z['path'])
    value=p.read_bytes()
    assert p.resolve()==p and z['bytes']==len(value) and digest(value)==z['sha256'] and z['links']==p.stat().st_nlink
    assert z['body_and_EOF_requested']==len(value)+1
assert all(all(t[k]==held[t['path']][k]for k in ('bytes','sha256','identity','links'))for t in rows)
for z in [*sources.values(),abi,files['root_provider.py'],pr['raw_witness'],*files1311.values(),*files1376.values()]:
    assert all(z[k]==held[z['path']][k]for k in ('path','bytes','sha256'))
    assert held[z['path']]['links']==1
paths={}
for node in ast.parse(WH).body:
    if isinstance(node,ast.Assign)and getattr(node.targets[0],'id',None)in ('BASE','INNER_OUTPUT','HOST_OUTPUT'):
        assert all(isinstance(p,(ast.Assign,ast.Name,ast.Load,ast.Store,ast.BinOp,ast.Add,ast.Constant)) for p in ast.walk(node))
        exec(compile(ast.Module([node],type_ignores=[]),'<path constants>','exec'),{'__builtins__':{}},paths)
inner=Path(paths['INNER_OUTPUT'])
assert inner.parent.name=='verification_runs'
def path_width(p):
    # FileFacade.identity queries a UTF-16 string with room for the prefix and the terminal zero.
    units=len(str(p).encode('utf-16-le','surrogatepass'))//2
    assert units+5<512
    return (units+5)*2
def identity(p):
    return [['file_identity',24],['file_standard',24],['file_attributes',8],['file_final_path',path_width(p)]]
def inspect(activity,p,q,tally,body=None):
    if body is None:
        scans=sum(1 for k,n in activity if k=='directory_enum_batch')
        assert 1<=scans<=4
        mid=[['directory_enum_batch',1024]]*scans
        tally['directories']+=1;tally['enumerations']+=scans
    else:
        mid=[['ReadFile',min(body-i,65536)]for i in range(0,body,65536)]+[['ReadFile',1]]
        tally['files']+=1;tally['body']+=body;tally['tail']+=1;tally['empty']+=int(body==0)
    assert activity==[['CreateFileW',0],*identity(p),*mid,*identity(p),['CloseHandle',0]],(p,activity)
    actual=sum(n for k,n in activity)
    tally['requests']+=actual;tally['calls']+=len(activity)
    tally['id_and_tag']+=2*56
    tally['path']+=2*path_width(p)
    tally['as_proposed']+=actual-2*path_width(p)+2*path_width(q)
    tally['additional_if_path_fallback']+=2*1024
stats={k:collections.Counter()for k in ('V1311','V1376')}
seen=set()
for planned,obs in zip(cfg['directories'],r['observed'],strict=True):
    kind=obs['kind'];p=Path(obs['directory'])
    assert kind==planned['kind'] and p==Path(planned['path']) and p not in seen
    seen.add(p)
    assert p in ([rootpins/v.replace('/','__') for v in variants]if kind=='V1311'else [earlypins])
    projected=inner/p.name
    t=stats[kind]
    assert obs['before']==obs['after'] and obs['before']['directory'] and len(obs['before']['identity'])==48
    assert len(obs['entries'])==len(set(obs['entries'])) and set(obs['entries'])==set(obs['files'])==set(planned['files'])
    inspect(obs['activity'],p,projected,t)
    for name,rec in obs['files'].items():
        q=p/name;pin=held[str(q)]
        assert all(v==pin[k]for k,v in planned['files'][name].items())
        assert pin['bytes']<=caps[name] and not rec['facts']['directory']
        assert rec['facts']['identity']==pin['identity'] and rec['facts']['bytes']==pin['bytes']
        assert rec['sha256']==pin['sha256']
        inspect(rec['activity'],q,projected/name,t,pin['bytes'])
for t in stats.values():
    assert t['requests']==t['body']+t['tail']+t['id_and_tag']+t['path']+t['enumerations']*1024
assert sum(t['requests']for t in stats.values())==r['total'] and sum(t['calls']for t in stats.values())==r['calls']
measured=stats['V1311']
assert measured['files']==76 and measured['directories']==20 and measured['body']+measured['tail']==57319
assert stats['V1376']['files']==8 and stats['V1376']['body']==prior_failure['counts']['payload']
assert measured['body']+measured['tail']==pr['read_attribution']['workload_components']['artifact_reads']
# Distinct ROOT calls. The V1356 formula only includes the earlier W copy of the 76 reads.
assert 'independent_artifacts(h, protection, self_identity, state["named_child_reads"])' in Rp
old_model=doc(corrected['independent'])['partial_read']
assert old_model['role_substitution']['W']['already_in_source_and_output']==57319
assert old_model['ROOT']==3854729
assert 'independent_artifacts' not in read(doc(doc(pr['actual'])['intent'])['script']).decode()

from copy import deepcopy
def value(key):
    return ast.literal_eval(next(n.value for n in ast.parse(W).body if isinstance(n,ast.Assign)and getattr(n.targets[0],'id',None)==key))
def frame(stage):
    row,=[n for n in ast.walk(method(W,'run_worker')) if isinstance(n,ast.Call) and ast.unparse(n.func)=='store.emit'
          and isinstance(n.args[0],ast.Constant) and n.args[0].value==stage]
    return row.args[1]
formatter=dict(json=json)
exec(compile(ast.Module([method(W,'canonical')],type_ignores=[]),'<V1337 format>','exec'),formatter)
canon=formatter['canonical']
assert all(canon(x)==b for x,b in zip(traces,read(pr['raw_witness']).splitlines(keepends=True),strict=True))
witnesses=[deepcopy(v['witness'])for v in traces]
episode=witnesses[0].pop('V760_t01')
assert set(episode)=={'consumed','loaded','extension_images'}
assert all('V760_t01'not in w for w in witnesses)
assert all(sum(1 for t in witnesses if t['variant_id']==k)==1 for k in variants)
assert sum(len(x['events'])for x in witnesses)==1121
pieces=[t for t in ast.walk(method(W,'run_worker')) if isinstance(t,ast.Assign)and ast.unparse(t.targets[0]).startswith("witness['T01_")]
assert {ast.unparse(t.targets[0]) for t in pieces}=={"witness['T01_python_consumed']","witness['T01_loaded_paths']","witness['T01_extension_backing']"}
witnesses[0].update(T01_python_consumed=episode['consumed'],T01_loaded_paths=episode['loaded'],
                    T01_extension_backing=episode['extension_images'])
labels=['CONTROL_FLOW_WITNESS.json','LOCAL_RESULTS.json']
base_expr=next(x.value for x in method(W,'run_worker').body if isinstance(x,ast.Assign)and ast.unparse(x.targets[0])=='results')
assert all(ast.unparse(x.func)=='variant_ids'for x in ast.walk(base_expr)if isinstance(x,ast.Call))
objects=eval(compile(ast.Expression(base_expr),'<initial state>','eval'),{'__builtins__':{},'variant_ids':lambda:variants})
assert 'current.update(result)' in W and 'self.budget.current_row["driver_main_entry_observed"] = True' in W
for obj,item in zip(objects,traces,strict=True):
    assert obj['variant_id']==item['variant_id'] and item['result']['status']=='PASS'
    obj.update(executed=True,driver_main_entry_observed=True)
    obj.update(item['result'])
context=dict(witnesses=witnesses,infrastructure=None,results=objects,passed=True,
             SELECTOR=value('SELECTOR'),DRIVER_SHA=value('DRIVER_SHA'),variant_ids=lambda:variants)
widths={}
for name in labels:
    expr=frame(name)
    assert all(ast.unparse(x.func)=='variant_ids'for x in ast.walk(expr)if isinstance(x,ast.Call))
    payload=canon(eval(compile(ast.Expression(expr),'<current output expression>','eval'),{'__builtins__':{}},context))
    assert len(payload)<=value('SUITE_CAPS')[name]
    width=len(payload)
    widths[name]=dict(body=width,serialized_sha256=digest(payload),bytes_and_eof=width+1,
        ordinary_identity=2*(56+path_width(inner/name)),total=width+1+2*(56+path_width(inner/name)),
        calls=11+(width+65535)//65536,cap=value('SUITE_CAPS')[name])
projected=measured['as_proposed']
witness_amount=widths[labels[0]]['total']
two=sum(t['total'] for t in widths.values())
pricing=revised['pricing']
room=pricing['remaining_selected']
terms=dict(previous_selected=pricing['selected_with_id_allowance'],before_omitted_readback=room,
    earlier_path_fallback=pricing['prior_fallback'],remaining_after_previous_fallback=pricing['remaining_if_fallback'],
    difference_if_just_body_and_EOF_after_earlier_fallback=57319-pricing['remaining_if_fallback'],
    variant_SDK_on_proposed_names=projected,remaining_after_variant_sites=room-projected,
    gap_after_witness=projected+witness_amount-room,gap_after_two_summaries=projected+two-room,
    conditional_total=pricing['selected_with_id_allowance']+projected+two,
    plus_earlier_fallback_gap=projected+two-room+pricing['prior_fallback'],
    number_of_more_calls=measured['calls']+sum(v['calls']for v in widths.values()))
assert terms['difference_if_just_body_and_EOF_after_earlier_fallback']==1408
assert terms['conditional_total']-33554432==terms['gap_after_two_summaries']


assert terms['gap_after_two_summaries']==71828 and measured['requests']==171943
records82=[make(t) for t in sorted((root82/'actual').iterdir())]
assert len(records82)==8
report=dict(schema='g2-v1383-current-output-readback-account/1',anchor=ledger,state='CURRENT_SDK_ARTIFACT_READS_SEPARATE_ROOT_PROJECTION_EXCEEDS_REFERENCE',
    source=outer,scope=scope,verifier=make(Path(__file__)),caller=ticket['owner'],component=script,inventory=records82,
    previous=live_source,earlier_price=current,variant_archive=pr['independent'],witness=pr['raw_witness'],failed_group=revised['previous_failure'],
    held=result['held'],released=result['released'],held_originals=result['originals'],terminal=result['terminal'],original=terminal['original'],
    exit=terminal['exit'],eof=terminal['eof'],roles_invoked=0,role_starts=0,ordinary_remaining=0,automatic_retries=0,
    measurements=stats,peak_borrowed_handles=r['peak'],live_end=r['terminal'],overall_calls=r['calls'],overall_requests=r['total'],
    above_cases_combined_in_budget=False,location=str(inner),summaries=widths,terms=terms,
    limits=['Actual read-only calls of the current CPython SDK on two distinct pre-existing archives. Both data groups are measured, only V1311 is used for the twenty-variant estimate.',
       'The proposed paths adjust the final-path byte buffers for their UTF-16 lengths. Directory enumeration counts are held at the observations, name fallbacks are additional.',
       'Both summary widths are conditional Python serializations of prior ordinary data. The three T01 fields are unpacked into the current shape and each result updates its initialized row. No live formal summaries were produced.',
       'V1379 partial aggregation can include control widths read with non-sized convenience reads. Neither actual formal overrun nor a complete sufficient value follows.',
       'Other required H/L receipts, final closures, wider paths, other ownership, post-error work and external supervision remain unproved.'],
    formal_approved_resources=a['formal_approved_resources'],formal_native_starts=0,formal_native_remaining=1,formal_R56_starts=0,
    protected_writes=0,formal_dispatch_allowed=False,actual_formal_overrun='UNKNOWN')
target=HERE/'independent.json'
create(target,encode(report))
print(make(target),terms)
