"""Read the completed W and the V1136 baseline. No role execution."""
from collections import Counter
from copy import deepcopy
import ast
import re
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
ledger=checked(ROOT/"G2_V1205_PARTIAL_LEDGER_V1.json","07a67ba5d59ca3ab76d870c986c264c530df78f08c7e38a1129f963e9d3a0148")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1205'
assert prior['acceptance']['sha256']=='cf4556a791e99d44fdcdd8ba9fc454f7fadf140f20c60ee79afb87906aa028a2'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError("assertions required")
def wire(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode()+b'\n'
outer_ref=checked(ROOT/'G2_V1209_R56_R1_CAPPED_W_COMPONENT_V1/outside.actual.json',
    '95960af9c6db54afb861f5d2a9135840668b50d5203131f45b1806040d1ae086')
outer=doc(outer_ref)
birth=doc(outer['birth'])
start=birth['birth']
launch=doc(birth['intent'])
ann=json.loads(read(outer['stdout']))
assert not read(outer['stderr']) and outer['pipes_closed'] and outer['communicate_returned']
assert outer['original_close_returned'] and outer['exit_code']==outer['ordinary_component_remaining']==0
assert all(start[k]==outer['terminal'][k] for k in ('pid','created'))
assert int(start['exited'])==0 and int(start['created'])<int(outer['terminal']['exited'])
assert outer['inside']==ann['receipt']
local=doc(outer['inside'])
i=doc(local['intent'])
assert local['host_pid']==i['host_pid']==start['pid']
assert local['state']==ann['state']=='PASS_ORDINARY_CAPPED_W_COMPONENT_ONLY' and local['budget']==ann['budget']
assert i['checker']==launch['source'] and i['scope']==launch['scope']
read(i['checker']);read(i['scope'])
assert local['remaining']==local['automatic_retries']==local['formal_R56_starts']==local['formal_native_starts']==0
assert local['source_handles_closed'] and local['sources_rechecked'] and local['tool_free']
assert local['native']==dict(state='RELEASE_CONFIRMED',views=0,handles=0,return_slots=0,calls=0,ownership_unknown=False)
plan=doc(i['build'])
assert plan['anchor']==ledger and not plan['formal_dispatch_allowed'] and plan['worktree']==i['inputs']['candidate']
for record in (plan['scope'],plan['R52_contract'],plan['patch'],plan['source'],plan['worktree']):read(record)
tr=doc(plan['trace_conflict'])
baseline=tr['archived_ordinary_results']['V1136']
source=plan['source']
candidate=plan['worktree']
proposal=doc(i['inputs']['proposal'])
assert proposal['resources'][0]['approved_maximum'] is None
assert i['limited']['trace']==proposal['resources'][0]['proposed_maximum']['trace_callbacks']==20480
assert set(local['source_stats'])==set(i['inputs']) and len(i['inputs'])==13
for name,row in i['inputs'].items():
    assert len(read(row))==local['source_stats'][name][2] and local['source_stats'][name][4]==1
control=doc(i['controls'])
assert control['busy']=='TRACE_TOOL_OCCUPIED' and control['build']==i['build']
for case in ('error','exit'):
    pair=[v for v in control['cases'] if v['kind']==case]
    assert [v['unrelated'] for v in pair]==[0,4096] and pair[0]['callbacks']==pair[1]['callbacks']
    assert all(v['restored'] and v['callbacks']==sum(v['detail'].values()) for v in pair)
iface=doc(plan['features'])
assert launch['image']==doc(iface['intent'])['inputs'][0]
for case in ('caught','uncaught'):
    records=[v for v in iface['rows'] if v['case']==case]
    assert records[1]['total']-records[0]['total']==4096 and records[3]['total']==records[2]['total']
    assert all('RAISE' in v['exact_before_store_at_call'] for v in records[2:])
def methods(row):
    tree=ast.parse(read(row))
    subject,=[n for n in tree.body if getattr(n,'name',None)=='Subject']
    tree.body.remove(subject)
    return ast.dump(tree),{n.name:ast.dump(n) for n in subject.body if isinstance(n,ast.FunctionDef)}
oldbody,oldfuncs=methods(source)
newbody,newfuncs=methods(candidate)
changed=sorted(k for k in oldfuncs.keys()|newfuncs.keys() if oldfuncs.get(k)!=newfuncs.get(k))
assert oldbody==newbody and changed==['_monitor_invocation','invoke','trace']
driver=i['inputs']['Driver']
main,=[n for n in ast.parse(read(driver)).body if getattr(n,'name',None)=='main']
call,=[n.lineno for n in ast.walk(main) if isinstance(n,ast.Call) and getattr(n.func,'id',None)=='call']
assert call==1058
proof=read(local['witness'])
oldjournal=read(baseline['witness'])
oldrows=list(map(json.loads,oldjournal.splitlines()))
rows=proof.splitlines(keepends=True)
assert len(rows)==len(oldrows)==len(local['rows'])==20
new_root=Path(local['witness']['path']).parent
old_root=Path(baseline['witness']['path']).parent
assert new_root!=old_root
v6=doc(a['thesis_V1151_scoped_evidence']['index'])['R56']['W']['observed_files']
assert len(v6) in (76,77)
def replacement(text):
    return text.replace(candidate['path'],source['path']).replace('_worktree_observation_component.','_r56_target_W.')
def normalize(data):
    if isinstance(data,list):return [normalize(x) for x in data]
    if isinstance(data,dict):return {k:replacement(v) if k=='full_traceback' else normalize(v) for k,v in data.items()}
    return data
seen=set()
cumulative=0
totals=Counter()
stats=Counter()
mon=Counter()
inventory={}
emitted=0
metrics=[]
missed=[]
for old,line,measurement in zip(oldrows,rows,local['rows'],strict=True):
    fresh=json.loads(line)
    assert wire(fresh)==line and len(line)==measurement['journal_bytes'] and digest(line)==measurement['sha256']
    key=fresh['variant_id']
    assert key==measurement['variant']==old['variant_id']==fresh['witness']['variant_id']
    assert key not in seen and fresh['result']==old['result'] and fresh['result']['status']=='PASS'
    seen.add(key)
    assert measurement['subject_released'] and measurement['restored'] and measurement['imports']==1
    assert measurement['driver_main_code']==driver['path'] and measurement['call_line']==call
    assert measurement['main_exception_sites']==([] if key.startswith('R52-MF-T14/') else [call])
    mon.update(measurement['events'])
    assert measurement['trace']==sum(measurement['events'].values())
    cumulative+=measurement['trace']
    assert cumulative==measurement['trace_cumulative'] and cumulative<=i['limited']['trace']
    before=old['witness']
    after=fresh['witness']
    assert before.keys()==after.keys() and after['events']==before['events']
    assert after['result_statuses']==before['result_statuses'] and after['observation_complete']
    assert normalize(after['descriptors'])==before['descriptors']
    assert [x['seq'] for x in after['events']]==list(range(1,len(after['events'])+1))
    totals.update(e['event'] for e in after['events'])
    if key=='R52-MF-T01/BASE':
        t01=after['V760_t01']
        assert t01==local['T01'] and t01['consumed']==before['V760_t01']['consumed']
        assert t01['loaded']==before['V760_t01']['loaded'] and len(t01['consumed'])==4
        ext=t01['extension_images']
        assert ext['rows']==before['V760_t01']['extension_images']['rows'] and len(ext['rows'])==2
        for n,meta in t01['consumed'].items():
            orig=i['inputs']['T01_'+n]
            assert meta['source_closed'] and all(meta[field]==orig[field] for field in ('path','sha256','bytes'))
        assert all(v['same_ntstatus']==0 and v['source_closed'] and v['unmap_returned'] for v in ext['rows'])
        assert ext['metadata_request_bytes']==4100+2048*ext['enumerated_modules']+96*len(ext['rows'])
    files=after['output_charges']
    assert files.keys()==before['output_charges'].keys()
    for leaf,billed in files.items():
        rel=key.replace('/','__')+'/'+leaf
        p=new_root/rel
        refpath=old_root/rel
        raw=p.read_bytes()
        other=refpath.read_bytes()
        assert digest(other)==v6[rel]['sha256']
        assert p.stat().st_nlink==1 and rel not in inventory
        if len(raw)!=billed:
            assert len(raw)==0 and not fresh['result']['protocols'][leaf]
            missed.append([rel,billed])
        if raw!=other:
            stats[leaf]+=1
            revised=json.loads(raw)
            prior=json.loads(other)
            if leaf=='SOURCE_LOCK.json':
                pins=revised['input_pins']
                assert pins.pop(candidate['path'])==candidate['sha256']
                pins[source['path']]=source['sha256']
            elif leaf=='RESOURCE_LEDGER.json':
                field='source_output_charges_before_ledger_write'
                assert set(revised[field])==set(prior[field])
                for name in revised[field]:
                    assert revised[field][name]==files[name] and prior[field][name]==before['output_charges'][name]
                revised[field]=prior[field]
            else:
                assert leaf in ('RESULTS.json','EARLY_FAILURE.json')
                revised=normalize(revised)
            assert revised==prior
        emitted+=billed
        inventory[rel]=dict(bytes=len(raw),charged=billed,sha256=digest(raw),protocol=fresh['result']['protocols'][leaf])
    metrics.append(dict(variant=key,trace=measurement['trace'],milestones=len(after['events']),charged=sum(files.values())))
assert {p for p in new_root.rglob('*') if p.is_file()}=={new_root/k for k in inventory}|{Path(local['witness']['path'])}
assert len(inventory)==76 and len(missed)==2
assert totals['SYNTHETIC_CALLBACK']==66 and totals['INJECTED_FAILURE']==37 and sum(totals.values())==1121
assert sum(mon.values())==cumulative==local['budget']['trace']==6138
assert len(seen)==20 and len({s.split('/')[0] for s in seen})==14
assert emitted+len(proof)==local['budget']['payload']
assert all(n<=i['limited'][k] for k,n in local['budget'].items())
stored=sum(x['bytes'] for x in inventory.values())+len(proof)
assert stored==189283 and emitted+len(proof)-stored==sum(x[1] for x in missed)
print('verified',stats,mon,cumulative,stored,missed)

remaining={k:i['limited'][k]-n for k,n in local['budget'].items() if k!='handles'}
envelope=dict(schema='g2-v1210-R56-original-W-comparison/1',state='PASS_ARCHIVED_CAPPED_COMPONENT_AND_EVENT_EQUIVALENCE_ONLY',
 anchor=ledger,outside=outer_ref,terminal=outer['terminal'],exit=outer['exit_code'],candidate=candidate,
 previous=source,changed=changed,controls=i['controls'],runtime_control=plan['features'],
 earlier=baseline,trace_guard=plan['trace_conflict'],component=outer['inside'],intent=local['intent'],
 driver=driver,witness=local['witness'],templates=len({x.split('/')[0] for x in seen}),variants=len(rows),
 per_variant=metrics,trace_categories=dict(mon),selected_R1_used=dict(deterministic_fault_raises=totals['INJECTED_FAILURE'],
 synthetic_callback_invocations=totals['SYNTHETIC_CALLBACK'],execution_variants=len(rows),
 persisted_milestones=sum(totals.values()),trace_callbacks=cumulative),
 limits=i['limited'],remaining_under_fixture_limits=remaining,
 reference_trace=baseline['counts']['trace_callbacks'],reduction_vs_V1136=baseline['counts']['trace_callbacks']-cumulative,
 same_ordered_milestones=sum(totals.values()),same_variant_results=len(rows),
 changed_artifacts_by_leaf=dict(stats),variant_files=inventory,charged_payload=local['budget']['payload'],
 retained_payload=stored,failed_before_write=missed,output_read_if_one_body_plus_eof=stored+len(inventory)+1,
 extra_worktree_source_bytes=plan['delta_bytes'],W_journal_size_delta=len(proof)-len(oldjournal),
 T01_six_inputs_held=True,T01_extensions_same_as_prior=True,observed_image_count=ext['enumerated_modules'],
 prior_image_count=oldrows[0]['witness']['V760_t01']['extension_images']['enumerated_modules'],
 added_image_metadata_requests=ext['metadata_request_bytes']-oldrows[0]['witness']['V760_t01']['extension_images']['metadata_request_bytes'],
 ordinary_group_remaining=0,formal_native_starts=0,formal_native_remaining=1,formal_R56_starts=0,formal_28_54='NOT_RUN',
 formal_dispatch_allowed=False,actual_formal_overrun='UNKNOWN',protected_writes=0,
 scope=['Only one ordinary W exercise with local worktree code. The actual unmodified Driver and original oracle were used. V941 still names the old worker.',
 'The 20 verdicts and all milestone records compare exactly without normalization. Only filenames, module qualifiers, corresponding candidate hash and output length counters were normalized for secondary artifact comparison.',
 'This diagnostic holds 13 explicit inputs. The loaded T01 extension identities matched. The additional enumerated image is not identified by this prior receipt.',
 'No issuer, ROOT, H or L ran here. No new protected publication, full W closure, worst-case trace bound, memory enforcement or official resource approval is inferred.'])
target=HERE/'original_comparison.actual.json'
body=encode(envelope)
if target.exists():assert target.read_bytes()==body
else:create(target,body)
print(json.dumps([ref(target,body),ref(Path(__file__),Path(__file__).read_bytes()),remaining]))
